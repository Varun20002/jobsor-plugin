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
print(f"ok {N} tests")
