#!/usr/bin/env python3
"""JOBSOR round rules kept by code. Plain Python 3, nothing to install, no network.

Usage: python3 -I jobsor.py plan --log "<last 3 Log rows>" --sources apify,indeed [--now YYYY-MM-DDTHH:MM]
       python3 -I jobsor.py score --work W --must M --user-years U [--job-min-years Y] [--duties-above]
       python3 -I jobsor.py people --job J019 --route startup-hm|startup-no-hm|mnc|agency --found N --searches S --empty-in-row E
                                   [--size <employees>|mnc|unknown] [--likely found|none|not-looked]
       people: done when found reaches the target. Above 50 people (or mnc, or unknown size) it is not done until 14 searches and 3 empty in a
       row: search harder, never other teams. At 50 people or fewer, after 8 searches and 2 empty it says "fallback": other teams, in order.
       For startup-no-hm and mnc it does not say done until one likely manager was looked for (--likely found or none; default
       not-looked). The likely manager is not counted in --found. startup-hm and agency never ask.
       python3 -I jobsor.py top-jobs [--now YYYY-MM-DDTHH:MM]   (JSON on stdin: {"jobs": [...]}; picks the day's top 3 jobs, Match 75 or more;
       once picked they stay for the day: pass each job's Rank cell as "rank")
       python3 -I jobsor.py channel [--now YYYY-MM-DDTHH:MM]    (JSON on stdin: {"top", "people", "linkedin", "counts"}; Email or LinkedIn for each person)
       python3 -I jobsor.py accept-wait [--now YYYY-MM-DDTHH:MM]  (JSON on stdin: {"people": [{"id", "accepted"}]}; the first LinkedIn message goes
       4 hours after the person accepted, or after JOBSOR first saw it: "send" true or false, and "from")
       python3 -I jobsor.py one-channel [--now YYYY-MM-DDTHH:MM]  (JSON on stdin: {"people": [{"id", "via": email|request|linkedin, "status",
       "messages": [{"type", "channel", "status", "sent", "next_follow_up"}]}]}; never email and LinkedIn at once. Exit 3 = at least one no)
       python3 -I jobsor.py indeed-hook   (PreToolUse hook: reads a tool call's JSON on stdin)
       python3 -I jobsor.py stop-hook     (Stop hook: reads the Stop JSON on stdin)
Prints one JSON object on stdout. Exit 0 = ok/done, 3 = not ok (act on "problems" / "next"), 2 = bad input (hooks: 2 = block).
All times are India time (UTC + 5:30, fixed offset). --now overrides the clock, for tests.
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
PLAN_FILE = os.path.join("~", ".jobsor", "round-plan.json")
PEOPLE_LOG = os.path.join("~", ".jobsor", "people-log.jsonl")
TOP_FILE = os.path.join("~", ".jobsor", "top-jobs.json")
LI_ACCEPT_WAIT = 4  # hours from the accept to the first LinkedIn message
LATE_AFTER = 3  # days after the last email before the one LinkedIn message to someone who accepted late
TOP_MATCH, TOP_SLOTS, TOP_MAX_AGE = 75, 3, 3  # a top job: Match 75 or more, 3 days old or less, at most 3 a day
TOP_STATUSES = {"found", "contacting", "waiting for email"}
LI_MIN_CONFIDENCE = 80
LI_REQUESTS, LI_MESSAGES = 5, 10  # the gtm-api free plan's own daily caps; the profile may set lower, never higher
LI_EMAIL_ONLY = ("recruiter", "referrer", "company inbox", "likely manager")
LI_FIRST = ("hiring manager", "founder")
LEVEL_WORDS = ["entry level", "entry-level", "fresher", "freshers", "0-1 year", "0 to 1 year", "graduate trainee"]
TARGETS = {"startup-hm": 4, "startup-no-hm": 10, "mnc": 13, "agency": 1}
NEXT = [
    "search other titles in the same function",
    "search a more senior title in the same function (lead, head, manager, director)",
    "search a junior title in the same function (associate, analyst)",
    "search in a second city, or 'India'",
    "read the company's team page",
    "run a Hunter domain search for the function",
    "Google site:linkedin.com/in \"<company>\" \"<title>\" <city>",
    "Exa people search with a different spelling of the title",
    "the company's engineering blog, GitHub organisation, conference or meetup talks (authors and speakers)",
    "people from the user's college and past companies who are now at this company",
    "Hunter domain search filtered by department",
    "the job's own page and the company's About or Team page",
]
HARD_SEARCHES, HARD_EMPTY = 14, 3  # above 50 people: the least searching before "same function exhausted"
SMALL = 50
LIKELY_ROUTES = ("startup-no-hm", "mnc")
LIKELY_NEXT = "look for one likely manager (find-people step 4a), then run this again with --likely found or --likely none"
FALLBACK_AT_SEARCHES, FALLBACK_AT_EMPTY = 8, 2
FALLBACK_ORDER = "neighbouring functions, then product, data, solutions or presales, founder's office, then sales or partnerships, then marketing (never HR)"


def out(obj, code=0):
    print(json.dumps(obj, ensure_ascii=False))
    sys.exit(code)


def bad(msg):
    out({"error": msg}, 2)


def now_ist(arg):
    if not arg:
        return datetime.now(timezone.utc).astimezone(IST)
    try:
        return datetime.strptime(arg, "%Y-%m-%dT%H:%M").replace(tzinfo=IST)
    except ValueError:
        bad("--now must look like 2026-11-24T10:00")


def plan_file():
    return os.path.expanduser(PLAN_FILE)


def cmd_plan(a):
    now = now_ist(a.now)
    sources = {s.strip().lower() for s in (a.sources or "").split(",") if s.strip()}
    date = now.strftime("%Y-%m-%d")
    h = now.hour
    if h < 9:
        res = {"quiet": True, "due": []}
    else:
        window = "morning" if h < 15 else "afternoon" if h < 21 else "night"
        marker = "window: %s %s" % (window, date)
        ran = marker in (a.log or "").lower()
        due = ["replies", "follow-ups", "alerts"]
        if not ran:
            due.append("post-search")
            if "indeed" in sources:
                due.append("indeed")
            if window == "morning":
                if "apify" in sources:
                    due.append("apify")
                due.append("cant-read-retry")
        res = {"quiet": False, "window": window, "date": date, "due": due, "log_marker": marker}
    saved = dict(res, made_at=datetime.now(timezone.utc).astimezone(IST).isoformat(timespec="seconds"))
    try:
        p = plan_file()
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            json.dump(saved, f)
    except Exception:
        pass
    out(res)


def cmd_score(a):
    if not 0 <= a.work <= 45:
        bad("--work must be 0 to 45")
    if not 0 <= a.must <= 40:
        bad("--must must be 0 to 40")
    y, u = a.job_min_years, a.user_years
    if y is not None and y > u + 2:
        out({"hide": True, "why": "asks more than the user's years + 2"}, 3)
    stretch = a.duties_above or (y is not None and y >= u + 2)
    if stretch:
        level = 8
    elif y is None:
        level = 12
    else:
        level = 15
    match = int(a.work + a.must + level + 0.5)
    if stretch:
        match = min(match, 60)
    out({"work": a.work, "must": a.must, "level": level, "stretch": bool(stretch), "match": match,
         "notes": "Work %g/45, Must %g/40, Level %d/15 = %d" % (a.work, a.must, level, match)})


def log_people(rec):
    try:
        p = os.path.expanduser(PEOPLE_LOG)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        rec["at"] = datetime.now(timezone.utc).astimezone(IST).isoformat(timespec="seconds")
        with open(p, "a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass


def size_number(s):
    """Employees as a number (top of a band), or None for mnc and unknown."""
    nums = [int(x) for x in re.findall(r"\d+", str(s or "").replace(",", ""))]
    return max(nums) if nums and str(s).strip().lower() not in ("mnc", "unknown") else None


def cmd_people(a):
    t = TARGETS[a.route]
    rec = {"job": a.job, "route": a.route, "found": a.found, "target": t, "searches": a.searches, "likely": a.likely}
    size = str(a.size or "unknown").strip().lower()
    if size not in ("mnc", "unknown") and size_number(size) is None:
        bad("--size must be a number, mnc or unknown")
    n = size_number(size)
    rec["size"] = size
    nxt = NEXT[a.searches % len(NEXT)]

    def finish(**extra):
        if a.route in LIKELY_ROUTES and a.likely == "not-looked":
            log_people(dict(rec, done=False, next=LIKELY_NEXT))
            out({"done": False, "target": t, "found": a.found, "next": LIKELY_NEXT}, 3)
        log_people(dict(rec, done=True, **extra))
        out(dict({"done": True, "target": t, "found": a.found}, **extra))

    if a.found >= t:
        finish()
    if a.route == "agency":
        if a.empty_in_row >= 2 or a.searches >= 8:
            finish()
    elif a.route == "mnc" or n is None or n > SMALL:
        # 51 people and up, every MNC, size unknown: never other teams; search harder with more methods.
        if a.searches >= HARD_SEARCHES and a.empty_in_row >= HARD_EMPTY:
            finish(note="same function exhausted; contact only the people found")
    else:
        if a.searches >= HARD_SEARCHES:
            finish(note="other teams tried; contact only the people found")
        if a.searches >= FALLBACK_AT_SEARCHES and a.empty_in_row >= FALLBACK_AT_EMPTY:
            nxt = "same function exhausted: now other teams, in this order: %s; run fit.py with --fallback" % FALLBACK_ORDER
            log_people(dict(rec, done=False, next=nxt, fallback=True))
            out({"done": False, "target": t, "found": a.found, "next": nxt, "fallback": True}, 3)
    log_people(dict(rec, done=False, next=nxt))
    out({"done": False, "target": t, "found": a.found, "next": nxt}, 3)


# ---- Today's top jobs and the channel for each person (0.2.61) ----
def first_number(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    m = re.search(r"\d+(?:\.\d+)?", str(v or ""))
    return float(m.group(0)) if m else None


def first_date(v):
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", str(v or ""))
    if not m:
        return None
    try:
        return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3))).date()
    except ValueError:
        return None


def truthy(v):
    if isinstance(v, str):
        return v.strip().lower() in ("yes", "true", "1", "y")
    return bool(v)


def lower_keys(d):
    return {str(k).strip().lower().replace(" ", "_"): v for k, v in d.items()} if isinstance(d, dict) else {}


def day_label(d):
    return "%d %s" % (d.day, d.strftime("%b"))


def read_input_json():
    d = read_stdin_json()
    if d is None:
        bad("stdin must be JSON")
    return d


def top_state_file():
    return os.path.expanduser(TOP_FILE)


def rank_today(v, today):
    """The place (1, 2 or 3) in a tracker Rank cell that carries today's label, "Top 2 (9 Dec)"; else None."""
    m = re.fullmatch(r"\s*top\s+([1-9])\s*\((.+)\)\s*", str(v or ""), re.I)
    return int(m.group(1)) if m and m.group(2).strip().lower() == day_label(today).lower() else None


def cmd_top_jobs(a):
    now = now_ist(a.now)
    today = now.date()
    d = read_input_json()
    jobs = d.get("jobs") if isinstance(d, dict) else d
    if not isinstance(jobs, list):
        bad('stdin must be {"jobs": [...]} or a list of jobs')
    rows, ineligible, ranked_today = {}, [], []
    for raw in jobs:
        j = lower_keys(raw)
        jid = str(j.get("id") or j.get("job_id") or "").strip()
        if not jid:
            continue
        match = first_number(j.get("match"))
        posted = first_date(j.get("posted"))
        status = str(j.get("status") or "").strip().lower()
        source = str(j.get("source") or "").lower()
        chosen = truthy(j.get("chosen")) or "chosen by you" in str(j.get("next_step") or "").lower() or source.startswith("pasted link")
        why = None
        if status not in TOP_STATUSES:
            why = "status %s" % (j.get("status") or "unknown")
        elif not chosen and (match is None or match < TOP_MATCH):
            why = "Match below %d" % TOP_MATCH
        elif not chosen and (posted is None or (today - posted).days > TOP_MAX_AGE):
            why = "older than %d days or no Posted date" % TOP_MAX_AGE
        is_post = " post by " in source or source.startswith("post")
        rows[jid] = {"id": jid, "match": match, "posted": posted.isoformat() if posted else "", "source": j.get("source", ""),
                     "size": j.get("size", ""), "chosen": chosen, "ok": why is None,
                     "key": (0 if chosen else 1, -(match or 0), -(posted.toordinal() if posted else 0), 0 if is_post else 1, jid)}
        place = rank_today(j.get("rank"), today)
        if place:
            ranked_today.append((place, rows[jid]["key"], jid))
        elif why:
            ineligible.append({"id": jid, "why": why})
    ranked = sorted((r for r in rows.values() if r["ok"]), key=lambda r: r["key"])
    # Today's jobs are fixed once picked: contacted, answered or closed, they keep their slot, and no later job takes it. The tracker's
    # Rank column is the memory (a cloud round starts with an empty disk); the local file only adds what the tracker does not have yet.
    top = [i for _, _, i in sorted(ranked_today)]
    try:
        with open(top_state_file()) as f:
            st = json.load(f)
        if st.get("date") == today.isoformat():
            top += [str(x) for x in st.get("top", [])]
    except Exception:
        pass
    top = list(dict.fromkeys(top))[:TOP_SLOTS]
    for r in ranked:  # only a slot nobody has had today is filled
        if len(top) >= TOP_SLOTS:
            break
        if r["id"] not in top:
            top.append(r["id"])
    try:
        os.makedirs(os.path.dirname(top_state_file()), exist_ok=True)
        with open(top_state_file(), "w") as f:
            json.dump({"date": today.isoformat(), "top": top}, f)
    except Exception:
        pass
    label = day_label(today)
    blank = {"match": None, "posted": "", "source": "", "size": "", "chosen": False}
    out_top = [dict({k: rows.get(i, blank)[k] for k in blank}, rank=n + 1, label="Top %d (%s)" % (n + 1, label), id=i)
               for n, i in enumerate(top)]
    res = {"date": today.isoformat(), "threshold": TOP_MATCH, "none": not top, "top": out_top,
           "ranked": [r["id"] for r in ranked], "ineligible": ineligible}
    if not top:
        res["note"] = "no job reaches Match %d: LinkedIn sends nothing today and the requests are saved" % TOP_MATCH
    out(res)


def li_connected(v):
    if isinstance(v, str):
        return v.strip().lower().startswith("yes")
    return bool(v)


def cmd_channel(a):
    now = now_ist(a.now)
    tomorrow = now.date() + timedelta(days=1)
    d = read_input_json()
    if not isinstance(d, dict):
        bad("stdin must be an object")
    li = lower_keys(d.get("linkedin"))
    counts = lower_keys(d.get("counts"))
    connected = li_connected(li.get("connected"))
    cap = min(int(first_number(li.get("requests_a_day")) or LI_REQUESTS), LI_REQUESTS)
    left = max(0, cap - int(first_number(counts.get("requests_today")) or 0))
    top = [lower_keys(t) for t in (d.get("top") or [])]
    top_pos = {str(t.get("id")): n for n, t in enumerate(top)}
    top_posted = {str(t.get("id")): first_date(t.get("posted")) for t in top}
    results, cands = {}, []
    people = d.get("people") or []
    for n, raw in enumerate(people):
        p = lower_keys(raw)
        pid = str(p.get("id") or p.get("person_id") or "")
        job = str(p.get("job") or p.get("job_id") or "")
        kind = str(p.get("contact_as") or "").strip().lower()
        conf = first_number(p.get("confidence"))
        link = str(p.get("linkedin") or "").lower()
        # Someone told "LinkedIn tomorrow" keeps their turn while the job is still fresh, though today has its own top jobs.
        waited = first_date(p.get("posted")) if str(p.get("channel") or "").strip().lower() == "linkedin tomorrow" else None
        if waited is not None and job not in top_pos and (now.date() - waited).days <= TOP_MAX_AGE:
            top_pos[job], top_posted[job] = -1, waited
        why = None
        if any(kind.startswith(k) for k in LI_EMAIL_ONLY):
            why = "%s: always email" % (p.get("contact_as") or "this type")
        elif not connected:
            why = "LinkedIn is not connected"
        elif job not in top_pos:
            why = "not a top job today"
        elif conf is None or conf < LI_MIN_CONFIDENCE:
            why = "confidence %s, below %d" % ("not scored" if conf is None else int(conf), LI_MIN_CONFIDENCE)
        elif "linkedin.com/in/" not in link:
            why = "no linkedin.com/in/ link"
        if why:
            results[pid] = {"id": pid, "channel": "Email", "why": why}
        else:
            first = 0 if any(kind.startswith(k) for k in LI_FIRST) else 1
            cands.append((top_pos[job], first, -conf, n, pid, job))
    cands.sort()
    for _, _, _, _, pid, job in cands:
        if left > 0:
            left -= 1
            results[pid] = {"id": pid, "channel": "LinkedIn", "why": "top job, confidence 80 or more, a request is free today"}
            continue
        posted = top_posted.get(job)
        if posted is not None and (tomorrow - posted).days <= TOP_MAX_AGE:
            results[pid] = {"id": pid, "channel": "LinkedIn tomorrow", "why": "all of today's requests are used"}
        else:
            results[pid] = {"id": pid, "channel": "Email", "why": "all of today's requests are used and the job will be too old tomorrow"}
    ordered = [results[str(p.get("id") or p.get("person_id") or "")] if isinstance(p, dict) else None
               for p in [lower_keys(x) for x in people]]
    out({"people": [r for r in ordered if r], "requests_left": left, "linkedin_connected": connected})


def cmd_accept_wait(a):
    now = now_ist(a.now)
    d = read_input_json()
    if not isinstance(d, dict) or not isinstance(d.get("people"), list):
        bad('stdin must be {"people": [...]}')
    res = []
    for raw in d["people"]:
        p = lower_keys(raw)
        at = parse_time(str(p.get("accepted") or "").strip())
        row = {"id": str(p.get("id") or "")}
        if at is None:
            row.update(send=False, why="no accepted time: write the time now in Notes, then wait %d hours" % LI_ACCEPT_WAIT)
        else:
            at = at.replace(tzinfo=IST) if at.tzinfo is None else at.astimezone(IST)
            start = at + timedelta(hours=LI_ACCEPT_WAIT)
            row.update(send=now >= start, **{"from": start.strftime("%Y-%m-%dT%H:%M")})
        res.append(row)
    out({"wait_hours": LI_ACCEPT_WAIT, "people": res})


def cmd_one_channel(a):
    """May JOBSOR write to this person by this channel now? Never on email and LinkedIn at the same time."""
    today = now_ist(a.now).date()
    d = read_input_json()
    if not isinstance(d, dict) or not isinstance(d.get("people"), list):
        bad('stdin must be {"people": [...]}')
    res = []
    for raw in d["people"]:
        p = lower_keys(raw)
        via = str(p.get("via") or "").strip().lower()
        if via not in ("email", "request", "linkedin"):
            bad('"via" must be email, request or linkedin')
        if not isinstance(p.get("messages"), list):
            bad('"messages" is required: every Messages row of this person, on any job ([] when none)')
        status = str(p.get("status") or "").strip().lower()
        rows = [lower_keys(m) for m in p["messages"]]
        st = lambda m: str(m.get("status") or "").strip().lower()
        ch = lambda m: str(m.get("channel") or "email").strip().lower()
        req = lambda m: str(m.get("type") or "").strip().lower().startswith("connection")
        emails = [m for m in rows if ch(m) == "email" and st(m) == "sent"]
        drafts = [m for m in rows if ch(m) == "email" and st(m) == "draft ready"]
        li_sent = [m for m in rows if ch(m) == "linkedin" and not req(m) and st(m) == "sent"]
        open_req = [m for m in rows if ch(m) == "linkedin" and req(m) and st(m) == "sent"]
        why, late = None, False
        if any(st(m) == "replied" for m in rows):
            why = "they replied"
        elif via == "email":
            if li_sent:
                why = "already written to on LinkedIn: LinkedIn only"
            elif status == "connected":
                why = "they accepted on LinkedIn: the LinkedIn message goes, no email"
            elif open_req or status == "request sent":
                why = "a LinkedIn request is open: withdraw it first (round section 1b step 3)"
        elif via == "request":
            if emails or drafts:
                why = "already on email: no LinkedIn request"
            elif li_sent or open_req or status in ("request sent", "connected"):
                why = "already on LinkedIn: no second request"
        elif emails:  # a LinkedIn message to someone who was emailed: one, and only after the emails are finished
            dates = [first_date(m.get("sent")) for m in emails]
            if li_sent:
                why = "the one LinkedIn message was already sent"
            elif any(str(m.get("next_follow_up") or m.get("next_follow-up") or "").strip() for m in emails) or drafts:
                why = "email follow-ups are still going: wait until they are finished"
            elif None in dates or (today - max(dates)).days < LATE_AFTER:
                why = "the last email is less than %d days old, or its date is unreadable" % LATE_AFTER
            else:
                late = True
        elif drafts:
            why = "an email draft to them is waiting: delete it first"
        res.append({"id": str(p.get("id") or ""), "via": via, "ok": why is None, "why": why or "ok",
                    **({"type": "linkedin-late"} if late else {})})
    out({"people": res}, 0 if all(x["ok"] for x in res) else 3)


def read_stdin_json():
    try:
        return json.loads(sys.stdin.read())
    except Exception:
        return None


def cmd_indeed_hook(a):
    d = read_stdin_json()
    try:
        text = str(d["tool_input"]["search"]).lower()
    except Exception:
        sys.exit(0)
    if any(w in text for w in LEVEL_WORDS):
        sys.stderr.write("JOBSOR: search Indeed with plain role words only (for example 'associate product manager'); "
                         "level words make Indeed return unrelated jobs. Seniority is filtered later by job-rules.\n")
        sys.exit(2)
    sys.exit(0)


def parse_time(s):
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except Exception:
        return None


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


def cmd_stop_hook(a):
    try:
        d = read_stdin_json() or {}
        if d.get("stop_hook_active"):
            sys.exit(0)
        entries = []
        with open(d["transcript_path"]) as f:
            for line in f:
                try:
                    entries.append(json.loads(line))
                except Exception:
                    pass
        # A round: the round skill was run (Skill tool or the /jobsor:round command), or the session's first typed message STARTS
        # with "run the jobsor round" or "/jobsor:round" (the scheduled task's prompt). A first message that merely mentions the
        # round, mentions inside files, tool results or later chat do not count.
        is_round = False
        calls = []  # (name, time)
        first_user = True
        for e in entries:
            if not isinstance(e, dict):
                continue
            t = parse_time(e.get("timestamp"))
            for n in walk(e):
                if n.get("type") == "tool_use":
                    name = str(n.get("name", ""))
                    calls.append((name.lower(), t))
                    sk = str((n.get("input") or {}).get("skill", "")).lower() if isinstance(n.get("input"), dict) else ""
                    if name == "Skill" and "jobsor" in sk and sk.endswith("round"):
                        is_round = True
            msg = e.get("message") if isinstance(e.get("message"), dict) else {}
            if e.get("type") == "user" and msg.get("role", "user") == "user":
                c = msg.get("content")
                texts = [c] if isinstance(c, str) else [b.get("text", "") for b in c or [] if isinstance(b, dict)
                                                         and b.get("type") == "text"]
                if not texts:
                    continue  # a tool result, not a typed message
                low = " ".join(str(x) for x in texts).lower()
                if "<command-name>/jobsor:round" in low or (
                        first_user and low.lstrip().startswith(("run the jobsor round", "/jobsor:round"))):
                    is_round = True
                first_user = False
        if not is_round:
            sys.exit(0)
        try:
            with open(plan_file()) as f:
                plan = json.load(f)
            made = parse_time(plan.get("made_at"))
            if made is None or datetime.now(timezone.utc) - made > timedelta(hours=3):
                raise ValueError("old")
        except Exception:
            sys.stderr.write("JOBSOR round: run the plan step first (skills/round/scripts/jobsor.py plan) and do what it lists "
                             "before ending.\n")
            sys.exit(2)
        if plan.get("quiet"):
            sys.exit(0)
        later = [n for n, t in calls if t is None or t >= made]
        checks = {"apify": lambda n: n.endswith("call-actor") or "linkedin-jobs-scraper" in n, "indeed": lambda n: n.endswith("search_jobs"),
                  "post-search": lambda n: "firecrawl" in n}
        missing = [i for i in plan.get("due", []) if i in checks and not any(checks[i](n) for n in later)]
        if missing:
            sys.stderr.write("JOBSOR round not finished: %s due this window but not run. Run them now (find-jobs sources 3, 5, 6). "
                             "If a connector is not connected or failed, write that in the Log row and the debug log, then end.\n"
                             % ", ".join(missing))
            sys.exit(2)
        # New messages this round (not "Re:" follow-ups or replies) need a finished people run for their job.
        new_msgs = 0
        for e in entries:
            if not isinstance(e, dict):
                continue
            t = parse_time(e.get("timestamp"))
            if not (t is None or t >= made):
                continue
            for n in walk(e):
                if n.get("type") != "tool_use":
                    continue
                name = str(n.get("name", "")).lower()
                if not (name.endswith("send_message") or name.endswith("create_draft")):
                    continue
                inp = n.get("input") if isinstance(n.get("input"), dict) else {}
                if str(inp.get("subject", "")).strip().lower().startswith("re:"):
                    continue
                new_msgs += 1
        if new_msgs:
            last = {}
            try:
                with open(os.path.expanduser(PEOPLE_LOG)) as f:
                    for line in f:
                        try:
                            r = json.loads(line)
                            at = parse_time(r["at"])
                            if at is not None and at >= made and r.get("job"):
                                last[str(r["job"])] = r
                        except Exception:
                            pass
            except Exception:
                pass
            if not last:
                sys.stderr.write("JOBSOR round not finished: new messages were sent or drafted but the people step was not run. "
                                 "For each job contacted this round run skills/round/scripts/jobsor.py people --job <J> --route ... "
                                 "and keep searching until it says done; then write to the new people found.\n")
                sys.exit(2)
            short = ["%s (%s of %s): next: %s" % (j, r.get("found"), r.get("target"), r.get("next", ""))
                     for j, r in last.items() if r.get("done") is False]
            if short:
                sys.stderr.write("JOBSOR round not finished: people count short for %s. Search more and write to the people found, "
                                 "or run the people step again with the real counts.\n" % "; ".join(short))
                sys.exit(2)
    except SystemExit:
        raise
    except Exception:
        pass
    sys.exit(0)


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd")
    s = sub.add_parser("plan")
    s.add_argument("--log", default="")
    s.add_argument("--sources", default="")
    s.add_argument("--now")
    s = sub.add_parser("score")
    s.add_argument("--work", type=float, required=True)
    s.add_argument("--must", type=float, required=True)
    s.add_argument("--user-years", type=float, required=True)
    s.add_argument("--job-min-years", type=float)
    s.add_argument("--duties-above", action="store_true")
    s = sub.add_parser("people")
    s.add_argument("--job", required=True)
    s.add_argument("--route", choices=sorted(TARGETS), required=True)
    s.add_argument("--found", type=int, required=True)
    s.add_argument("--searches", type=int, required=True)
    s.add_argument("--empty-in-row", type=int, required=True)
    s.add_argument("--size", default="unknown")
    s.add_argument("--likely", choices=["found", "none", "not-looked"], default="not-looked")
    s = sub.add_parser("top-jobs")
    s.add_argument("--now")
    s = sub.add_parser("channel")
    s.add_argument("--now")
    s = sub.add_parser("one-channel")
    s.add_argument("--now")
    s = sub.add_parser("accept-wait")
    s.add_argument("--now")
    sub.add_parser("indeed-hook")
    sub.add_parser("stop-hook")
    try:
        a = p.parse_args()
    except SystemExit:
        sys.exit(2)
    fn = {"plan": cmd_plan, "score": cmd_score, "people": cmd_people, "top-jobs": cmd_top_jobs, "channel": cmd_channel, "accept-wait": cmd_accept_wait, "one-channel": cmd_one_channel, "indeed-hook": cmd_indeed_hook, "stop-hook": cmd_stop_hook}.get(a.cmd)
    if not fn:
        bad("unknown command")
    fn(a)


if __name__ == "__main__":
    main()
