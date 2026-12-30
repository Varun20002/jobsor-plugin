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

# ---- product, business analysis and unknown functions (0.2.62) ----
for title, fn in [("Product Analyst", "product"), ("Product Management", "product"), ("Director of Product", "product"),
                  ("Associate Director, Product", "product"), ("Chief Product Officer", "product"),
                  ("Product Manager, Growth", "product"), ("Business Analyst", "business_analysis"),
                  ("Product Marketing Manager", "marketing"), ("Product Designer", "design"), ("Product Engineer", "engineering"),
                  ("Co-founder and CPO", "leadership"), ("Vice President of Engineering", "engineering"),
                  ("Vice-President, Engineering", "engineering")]:
    eq(fit.classify(title), fn, title)
eq("business_analysis" in fit.neighbours_of("product") and "business_analysis" in fit.neighbours_of("ai_data"), True)
for title, lv in [("Intern", 0), ("Management Trainee", 0), ("Associate Product Manager", 1), ("Junior Engineer", 1),
                  ("Product Manager", 2), ("Backend Engineer", 2), ("Senior Product Manager", 3), ("Staff Engineer", 3),
                  ("Principal Engineer", 3), ("Solutions Architect", 3), ("Lead Product Manager", 4),
                  ("Principal Product Manager", 4), ("Engineering Manager", 4), ("Associate Engineering Manager", 4),
                  ("Lead Generation Executive", 2), ("Group Product Manager", 5), ("Principal Group Product Manager", 5),
                  ("Senior Manager", 5), ("Associate Vice President", 5), ("AVP, Product", 5), ("Head of Engineering", 6),
                  ("Associate Director, Product", 6), ("VP Engineering", 7), ("Chief Product Officer", 7), ("CTO", 7)]:
    eq(fit.level(title), lv, title)

for person in ("Product Analyst", "Senior Product Manager"):
    ok("Product Analyst", "mnc", "referrer", person)
for person in ("Business Analyst", "Senior Business Analyst"):
    ok("Business Analyst", 5000, "referrer", person)
ok("Supply Chain Planner", "mnc", "referrer", "Senior Supply Chain Planner")
ok("Supply Chain Planner", "mnc", "referrer", "Financial Planner", want=False)
ok("Supply Chain Planner", "mnc", "referrer", "Recruiter", want=False)
ok("Risk Analyst", "mnc", "referrer", "Tax Analyst", want=False)
ok("Software Engineer", 400, "pitch", "Vice President of Engineering")
# the pitch head test for job names with "manager" in them
ok("Associate Product Manager", 400, "pitch", "Product Manager")
ok("Product Analyst", 400, "pitch", "Product Manager")
ok("Product Manager", 400, "pitch", "Product Manager", want=False)
ok("Associate Product Manager", 400, "pitch", "Associate Product Manager", want=False)
eq(fit.check("Associate Product Manager", 400, "pitch", "Associate Product Manager")[2],
   "a colleague at the same level, not a head of the function")

# likely managers
for person in ("Principal Group Product Manager",):
    ok("Product Management", "mnc", "likely", person)
for person in ("Director of Product", "Product Manager"):
    ok("Product Management", "mnc", "likely", person, want=False)
for person in ("Senior Product Manager", "Associate Director, Product"):
    ok("Product Analyst", 1000, "likely", person)
ok("Product Analyst", 1000, "likely", "Chief Product Officer", want=False)
ok("Backend Engineer", "mnc", "likely", "Engineering Manager")
for person in ("Senior Backend Engineer", "Staff Engineer", "Director of Engineering", "Talent Acquisition Lead"):
    ok("Backend Engineer", "mnc", "likely", person, want=False)
for person in ("Head of Engineering", "VP Engineering"):
    ok("Backend Engineer", 30, "likely", person)
ok("Backend Engineer", 30, "likely", "Co-founder and CEO", want=False)
ok("Backend Engineer", 30, "likely", "Data Science Manager", want=False)  # a neighbouring function is not enough
ok("Backend Engineer", 400, "likely", "Director of Engineering")
ok("Backend Engineer", 400, "likely", "VP Engineering", want=False)
ok("Lead Backend Engineer", 400, "likely", "VP Engineering")
ok("Senior Backend Engineer", "unknown", "likely", "Head of Engineering")
for person, why in [("Engineering Manager", "works above this job in the same function"),
                    ("Senior Backend Engineer", "same level as the job: a colleague, not the manager"),
                    ("Director of Engineering", "too senior for this job at a company this size"),
                    ("Founder", "a founder or CEO is never a likely manager: the founder rule applies")]:
    eq(fit.check("Backend Engineer", "mnc", "likely", person)[2], why, person)
eq(fit.check("Backend Engineer", "mnc", "likely", "Engineering Manager", posted_job=True)[::2],
   (False, "posted the job: confirmed, use pitch"))
c, d = run(["--job", "Backend Engineer", "--size", "mnc", "--contact", "likely", "--person", "Engineering Manager"])
eq((c, d["people"][0]["ok"], d["people"][0]["level"]), (0, True, 4))
c, d = runc(["--job", "Software Engineer", "--contact", "likely", "--person", "X", "--proof", "named"])
eq(c, 2)
# more titles that were unknown, so the right people were refused
for title, fn in [("Head of Data", "ai_data"), ("Data Entry Operator", "operations"), ("Accountant", "operations"),
                  ("Financial Analyst", "operations"), ("Head of Data Product", "product"), ("Key Account Manager", "sales_gtm")]:
    eq(fit.classify(title), fn, title)
ok("Associate Product Manager", 400, "pitch", "CPO")
ok("Data Analyst", 400, "likely", "Head of Data")
ok("Financial Analyst", 800, "likely", "Finance Manager")
ok("Accountant", 300, "likely", "Finance Manager")
# every spelling of HR is HR, for peers too at a tiny company
for person in ("HR-Manager", "HR-Business Partner", "H.R. Manager", "Head of People", "Chief People Officer", "People & Culture Lead",
               "People Ops", "People Partner", "TA Specialist", "Talent Lead", "Talent Partner", "Talent Acquisition-Specialist",
               "Technical Sourcer", "Campus Hiring Lead", "Human Capital Manager", "Staffing Specialist", "Hiring Specialist"):
    eq(fit.classify(person), "hr", person)
    ok("Backend Engineer", 12, "peer", person, fallback=True, want=False)
# not HR: real roles, "hiring manager" is a relation, "Talent" in a company's name
for person, fn in [("Head of Product", "product"), ("People Analytics Engineer", "ai_data"), ("Engineering Hiring Manager", "engineering"),
                   ("Software Engineer, Talent500", "engineering"), ("Backend Engineer at Talent Labs", "engineering"),
                   ("SDE-2", "engineering"), ("SDE-II", "engineering"), ("SWE-1", "engineering"), ("ML-Engineer", "ai_data"),
                   ("QA-Lead", "engineering"), ("Co-Founder", "leadership"), ("Forward-Deployed Engineer", "solutions"),
                   ("Full-Stack Developer", "engineering"), ("Front-End Engineer", "engineering"), ("Back-end Developer", "engineering")]:
    eq(fit.classify(person), fn, person)
ok("SDE-2", 400, "peer", "Software Engineer")
eq(fit.level("QA-Lead"), 4)
for size in ("40", "11-50", "11 - 50", "1,000", "10,001+", "mnc", "unknown", ""):
    eq(fit.valid_size(size), True, size)
for size, n in (("5k", 5000), ("10K+", 10000), ("1.5k", 1500), ("1k-5k", 5000), ("1-10 employees", 10), ("2,000 people", 2000)):
    eq((fit.valid_size(size), fit.parse_size(size)), (True, n), size)
for size in ("1.2 lakh", "about 40", "-5", "k", "5km", "1.55k", "employees"):
    eq((fit.valid_size(size), fit.parse_size(size)), (False, None), size)
    eq(run(["--job", "Backend Engineer", "--size", size, "--contact", "peer", "--person", "Engineer"])[0], 2, size)
eq(fit.confidence("Data Analyst", 40, "peer", "Data Analyst", "profile", "2030-01-01", today=fit.parse_date("2026-12-30"))["parts"]["proof"], 10)
print(f"ok {N} tests")
