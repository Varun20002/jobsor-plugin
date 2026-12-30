#!/usr/bin/env python3
"""Tests for jobsor.py. Run: python3 -I test_jobsor.py"""
import json
import os
import subprocess
import sys
import tempfile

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
print("ok %d tests" % N)
