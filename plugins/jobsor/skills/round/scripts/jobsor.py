#!/usr/bin/env python3
"""JOBSOR round rules kept by code. Plain Python 3, nothing to install, no network.

Usage: python3 -I jobsor.py plan --log "<last 3 Log rows>" --sources apify,indeed,hiringcafe,gullyhire,workfinds [--now YYYY-MM-DDTHH:MM]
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
       python3 -I jobsor.py can-send [--now YYYY-MM-DDTHH:MM]   (JSON on stdin: {"mode": "send"|"drafts", "cap", "never_contact": [],
       "today": {"sent"}, "sends": [{"id", "email", "company", "kind": "first"|"followup"|"thankyou"|"address-ask", "number" (follow-ups),
       "type", "job", "named_in_reply", "email_label", "person_status", "job_status", "company_jobs": [{"id", "status"}],
       "messages": [...], "company_replied", "in_sent" (only after an unclear send)}]}. The send guard refuses a JOBSOR email without
       the permission this gives. Output {"people": [{"id", "ok", "why", "permission", "address", "at"}]}; exit 3 = at least one no)
       python3 -I jobsor.py send-guard    (used by scripts/send-guard.sh: a Gmail tool call's JSON on stdin; 0 go, 3 refused)
       python3 -I jobsor.py count --log FILE --cap N [--add]   (used by the guards: one locked day count; 3 = full)
       python3 -I jobsor.py indeed-hook   (PreToolUse hook: reads a tool call's JSON on stdin; only Indeed searches are judged)
       python3 -I jobsor.py stop-hook     (Stop hook: reads the Stop JSON on stdin)
Prints one JSON object on stdout. Exit 0 = ok/done, 3 = not ok (act on "problems" / "next"), 2 = bad input (hooks: 2 = block).
All times are India time (UTC + 5:30, fixed offset). --now overrides the clock, for tests.
"""
import argparse
import contextlib
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
PLAN_FILE = os.path.join("~", ".jobsor", "round-plan.json")
PEOPLE_LOG = os.path.join("~", ".jobsor", "people-log.jsonl")
TOP_FILE = os.path.join("~", ".jobsor", "top-jobs.json")
PERMIT_FILE = os.path.join("~", ".jobsor", "permissions.jsonl")  # hashes only, no addresses
MAIL_CAP = 100  # the most emails in an India day, whatever the profile says
PERMIT_MINUTES, KEEP_DAYS = 60, 90
LABELS = ("published", "checked", "checked (accept-all)", "guessed (not checked)")
LI_ACCEPT_WAIT = 4  # hours from the accept to the first LinkedIn message
LATE_AFTER = 3  # days after the last email before the one LinkedIn message to someone who accepted late
TOP_MATCH, TOP_SLOTS, TOP_MAX_AGE = 75, 3, 3  # a top job: Match 75 or more, 3 days old or less, at most 3 a day
TOP_STATUSES = {"found", "contacting", "waiting for email"}
LI_MIN_CONFIDENCE = 80
LI_REQUESTS, LI_MESSAGES = 5, 10  # the gtm-api free plan's own daily caps; the profile may set lower, never higher
LI_EMAIL_ONLY = ("recruiter", "referrer", "company inbox", "likely manager")
LI_FIRST = ("hiring manager", "founder")
LEVEL_WORDS = ["entry level", "entry-level", "fresher", "freshers", "0-1 year", "0 to 1 year", "graduate trainee"]
FREE_SITES = ("hiringcafe", "gullyhire", "workfinds")  # free job sites whose search tool has the same name as Indeed's (search_jobs)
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


STATE = {}


def state(path):
    """Where a ~/.jobsor file is kept. Some apps lock that folder for the commands they run (Antigravity does): then it is .jobsor in the
    folder the command runs in, the user's JOBSOR folder."""
    if "dir" not in STATE:
        home = os.path.expanduser(os.path.join("~", ".jobsor"))
        probe = os.path.join(home, ".probe-%d" % os.getpid())
        try:
            os.makedirs(home, exist_ok=True)
            with open(probe, "w"):
                pass
            os.remove(probe)
        except OSError:
            home = os.path.join(os.getcwd(), ".jobsor")
        STATE["dir"] = home
    return os.path.join(STATE["dir"], os.path.basename(path))


def permit_files():
    """The permissions file, and for a hook that runs outside that lock also the one in the folders the app named (JOBSOR_ALSO)."""
    return [state(PERMIT_FILE)] + [os.path.join(d, ".jobsor", os.path.basename(PERMIT_FILE))
                                   for d in os.environ.get("JOBSOR_ALSO", "").split(os.pathsep) if os.path.isabs(d)]


def plan_file():
    return state(PLAN_FILE)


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
            due += [s for s in FREE_SITES if s in sources]
            if window == "morning":
                if "apify" in sources:
                    due.append("apify")
                due.append("cant-read-retry")
        res = {"quiet": False, "window": window, "date": date, "due": due, "log_marker": marker}
    made = datetime.now(timezone.utc).astimezone(IST)
    try:  # the plan run again in the same round keeps its start time, so the searches already done still count
        with open(plan_file()) as f:
            old = json.load(f)
        was = parse_time(old.get("made_at"))
        if old.get("log_marker") == res.get("log_marker") and old.get("due") == res["due"] and timedelta(0) <= made - was < timedelta(minutes=20):
            made = was
    except Exception:
        pass
    saved = dict(res, made_at=made.isoformat(timespec="seconds"))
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
        p = state(PEOPLE_LOG)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        rec["at"] = datetime.now(timezone.utc).astimezone(IST).isoformat(timespec="seconds")
        with open(p, "a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:
        pass


def size_number(s):
    """Employees from a plain number or a band like 11-50 (its top); None for anything else."""
    num = r"(?:\d{1,3}(?:,\d{3})+|\d+)"
    m = re.fullmatch(r"(%s)(?:\s*[-\u2013]\s*(%s))?" % (num, num), str(s or "").strip())
    return int((m.group(2) or m.group(1)).replace(",", "")) if m else None


def cmd_people(a):
    t = TARGETS[a.route]
    rec = {"job": a.job, "route": a.route, "found": a.found, "target": t, "searches": a.searches, "likely": a.likely}
    size = str(a.size or "unknown").strip().lower()
    if size not in ("mnc", "unknown") and size_number(size) is None:
        bad('--size must be a number, a band like "11-50", mnc or unknown')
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


MONTHS = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")


def first_date(v):
    """2026-12-29, 29 Dec 2026 or 29/12/2026 (day first)."""
    v = str(v or "")
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", v)
    if m:
        y, mo, d = m.groups()
    else:
        m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", v) or re.search(r"\b(\d{1,2})[ -]([A-Za-z]{3,9})\.?,?[ -](\d{4})\b", v)
        if not m:
            return None
        d, mo, y = m.groups()
        if not mo.isdigit():
            if mo[:3].lower() not in MONTHS:
                return None
            mo = MONTHS.index(mo[:3].lower()) + 1
    try:
        return datetime(int(y), int(mo), int(d)).date()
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
    return state(TOP_FILE)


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
        elif not chosen and (posted is None or not -1 <= (today - posted).days <= TOP_MAX_AGE):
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
    own = first_number(li.get("requests_a_day"))
    cap = LI_REQUESTS if own is None else min(int(own), LI_REQUESTS)  # 0 means none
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
        if waited is not None and job not in top_pos and -1 <= (now.date() - waited).days <= TOP_MAX_AGE:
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
            results[n] = {"id": pid, "channel": "Email", "why": why}
        else:
            first = 0 if any(kind.startswith(k) for k in LI_FIRST) else 1
            cands.append((top_pos[job], first, -conf, n, pid, job))
    cands.sort()
    for _, _, _, n, pid, job in cands:
        if left > 0:
            left -= 1
            results[n] = {"id": pid, "channel": "LinkedIn", "why": "top job, confidence 80 or more, a request is free today"}
            continue
        posted = top_posted.get(job)
        if posted is not None and (tomorrow - posted).days <= TOP_MAX_AGE:
            results[n] = {"id": pid, "channel": "LinkedIn tomorrow", "why": "all of today's requests are used"}
        else:
            results[n] = {"id": pid, "channel": "Email", "why": "all of today's requests are used and the job will be too old tomorrow"}
    out({"people": [results[n] for n in sorted(results)], "requests_left": left, "linkedin_connected": connected})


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


def st(m):
    return str(m.get("status") or "").strip().lower()


def ch(m):
    return str(m.get("channel") or "email").strip().lower()


def channel_why(via, status, rows, today):
    """(why not, or None; True for the one late LinkedIn message). Shared by one-channel and can-send."""
    status = str(status or "").strip().lower()
    req = lambda m: str(m.get("type") or "").strip().lower().startswith("connection")
    emails = [m for m in rows if ch(m) == "email" and st(m) == "sent"]
    drafts = [m for m in rows if ch(m) == "email" and st(m) == "draft ready"]
    li_sent = [m for m in rows if ch(m) == "linkedin" and not req(m) and st(m) == "sent"]
    open_req = [m for m in rows if ch(m) == "linkedin" and req(m) and st(m) == "sent"]
    why, late = None, False
    if status == "do not contact" or status.startswith("stopped"):
        why = "their status is %s" % status
    elif any(st(m) == "replied" for m in rows):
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
    return why, late


# ---- one permission per email (can-send), and the send guard that asks for it ----
@contextlib.contextmanager
def locked(folder):
    """A lock that works on macOS and Linux: mkdir is atomic. Waits 5 s at most; a lock older than 30 s was left behind."""
    path = os.path.join(folder, "lock")
    os.makedirs(folder, exist_ok=True)
    end = time.time() + 5
    while True:
        try:
            os.mkdir(path)
            break
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(path) > 30:
                    os.rmdir(path)
                    continue
            except OSError:
                pass
            if time.time() > end:
                raise TimeoutError("lock busy")
            time.sleep(0.02)
    try:
        yield
    finally:
        with contextlib.suppress(OSError):
            os.rmdir(path)


def read_jsonl(path):
    rows = []
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    r = json.loads(line)
                    if isinstance(r, dict):
                        rows.append(r)
                except ValueError:
                    pass
    except OSError:
        pass
    return rows


def keep_recent(path, rows):
    """Writes the rows of the last 90 days."""
    old = datetime.now(timezone.utc) - timedelta(days=KEEP_DAYS)
    good = [r for r in rows if (parse_time(r.get("at")) or old).astimezone(timezone.utc) > old]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".new", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r) + "\n" for r in good)
    os.replace(path + ".new", path)


def address_hash(email):
    return hashlib.sha256(str(email).strip().lower().encode()).hexdigest()[:16]


def company_key(name):
    words = re.sub(r"[^\w]+", " ", str(name or "").lower().replace("_", " ")).split()
    while len(words) > 1 and words[-1] in ("pvt", "private", "ltd", "limited", "inc", "technologies"):
        words.pop()
    return "".join(words)


NEEDED = ("id", "email", "company", "kind", "type", "job", "email_label", "person_status", "job_status", "company_jobs", "messages",
          "company_replied")


def send_why(s, top, now):
    """Why this one email may not go, or None. s and top have lower-case keys."""
    for k in NEEDED:
        if s.get(k) is None:
            return "missing field %s" % k
    for k in ("id", "email", "company", "kind", "type", "job"):
        if not str(s[k]).strip():
            return "missing field %s" % k
    for k in ("messages", "company_jobs"):
        if not isinstance(s[k], list) or not all(isinstance(x, dict) for x in s[k]):
            return "%s must be a list of rows" % k
    replied = str(s["company_replied"]).strip().lower()
    if replied not in ("true", "false", "yes", "no"):
        return "company_replied must be true or false"
    kind = str(s["kind"]).strip().lower()
    if kind not in ("first", "followup", "thankyou", "address-ask"):
        return "kind must be first, followup, thankyou or address-ask"
    words = {"first": FIRST_TYPES, "followup": ("Follow-up 1", "Follow-up 2", "Follow-up 3"), "thankyou": ("Thank-you",),
             "address-ask": ("Address ask",)}[kind]
    if str(s["type"]).strip().lower() not in [w.lower() for w in words]:
        return "type must be the tracker's word: %s (use it in the Messages row too)" % ", ".join(words)
    answer = kind in ("thankyou", "address-ask")  # the two replies JOBSOR sends itself
    named = truthy(s.get("named_in_reply"))
    email = str(s["email"]).strip()
    if not re.fullmatch(r"[^\s@<>,;]+@[^\s@<>,;]+\.[^\s@<>,;]+", email):
        return "email must be one plain address"
    if top["mode"] == "drafts" and not answer:
        return "the profile says drafts: make a Gmail draft, do not send"
    if now.hour < 9:
        return "no sending between 12 midnight and 9 AM India time"
    company = company_key(s["company"])
    if any(company_key(n) == company for n in top["never_contact"]):
        return "the company is on the never-contact list"
    person = str(s["person_status"]).strip().lower()
    if person in ("do not contact", "bounced", "address invalid") or (not answer and (person == "replied" or person.startswith("stopped"))):
        return "their status is %s" % person
    job = str(s["job_status"]).strip().lower()
    if job in ("skipped", "no response"):
        return "the job is %s" % job
    if not (named or answer):
        statuses = [job] + [str(lower_keys(j).get("status") or "").strip().lower() for j in s["company_jobs"]]
        if replied in ("true", "yes"):
            return "the company replied: nothing more goes to it"
        if any(x in ("replied", "interview", "rejected") for x in statuses):
            return "a job at this company is Replied, Interview or Rejected"
    label = str(s["email_label"]).strip().lower()
    if label not in LABELS:
        return "email label %r may not be sent: keep it as a draft" % label
    if named and label not in LABELS[:3]:
        return "a person named in a reply needs a published or checked address"
    rows = [lower_keys(m) for m in s["messages"]]
    mine = [m for m in rows if str(m.get("job") or "").strip().lower() == str(s["job"]).strip().lower()]
    sent = [m for m in mine if st(m) in ("sent", "replied", "bounced", "accepted")
            or (str(m.get("sent") or "").strip() and st(m) != "draft ready")]
    tidy = lambda v: re.sub(r"[^a-z0-9]", "", str(v or "").lower())
    if any(tidy(m.get("type")) == tidy(s["type"]) for m in sent):
        return "a %s was already sent to this person for this job" % str(s["type"]).strip()
    firsts = [m for m in sent if ch(m) == "email" and not tidy(m.get("type")).startswith(("follow", "thankyou", "addressask", "reply"))]
    if kind == "first" and firsts:  # whatever the row calls it
        return "a first message was already sent to this person for this job"
    if kind == "followup":
        n = first_number(s.get("number"))
        follows = [m for m in sent if tidy(m.get("type")).startswith("follow")]
        last = max([int(first_number(m.get("type")) or 0) for m in follows] + [len(follows)])
        if n is None or n != last + 1 or n > 3:
            return "follow-up number must be %d, and at most 3" % (last + 1)
        if not firsts:
            return "no first message to them was sent for this job"
        due = [d for d in (first_date(m.get("next_follow_up") or m.get("next_follow-up")) for m in sent if ch(m) == "email") if d]
        if not due or max(due) > now.date():
            return "the follow-up date is not reached, or none is set"
    if kind in ("first", "followup"):
        return channel_why("email", s["person_status"], rows, now.date())[0]
    return None


FIRST_TYPES = ("Pitch", "Recruiter", "Peer ask", "Referral ask")


def cmd_can_send(a):
    now = now_ist(a.now)
    hour = os.environ.get("JOBSOR_TEST_HOUR")
    if hour and not a.now:  # only for the tests, as in the guard
        now = now.replace(hour=int(hour))
    at = (now_ist(a.now)).isoformat(timespec="seconds")
    d = lower_keys(read_input_json())
    today = lower_keys(d.get("today"))
    for k, v in (("mode", d.get("mode")), ("cap", first_number(d.get("cap"))), ("never_contact", d.get("never_contact")),
                 ("today.sent", first_number(today.get("sent"))), ("sends", d.get("sends"))):
        if v is None:
            bad("missing field %s" % k)
    top = {"mode": str(d["mode"]).strip().lower(), "never_contact": d["never_contact"]}
    if top["mode"] not in ("send", "drafts") or not isinstance(top["never_contact"], list) or not isinstance(d["sends"], list):
        bad('mode must be "send" or "drafts"; never_contact and sends must be lists')
    cap, sent_rows = min(int(first_number(d["cap"])), MAIL_CAP), int(first_number(today["sent"]))
    path = state(PERMIT_FILE)
    res, given, addresses = [], [], set()
    try:
        with locked(os.path.dirname(path)):
            rows = read_jsonl(path)
            day = at[:10]
            today_ids = {str(r.get("permission")) for r in rows if str(r.get("at", "")).startswith(day)}
            for raw in d["sends"]:
                s = lower_keys(raw)
                pid = str(s.get("id") or "")
                why = send_why(s, top, now)
                # A draft left from an earlier day, or a person a reply named: no new people search is owed for them.
                no_search = truthy(s.get("named_in_reply")) or any(
                    str(m.get("status") or "").strip().lower() == "draft ready" and str(m.get("job")) == str(s.get("job"))
                    and first_date(m.get("created")) is not None and first_date(m.get("created")) < now.date()
                    for m in map(lower_keys, s["messages"] if isinstance(s.get("messages"), list) else []))
                extra = {"waiting_draft": True, "address": address_hash(str(s.get("email") or ""))} if no_search else {}
                permission = address = None
                if why is None:
                    address = address_hash(s["email"])
                    kind = str(s["kind"]).strip().lower()
                    key = "%s|%s|%s%s" % (str(s["email"]).strip().lower(), s["job"], kind,
                                          int(first_number(s.get("number"))) if kind == "followup" else "")
                    if s.get("in_sent") is not None:
                        if truthy(s["in_sent"]):
                            why = "it is in Gmail's Sent: write the row, do not send again"
                        key += "|retry1"
                    permission = "JP-" + hashlib.sha256(key.encode()).hexdigest()[:12]
                    used = max(sent_rows + len(given), len((today_ids | set(given)) - {permission}))
                    if why is None and s.get("in_sent") is not None and permission in {r.get("permission") for r in rows}:
                        why = "already retried once: leave it as a draft and tell the user"
                    if why is None and address in addresses:
                        why = "this address already has a permission in this call: one email at a time"
                    if why is None and used >= cap:
                        why = "the daily cap of %d is reached" % cap
                if why:
                    res.append({"id": pid, "ok": False, "why": why, **extra})
                    continue
                given.append(permission)
                addresses.add(address)
                rows.append({"permission": permission, "address": address, "at": at})
                res.append({**extra, "id": pid, "ok": True, "why": "ok", "permission": permission, "address": address, "at": at})
            if given:
                keep_recent(path, rows)
    except (OSError, TimeoutError) as e:
        bad("could not record the permission (%s): keep the mail as a draft" % e)
    out({"people": res}, 0 if all(x["ok"] for x in res) else 3)


RUN_JOBSOR = re.compile(r"""python3?[\d.]*\s[^\n;|&]*?(?<![\w-])(?:jobsor\.py["']?\s+(?:plan|score|people|top-jobs|channel|accept-wait|"""
                        r"""one-channel|can-send)|check_message\.py["']?\s+(?!-)["']?[^\s"']+\.json)""")
RUN_CAN_SEND = re.compile(r"""python3?[\d.]*\s[^\n;|&]*?(?<![\w-])jobsor\.py["']?\s+can-send""")
TYPED = re.compile(r"(?:<command-message>[^<]*</command-message>\s*)?<command-name>/jobsor:|/jobsor:|run /jobsor:round|run the jobsor round")


def typed_text(e, msg):
    """What the user typed in this transcript entry, lower case, without the wrappers apps put in front."""
    if e.get("isMeta") or e.get("type", msg.get("role")) != "user":
        return ""
    c = msg.get("content")
    if isinstance(c, list):
        c = " ".join(str(b.get("text", "")) for b in c if isinstance(b, dict) and b.get("type") == "text")
    c = re.sub(r"^\s*(?:<system-reminder>.*?</system-reminder>\s*|<scheduled-task\b[^>]*>\s*)+", "", str(c or ""), flags=re.S)
    return c.strip().lower()


def read_transcript(path):
    """(did this session use JOBSOR, permissions that can-send printed, addresses that need no people search), or None when the transcript cannot be read."""
    try:
        used, asked, permits, waiting = False, set(), [], set()
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                low = line.lower()
                if "jobsor" not in low and "check_message" not in low and "tool_result" not in low:
                    continue
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(e, dict):
                    continue
                msg = e["message"] if isinstance(e.get("message"), dict) else e
                if TYPED.match(typed_text(e, msg)):
                    used = True
                for n in walk(msg.get("content")):
                    if n.get("type") == "tool_use" and isinstance(n.get("input"), dict):
                        name, inp = str(n.get("name", "")).lower(), n["input"]
                        cmd = str(inp.get("command", ""))
                        if name == "skill" and str(inp.get("skill", "")).lower().startswith("jobsor:"):
                            used = True
                        if name == "bash" or name.endswith("__bash"):
                            if RUN_JOBSOR.search(cmd):
                                used = True
                            if RUN_CAN_SEND.search(cmd):
                                asked.add(n.get("id"))
                    elif n.get("type") == "tool_result" and n.get("tool_use_id") in asked:  # also a result marked as an error: one person refused = exit 3
                        c = n.get("content")
                        texts = [c] if isinstance(c, str) else [str(b.get("text", "")) for b in c or [] if isinstance(b, dict)]
                        for out_line in "\n".join(texts).splitlines():
                            try:
                                for p in json.loads(out_line)["people"]:
                                    if p.get("waiting_draft"):
                                        waiting.add(p.get("address"))
                                    if p.get("ok") is True and p.get("permission"):
                                        permits.append(p)
                            except Exception:
                                pass
        return used, permits, waiting
    except (OSError, TypeError):
        return None


def walk_keys(node):
    """Every (key, value) in the call, the key lower-case without _ and -."""
    for d in walk(node):
        for k, v in d.items():
            yield re.sub(r"[_-]", "", str(k).lower()), v


MAIL_KEYS = {"subject", "draftid", "messageid", "threadid", "replythreadid", "replytomessageid", "htmlbody", "cc", "bcc"}
TO_KEYS = {"to", "cc", "bcc", "recipient", "recipients", "toemail", "toemails", "ccemail", "bccemail", "recipientemail",
           "recipientemails", "toaddress", "toaddresses"}


def is_mail(name, ti):
    """Judged by the tool's name and the call's field names, never by words inside the text, so Slack and others are left alone."""
    pairs = list(walk_keys(ti))
    keys = {k for k, _ in pairs}
    if keys & {"channel", "channelid", "chatid"}:
        return False
    if "mail" in str(name).lower() or keys & MAIL_KEYS:
        return True
    return any(k in TO_KEYS and re.search(r"[^\s@]+@[^\s@]+\.[a-zA-Z]{2,}", str(v)) for k, v in pairs)


def recipients(ti):
    found = []
    for k, v in walk_keys(ti):
        if k in TO_KEYS:
            for x in v if isinstance(v, list) else [v]:
                if isinstance(x, str) and x.strip():
                    found += re.findall(r"[^\s<>,;\"']+@[^\s<>,;\"']+", x) or [x.strip()]
                elif isinstance(x, dict):
                    found += [str(y) for y in x.values() if "@" in str(y)]
    return [f.lower().rstrip(".") for f in found]


def looks_like_job_mail(ti):
    text = " ".join(str(v) for k, v in walk_keys(ti) if k in ("subject", "body", "htmlbody", "text", "message", "content")
                    and isinstance(v, str)).lower()
    return re.search(r"\b(?:resume|r\u00e9sum\u00e9|cv)\b|following up on|i['\u2019]d like to apply|last note from me|"
                     r"refer(?:ring)? me|are you hiring", text) is not None


def by_draft_id(ti, name):
    """A send that names a Gmail draft: the hook cannot see who it goes to or what it says."""
    return any(k == "draftid" and v for k, v in walk_keys(ti)) or re.search(r"send_?drafts?$", str(name).lower().split("__")[-1]) is not None


def permit_why(ti, name, permits, data_dir):
    """Why this JOBSOR email may not go, or None after marking its permission used. Call it under the lock."""
    if by_draft_id(ti, name):
        return "JOBSOR never sends by draft id: send it as a new email with the file"
    if any(k == "replyall" and truthy(v) for k, v in walk_keys(ti)):
        return "one recipient per email: no reply-all"
    to = recipients(ti)
    if len(to) != 1:
        return ("one recipient per email: send one mail to each person, with the address in \"to\" (a reply needs \"to\" as well)"
                " and no cc or bcc")
    address, now = address_hash(to[0]), datetime.now(timezone.utc)
    ledger = os.path.join(data_dir, "used.jsonl")
    rows = read_jsonl(ledger)
    used = {r.get("permission") for r in rows}
    fresh, spent = None, False
    for p in permits + [r for f in permit_files() for r in read_jsonl(f)]:
        at = parse_time(p.get("at"))
        if p.get("address") != address or at is None or at.tzinfo is None:
            continue
        if p.get("permission") in used:
            spent = True
        elif -5 <= (now - at).total_seconds() / 60 <= PERMIT_MINUTES:
            fresh = p.get("permission")
    if fresh is None:
        if spent:
            return ("This was already sent or tried. Look in Gmail's Sent: if it is there, write the row; if it is not, run can-send "
                    "again with in_sent false.")
        return "no fresh permission for this address: run jobsor.py can-send right before sending (a permission lasts 60 minutes)"
    keep_recent(ledger, rows + [{"permission": fresh, "at": now.astimezone(IST).isoformat(timespec="seconds")}])
    return None


def refuse(why):
    sys.stderr.write("JOBSOR: %s\n" % why)
    sys.exit(3)


def count_lines(path):
    try:
        with open(path, "rb") as f:
            return len(f.read().splitlines())
    except FileNotFoundError:
        return 0


def add_line(path):
    with open(path, "a") as f:
        f.write(datetime.now(timezone.utc).astimezone(IST).strftime("%H:%M:%S") + "\n")


def cmd_count(a):
    try:
        with locked(os.path.dirname(os.path.abspath(a.log))):
            if count_lines(a.log) >= a.cap:
                sys.exit(3)
            if a.add:
                add_line(a.log)
    except (OSError, TimeoutError):
        sys.exit(4)
    sys.exit(0)


def cmd_send_guard(a):
    """Exit 0 = go, 3 = refused (reason on stderr). Anything else: the guard script falls back to its own careful rules."""
    raw = sys.stdin.buffer.read().decode("utf-8", "replace")
    try:
        data = json.loads(raw)
    except ValueError:  # a call that arrives cut off cannot be checked: a mail is refused, other apps are left alone
        if not re.search(r'"(channel|channel_?id|chat_?id)" *:', raw, re.I) and re.search(
                r'"tool_name" *: *"[^"]*mail|"(to|cc|bcc|subject|draftId|messageId|threadId|replyThreadId|htmlBody)" *:', raw, re.I):
            refuse("this email call arrived cut off, so it could not be checked and is not sent. Try it once more.")
        raise
    name, ti = str(data.get("tool_name", "")), data.get("tool_input")
    if not is_mail(name, ti):
        sys.exit(0)
    seen = read_transcript(data["transcript_path"]) if data.get("transcript_path") else None
    # The content check knows the tools by the end of their name.
    tool = name.lower().split("__")[-1]
    kind = "reply" if "reply" in tool else "forward" if "forward" in tool else "send_message"
    check = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "send", "scripts", "check_message.py")
    r = subprocess.run([sys.executable, "-I", check, "--hook"], input=json.dumps(dict(data, tool_name="mcp__gmail__" + kind)),
                       capture_output=True, text=True, timeout=15)
    problems = []
    if r.returncode == 3:
        try:
            problems = [str(p) for p in json.loads(r.stdout)["problems"]]
        except Exception:
            problems = ["see the JOBSOR check"]
    if seen is not None and not seen[0] and not looks_like_job_mail(ti):
        # The user's own mail in a session without JOBSOR: only an address a checker called invalid in this session is stopped.
        for p in problems:
            if "invalid" in p and "address" in p:
                refuse(p)
        sys.exit(0)
    now = now_ist(None)
    hour = int(os.environ.get("JOBSOR_TEST_HOUR") or now.hour)
    if hour < 9:
        refuse("no sending between 12 midnight and 9 AM India time. Leave it as a draft; the round sends after 9 AM.")
    data_dir = os.environ.get("CLAUDE_PLUGIN_DATA") or os.path.expanduser("~/.claude/plugins/data/jobsor")
    log = os.path.join(data_dir, "sends-%s.log" % now.strftime("%Y-%m-%d"))
    full = "%d emails already sent today (India time), the most JOBSOR allows. Leave the rest as drafts for tomorrow." % MAIL_CAP
    if count_lines(log) >= MAIL_CAP:
        refuse(full)
    if problems:
        sys.stderr.write("JOBSOR check refused this email: %s\n" % "; ".join(problems))
        sys.exit(3)
    if seen is None:
        recent = any(os.path.isfile(f) and time.time() - os.path.getmtime(f) < 3 * 3600 for f in permit_files())
        # Another app (STRICT) shows no transcript: a draft nobody can read counts as JOBSOR's, so it is refused.
        ours, permits = recent or looks_like_job_mail(ti) or bool(os.environ.get("JOBSOR_STRICT") and by_draft_id(ti, name)), []
    else:
        ours, permits = seen[:2]
    if r.returncode != 0 and (ours or os.environ.get("JOBSOR_STRICT")):
        refuse("the message check could not run, so it is not sent. Keep it as a draft.")
    try:
        with locked(data_dir):
            if count_lines(log) >= MAIL_CAP:
                refuse(full)
            why = permit_why(ti, name, permits, data_dir) if ours else None
            if why:
                refuse(why)
            add_line(log)
    except TimeoutError:
        refuse("another send is being checked: try again in a minute, or keep it as a draft.")
    sys.exit(0)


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
        why, late = channel_why(via, p.get("status"), [lower_keys(m) for m in p["messages"]], today)
        res.append({"id": str(p.get("id") or ""), "via": via, "ok": why is None, "why": why or "ok",
                    **({"type": "linkedin-late"} if late else {})})
    out({"people": res}, 0 if all(x["ok"] for x in res) else 3)


def read_stdin_json():
    try:
        return json.loads(sys.stdin.read())
    except Exception:
        return None


def job_site(name, ti):
    """Which job site a search_jobs call went to: by the connector's name, else (a connector the user added, with a random name) by its inputs."""
    n = re.sub(r"[^a-z]", "", str(name).lower())
    for s in FREE_SITES + ("indeed",):
        if s in n:
            return s
    keys = set(ti) if isinstance(ti, dict) else set()
    if "country_code" in keys:
        return "indeed"
    if keys & {"posted_within_days", "max_per_company", "max_years_experience", "workplace_types"}:
        return "hiringcafe"
    if "city" in keys:
        return "gullyhire"
    if keys & {"posted_within", "country"}:
        return "workfinds"
    return "indeed"


def cmd_indeed_hook(a):
    d = read_stdin_json()
    try:
        if job_site(d.get("tool_name", ""), d["tool_input"]) != "indeed":
            sys.exit(0)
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
        calls = []  # (name, time, input)
        first_user = True
        for e in entries:
            if not isinstance(e, dict):
                continue
            t = parse_time(e.get("timestamp"))
            for n in walk(e):
                if n.get("type") == "tool_use":
                    name = str(n.get("name", ""))
                    calls.append((name.lower(), t, n.get("input")))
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
        later = [(n, ti) for n, t, ti in calls if t is None or t >= made]
        sites = {job_site(n, ti) for n, ti in later if n.endswith("search_jobs")}
        ran = {"apify": any(n.endswith("call-actor") or "linkedin-jobs-scraper" in n for n, _ in later),
               "post-search": any("firecrawl" in n for n, _ in later)}
        ran.update({s: s in sites for s in FREE_SITES + ("indeed",)})
        missing = [i for i in plan.get("due", []) if ran.get(i) is False]
        if missing:
            sys.stderr.write("JOBSOR round not finished: %s due this window but not run. Run them now (find-jobs sources 3, 5, 6, 7). "
                             "If a connector is not connected or failed, write that in the Log row and the debug log, then end.\n"
                             % ", ".join(missing))
            sys.exit(2)
        # New messages this round (not "Re:" follow-ups or replies) need a finished people run for their job.
        new_msgs = 0
        waiting = (read_transcript(d["transcript_path"]) or (0, [], set()))[2]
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
                to = inp.get("to")
                if any(address_hash(x) in waiting for x in re.findall(r"[^\s<>,;\"'\[\]]+@[^\s<>,;\"'\[\]]+", str(to or ""))):
                    continue  # its people search was done when the draft was made, or a reply named this person
                new_msgs += 1
        if new_msgs > 0:
            last = {}
            try:
                with open(state(PEOPLE_LOG)) as f:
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
    s.add_argument("--work", type=float, required=True, help="work fit, 0 to 45 (points, not a fraction)")
    s.add_argument("--must", type=float, required=True, help="specific must-haves, 0 to 40 (points, not a fraction)")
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
    s = sub.add_parser("can-send")
    s.add_argument("--now")
    sub.add_parser("send-guard")
    s = sub.add_parser("count")
    s.add_argument("--log", required=True)
    s.add_argument("--cap", type=int, required=True)
    s.add_argument("--add", action="store_true")
    sub.add_parser("indeed-hook")
    sub.add_parser("stop-hook")
    try:
        a = p.parse_args()
    except SystemExit:
        sys.exit(2)
    fn = {"plan": cmd_plan, "score": cmd_score, "people": cmd_people, "top-jobs": cmd_top_jobs, "channel": cmd_channel, "accept-wait": cmd_accept_wait, "one-channel": cmd_one_channel, "indeed-hook": cmd_indeed_hook, "stop-hook": cmd_stop_hook,
          "can-send": cmd_can_send, "send-guard": cmd_send_guard, "count": cmd_count}.get(a.cmd)
    if not fn:
        bad("unknown command")
    try:
        fn(a)
    except Exception as e:  # bad input of any shape
        bad("bad input: %s: %s" % (type(e).__name__, e))


if __name__ == "__main__":
    main()
