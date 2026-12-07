#!/usr/bin/env python3
"""JOBSOR round rules kept by code. Plain Python 3, nothing to install, no network.

Usage: python3 -I jobsor.py plan --log "<last 3 Log rows>" --sources apify,indeed [--now YYYY-MM-DDTHH:MM]
       python3 -I jobsor.py score --work W --must M --user-years U [--job-min-years Y] [--duties-above]
       python3 -I jobsor.py people --job J019 --route startup-hm|startup-no-hm|mnc|agency --found N --searches S --empty-in-row E
                                   [--size <employees>|mnc|unknown]
       people: done when found reaches the target. Above 50 people (or mnc, or unknown size) it is not done until 14 searches and 3 empty in a
       row: search harder, never other teams. At 50 people or fewer, after 8 searches and 2 empty it says "fallback": other teams, in order.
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
    rec = {"job": a.job, "route": a.route, "found": a.found, "target": t, "searches": a.searches}
    size = str(a.size or "unknown").strip().lower()
    if size not in ("mnc", "unknown") and size_number(size) is None:
        bad("--size must be a number, mnc or unknown")
    n = size_number(size)
    rec["size"] = size
    nxt = NEXT[a.searches % len(NEXT)]
    if a.found >= t:
        log_people(dict(rec, done=True))
        out({"done": True, "target": t, "found": a.found})
    if a.route == "agency":
        if a.empty_in_row >= 2 or a.searches >= 8:
            log_people(dict(rec, done=True))
            out({"done": True, "target": t, "found": a.found})
    elif a.route == "mnc" or n is None or n > SMALL:
        # 51 people and up, every MNC, size unknown: never other teams; search harder with more methods.
        if a.searches >= HARD_SEARCHES and a.empty_in_row >= HARD_EMPTY:
            note = "same function exhausted; contact only the people found"
            log_people(dict(rec, done=True, note=note))
            out({"done": True, "target": t, "found": a.found, "note": note})
    else:
        if a.searches >= HARD_SEARCHES:
            note = "other teams tried; contact only the people found"
            log_people(dict(rec, done=True, note=note))
            out({"done": True, "target": t, "found": a.found, "note": note})
        if a.searches >= FALLBACK_AT_SEARCHES and a.empty_in_row >= FALLBACK_AT_EMPTY:
            nxt = "same function exhausted: now other teams, in this order: %s; run fit.py with --fallback" % FALLBACK_ORDER
            log_people(dict(rec, done=False, next=nxt, fallback=True))
            out({"done": False, "target": t, "found": a.found, "next": nxt, "fallback": True}, 3)
    log_people(dict(rec, done=False, next=nxt))
    out({"done": False, "target": t, "found": a.found, "next": nxt}, 3)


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
    sub.add_parser("indeed-hook")
    sub.add_parser("stop-hook")
    try:
        a = p.parse_args()
    except SystemExit:
        sys.exit(2)
    fn = {"plan": cmd_plan, "score": cmd_score, "people": cmd_people, "indeed-hook": cmd_indeed_hook, "stop-hook": cmd_stop_hook}.get(a.cmd)
    if not fn:
        bad("unknown command")
    fn(a)


if __name__ == "__main__":
    main()
