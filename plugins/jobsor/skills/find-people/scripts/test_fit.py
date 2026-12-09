#!/usr/bin/env python3
"""Tests for fit.py. Run: python3 -I test_fit.py"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "fit.py")
sys.path.insert(0, HERE)
import fit  # noqa: E402

N = 0


def eq(a, b, msg=""):
    global N
    assert a == b, (a, b, msg)
    N += 1


def ok(job, size, contact, person, posted=False, fallback=False, want=True):
    r = fit.check(job, size, contact, person, posted, fallback)
    eq(r[0], want, (job, size, contact, person, posted, fallback, r))


for title, fn in [("Partner Deployed Engineer - APAC", "solutions"), ("Partner Director (GSI partnerships)", "sales_gtm"),
                  ("Founder's Office, Presales Engineer", "solutions"), ("Founder's Office - Generalist", "founders_office"),
                  ("DevOps Engineer", "engineering"), ("Head of Engineering", "engineering"), ("Co-founder and CEO", "leadership"),
                  ("Technical Research Analyst (AI/ML)", "content"), ("Associate HR Manager", "hr"),
                  ("Talent Acquisition Lead", "hr"), ("Group CEO", "leadership"), ("Founding AI Engineer", "ai_data"),
                  ("Founding Engineer", "engineering"), ("Lead AI Engineer (GenAI & ML)", "ai_data"),
                  ("Manager (data science)", "ai_data"), ("Account Executive", "sales_gtm"), ("Product Manager", "product"),
                  ("Dashboard Wizard", "unknown")]:
    eq(fit.classify(title), fn, title)

# Cognition
J = "Partner Deployed Engineer - APAC"
ok(J, 400, "peer", "Partner Director (GSI partnerships)", want=False)
ok(J, 400, "peer", "Partner Director (GSI partnerships)", fallback=True, want=False)
ok(J, 400, "peer", "Deployed Engineer")
# Intellipaat
J = "AI Engineer - Generative AI, LLM and RAG"
ok(J, 500, "peer", "Technical Research Analyst (AI/ML)", want=False)
ok(J, 500, "peer", "Lead AI Engineer (GenAI & ML)")
ok(J, 500, "peer", "Manager (data science)")
# Leucine
J = "Forward Deployed Engineer"
ok(J, 500, "peer", "Solutions Architect")
ok(J, 500, "peer", "DevOps Engineer")
ok(J, 500, "peer", "Founder's Office - Generalist", want=False)
# tiny startup
J = "Backend Engineer"
ok(J, 12, "peer", "Founder's Office - Generalist", fallback=True)
ok(J, 12, "peer", "Founder's Office - Generalist", want=False)
ok(J, 12, "peer", "Talent Acquisition", fallback=True, want=False)
ok(J, 12, "peer", "Co-founder and CEO")
ok(J, 400, "peer", "Co-founder and CEO", want=False)
ok(J, "201-500", "peer", "Marketing Manager", fallback=True, want=False)
ok(J, "unknown", "peer", "Marketing Manager", fallback=True, want=False)
# MNC
ok(J, "mnc", "referrer", "Account Executive", fallback=True, want=False)
ok(J, "mnc", "referrer", "Software Engineer II")
ok(J, "mnc", "referrer", "Recruiter", want=False)
# pitch
ok(J, 400, "pitch", "Associate HR Manager", posted=True, want=False)
ok(J, 600, "pitch", "Group CEO", want=False)
ok(J, 600, "pitch", "Group CEO", posted=True)
ok(J, 30, "pitch", "Group CEO", want=False)
ok(J, 30, "pitch", "Co-founder and CEO")
ok(J, 400, "pitch", "Co-founder and CEO", want=False)
ok(J, 400, "pitch", "Co-founder and CEO", posted=True)
ok("Software Engineer", 400, "pitch", "Head of Engineering")
ok("Software Engineer", 400, "pitch", "Software Engineer", want=False)
ok("Software Engineer", "mnc", "pitch", "VP Sales", want=False)
ok("Software Engineer", 400, "pitch", "Founder's Office - GTM", posted=True)
ok("Software Engineer", 400, "pitch", "Founder's Office - GTM", want=False)

# fallback order
o = fit.fallback_order("engineering")
eq(o[:2], ["ai_data", "solutions"], o)
eq("hr" in o or "engineering" in o, False)
eq(o[-1], "marketing", o)
eq(len(o), len(set(o)))

# CLI
def run(args):
    r = subprocess.run([sys.executable, "-I", SCRIPT] + args, capture_output=True, text=True)
    return r.returncode, json.loads(r.stdout) if r.stdout.strip() else {}


c, d = run(["--job", "AI Engineer", "--size", "500", "--contact", "peer", "--person", "ML Engineer", "--person", "Recruiter"])
eq(c, 3)
eq([p["ok"] for p in d["people"]], [True, False])
eq(d["job_function"], "ai_data")
c, d = run(["--job", "AI Engineer", "--size", "mnc", "--contact", "peer", "--person", "ML Engineer"])
eq(c, 0)
c, d = run(["--job", "AI Engineer", "--size", "20", "--contact", "pitch", "--person", "Recruiter", "--person", "Founder",
            "--posted-job", "1"])
eq((c, [p["ok"] for p in d["people"]]), (3, [False, True]))
c, d = run(["--job", "AI Engineer", "--size", "big", "--contact", "peer", "--person", "ML Engineer"])
eq(c, 2)
c, d = run(["--job", "AI Engineer", "--size", "20", "--contact", "peer", "--person", "ML Engineer", "--posted-job", "4"])
eq(c, 2)
c, d = run(["--job", "AI Engineer", "--size", "20", "--contact", "boss", "--person", "ML Engineer"])
eq(c, 2)

# ---- confidence (0.2.61) ----
TODAY = fit.parse_date("2026-12-09")


def conf(job, size, contact, person, proof, **kw):
    kw.setdefault("today", TODAY)
    return fit.confidence(job, size, contact, person, proof, **kw)


# the poster: 35 + 35 + 15 + 10 = 95
r = conf("Software Engineer", 400, "pitch", "Engineering Manager", "posted", posted_job=True, india=True, senior="head")
eq((r["eligible"], r["score"], r["linkedin"]), (True, 95, True))
eq(r["label"], "95: same function, posted this job, India")
# a same-function engineer whose profile shows the company, in India: 35 + 25 + 15 + 10 = 85
r = conf("Software Engineer", 400, "peer", "Backend Engineer", "profile", proof_date="2026-10-01", india=True, senior="ic")
eq((r["score"], r["linkedin"]), (85, True))
eq(r["label"], "85: same function, profile shows company, India")
eq(r["parts"], {"function": 35, "proof": 25, "person": 15, "place": 10, "shared": 0})
# a neighbouring function: usually 70 (Gmail), at most 80 with the strongest proof
r = conf("Software Engineer", 400, "peer", "Data Scientist", "profile", proof_date="2026-11-01", india=True, senior="ic")
eq((r["score"], r["linkedin"]), (70, False))
r = conf("Software Engineer", 400, "peer", "Data Scientist", "hiring-team", india=True, senior="ic", shared=True)
eq((r["score"], r["linkedin"]), (80, True))
r = conf("Software Engineer", 400, "peer", "Data Scientist", "named", india=True, senior="ic")
eq(r["score"], 75)
# a person who fails the function check gets no score
for person in ("Talent Acquisition Lead", "Account Executive"):
    r = conf("Software Engineer", 400, "peer", person, "posted", india=True, senior="ic", shared=True)
    eq((r["eligible"], r["score"], r["linkedin"]), (False, None, False), person)
r = conf("Software Engineer", 400, "pitch", "Software Engineer", "posted", india=True, senior="ic")
eq((r["eligible"], r["score"]), (False, None))
r = conf("Software Engineer", 600, "pitch", "Group CEO", "named")
eq((r["eligible"], r["score"]), (False, None))
# proof points, and a profile title older than 6 months (or with no date) is worth 10
for proof, pts in (("posted", 35), ("hiring-team", 30), ("named", 30), ("team-page", 20), ("search", 10)):
    eq(conf("Software Engineer", 400, "peer", "Backend Engineer", proof, senior="ic")["parts"]["proof"], pts, proof)
eq(conf("Software Engineer", 400, "peer", "Backend Engineer", "profile", proof_date="2026-06-09", senior="ic")["parts"]["proof"], 25)
eq(conf("Software Engineer", 400, "peer", "Backend Engineer", "profile", proof_date="2026-06-01", senior="ic")["parts"]["proof"], 10)
eq(conf("Software Engineer", 400, "peer", "Backend Engineer", "profile", senior="ic")["parts"]["proof"], 10)
# other team counts only at 50 people or fewer (or for the poster)
r = conf("Backend Engineer", 12, "peer", "Marketing Manager", "named", fallback=True, senior="manager")
eq((r["eligible"], r["parts"]["function"], r["parts"]["person"]), (True, 5, 10))
r = conf("Software Engineer", 400, "pitch", "Founder's Office - GTM", "posted", posted_job=True, india=True)
eq((r["eligible"], r["parts"]["function"], r["parts"]["person"], r["score"]), (True, 5, 15, 65))
# the right person: pitch and peer
eq(conf("Software Engineer", 400, "pitch", "Head of Engineering", "named", senior="head")["parts"]["person"], 15)
eq(conf("Software Engineer", 400, "pitch", "Head of Engineering", "named", senior="senior")["parts"]["person"], 10)
eq(conf("Software Engineer", 400, "peer", "Backend Engineer", "named", senior="manager")["parts"]["person"], 10)
eq(conf("Software Engineer", 400, "peer", "Backend Engineer", "named", senior="other")["parts"]["person"], 5)
# the ceiling
r = conf("Software Engineer", 400, "peer", "Backend Engineer", "posted", india=True, shared=True, senior="ic")
eq(r["score"], 100)
fit.PROOF_POINTS["posted"] = 80
r = conf("Software Engineer", 400, "peer", "Backend Engineer", "posted", india=True, shared=True, senior="ic")
eq(r["score"], 100)
fit.PROOF_POINTS["posted"] = 35

def runc(args):
    r = subprocess.run([sys.executable, "-I", SCRIPT, "confidence"] + args, capture_output=True, text=True)
    return r.returncode, json.loads(r.stdout) if r.stdout.strip() else {}


BASE = ["--job", "Software Engineer", "--size", "400", "--contact", "peer", "--person", "Backend Engineer"]
c, d = runc(BASE + ["--proof", "profile", "--proof-date", "2026-11-20", "--india", "yes", "--senior", "ic", "--today", "2026-12-09"])
eq((c, d["score"], d["linkedin"]), (0, 85, True))
c, d = runc(BASE + ["--proof", "team-page", "--india", "no", "--senior", "ic"])
eq((c, d["score"], d["linkedin"]), (3, 70, False))
c, d = runc(["--job", "Software Engineer", "--size", "400", "--contact", "peer", "--person", "Recruiter", "--proof", "posted"])
eq((c, d["eligible"], d["score"]), (3, False, None))
c, d = runc(BASE + ["--proof", "guess"])
eq(c, 2)
c, d = runc(BASE + ["--proof", "profile", "--proof-date", "last week"])
eq(c, 2)
c, d = runc(["--job", "Software Engineer", "--size", "big", "--contact", "peer", "--person", "X", "--proof", "named"])
eq(c, 2)
c, d = runc(["--job", "Software Engineer", "--contact", "referrer", "--person", "X", "--proof", "named"])
eq(c, 2)
print(f"ok {N} tests")
