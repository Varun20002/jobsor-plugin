#!/usr/bin/env python3
"""JOBSOR function check. Plain Python 3, nothing to install, no network.

Says whether a person's title is right for a peer ask, a referral ask or a pitch for a job.

Usage: python3 -I fit.py --job "<job title>" --size <employees|mnc|unknown> --contact peer|referrer|pitch --person "<title>"
                         [--person "<title>" ...] [--posted-job <index, 0-based, may repeat>] [--fallback]
Prints one JSON object: {"job_function", "people": [{"title", "function", "fit", "ok", "why"}], "fallback_order"}.
Exit 0 = every person ok, 3 = at least one is not ok, 2 = bad input.
--posted-job N means person number N (0-based) posted the job. --fallback means the same-function search is exhausted.
A company of 51 people and up (and every MNC, and unknown) never leaves the job's function and its neighbours.

Confidence (0.2.61): decides who goes on LinkedIn. It runs the check above first; a person who fails it gets no score.
Usage: python3 -I fit.py confidence --job "<job title>" --size <employees|mnc|unknown> --contact pitch|peer --person "<title>"
                         --proof posted|hiring-team|named|profile|team-page|search [--proof-date YYYY-MM-DD]
                         [--india yes|no] [--shared yes|no] [--senior head|senior|manager|ic|other] [--posted-job] [--fallback] [--today YYYY-MM-DD]
Prints {"eligible", "score", "linkedin", "parts", "label", "why"}. Exit 0 = score 80 or more (LinkedIn), 3 = lower or not eligible, 2 = bad input.
--india yes means the person is in India and the job is in India. --proof-date matters only for "profile" (6 months old or less).
"""
import argparse
import json
import re
import sys
from datetime import date, datetime

# ---- The one table to edit. Checked in this order, the first hit wins. ----
FUNCTIONS = [
    ("hr", ["recruiter", "recruiting", "recruitment", "talent acquisition", "talent advisor", "talent partner", "hr",
            "human resources", "people operations", "people partner", "hrbp"]),
    ("content", ["research analyst", "technical research analyst", "content", "trainer", "instructor", "teaching", "curriculum",
                 "academic", "faculty", "mentor"]),
    ("solutions", ["forward deployed", "forward-deployed", "deployed engineer", "solutions engineer", "solution engineer",
                   "solutions architect", "solution architect", "solution consultant", "solutions consultant",
                   "customer engineer", "field engineer", "implementation", "presales", "pre-sales", "sales engineer",
                   "technical consultant", "professional services"]),
    ("founders_office", ["founder's office", "founders office", "founder office", "chief of staff", "generalist"]),
    # "founding engineer" and the like belong to engineering or ai_data: they are cut out before this row is read.
    ("leadership", ["group ceo", "chairman", "board", "founder", "co-founder", "cofounder", "ceo", "managing director",
                    "president"]),
    ("sales_gtm", ["partner", "partners", "partnership", "partnerships", "alliance", "alliances", "channel", "gtm",
                   "go-to-market", "sales", "account executive", "account manager", "business development", "bdr", "sdr",
                   "growth", "revenue", "customer success"]),
    ("marketing", ["marketing", "brand", "community", "social media", "seo", "demand generation"]),
    ("product", ["product manager", "product owner", "product lead", "head of product", "vp product", "cpo", "pm"]),
    ("design", ["designer", "design", "ux", "ui"]),
    ("ai_data", ["machine learning", "ml", "ai", "artificial intelligence", "llm", "genai", "gen ai", "nlp", "data scientist",
                 "data science", "data engineer", "data analyst", "analytics", "applied scientist", "research scientist",
                 "computer vision", "mlops"]),
    ("engineering", ["engineer", "engineering", "developer", "sde", "swe", "software", "programmer",
                     "member of technical staff", "mts", "smts", "pmts", "devops", "sre", "platform", "backend", "back-end",
                     "frontend", "front-end", "full stack", "fullstack", "architect", "tech lead", "technical lead", "cto",
                     "qa", "test"]),
    ("operations", ["operations", "ops", "finance", "legal", "admin", "procurement"]),
]
FOUNDING = ["founding engineer", "founding ai engineer", "founding member of technical staff", "founding"]
NEIGHBOURS = [("engineering", "ai_data"), ("engineering", "solutions"), ("ai_data", "solutions"), ("product", "design"),
              ("sales_gtm", "marketing")]
FALLBACK_AFTER_NEIGHBOURS = ["product", "ai_data", "solutions", "founders_office", "sales_gtm", "marketing"]
HEAD_WORDS = ["head", "vp", "vice president", "director", "chief", "cto", "cdo", "engineering manager", "manager", "lead"]
NO_PITCH_LEADERS = ["group ceo", "chairman", "board", "president"]
SMALL = 50  # a company of this many people or fewer may be asked across teams, after the same-function search


def has(title, words):
    for w in words:
        if re.search(r"(?<![\w'-])" + re.escape(w) + r"(?![\w'-])", title):
            return True
    return False


def classify(title):
    t = re.sub(r"\s+", " ", str(title or "").lower().replace("’", "'")).strip()
    if has(t, FOUNDING):
        t = re.sub(r"founding(?! office)", " ", t)  # the word "founding" is not a founder; read the rest
    for name, words in FUNCTIONS:
        if has(t, words):
            return name
    return "unknown"


def neighbours_of(fn):
    return [b if a == fn else a for a, b in NEIGHBOURS if fn in (a, b)]


def fallback_order(job_fn):
    order = neighbours_of(job_fn)
    for f in FALLBACK_AFTER_NEIGHBOURS:
        if f != job_fn and f not in order:
            order.append(f)
    return [f for f in order if f != "hr"]


def parse_size(size):
    """A number of people (top of a band), or None for mnc and unknown."""
    s = str(size or "").strip().lower()
    if s in ("", "unknown", "mnc"):
        return None
    nums = [int(x) for x in re.findall(r"\d+", s.replace(",", ""))]
    return max(nums) if nums else None


def check(job_title, size, contact, person_title, posted_job=False, fallback=False):
    """Returns (ok, fit, why). contact is peer, referrer or pitch. size is a number, 'mnc' or 'unknown'."""
    jf = classify(job_title)
    pf = classify(person_title)
    n = parse_size(size)
    small = n is not None and n <= SMALL
    t = str(person_title or "").lower()
    if pf == "hr":
        return False, "never", "HR gets the recruiter note, never a peer ask, referral ask or pitch"
    if contact == "pitch":
        if posted_job:
            return True, "same" if pf == jf else "other", "posted the job: they know the context"
        if pf == "leadership":
            if has(t, NO_PITCH_LEADERS):
                return False, "never", "never pitch a group CEO, chairman, board member or president for one role"
            if small:
                return True, "other", "founder or CEO at a company of 50 people or fewer"
            return False, "other", "a founder or CEO is pitched only at 50 people or fewer, or if they posted the job"
        mine = (pf == jf and pf != "unknown") or pf in neighbours_of(jf)
        if mine and has(t, HEAD_WORDS):
            return True, "same" if pf == jf else "neighbour", "head of the job's function"
        if mine:
            return False, "same" if pf == jf else "neighbour", "not a head of the function: pitch the poster or the head"
        return False, "other", "pitch goes to the poster or the head of the job's function"
    if pf == jf and pf != "unknown":
        return True, "same", "same function"
    if pf in neighbours_of(jf):
        return True, "neighbour", "neighbouring function"
    if pf == "leadership" and small:
        return True, "other", "founder at a company of 50 people or fewer"
    if fallback and small:
        return True, "other", "other team, allowed because the company has 50 people or fewer and the same-function search is done"
    return False, "other", "other team allowed only at 50 people or fewer, after the same-function search"


# ---- Confidence score (the table is in the find-people skill) ----
CONF_THRESHOLD = 80
PROOF_POINTS = {"posted": 35, "hiring-team": 30, "named": 30, "profile": 25, "team-page": 20, "search": 10}
PROOF_OLD = 10  # a profile title older than 6 months (or with no date)
PROOF_LABEL = {"posted": "posted this job", "hiring-team": "in the hiring-team box", "named": "named by someone at the company",
               "profile": "profile shows company", "team-page": "on the team page", "search": "search result only"}
SENIORS = ["head", "senior", "manager", "ic", "other"]


def parse_date(s):
    try:
        return datetime.strptime(str(s), "%Y-%m-%d").date()
    except ValueError:
        return None


def confidence(job_title, size, contact, person_title, proof, proof_date=None, india=False, shared=False, senior="other",
               posted_job=False, fallback=False, today=None):
    """Score 0 to 100 for one person. contact is pitch or peer. Returns a dict; "eligible" is False (and "score" None) if the
    function check fails."""
    ok, fit, why = check(job_title, size, contact, person_title, posted_job, fallback)
    if not ok:
        return {"eligible": False, "score": None, "linkedin": False, "parts": {}, "label": "not eligible: " + why, "why": why}
    n = parse_size(size)
    small = n is not None and n <= SMALL
    if fit == "same":
        fn_pts, fn_label = 35, "same function"
    elif fit == "neighbour":
        fn_pts, fn_label = 20, "neighbouring function"
    elif small or posted_job:
        fn_pts, fn_label = 5, "other team"
    else:
        fn_pts, fn_label = 0, "other team"
    pr_pts, pr_label = PROOF_POINTS[proof], PROOF_LABEL[proof]
    if proof == "profile":
        d, t = parse_date(proof_date), today or date.today()
        if d is None or (t - d).days > 183:
            pr_pts, pr_label = PROOF_OLD, "profile shows company, older than 6 months"
    if contact == "pitch":
        who = 15 if (posted_job or senior == "head") else 10 if senior in ("senior", "manager") else 0
    else:
        who = 15 if senior in ("ic", "senior") else 10 if senior in ("manager", "head") else 5
    place = 10 if india else 0
    shared_pts = 5 if shared else 0
    score = min(100, fn_pts + pr_pts + who + place + shared_pts)
    label = "%d: %s, %s" % (score, fn_label, pr_label) + (", India" if india else "") + (", shared college or company" if shared else "")
    return {"eligible": True, "score": score, "linkedin": score >= CONF_THRESHOLD,
            "parts": {"function": fn_pts, "proof": pr_pts, "person": who, "place": place, "shared": shared_pts}, "label": label, "why": why}


def main_confidence(argv):
    p = argparse.ArgumentParser(prog="fit.py confidence")
    p.add_argument("--job", required=True)
    p.add_argument("--size", default="unknown")
    p.add_argument("--contact", choices=["pitch", "peer"], required=True)
    p.add_argument("--person", required=True)
    p.add_argument("--proof", choices=sorted(PROOF_POINTS), required=True)
    p.add_argument("--proof-date")
    p.add_argument("--india", choices=["yes", "no"], default="no")
    p.add_argument("--shared", choices=["yes", "no"], default="no")
    p.add_argument("--senior", choices=SENIORS, default="other")
    p.add_argument("--posted-job", action="store_true")
    p.add_argument("--fallback", action="store_true")
    p.add_argument("--today")
    try:
        a = p.parse_args(argv)
    except SystemExit:
        return 2
    s = str(a.size).strip().lower()
    if s not in ("mnc", "unknown") and parse_size(s) is None:
        print(json.dumps({"error": "--size must be a number, mnc or unknown"}))
        return 2
    for name in ("proof_date", "today"):
        v = getattr(a, name)
        if v is not None and parse_date(v) is None:
            print(json.dumps({"error": "--%s must look like 2026-12-09" % name.replace("_", "-")}))
            return 2
    r = confidence(a.job, a.size, a.contact, a.person, a.proof, a.proof_date, a.india == "yes", a.shared == "yes", a.senior,
                   a.posted_job, a.fallback, parse_date(a.today) if a.today else None)
    print(json.dumps(r, ensure_ascii=False))
    return 0 if r["linkedin"] else 3


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "confidence":
        return main_confidence(sys.argv[2:])
    p = argparse.ArgumentParser()
    p.add_argument("--job", required=True)
    p.add_argument("--size", default="unknown")
    p.add_argument("--contact", choices=["peer", "referrer", "pitch"], required=True)
    p.add_argument("--person", action="append", required=True)
    p.add_argument("--posted-job", type=int, action="append", default=[])
    p.add_argument("--fallback", action="store_true")
    try:
        a = p.parse_args()
    except SystemExit:
        return 2
    s = str(a.size).strip().lower()
    if s not in ("mnc", "unknown") and parse_size(s) is None:
        print(json.dumps({"error": "--size must be a number, mnc or unknown"}))
        return 2
    if any(i < 0 or i >= len(a.person) for i in a.posted_job):
        print(json.dumps({"error": "--posted-job must be the 0-based number of a --person"}))
        return 2
    jf = classify(a.job)
    people, all_ok = [], True
    for i, title in enumerate(a.person):
        ok, fit, why = check(a.job, a.size, a.contact, title, i in a.posted_job, a.fallback)
        all_ok = all_ok and ok
        people.append({"title": title, "function": classify(title), "fit": fit, "ok": ok, "why": why})
    print(json.dumps({"job_function": jf, "people": people, "fallback_order": fallback_order(jf)}, ensure_ascii=False))
    return 0 if all_ok else 3


if __name__ == "__main__":
    sys.exit(main())
