#!/usr/bin/env python3
"""Tests for resume_pdf.py. Run: python3 -I test_resume_pdf.py"""
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "resume_pdf.py")
sys.path.insert(0, HERE)
import resume_pdf as rp  # noqa: E402

TMP = tempfile.mkdtemp()
N = 0

SOURCE = """### Summary
- Product person who likes onboarding: found why users drop off and fixed it.
### Education
- B.Tech, Computer Science | NIT Trichy, Tiruchirappalli | 2021 - 2025 | 8.4 CGPA
### Experience
- Product Intern | Acme, Bengaluru | Jan 2026 - Jun 2026
  - Built the onboarding checklist; activation went from 31% to 44%
  - Interviewed 12 users who had dropped off and wrote up what stopped
    them at the address step
  - Cut report time from 14 hours to 3 hours - saved ₹5 lakh
  - Wrote the "first week" playbook used by the support team
### Projects
- Fit Tracker | Demo: https://fit.example/demo | 2025
  - A habit app with streaks, used by 200 students
### Skills
- Languages: Python, SQL, C++
- Tools: Figma, Mixpanel
"""
PROFILE = """- Name: Asha Rao
- Email used to send: asha@x.com
- Phone: +91 98765 43210
## Links
- GitHub: https://github.com/asha
"""
BULLET = "Built the onboarding checklist; activation went from **31% to 44%**"


def resume(**entry):
    e = dict({"title": "Product Intern", "right": "Jan 2026 - Jun 2026", "sub": "Acme", "sub_right": "Bengaluru", "bullets": [BULLET]}, **entry)
    return {"source": SOURCE, "profile": PROFILE, "name": "Asha Rao",
            "contact": [{"text": "+91 98765 43210"}, {"text": "asha@x.com", "url": "mailto:asha@x.com"},
                        {"text": "GitHub", "url": "https://github.com/asha"}],
            "sections": [{"heading": "Experience", "entries": [e]}]}


def run(data):
    d = tempfile.mkdtemp(dir=TMP)
    with open(d + "/r.json", "w") as f:
        json.dump(data, f)
    r = subprocess.run([sys.executable, "-I", SCRIPT, d + "/r.json", d + "/o.pdf"], capture_output=True, text=True)
    pdf = open(d + "/o.pdf", "rb").read().decode("latin-1") if os.path.exists(d + "/o.pdf") else ""
    assert "Traceback" not in r.stderr, r.stderr
    return r.returncode, r.stdout, pdf


def check(data, code, needle=""):
    global N
    c, out, pdf = run(data)
    assert c == code and needle in out and bool(pdf) == (code == 0), (c, out, data)
    N += 1
    return pdf


def on_page(pdf):
    for f, size, x, y, s in re.findall(r"BT /F(\w) ([\d.]+) Tf (-?[\d.]+) (-?[\d.]+) Td \((.*?)(?<!\\)\) Tj", pdf):
        s = re.sub(r"\\(.)", r"\1", s).encode("latin-1").decode("cp1252")
        assert float(x) >= rp.MARGIN_X - 0.5 and float(x) + rp.width(s, f, float(size)) <= rp.PAGE_W - rp.MARGIN_X + 0.5, (x, s)
        assert float(y) >= rp.MARGIN_BOTTOM - 0.5, (y, s)


check(resume(), 0)
# the user's own lines, however they are marked, wrapped or ordered
for b in (BULLET, "- " + BULLET, "• Built the onboarding checklist; activation went from 31% to 44%",
          "Interviewed 12 users who had dropped off and wrote up what stopped them at the address step",
          "Cut report time from 14 hours to 3 hours – saved Rs. 5 lakh", "Wrote the “first week” playbook used by the support team",
          "Built   the onboarding checklist; activation went from 31% to 44%"):
    check(resume(bullets=[b]), 0)
check(resume(title="Fit Tracker", right="2025", sub=None, sub_right=None, link={"text": "Demo", "url": "https://fit.example/demo"},
             bullets=["A habit app with streaks, used by 200 students"]), 0)
check(resume(text="Product person who likes onboarding: found why users drop off and fixed it.", bullets=[]), 0)
check(resume(title="B.Tech, Computer Science", sub="NIT Trichy", sub_right="Tiruchirappalli", right="2021 - 2025", bullets=[]), 0)
for skills in (["Python, SQL, C++"], ["SQL, Figma, Python"], ["Languages: SQL, Python", "Tools: Mixpanel, Figma"]):
    d = resume()
    d["sections"].append({"heading": "Skills", "entries": [{"bullets": skills}]})
    check(d, 0)
for h in ("Summary", "Education", "Projects", "Achievements", "Other", "Certifications", "PROJECTS"):
    d = resume()
    d["sections"][0]["heading"] = h
    check(d, 0)
d = resume()
d["name"] = "ASHA RAO"
check(d, 0)
for c in ("github.com/asha", "https://github.com/asha"):
    check(dict(resume(), contact=[{"text": c}]), 0)
# anything added or reworded
for b in ("Led a team of 40 and grew revenue 300% at Google", "Built the onboarding checklist; activation went from 31% to 54%",
          "Built the onboarding checklist", "activation went from 31% to 44%", "Designed the onboarding checklist; activation went from 31% to 44%",
          "Built the onboarding checklist; activation went from 31% to 44% and retention too"):
    check(resume(bullets=[b]), 4, b)
for key, v in (("title", "Product Manager"), ("title", "Senior Product Intern"), ("sub", "Google"), ("right", "Jan 2024 - Jun 2026"),
               ("sub_right", "Mumbai"), ("title", "Product Int"), ("title", "Intern"), ("title", "Product"), ("sub", "Acm"),
               ("text", "Acme"), ("link", {"text": "Winner of XPrize", "url": "https://x"})):
    check(resume(**{key: v}), 4)
for d in (dict(resume(), name="Rahul Shah"), dict(resume(), contact=[{"text": "+91 90000 00000"}]),
          dict(resume(), contact=[{"text": "IIT Bombay alumna", "url": "https://x"}])):
    check(d, 4)
for skills in (["Python, SQL, Kubernetes"], ["Python, Activation"]):
    d = resume()
    d["sections"].append({"heading": "Skills", "entries": [{"bullets": skills}]})
    check(d, 4, skills[0])
d = resume()
d["sections"][0]["heading"] = "Awards from NASA"
check(d, 4, "Awards from NASA")
d = resume()
del d["profile"]
check(d, 4, "asha@x.com")
# source is required
for src in (None, "", "   "):
    check(dict(resume(), source=src), 2, "source")
# null prints nothing
for d in (resume(right=None, sub=None, sub_right="Bengaluru", text=None, bullets=None, link=None),
          {"source": SOURCE, "name": None, "contact": None, "sections": [{"heading": None, "entries": [{"title": None}]}]},
          {"source": SOURCE, "sections": None}):
    assert "(None)" not in check(d, 0)
# bad shapes
for d in ([1], "x", 5, None, dict(resume(), contact=["a@x.example"]), dict(resume(), contact="x"), dict(resume(), sections={}),
          dict(resume(), sections=[1]), dict(resume(), sections=[{"heading": "Skills", "entries": "x"}]), resume(bullets="x"),
          resume(bullets=[1]), resume(title=5), resume(link="x"), dict(resume(), name=["a"]), dict(resume(), source=["a"])):
    check(d, 2)
# characters the font cannot print
for d in (dict(resume(), name="आशा राव", profile=PROFILE + "- Name: आशा राव"), ):
    check(d, 2, "cannot print")
check(dict(resume(bullets=["Shipped it 🚀"]), source=SOURCE + "  - Shipped it 🚀\n"), 0)  # emoji are left out
check(dict(resume(bullets=["Shipped it ✅ for ❤️ users"]), source=SOURCE + "  - Shipped it for users\n"), 0)
check(dict(resume(bullets=["Shipped 🚀 a new thing"]), source=SOURCE + "  - Shipped it 🚀\n"), 4)
check(dict(resume(bullets=["Line one\x00 two"]), source=SOURCE + "  - Line one two\n"), 0)
# nothing runs off the page
LONG = ["https://x.example/" + "a" * 400, "Senior " * 22 + "Engineer", "University of " * 12 + "Pune", "M" * 150]
for long in LONG:
    src = SOURCE + "- %s\n" % long
    for data in (resume(bullets=[long]), resume(title=long), resume(sub=long), resume(right=long), resume(sub_right=long),
                 dict(resume(), name=long), resume(link={"text": long, "url": "https://x.example/é"})):
        on_page(check(dict(data, source=src), 0))
    on_page(check(dict(resume(), source=src, contact=[{"text": long}] * 3), 0))
# too long
many = ["Line %d of work" % i for i in range(200)]
check(dict(resume(bullets=many), source=SOURCE + "".join("  - %s\n" % x for x in many)), 3, "too long by")
for n in (30, 50, 60):
    c, out, pdf = run(dict(resume(bullets=many[:n]), source=SOURCE + "".join("  - %s\n" % x for x in many)))
    assert c in (0, 3), out
    if c == 0:
        on_page(pdf)
    N += 1
print(f"ok {N} tests")
