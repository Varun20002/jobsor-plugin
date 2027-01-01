#!/usr/bin/env python3
"""Tests for jobsor.py. Run: python3 -I test_jobsor.py"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "jobsor.py")
HOME = tempfile.mkdtemp()
TMP = tempfile.mkdtemp()
N = 0


def run(args, stdin=""):
    env = dict(os.environ, HOME=HOME)
    r = subprocess.run([sys.executable, "-I", SCRIPT] + args, input=stdin, capture_output=True, text=True, env=env)
    try:
        data = json.loads(r.stdout) if r.stdout.strip() else None
    except Exception:
        data = None
    return r.returncode, data, r.stderr


def check(cond, msg):
    global N
    assert cond, msg
    N += 1


def plan(now, log="", sources="apify,indeed"):
    return run(["plan", "--now", now, "--log", log, "--sources", sources])


c, d, _ = plan("2026-11-24T10:00")
check(c == 0 and d["window"] == "morning" and {"apify", "indeed", "post-search"} <= set(d["due"]), "morning")
c, d, _ = plan("2026-11-24T10:00", "x window: Morning 2026-11-24 y")
check(not ({"apify", "indeed", "post-search"} & set(d["due"])) and "replies" in d["due"], "ran")
c, d, _ = plan("2026-11-24T16:00")
check(d["window"] == "afternoon" and "apify" not in d["due"] and "indeed" in d["due"], "afternoon")
FREE = ["hiringcafe", "gullyhire", "workfinds"]
for h in ("10", "16", "22"):
    c, d, _ = plan("2026-11-24T%s:00" % h, "", "apify,indeed," + ",".join(FREE))
    check([x for x in d["due"] if x in FREE] == FREE, "free job sites due at " + h)
c, d, _ = plan("2026-11-24T16:00", "", "GullyHire")
check([x for x in d["due"] if x in FREE] == ["gullyhire"], "only the connected free site is due")
c, d, _ = plan("2026-11-24T16:30", "window: afternoon 2026-11-24", ",".join(FREE))
check(not set(FREE) & set(d["due"]), "free job sites once a window")
c, d, _ = plan("2026-11-24T03:00")
check(d["quiet"] is True and d["due"] == [] and c == 0, "quiet")
c, d, _ = plan("2026-11-24T22:00", "", "")
check(d["window"] == "night" and "indeed" not in d["due"], "night no sources")

c, d, _ = run(["score", "--work", "33", "--must", "25", "--user-years", "0.5", "--job-min-years", "1"])
check(c == 0 and d["level"] == 15 and d["match"] == 73, "score 73")
c, d, _ = run(["score", "--work", "33", "--must", "25", "--user-years", "0.5"])
check(d["level"] == 12 and d["match"] == 70, "level 12")
c, d, _ = run(["score", "--work", "40", "--must", "35", "--user-years", "0.5", "--job-min-years", "2.5"])
check(d["level"] == 8 and d["stretch"] and d["match"] == 60, "stretch cap")
c, d, _ = run(["score", "--work", "20", "--must", "20", "--user-years", "0.5", "--job-min-years", "2.5"])
check(d["match"] == 48, "stretch under cap")
c, d, _ = run(["score", "--work", "30", "--must", "30", "--user-years", "1", "--duties-above"])
check(d["level"] == 8 and d["match"] == 60, "duties above")
c, d, _ = run(["score", "--work", "33", "--must", "25", "--user-years", "0", "--job-min-years", "3"])
check(c == 3 and d["hide"] is True, "hide")
c, d, _ = run(["score", "--work", "50", "--must", "25", "--user-years", "0"])
check(c == 2, "range")

c, d, _ = run(["people", "--job", "J1", "--route", "startup-no-hm", "--found", "4", "--searches", "1", "--empty-in-row", "0"])
check(c == 3 and d["done"] is False and d["next"], "people more")
c, d, _ = run(["people", "--job", "J1", "--route", "startup-no-hm", "--found", "10", "--searches", "3", "--empty-in-row", "0",
                "--likely", "none"])
check(c == 0, "people done")
c, d, _ = run(["people", "--job", "J1", "--route", "startup-no-hm", "--found", "4", "--searches", "14", "--empty-in-row", "3",
                "--likely", "none"])
check(c == 0 and "same function exhausted" in d["note"], "people empty")
c, d, _ = run(["people", "--job", "J1", "--route", "agency", "--found", "0", "--searches", "8", "--empty-in-row", "0"])
check(c == 0, "people searches cap")

P = lambda route, found, s, e, size=None, likely="none": run(
    ["people", "--job", "J1", "--route", route, "--found", str(found), "--searches", str(s), "--empty-in-row", str(e)]
    + (["--size", size] if size else []) + (["--likely", likely] if likely else []))
c, d, _ = P("mnc", 5, 8, 2)
check(c == 3 and d["done"] is False and "fallback" not in d, "mnc 8/2 not done")
c, d, _ = P("mnc", 5, 14, 3)
check(c == 0 and d["done"] is True and "same function exhausted" in d["note"], "mnc 14/3 done")
c, d, _ = P("mnc", 5, 14, 2)
check(c == 3, "mnc 14/2 not done")
c, d, _ = P("mnc", 13, 1, 0)
check(c == 0, "mnc found target")
c, d, _ = P("startup-no-hm", 4, 8, 2, "30")
check(c == 3 and d["fallback"] is True and "other teams" in d["next"] and "--fallback" in d["next"], "size 30 fallback")
c, d, _ = P("startup-no-hm", 4, 8, 2, "400")
check(c == 3 and "fallback" not in d, "size 400 not done")
c, d, _ = P("startup-no-hm", 4, 8, 2, "unknown")
check(c == 3 and "fallback" not in d, "size unknown not done")
c, d, _ = P("startup-no-hm", 10, 8, 2, "30")
check(c == 0, "size 30 found target")
c, d, _ = P("startup-no-hm", 4, 14, 0, "30")
check(c == 0 and d["done"] is True, "size 30 at 14 searches done")
c, d, _ = P("startup-no-hm", 4, 5, 0, "30")
check(c == 3 and "fallback" not in d, "size 30 early")
c, d, _ = P("startup-no-hm", 4, 8, 2, "mnc")
check(c == 3 and "fallback" not in d, "size mnc not done")
c, _, _ = P("startup-no-hm", 4, 8, 2, "huge")
check(c == 2, "bad size")
# the likely manager (0.2.62)
for route, found, s, e in (("mnc", 13, 1, 0), ("mnc", 5, 14, 3), ("startup-no-hm", 10, 3, 0), ("startup-no-hm", 4, 14, 0)):
    for likely in (None, "not-looked"):
        c, d, _ = P(route, found, s, e, "30" if route == "startup-no-hm" else None, likely)
        check(c == 3 and d["done"] is False and "likely manager (find-people step 4a)" in d["next"], "likely asked %s" % route)
    rec = json.loads(open(os.path.join(HOME, ".jobsor", "people-log.jsonl")).read().strip().splitlines()[-1])
    check(rec["done"] is False and rec["likely"] == "not-looked", "likely log")
    for likely in ("found", "none"):
        c, d, _ = P(route, found, s, e, "30" if route == "startup-no-hm" else None, likely)
        check(c == 0 and d["done"] is True, "likely %s done %s" % (likely, route))
c, d, _ = P("mnc", 5, 8, 2, None, None)
check(c == 3 and "likely manager" not in d["next"], "not done yet: normal next search")
c, d, _ = P("startup-hm", 4, 1, 0, None, None)
check(c == 0 and d["done"] is True, "startup-hm never asks")
c, d, _ = P("agency", 1, 1, 0, None, None)
check(c == 0 and d["done"] is True, "agency never asks")
c, _, _ = P("mnc", 13, 1, 0, None, "maybe")
check(c == 2, "bad likely")
c, _, _ = run(["people", "--route", "mnc", "--found", "1", "--searches", "1", "--empty-in-row", "0"])
check(c == 2, "people needs --job")
lines = open(os.path.join(HOME, ".jobsor", "people-log.jsonl")).read().strip().splitlines()
rec = json.loads(lines[0])
check(len(lines) >= 5 and rec["job"] == "J1" and rec["done"] is False and rec["next"] and rec["at"], "people log")

c, _, e = run(["indeed-hook"], json.dumps({"tool_input": {"search": "associate product manager entry level"}}))
check(c == 2 and "plain role words" in e, "hook level")
c, _, _ = run(["indeed-hook"], json.dumps({"tool_input": {"search": "associate product manager"}}))
check(c == 0, "hook plain")
c, _, _ = run(["indeed-hook"], "not json")
check(c == 0, "hook bad json")
IH = lambda name, ti: run(["indeed-hook"], json.dumps({"tool_name": name, "tool_input": ti}))[0]
UU = "mcp__4ff60727-f76e-49ee-8ec5-b0ece9154552__search_jobs"
check(IH("mcp__plugin_jobsor_indeed__search_jobs", {"search": "fresher analyst"}) == 2, "hook names Indeed")
check(IH("mcp__plugin_jobsor_hiringcafe__search_jobs", {"search": "fresher analyst"}) == 0, "hook leaves HiringCafe alone")
check(IH("mcp__plugin_jobsor_gullyhire__search_jobs", {"query": "fresher analyst", "search": "fresher"}) == 0, "hook leaves GullyHire alone")
check(IH("mcp__Hiring_Cafe__search_jobs", {"search": "fresher analyst"}) == 0, "hook: custom name")
check(IH(UU, {"search": "fresher analyst", "country_code": "IN"}) == 2, "hook: unnamed Indeed by its inputs")
check(IH(UU, {"search": "fresher analyst", "posted_within_days": 3}) == 0, "hook: unnamed HiringCafe by its inputs")
check(IH(UU, {"search": "fresher analyst"}) == 2, "hook: unknown search is treated as Indeed")


def transcript(name, entries):
    p = os.path.join(TMP, name)
    with open(p, "w") as f:
        for e in entries:
            f.write(json.dumps(e) + "\n")
    return p


def use(name, inp=None):
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": name, "input": inp or {}}]}}


ROUND = use("Skill", {"skill": "jobsor:round"})
stop = lambda p, active=False: run(["stop-hook"], json.dumps({"transcript_path": p, "stop_hook_active": active}))
check(stop("/nonexistent", True)[0] == 0, "stop active")
plan("2026-11-24T10:00")  # fresh plan, due: apify, indeed, post-search
check(stop(transcript("a.jsonl", [ROUND]))[0] == 2, "stop missing")
full = [ROUND, use("mcp__plugin_jobsor_apify__call-actor"), use("mcp__plugin_jobsor_indeed__search_jobs"),
        use("mcp__plugin_jobsor_firecrawl__firecrawl_search")]
check(stop(transcript("b.jsonl", full))[0] == 0, "stop all present")
rest = [use("mcp__plugin_jobsor_indeed__search_jobs"), use("mcp__plugin_jobsor_firecrawl__firecrawl_search")]
CUST = "mcp__4ff60727-f76e-49ee-8ec5-b0ece9154552__"
check(stop(transcript("b2.jsonl", [ROUND, use(CUST + "call-actor")] + rest))[0] == 0, "custom connector call-actor")
check(stop(transcript("b3.jsonl", [ROUND, use(CUST + "curious_coder--linkedin-jobs-scraper")] + rest))[0] == 0, "custom connector jobs tool")
check(stop(transcript("b4.jsonl", [ROUND, use("mcp__5cb59e25-ae87-4680-b09e-8d5886634605__apify--web-fetch")] + rest))[0] == 2,
      "web fetch only, apify due")
check(stop(transcript("c.jsonl", [use("mcp__x__other")]))[0] == 0, "not a round")
plan("2026-11-24T16:00", "", "indeed," + ",".join(FREE))  # four sites with the same tool name: each one must really be searched
fc = use("mcp__plugin_jobsor_firecrawl__firecrawl_search")
site = lambda s: use("mcp__plugin_jobsor_%s__search_jobs" % s)
c, _, e = stop(transcript("h1.jsonl", [ROUND, fc, site("indeed")]))
check(c == 2 and all(s in e for s in FREE) and "indeed" not in e.split("due this")[0], "an Indeed search does not count for the free sites")
c, _, e = stop(transcript("h2.jsonl", [ROUND, fc] + [site(s) for s in FREE]))
check(c == 2 and "indeed" in e.split("due this")[0] and "gullyhire" not in e.split("due this")[0], "the free sites do not count for Indeed")
check(stop(transcript("h3.jsonl", [ROUND, fc, site("indeed")] + [site(s) for s in FREE]))[0] == 0, "all four searched")
byin = [use(UU, {"search": "x", "country_code": "IN"}), use(UU, {"search": "x", "posted_within_days": 3}), use(UU, {"city": "pune"}),
        use(UU, {"query": "x", "country": "IN"})]
check(stop(transcript("h4.jsonl", [ROUND, fc] + byin))[0] == 0, "connectors with random names are told apart by their inputs")
check(stop(transcript("h5.jsonl", [ROUND, fc] + byin[:3]))[0] == 2, "one of them missing")
plan("2026-11-24T10:00")
check(stop(transcript("d.jsonl", [{"type": "user", "message": {"content": "/jobsor:round"}}]))[0] == 2, "round by user text")
U = lambda t: {"type": "user", "message": {"content": t}}
check(stop(transcript("f.jsonl", [U("This session is being continued ... mentions /jobsor:round ...")]))[0] == 0, "mention only")
check(stop(transcript("g.jsonl", [U("Run the JOBSOR round (/jobsor:round). Profile: ...")]))[0] == 2, "round by first message")
# people check: fresh plan whose due list has only replies, follow-ups, alerts
os.remove(os.path.join(HOME, ".jobsor", "people-log.jsonl"))
plan("2026-11-24T10:00", "x window: Morning 2026-11-24 y")
SEND = use("mcp__Gmail__send_message", {"subject": "Product Analyst - Name"})
check(stop(transcript("h.jsonl", [ROUND, SEND]))[0] == 2, "new message, no people log")
check(stop(transcript("h2.jsonl", [ROUND, use("mcp__Gmail__send_message", {"subject": "Re: Product Analyst - Name"})]))[0] == 0,
      "re: only")
run(["people", "--job", "J1", "--route", "agency", "--found", "1", "--searches", "1", "--empty-in-row", "0"])
check(stop(transcript("i.jsonl", [ROUND, SEND]))[0] == 0, "people done")
run(["people", "--job", "J1", "--route", "mnc", "--found", "2", "--searches", "1", "--empty-in-row", "0"])
c, _, e = stop(transcript("j.jsonl", [ROUND, SEND]))
check(c == 2 and "J1 (2 of 13)" in e, "people short")
os.remove(os.path.join(HOME, ".jobsor", "round-plan.json"))
check(stop(transcript("e.jsonl", [ROUND]))[0] == 2, "no plan")

# ---- top-jobs (0.2.61) ----
def J(i, match, posted="2026-12-09", status="Found", source="Naukri alert", **kw):
    d = {"id": i, "match": match, "posted": posted, "status": status, "source": source, "size": "Startup"}
    d.update(kw)
    return d


def top(day, jobs, hour="10:00"):
    return run(["top-jobs", "--now", "%sT%s" % (day, hour)], json.dumps({"jobs": jobs}))


ids = lambda d: [t["id"] for t in d["top"]]
# thresholds: 75 in, 74 out; 3 days old in, 4 days out; statuses
c, d, _ = top("2026-12-01", [J("J1", 75, "2026-12-01"), J("J2", 74, "2026-12-01"), J("J3", "Match 90 / 100", "2026-11-28"),
                              J("J4", 90, "2026-11-27"), J("J5", 99, "2026-12-01", "Can't read"), J("J6", 99, "2026-12-01", "Skipped"),
                              J("J7", 80, "2026-12-01", "Waiting for email"), J("J8", 80, "2026-12-01", "Contacted")])
check(c == 0 and ids(d) == ["J3", "J7", "J1"], "top thresholds %s" % d)
check(d["top"][0]["label"] == "Top 1 (1 Dec)" and d["top"][0]["rank"] == 1, "top label")
check({x["id"] for x in d["ineligible"]} == {"J2", "J4", "J5", "J6", "J8"}, "ineligible list")
# ties: Match, then newer Posted, then a hiring post before an alert job, at most 3
c, d, _ = top("2026-12-02", [J("A", 80, "2026-12-01"), J("B", 80, "2026-12-02"), J("C", 80, "2026-12-02", source="LinkedIn post by Asha"),
                              J("D", 85, "2026-12-01"), J("E", 76, "2026-12-02")])
check(ids(d) == ["D", "C", "B"], "tie order %s" % ids(d))
# a bare list works too
c, d, _ = run(["top-jobs", "--now", "2026-12-03T10:00"], json.dumps([J("L1", 90, "2026-12-03")]))
check(c == 0 and ids(d) == ["L1"], "list input")
# no job at 75: no top jobs, exit 0
c, d, _ = top("2026-12-04", [J("N1", 70, "2026-12-04"), J("N2", 74, "2026-12-04")])
check(c == 0 and d["none"] is True and d["top"] == [] and "saved" in d["note"], "none at 75")
# a pasted or chosen job counts whatever its Match
c, d, _ = top("2026-12-05", [J("P1", 40, "2026-12-05", source="Pasted link"), J("P2", 30, "2026-12-05", next_step="Chosen by you"),
                              J("P3", 50, "2026-12-05", chosen=True), J("P4", 90, "2026-12-05"), J("P5", 20, "2026-12-05")])
check(ids(d) == ["P3", "P1", "P2"], "chosen jobs come first, whatever their Match, 3 slots %s" % ids(d))
c, d, _ = top("2026-12-06", [J("P1", 40, "2026-12-06", source="Pasted link"), J("P5", 20, "2026-12-06")])
check(ids(d) == ["P1"], "chosen below 75 still counts")
# a fixed day (0.2.65): once picked, the 3 jobs stay, whatever happens to them, and no later job takes a slot
day = "2026-12-07"
c, d, _ = top(day, [J("F1", 90, day), J("F2", 80, day)])
check(ids(d) == ["F1", "F2"], "day start")
c, d, _ = top(day, [J("F1", 90, day), J("F2", 80, day), J("F4", 99, day)], "15:00")
check(ids(d) == ["F1", "F2", "F4"], "an empty slot is filled, the picked ones keep their place %s" % ids(d))
c, d, _ = top(day, [J("F1", 90, day, "Contacted"), J("F2", 80, day, "Replied"), J("F4", 99, day, "Contacted"), J("F5", 98, day), J("F6", 97, day)], "18:00")
check(ids(d) == ["F1", "F2", "F4"], "contacted or replied jobs keep their slots %s" % ids(d))
c, d, _ = top(day, [J("F5", 98, day)], "19:00")
check(ids(d) == ["F1", "F2", "F4"], "a picked job left out of the input keeps its slot %s" % ids(d))
c, d, _ = top("2026-12-08", [J("F6", 99, "2026-12-08")])
check(ids(d) == ["F6"], "new day starts fresh")


# the cloud: an empty disk each round; the tracker's Rank column is the memory
def cloud(day, jobs, hour="10:00"):
    f = os.path.join(HOME, ".jobsor", "top-jobs.json")
    if os.path.exists(f):
        os.remove(f)
    return top(day, jobs, hour)[1]


day = "2026-12-10"
nine = [J("C%d" % i, 96 - i, day) for i in range(1, 10)]
picked = set()
for hour in ("09:10", "10:10", "11:10", "15:10"):
    d = cloud(day, nine, hour)
    picked |= set(ids(d))
    for t in d["top"]:
        row = next(x for x in nine if x["id"] == t["id"])
        row["rank"], row["status"] = t["label"], "Contacted"
check(picked == {"C1", "C2", "C3"}, "4 cloud rounds pick 3 jobs in all %s" % picked)
d = cloud("2026-12-11", nine)
check(ids(d) == ["C4", "C5", "C6"], "yesterday's ranks do not count today %s" % ids(d))
d = cloud(day, [J("K1", 80, day, "Contacted", rank="Top 2 (10 Dec)"), J("K2", 95, day)])
check(ids(d) == ["K1", "K2"], "one ranked job, two free slots %s" % ids(d))
c, _, _ = run(["top-jobs", "--now", "2026-12-10T10:00"], "not json")
check(c == 2, "top-jobs bad input")
c, _, _ = run(["top-jobs", "--now", "bad"], "{}")
check(c == 2, "top-jobs bad now")

# ---- channel (0.2.61) ----
LIC = {"connected": "yes (gtm-api)", "premium": "no", "requests_a_day": 5, "messages_a_day": 10}


def TJ(i, posted="2026-12-09"):
    return {"id": i, "posted": posted}


def PE(i, job, kind, conf, link="https://www.linkedin.com/in/x"):
    return {"id": i, "job": job, "contact_as": kind, "confidence": conf, "linkedin": link}


def chan(people, top_=None, li=LIC, used=0, now="2026-12-09T10:00"):
    top_ = top_ if top_ is not None else [TJ("J1"), TJ("J2"), TJ("J3")]
    c, d, _ = run(["channel", "--now", now], json.dumps({"top": top_, "people": people, "linkedin": li, "counts": {"requests_today": used}}))
    return c, d, ({p["id"]: p["channel"] for p in d["people"]} if d and "people" in d else {})


c, d, m = chan([PE("P1", "J1", "Hiring manager", 95), PE("P2", "J1", "Peer (to ask)", 85), PE("P3", "J1", "Recruiter", 99),
                PE("P4", "J1", "Referrer", 99), PE("P5", "J1", "Company inbox", 99), PE("P6", "J1", "Founder", 80),
                PE("P7", "J1", "Peer (to ask)", 79), PE("P8", "J9", "Hiring manager", 99), PE("P9", "J1", "Peer (to ask)", 90, link="")])
check(c == 0 and m == {"P1": "LinkedIn", "P2": "LinkedIn", "P3": "Email", "P4": "Email", "P5": "Email", "P6": "LinkedIn", "P7": "Email",
                       "P8": "Email", "P9": "Email"}, "channel types %s" % m)
check(d["requests_left"] == 2, "requests left")
# order for the 5 requests: Top 1 first, hiring manager or founder before peers, peers by confidence
ppl = [PE("a", "J2", "Hiring manager", 90), PE("b", "J1", "Peer (to ask)", 82), PE("c", "J1", "Peer (to ask)", 95), PE("d", "J1", "Founder", 81),
       PE("e", "J3", "Hiring manager", 99), PE("f", "J2", "Peer (to ask)", 88)]
c, d, m = chan(ppl)
check(m == {"d": "LinkedIn", "c": "LinkedIn", "b": "LinkedIn", "a": "LinkedIn", "f": "LinkedIn", "e": "LinkedIn tomorrow"}, "request order %s" % m)
# the cap: used requests count, never above 5
c, d, m = chan(ppl, used=3)
check(sum(1 for v in m.values() if v == "LinkedIn") == 2 and m["d"] == "LinkedIn" and m["c"] == "LinkedIn", "used 3")
c, d, m = chan(ppl, used=5)
check("LinkedIn" not in m.values() and m["d"] == "LinkedIn tomorrow", "all used")
c, d, m = chan(ppl, li=dict(LIC, requests_a_day=2))
check(sum(1 for v in m.values() if v == "LinkedIn") == 2, "profile cap 2")
c, d, m = chan(ppl, li=dict(LIC, requests_a_day=50))
check(sum(1 for v in m.values() if v == "LinkedIn") == 5, "never above 5")
# tomorrow only while the job is 3 days old or less tomorrow; else email
c, d, m = chan(ppl, top_=[TJ("J1", "2026-12-07"), TJ("J2"), TJ("J3")], used=5)
check(m["d"] == "LinkedIn tomorrow" and m["b"] == "LinkedIn tomorrow", "7 Dec job is 3 days old tomorrow %s" % m)
c, d, m = chan(ppl, top_=[TJ("J1", "2026-12-06"), TJ("J2"), TJ("J3")], used=5)
check(m["d"] == "Email" and m["a"] == "LinkedIn tomorrow", "old job goes to email %s" % m)
# not connected: everything is email
c, d, m = chan(ppl, li=dict(LIC, connected="no"))
check(set(m.values()) == {"Email"} and d["linkedin_connected"] is False, "not connected")
c, d, m = chan(ppl, li={})
check(set(m.values()) == {"Email"}, "no linkedin section")
c, d, m = chan([PE("L1", "J1", "Likely manager", 95)])
check(m == {"L1": "Email"} and d["requests_left"] == 5, "likely manager is email %s" % m)
c, _, _ = run(["channel"], "not json")
check(c == 2, "channel bad input")
# someone told "LinkedIn tomorrow" keeps their turn the next day while the job is fresh
W = dict(PE("W1", "J8", "Hiring manager", 90), channel="LinkedIn tomorrow", posted="2026-12-07")
c, d, m = chan([PE("d", "J1", "Founder", 99), W], used=4)
check(m == {"W1": "LinkedIn", "d": "LinkedIn tomorrow"}, "waited since yesterday, goes first %s" % m)
c, d, m = chan([dict(W, posted="2026-12-05")])
check(m == {"W1": "Email"}, "waited but the job is too old %s" % m)
c, d, m = chan([dict(W, channel="Email")])
check(m == {"W1": "Email"}, "not waiting: only today's top jobs %s" % m)


# one-channel (0.2.65): never email and LinkedIn at the same time
def M(ch, typ="Pitch", status="Sent", sent="2026-12-20", nxt=""):
    return {"channel": ch, "type": typ, "status": status, "sent": sent, "next_follow_up": nxt}


def one(via, status="", rows=(), now="2026-12-30T10:00"):
    c, d, _ = run(["one-channel", "--now", now], json.dumps({"people": [{"id": "P1", "via": via, "status": status, "messages": list(rows)}]}))
    check(c == (0 if d["people"][0]["ok"] else 3), "one-channel exit code")
    return d["people"][0]


REQ = M("LinkedIn", "Connection request")
check(one("email", "To contact")["ok"] and one("request", "To contact")["ok"], "nothing sent yet: either")
check(not one("email", "Request sent", [REQ])["ok"], "request open: no email")
check(not one("email", "Contacted", [REQ, M("Email", nxt="2026-12-30")])["ok"], "request still open from an older version: no email follow-up yet")
check(one("email", "Not accepted", [dict(REQ, status="Cancelled")])["ok"], "request withdrawn: email")
check(one("email", "Not accepted", [dict(REQ, status="Not withdrawn")])["ok"], "could not be withdrawn: email")
check(not one("email", "Connected", [dict(REQ, status="Accepted")])["ok"], "accepted: no email")
check(not one("email", "Contacted", [M("LinkedIn")])["ok"], "written to on LinkedIn: no email follow-up")
check(one("email", "Contacted", [M("Email", nxt="2026-12-30")])["ok"], "email follow-up")
check(one("email", "Contacted", [M("", nxt="2026-12-30")])["ok"], "a blank channel is email")
check(not one("request", "Contacted", [M("Email")])["ok"], "emailed: no request")
check(not one("request", "Draft made", [M("Email", status="Draft ready")])["ok"], "an email draft waits: no request")
check(one("request", "To contact", [M("Email", status="Bounced")])["ok"], "a bounced email reached nobody")
check(not one("request", "Request sent", [REQ])["ok"], "no second request")
check(one("linkedin", "Connected", [dict(REQ, status="Accepted")]) == {"id": "P1", "via": "linkedin", "ok": True, "why": "ok"}, "normal LinkedIn message")
check(one("linkedin", "Contacted", [M("LinkedIn")])["ok"], "LinkedIn follow-up")
check(not one("linkedin", "Contacted", [M("Email", nxt="2026-12-31")])["ok"], "email follow-ups still going")
check(not one("linkedin", "Contacted", [M("Email", sent="2026-12-28")])["ok"], "last email 2 days ago")
check(not one("linkedin", "Contacted", [M("Email", sent="last week")])["ok"], "unreadable date")
check(one("linkedin", "Contacted", [M("Email", sent="2026-12-27 10:00")]).get("type") == "linkedin-late", "emails finished 3 days ago: the one message")
check(not one("linkedin", "Contacted", [M("Email"), M("LinkedIn")])["ok"], "only one late message, no follow-up to it")
check(not one("linkedin", "Contacted", [M("Email", status="Replied")])["ok"], "they replied")
for bad_in in ("not json", json.dumps({"people": [{"id": "P1", "via": "email"}]}), json.dumps({"people": [{"id": "P1", "via": "sms", "messages": []}]})):
    c, _, _ = run(["one-channel"], bad_in)
    check(c == 2, "one-channel bad input")
# accept-wait: the first LinkedIn message goes 4 hours after the accept
def wait(accepted, now):
    c, d, _ = run(["accept-wait", "--now", now], json.dumps({"people": [{"id": "P1", "accepted": accepted}]}))
    return c, d["people"][0]


c, w = wait("2026-12-30T10:00", "2026-12-30T13:59")
check(c == 0 and w["send"] is False and w["from"] == "2026-12-30T14:00", "waits 4 hours %s" % w)
check(wait("2026-12-30T10:00", "2026-12-30T14:00")[1]["send"] is True, "sends at 4 hours")
check(wait("2026-12-30T04:30:00Z", "2026-12-30T13:59")[1]["send"] is False, "UTC time read as India time")
check(wait("2026-12-30T04:30:00Z", "2026-12-30T14:00")[1]["send"] is True, "UTC time, 4 hours on")
check(wait("2026-12-30 23:00", "2026-12-31T09:05")[1]["send"] is True, "accepted at night, sent next morning")
check(wait("", "2026-12-30T14:00")[1]["send"] is False, "no time: never sends")
check(wait("yesterday", "2026-12-30T14:00")[1]["send"] is False, "unreadable time: never sends")
c, _, _ = run(["accept-wait"], "not json")
check(c == 2, "accept-wait bad input")

# ---- people --size, dates, requests_a_day 0, bad shapes (0.2.66) ----
for size in ("50", "11-50", "51-200", "1,001-5,000", "mnc", "unknown"):
    check(P("startup-no-hm", 4, 1, 0, size)[0] == 3, "size %s" % size)
for size in ("5k", "10K+", "1.2 lakh", "1.5k", "about 30", "200+"):
    check(P("startup-no-hm", 4, 1, 0, size)[0] == 2, "size %s refused" % size)
for i, posted in enumerate(("29 Dec 2026", "29/12/2026", "2026-12-29", "29-December-2026")):
    c, d, _ = top("2026-12-%d" % (30), [J("D%d" % i, 90, posted)])
    check(c == 0 and "D%d" % i in [r for r in d["ranked"]], "date %s" % posted)
    os.remove(os.path.join(HOME, ".jobsor", "top-jobs.json"))
c, d, _ = top("2026-12-20", [J("F", 90, "2027-03-01"), J("G", 90, "2026-12-21")])
check(d["ranked"] == ["G"], "a date far in the future is not fresh; tomorrow is (time zones)")
for zero in (0, "0"):
    c, d, m = chan(ppl, li=dict(LIC, requests_a_day=zero))
    check("LinkedIn" not in m.values(), "requests_a_day 0 means none")
c, d, _ = chan([PE("P1", "J1", "Founder", 90), PE("P1", "J1", "Recruiter", 90)])
check([p["channel"] for p in d["people"]] == ["LinkedIn", "Email"], "same id twice: one answer each")
for cmd, x in (("channel", {"top": 5}), ("channel", {"people": 3}), ("top-jobs", {"jobs": [{"id": 1, "match": []}], "top": 1}),
               ("can-send", 5), ("can-send", {"mode": "send", "cap": "x", "never_contact": [], "today": {}, "sends": []})):
    c, d, e = run([cmd], json.dumps(x))
    check(c in (0, 2) and "Traceback" not in e, "bad shape %s %s %s" % (cmd, x, e[-200:]))
for status in ("Do not contact", "Stopped (company replied)"):
    check(not one("request", status)["ok"] and not one("email", status)["ok"], "one-channel %s" % status)

# ---- can-send and the send guard: one permission per email (0.2.66) ----
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
GUARD = os.path.join(ROOT, "scripts", "send-guard.sh")
NOW = datetime.now(timezone(timedelta(hours=5, minutes=30)))
BOX = None


def box():
    """A fresh computer: its own HOME (permissions) and guard data folder."""
    global BOX
    BOX = tempfile.mkdtemp()
    os.makedirs(os.path.join(BOX, "data"))
    return BOX


def env(hour="11", **kw):
    e = dict(os.environ, HOME=BOX, CLAUDE_PLUGIN_DATA=os.path.join(BOX, "data"), CLAUDE_PLUGIN_ROOT=ROOT, JOBSOR_TEST_HOUR=hour)
    e.update(kw)
    return e


def send(i="P1", email="ravi@zesty.example", **kw):
    d = {"id": i, "email": email, "company": "Zesty", "kind": "first", "type": "Pitch", "job": "J1", "email_label": "published",
         "person_status": "To contact", "job_status": "Found", "company_jobs": [{"id": "J1", "status": "Found"}], "messages": [],
         "company_replied": False}
    d.update(kw)
    return d


def can(*sends, mode="send", cap=40, never=(), today=0, hour="11"):
    r = subprocess.run([sys.executable, "-I", SCRIPT, "can-send"], capture_output=True, text=True, env=env(hour), input=json.dumps(
        {"mode": mode, "cap": cap, "never_contact": list(never), "today": {"sent": today}, "sends": list(sends)}))
    return r.returncode, r.stdout, json.loads(r.stdout)


def one_can(cond_ok, msg, *sends, **kw):
    c, _, d = can(*sends, **kw)
    p = d["people"][-1]
    check(p["ok"] == cond_ok and c == (0 if all(x["ok"] for x in d["people"]) else 3), "%s %s" % (msg, d))
    return p


def fresh(cond_ok, msg, **kw):
    box()
    extra = {k: kw.pop(k) for k in ("mode", "cap", "never", "today", "hour") if k in kw}
    return one_can(cond_ok, msg, send(**kw), **extra)


p = fresh(True, "a first mail")
check(p["permission"].startswith("JP-") and len(p["permission"]) == 15 and p["address"] and p["at"], "permission shape")
check("zesty" not in open(os.path.join(BOX, ".jobsor", "permissions.jsonl")).read(), "hashes only")
fresh(False, "drafts", mode="drafts")
fresh(True, "thankyou in drafts mode", mode="drafts", kind="thankyou", type="Thank-you", person_status="Replied", company_replied=True)
fresh(True, "address ask", kind="address-ask", type="Address ask", company_jobs=[{"id": "J1", "status": "Replied"}])
fresh(False, "night", hour="03")
fresh(False, "cap", today=40)
fresh(True, "under cap", today=39)
for n in ("zesty", "Zesty Pvt. Ltd.", "ZESTY Technologies Private Limited", "Zesty, Inc."):
    fresh(False, "never %s" % n, never=[n])
for st_ in ("Do not contact", "Bounced", "Stopped (company replied)", "Replied", "Address invalid"):
    fresh(False, st_, person_status=st_)
fresh(False, "company replied", company_replied=True)
fresh(True, "named in a reply", company_replied=True, named_in_reply=True)
fresh(False, "named needs a checked address", company_replied=True, named_in_reply=True, email_label="guessed (not checked)")
fresh(False, "other job interview", company_jobs=[{"id": "J2", "status": "Interview"}])
fresh(False, "job skipped", job_status="Skipped")
fresh(False, "job no response", job_status="No response")
fresh(False, "guess, checker offline", email_label="guessed (checker offline)")
fresh(True, "guess not checked", email_label="guessed (not checked)")
m = lambda typ="Pitch", status="Sent", sent=(NOW - timedelta(days=5)).strftime("%Y-%m-%d"), nxt="", job="J1": {
    "job": job, "type": typ, "channel": "Email", "status": status, "sent": sent, "next_follow_up": nxt}
fresh(False, "same type sent", messages=[m()])
fresh(False, "one-channel: on LinkedIn", messages=[dict(m("LinkedIn message"), channel="LinkedIn")])
due = NOW.strftime("%Y-%m-%d")
later = (NOW + timedelta(days=1)).strftime("%Y-%m-%d")
fu = dict(kind="followup", type="Follow-up 1", number=1, messages=[m(nxt=due)])
fresh(True, "follow-up due", **fu)
fresh(False, "follow-up early", **dict(fu, messages=[m(nxt=later)]))
fresh(False, "follow-up no date", **dict(fu, messages=[m()]))
fresh(False, "follow-up skips a number", **dict(fu, number=2, type="Follow-up 2"))
fresh(False, "follow-up without a first mail", **dict(fu, messages=[]))
fresh(False, "a fourth follow-up", kind="followup", type="Follow-up 4", number=4,
      messages=[m()] + [m("Follow-up %d" % i, nxt=due) for i in (1, 2, 3)])
fresh(True, "follow-up 3", kind="followup", type="Follow-up 3", number=3,
      messages=[m()] + [m("Follow-up %d" % i, nxt=due) for i in (1, 2)])
box()
for k in ("email", "company", "kind", "type", "job", "email_label", "person_status", "job_status", "company_jobs", "messages",
          "company_replied"):
    d = send()
    del d[k]
    check(k in one_can(False, "missing " + k, d)["why"], "names the field " + k)
# several people in one call count toward the cap; one address once
box()
c, _, d = can(*[send("P%d" % i, "p%d@z.example" % i) for i in range(5)], cap=3)
check([x["ok"] for x in d["people"]] == [True, True, True, False, False], "cap within one call %s" % d)
c, _, d = can(send("P9", "p9@z.example"), cap=3)
check(d["people"][0]["ok"] is False, "cap across calls")
box()
c, _, d = can(send(), send("P2", job="J2"))
check([x["ok"] for x in d["people"]] == [True, False], "same address twice in one call")
# retry after an unclear send
box()
first = one_can(True, "first try", send())
retry = one_can(True, "retry", send(in_sent=False))
check(retry["permission"] != first["permission"], "a retry has its own key")
one_can(False, "only one retry", send(in_sent=False))
one_can(False, "found in Sent", send(in_sent=True))


def tr(*entries):
    p = os.path.join(BOX, "t%d.jsonl" % len(os.listdir(BOX)))
    with open(p, "w") as f:
        for e in entries:
            f.write(json.dumps(e) + "\n")
    return p


def bash_use(i, command):
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": i, "name": "Bash", "input": {"command": command}}]}}


def result(i, text):
    return {"type": "user", "message": {"role": "user", "content": [{"type": "tool_result", "tool_use_id": i, "content": text}]}}


def said(text):
    return {"type": "user", "message": {"role": "user", "content": text}}


SKILL = {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "s", "name": "Skill", "input": {"skill": "jobsor:send"}}]}}
CAN_CMD = 'python3 -I "/x/skills/round/scripts/jobsor.py" can-send <<EOF'
MAIL = {"to": ["ravi@zesty.example"], "subject": "Role at Zesty", "body": "Hi Ravi,\nThe role: https://zesty.example/jobs/1"}
PLAIN = {"to": ["mum@home.example"], "subject": "Sunday", "body": "Lunch on Sunday?"}
TOOL = "mcp__abc__send_message"


def guard(ti, transcript=None, hour="11", tool=TOOL, raw=None, **kw):
    d = {"tool_name": tool, "tool_input": ti}
    if transcript:
        d["transcript_path"] = transcript
    r = subprocess.run(["bash", GUARD], input=raw or json.dumps(d), capture_output=True, text=True, env=env(hour, **kw))
    return r.returncode, r.stderr


def counted():
    d = os.path.join(BOX, "data")
    return sum(len(open(os.path.join(d, f)).read().splitlines()) for f in os.listdir(d) if f.startswith("sends-"))


def seed(n):
    with open(os.path.join(BOX, "data", "sends-%s.log" % NOW.strftime("%Y-%m-%d")), "w") as f:
        f.write("x\n" * n)


# the permission in the transcript: found, used once
box()
_, printed, _ = can(send())
ok_tr = tr(SKILL, bash_use("c1", CAN_CMD), result("c1", printed))
os.remove(os.path.join(BOX, ".jobsor", "permissions.jsonl"))  # the transcript alone is enough
c, e = guard(MAIL, ok_tr)
check(c == 0 and counted() == 1, "permission from the transcript %s" % e)
c, e = guard(MAIL, ok_tr)
check(c == 2 and "already sent or tried" in e and counted() == 1, "used once %s" % e)
# one person refused marks the whole answer as an error (exit 3): the other one's permission still counts
box()
c_, printed, _ = can(send(), send(id="P9", email="x@other.example", person_status="Do not contact"))
os.remove(os.path.join(BOX, ".jobsor", "permissions.jsonl"))
mixed = result("c1", printed)
for b in mixed["message"]["content"]:
    b["is_error"] = True
c, e = guard(MAIL, tr(SKILL, bash_use("c1", CAN_CMD), mixed))
check(c_ == 3 and c == 0, "permission from a mixed answer %s" % e)
# an older draft or a person a reply named says so, allowed or refused; a new person does not
old_row = [{"job": "J1", "type": "Recruiter", "channel": "Email", "status": "Draft ready", "created": "2026-01-02"}]
for kw, mode, want in (({"messages": old_row}, "send", True), ({"messages": old_row}, "drafts", True), ({"named_in_reply": True}, "send", True), ({}, "send", False)):
    box()
    s_ = send(**kw)
    s_["messages"] = [dict(m, job=s_["job"]) for m in s_["messages"]]
    got = json.loads(can(s_, mode=mode)[1])["people"][0]
    check(bool(got.get("waiting_draft")) is want, "waiting %s %s %s" % (kw, mode, got))
# only the tracker's words for a type; a second first message is refused whatever the old row calls it
for t, ok in (("Referral", False), ("Referral ask", True), ("Reply", False), ("recruiter", True), ("Follow-up 1", False)):
    box()
    check(json.loads(can(send(type=t))[1])["people"][0]["ok"] is ok, "type %s" % t)
box()
p = json.loads(can(send(type="Referral ask", messages=[{"job": "J1", "type": "Referral", "channel": "Email", "status": "Sent", "sent": "2026-01-02"}]))[1])["people"][0]
check(not p["ok"] and "already sent" in p["why"], "second first message %s" % p)
# a mail or a web page cannot forge a permission
box()
_, printed, _ = can(send())
os.remove(os.path.join(BOX, ".jobsor", "permissions.jsonl"))
for t in (tr(SKILL, bash_use("c1", "cat mail.txt # can-send"), result("c1", printed)), tr(SKILL, result("zz", printed)),
          tr(SKILL, said(printed)), tr(SKILL, bash_use("c1", "grep can-send jobsor.py"), result("c1", printed))):
    c, e = guard(MAIL, t)
    check(c == 2 and "can-send" in e, "forged permission %s" % e)
# from the file when the transcript has none; old ones do not count
box()
can(send())
c, e = guard(MAIL, tr(SKILL))
check(c == 0, "permission from the file %s" % e)
box()
can(send())
f = os.path.join(BOX, ".jobsor", "permissions.jsonl")
row = json.loads(open(f).read())
row["at"] = (NOW - timedelta(minutes=61)).isoformat(timespec="seconds")
open(f, "w").write(json.dumps(row) + "\n")
check(guard(MAIL, tr(SKILL))[0] == 2, "older than 60 minutes")
# what counts as a JOBSOR session
box()
JOB_WAYS = ([SKILL], [bash_use("p", "python3 -I /x/jobsor.py plan --log ''")], [bash_use("p", 'python3 -I "$S/check_message.py" /tmp/message.json')],
            [said("Run the JOBSOR round (/jobsor:round). Profile: x")], [said("Run /jobsor:round")], [said("/jobsor:send please")],
            [said("<command-message>jobsor:round</command-message>\n<command-name>/jobsor:round</command-name>")])
for way in JOB_WAYS:
    check(guard(PLAIN, tr(*way))[0] == 2, "a JOBSOR session %s" % way)
NOT_WAYS = ([said("what does jobsor do? my resume is in it")], [bash_use("p", "python3 -I test_jobsor.py")],
            [bash_use("p", "cat plugins/jobsor/skills/round/scripts/jobsor.py")], [bash_use("p", "python3 -I check_message.py --hook")],
            [{"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Edit", "input": {"new_string": "jobsor.py plan"}}]}}],
            [{"type": "user", "isMeta": True, "message": {"content": "/jobsor:round"}}])
for way in NOT_WAYS:
    c, e = guard(PLAIN, tr(*way))
    check(c == 0, "not a JOBSOR session %s %s" % (way, e))
# one recipient; no draft id; no reply-all; a reply needs "to"
box()
for extra in ({"cc": ["a@b.example"]}, {"bcc": ["a@b.example"]}, {"to": ["a@b.example", "c@d.example"]}, {"to": []}, {"to": "a@b.example, c@d.example"}):
    c, e = guard(dict(MAIL, **extra), tr(SKILL))
    check(c == 2 and "one recipient" in e, "recipients %s %s" % (extra, e))
for ti, tool in (({"draftId": "r1"}, TOOL), ({"draftId": "r1"}, "mcp__abc__send_draft"), ({"messageId": "1", "body": "x"}, "mcp__abc__reply")):
    check(guard(ti, tr(SKILL), tool=tool)[0] == 2, "refused %s" % ti)
can(send())
c, e = guard({"messageId": "1", "to": ["ravi@zesty.example"], "body": "Hi Ravi"}, tr(SKILL), tool="mcp__abc__reply")
check(c == 0, "a reply with to %s" % e)
# cc-only and bcc-only mails reach the rules
box()
for k in ("cc", "bcc"):
    check(guard({k: ["a@b.example"], "body": "x"}, hour="03")[0] == 2, k + " only at night")
# other apps are never touched or counted
for ti in ({"channel_id": "C1", "text": "mail me on asha@gmail.com {x}"}, {"channel": "C1", "text": "hi", "thread_ts": "1"},
           {"to": "@me", "text": "round done"}, {"channel_id": "C", "subject": "s"}):
    check(guard(ti, tr(SKILL), "03", "mcp__slack__send_message")[0] == 0 and counted() == 0, "slack %s" % ti)
# a mail call that arrives cut off is refused; other apps' cut-off calls are not touched
box()
for raw in ('{"tool_name":"x__send_message","tool_input":{"to":"a@b.example","body":"Hi', '{"tool_name":"mcp__gmail__send","tool_input":{'):
    c, e = guard(None, raw=raw)
    check(c == 2 and "cut off" in e, "cut off %s %s" % (raw, e))
check(guard(None, raw='{"tool_name":"mcp__slack__send_message","tool_input":{"channel_id":"C1","text":"Hi')[0] == 0, "cut-off slack call")
# the user's own mail outside JOBSOR: only an address a checker called invalid is stopped, in to, cc or bcc
VERIFY = lambda i, a: {"message": {"content": [{"type": "tool_use", "id": i, "name": "mcp__x__verify_email", "input": {"email": a}}]}}
SAID = lambda i, st: {"message": {"content": [{"type": "tool_result", "tool_use_id": i, "content": json.dumps({"status": st})}]}}
bad_tr = tr(VERIFY("v1", "bad@home.example"), SAID("v1", "invalid"))
for k in ("to", "cc", "bcc"):
    c, e = guard(dict(PLAIN, **{k: ["bad@home.example"]}), bad_tr)
    check(c == 2 and "invalid" in e, "own mail, invalid in %s %s" % (k, e))
check(guard(PLAIN, bad_tr)[0] == 0, "own mail to another address passes")
check(guard(dict(PLAIN, body="Hi {name}, J001"), bad_tr)[0] == 0, "own mail: no other JOBSOR rule")
check(guard(dict(PLAIN, to=["bad@home.example"]), tr(VERIFY("v1", "bad@home.example"), SAID("v1", "invalid"), VERIFY("v2", "bad@home.example"),
      SAID("v2", "valid")))[0] == 0, "valid later")
# no transcript: a fresh permissions file or a job mail makes it JOBSOR's
box()
check(guard(PLAIN)[0] == 0, "own mail, no transcript")
check(guard(dict(PLAIN, body="My resume is attached https://a.example", attachments=[{"content": "eA=="}]))[0] == 2, "job-like mail")
can(send())
check(guard(PLAIN)[0] == 2, "permissions written lately")
# the check cannot run: a JOBSOR mail stays a draft, other mail passes
box()
nopy = os.path.join(BOX, "nopy")
os.makedirs(nopy)
for tool_ in ("bash", "cat", "date", "mkdir", "wc", "tr", "find", "grep", "sed", "head"):
    os.symlink(shutil.which(tool_), os.path.join(nopy, tool_))
broken_root = os.path.join(BOX, "plugin")
shutil.copytree(ROOT, broken_root, ignore=shutil.ignore_patterns("__pycache__"))
with open(os.path.join(broken_root, "skills", "send", "scripts", "check_message.py"), "a") as f:
    f.write("\n(((\n")
for how, kw in (("no python3", {"PATH": nopy}), ("broken check", {"CLAUDE_PLUGIN_ROOT": broken_root}),
                ("wrong root", {"CLAUDE_PLUGIN_ROOT": "/nonexistent"})):
    for way in JOB_WAYS:
        c, e = guard(PLAIN, tr(*way), **kw)
        check(c == 2 and "draft" in e, "%s: JOBSOR mail refused %s %s" % (how, way, e))
    for way in NOT_WAYS:
        c, e = guard(PLAIN, tr(*way), **kw)
        check(c == 0, "%s: own mail passes %s %s" % (how, way, e))
    check(guard(PLAIN, **kw)[0] == 0, how + ": no transcript, own mail")
    check(guard(PLAIN, JOBSOR_STRICT="1", **kw)[0] == 2, how + ": strict")
# 40 parallel sends with 95 counted: exactly 5 pass
for own in (True, False):
    box()
    seed(95)
    if own:
        mails, t = [dict(PLAIN, to=["p%d@z.example" % i]) for i in range(40)], None
    else:
        _, printed, d = can(*[send("P%d" % i, "p%d@z.example" % i) for i in range(40)], cap=100)
        t = tr(SKILL, bash_use("c1", CAN_CMD), result("c1", printed))
        mails = [dict(MAIL, to=["p%d@z.example" % i]) for i in range(40)]
    with ThreadPoolExecutor(40) as ex:
        codes = list(ex.map(lambda ti: guard(ti, t)[0], mails))
    check(codes.count(0) == 5 and counted() == 100, "race at 95: %s passed, %s counted" % (codes.count(0), counted()))
# the same mail twice at the same moment: exactly 1
for _ in range(5):
    box()
    can(send())
    t = tr(SKILL)
    with ThreadPoolExecutor(2) as ex:
        codes = list(ex.map(lambda i: guard(MAIL, t)[0], range(2)))
    check(sorted(codes) == [0, 2] and counted() == 1, "same mail twice %s" % codes)
# the matcher in hooks.json
M = json.load(open(os.path.join(ROOT, "hooks", "hooks.json")))["hooks"]["PreToolUse"][0]["matcher"]
for n in ("send_message", "send_messages", "send_email", "send_emails", "send_draft", "send_drafts", "send_email_draft", "reply",
          "reply_all", "reply_to_email", "forward", "forward_message", "batch_send", "schedule_send", "create_and_send",
          "gmail_send_email", "GMAIL_SEND_EMAIL", "GMAIL_REPLY_TO_THREAD", "send-email"):
    check(re.search(M, "mcp__x__" + n), "matcher " + n)
for n in ("create_draft", "search_threads", "call_tool", "list_drafts", "delete_draft"):
    check(not re.search(M, "mcp__x__" + n), "matcher leaves " + n)
print("ok %d tests" % N)
