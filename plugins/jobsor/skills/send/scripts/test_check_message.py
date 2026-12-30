#!/usr/bin/env python3
"""Tests for check_message.py. Run: python3 -I test_check_message.py"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "check_message.py")
FACTS = "Built a billing dashboard at Lumo Labs that cut report time from 14 hours to 3 hours. Handled 200-300 tickets a week."
JOB = "Associate Product Manager at Zesty. Owns the onboarding funnel. 1 to 2 years."
SIG = "\nRegards,\nAsha Rao\nlinkedin.com/in/asharao"
JL = "https://zesty.example/jobs/123"
GOOD = ("Hi Ravi,\nI am writing about the Associate Product Manager role at Zesty: " + JL + "\n"
        "At Lumo Labs I built a billing dashboard that cut report time from 14 hours to 3 hours.\n"
        "Could we grab 15 minutes to discuss the role?" + SIG)
ASK = "Could we grab 15 minutes to discuss the role?"


def msg(body, typ="pitch", subject="Associate Product Manager at Zesty", linkedin="https://www.linkedin.com/in/asharao",
        job_link=JL, phone=None):
    d = {"type": typ, "subject": subject, "body": body, "facts": FACTS, "job_text": JOB,
         "name": "Asha Rao", "linkedin": linkedin, "first_name": "Ravi", "job_link": job_link,
         "job_title": "Associate Product Manager", "person_title": "Head of Product", "company_size": 40, "posted_job": False,
         "fallback": False}
    if phone:
        d["phone"] = phone
    return d


def with_(m, **kw):
    m = dict(m)
    m.update(kw)
    return m


def run(args, stdin=None):
    r = subprocess.run([sys.executable, "-I", SCRIPT] + args, input=stdin, capture_output=True, text=True)
    return r.returncode, json.loads(r.stdout) if r.stdout.strip() else {}


def check(m):
    path = os.path.join(os.environ.get("TMPDIR", "/tmp"), "jobsor_check_test_%d.json" % os.getpid())
    with open(path, "w") as f:
        json.dump(m, f)
    try:
        return run([path])
    finally:
        os.remove(path)


n = 0


def ok(m, expect_pass, needle=None):
    global n
    code, out = check(m)
    assert out["pass"] == expect_pass, (out, m["body"])
    assert code == (0 if expect_pass else 3), code
    if needle:
        assert any(needle in p for p in out["problems"]), out
    n += 1


ok(msg(GOOD), True)
ok(msg(GOOD.replace("Hi Ravi,", "Hi Ravi,\nRe J003.")), False, "J003")
ok(msg(GOOD.replace("Zesty: " + JL + "\n", "Zesty: " + JL + "\nYour post on 12 Nov caught my eye.\n", 1)), False, "12 Nov")
ok(msg(GOOD.replace("Could we", "I cut costs by 45%. Could we")), False, "number 45")
ok(msg(GOOD.replace("I am writing", "Congrats on the launch. I am writing")), False, "congrats")
ok(msg(GOOD.replace("I am writing", 'Your post said "this is amazing work". I am writing')), True)
FU = "Hi Ravi,\nFollowing up on my previous message. Please let me know if this aligns with you." + SIG
ok(msg(FU, "followup"), True)
ok(msg(FU.replace("aligns with you.", "aligns with you. I also attached more."), "followup"), False, "fixed text")
TY1 = "Hi Ravi,\nThank you, Ravi. I'll write to Meera." + SIG
TY2 = "Hi Ravi,\nThank you, Ravi. Could you share Meera Shah's email address so I can write to them?" + SIG
ok(msg(TY1, "thankyou", subject="Re: Associate Product Manager at Zesty", job_link=None), True)
ok(msg(TY2, "thankyou", subject="Re: Associate Product Manager at Zesty", job_link=None), True)
ok(msg(FU + "\n\nOn Mon, 3 Nov 2025 at 10:00, Ravi <r@zesty.com> wrote:\n> Hello Asha\n> Thanks", "followup"), True)
ok(msg("Hi Ravi,\n" + " ".join(["word"] * 120) + SIG, "peer"), False, "too long")
ok(msg(GOOD.replace("linkedin.com/in/asharao", "")), False, "LinkedIn")
ok(msg(GOOD.replace(ASK, "- a\n- b\n- c\n- d\n- e\n" + ASK)), False, "5 bullets")
ok(msg(GOOD.replace(ASK, ASK + " Or a call?")), False, "question")
ok(msg(GOOD, job_link=""), False, "no job link")
ok(msg(GOOD.replace(JL, "https://other.example/x")), False, "job link missing")
REC = GOOD.replace(ASK, "Can we have a quick chat?")  # the recruiter note keeps its own ask
ok(msg(REC, "recruiter"), True)
ok(msg(FU, "followup", job_link=""), True)
ok(msg(GOOD.replace(JL, "https://www.google.com/url?q=" + JL)), False, "redirect link")
ok(msg(GOOD, linkedin="https://www.google.com/url?q=http://linkedin.com/in/asharao&source=gmail"), False, "not a linkedin.com/in/")
SHARE = "https://www.linkedin.com/in/asharao?utm_source=share_via&utm_medium=member_ios"
ok(msg(GOOD.replace("linkedin.com/in/asharao", SHARE), linkedin=SHARE), True)
PH = "+91 98765 43210"
ok(msg(GOOD.replace("Asha Rao\n", "Asha Rao\n" + PH + "\n"), phone=PH), True)
ok(msg(GOOD.replace("Asha Rao\nlinkedin.com/in/asharao", "Asha Rao\nlinkedin.com/in/asharao\n" + PH), phone=PH), False, "right after the phone")
# the right person (fit.py)
ME = "I'm a product intern at Lumo Labs, where I cut report time from 14 hours to 3 hours."
PEER_Q = ("Could you please point me to the right person to contact for this role, or the HR handling it? "
          "Their name and email would really help.")
PEER = ("Hi Ravi,\nI saw Zesty is hiring for an Associate Product Manager: " + JL + "\n" + ME + "\n"
        + PEER_Q + " My resume is attached in case it helps." + SIG)
_msg = msg


def msg(body, typ="pitch", **kw):
    return with_(_msg(body, typ, **kw), company="Zesty")


ok(msg(PEER, "peer"), True)
ok(with_(msg(PEER, "peer"), person_title="Senior Product Manager"), True)
ok(with_(msg(PEER, "peer"), person_title="Account Executive", company_size=400), False, "wrong person for a peer")
ok(with_(msg(PEER, "peer"), person_title="Account Executive", company_size=400, fallback=True), False, "wrong person for a peer")
ok(with_(msg(PEER, "peer"), person_title="Marketing Manager", company_size=12, fallback=True), True)
ok(with_(msg(PEER, "referral"), person_title="Recruiter"), False, "HR gets the recruiter note")
ok(with_(msg(GOOD, "pitch"), person_title="Associate HR Manager", posted_job=True), False, "wrong person for a pitch")
ok(with_(msg(GOOD, "pitch"), person_title="Group CEO", company_size=600), False, "wrong person for a pitch")
ok(with_(msg(GOOD, "pitch"), person_title="Co-founder and CEO", company_size=30), True)
ok(with_(msg(GOOD, "pitch"), person_title="Co-founder and CEO", company_size="mnc"), False, "wrong person for a pitch")
bad_m = msg(PEER, "peer")
del bad_m["person_title"]
ok(bad_m, False, "person_title and job_title are required")
bad_m = msg(GOOD, "pitch")
bad_m["job_title"] = ""
ok(bad_m, False, "person_title and job_title are required")
ok(with_(msg(REC, "recruiter"), person_title="Talent Acquisition Lead"), True)
ok(with_(msg(FU, "followup"), person_title="", job_title=""), True)
# likely manager (0.2.62)
LIKELY = GOOD.replace(ASK, "Could we grab 15 minutes to discuss the role, or could you point me to the right person?")
ok(with_(msg(LIKELY), likely=True), True)
ok(with_(msg(GOOD), likely=True), False, "likely manager's message must ask exactly")
ok(with_(msg(LIKELY.replace("I am writing", "I hear you are the hiring manager. I am writing")), likely=True), False,
   "never call a likely manager the hiring manager")
ok(with_(msg(LIKELY.replace("I am writing", "I saw that you’re hiring. I am writing")), likely=True), False,
   "never call a likely manager the hiring manager")
ok(with_(msg(LIKELY), likely=True, person_title="Product Manager", company_size=400), False, "wrong person for a pitch")
ok(with_(msg(LIKELY), likely=True, person_title="Co-founder and CEO", company_size=30), False, "the founder rule applies")
ok(with_(msg(LIKELY), likely=True, posted_job=True), False, "posted the job")
ok(with_(msg(LIKELY), likely=True, channel="linkedin"), False, "likely managers go by email only")
ok(with_(msg(FU, "followup"), likely=True), True)
code, out = run(["--hook"], json.dumps({"tool_name": "mcp__Gmail__send_message", "tool_input": {"to": "r@zesty.com", "subject": "Role at Zesty", "body": "Hi Ravi,\nMy resume is attached. https://www.linkedin.com/in/asharao"}}))
assert code == 3 and "no job link" in out["problems"][0], out
n += 1
code, out = run(["--hook"], json.dumps({"tool_name": "mcp__Gmail__send_message", "tool_input": {"to": "r@zesty.com", "subject": "Role at Zesty", "attachments": [{"filename": "r.pdf", "content": "JVBERi0="}], "body": "Hi Ravi,\nMy resume is attached. " + JL}}))
assert code == 0, out
n += 1
code, out = run(["--hook"], json.dumps({"tool_name": "mcp__Gmail__send_message", "tool_input": {"to": "r@zesty.com", "subject": "Re: Role at Zesty", "attachments": [{"content": "JVBERi0="}], "body": "Hi Ravi,\nMy resume is attached."}}))
assert code == 0, out
n += 1
code, out = run(["--hook"], json.dumps({"tool_name": "mcp__Gmail__send_message", "tool_input": {"to": "r@zesty.com", "subject": "Thank you", "body": "Hi Ravi,\nThank you for the pointer."}}))
assert code == 0, out
n += 1
code, out = run(["--hook"], json.dumps({"tool_name": "mcp__Gmail__send_message", "tool_input": {"to": "r@zesty.com", "subject": "Role", "body": "Hi Ravi,\nSee https://www.google.com/url?q=http://x.example&source=gmail"}}))
assert code == 3 and "redirect" in out["problems"][0], out
n += 1
code, out = run(["--hook"], json.dumps({"tool_input": {"to": "r@zesty.com", "subject": "JOBSOR-HOOK-TEST", "body": "Hi Ravi,\nHello."}}))
assert code == 3 and not out["pass"] and "hook test" in out["problems"][0], out
n += 1
code, out = run(["--hook"], json.dumps({"tool_input": {"to": "r@zesty.com", "subject": "Product role", "body": "Hi Ravi,\nA short note."}}))
assert code == 0 and out["pass"], out
n += 1


# 0.2.65: a LinkedIn job or post link is a job link; "attached" needs a file
def mail(text, files=None, subject="Role at Zesty", tool="mcp__x__send_message", key="body", **kw):
    ti = dict({"to": ["r@zesty.com"], "subject": subject, key: text}, **kw)
    if files is not None:
        ti["attachments"] = files
    code, out = run(["--hook"], json.dumps({"tool_name": tool, "tool_input": ti}))
    return code, " ".join(out["problems"])


PDF = [{"filename": "Asha.pdf", "mimeType": "application/pdf", "content": "sha256:ab:/tmp/Asha.pdf"}]
TEXT = "Hi Ravi,\nI'd like to apply for the role: %s\nMy resume is attached.\nRegards,\nAsha\nhttps://www.linkedin.com/in/asharao"
for link in ("https://www.linkedin.com/jobs/view/4012345678", "https://in.linkedin.com/jobs/view/pm-at-zesty-4012345678/",
             "https://www.linkedin.com/comm/jobs/view/4012345678", "https://www.linkedin.com/posts/ravi_hiring-activity-7212-abcd",
             "https://www.linkedin.com/feed/update/urn:li:activity:7212", "https://zesty.example/jobs/1"):
    assert mail(TEXT % link, PDF)[0] == 0, link
    n += 1
for link in ("", "https://www.linkedin.com/in/ravi", "https://www.linkedin.com/company/zesty", "https://www.linkedin.com/jobs/search?keywords=pm"):
    code, p = mail(TEXT % link, PDF)
    assert code == 3 and "no job link" in p, (link, p)
    n += 1
GOOD = TEXT % JL
for files in (None, [], [{"filename": "Asha.pdf"}], [{"filename": "Asha.pdf", "content": ""}], [{"content": "abc", "inline": True}]):
    code, p = mail(GOOD, files)
    assert code == 3 and "no file is attached" in p, (files, p)
    n += 1
REFER = "Hi Ravi,\nApply: " + JL + "\nIf the job link and my attached resume give you enough to go on, that's all I need."
for text, kw, want in ((REFER, {}, 3), (GOOD, {"tool": "mcp__x__reply"}, 3), ("<p>My resume is attached. " + JL + "</p>", {"key": "htmlBody"}, 3),
                       (GOOD, {"tool": "mcp__x__forward"}, 0), ("Hi Ravi,\nThank you. I'll write to Neha.", {}, 0),
                       ("Hi Ravi,\nMy resume is attached to my first email.", {"subject": "Re: Role"}, 0),
                       ("Hi Ravi,\nMy resume is in my first email if it's useful later.", {"subject": "Re: Role"}, 0),
                       ("Hi Ravi,\nThanks.\n\nOn Mon, Asha wrote:\n> My resume is attached.", {"subject": "Re: Role"}, 0)):
    code, p = mail(text, **kw)
    assert code == want, (text, kw, p)
    n += 1
assert mail(REFER, PDF)[0] == 0
n += 1
import tempfile
CLEAN = "Hi Ravi,\nA short note.\nRegards,\nAsha"
TMP = tempfile.mkdtemp()


def hook(subject="Product Analyst at Zesty", entries=None, tool="mcp__Gmail__send_message", transcript=True):
    d = {"tool_name": tool, "tool_input": {"to": "ravi.k@zesty.in", "subject": subject, "body": CLEAN}}
    if transcript:
        p = os.path.join(TMP, f"t{n}.jsonl")
        with open(p, "w") as f:
            for e in entries or [{"type": "user", "message": {"role": "user", "content": "hello"}}]:
                f.write(json.dumps(e) + "\n")
        d["transcript_path"] = p
    return run(["--hook"], json.dumps(d))


def verify(result):
    return [{"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "t1", "name": "mcp__hunter__Email-Verifier",
                                                           "input": {"email": "Ravi.K@zesty.in"}}]}},
            {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t1", "content": [{"type": "text", "text": result}]}]}}]


code, out = hook()
assert code == 0, out
n += 1
code, out = hook(entries=verify('{"status": "valid", "accept_all": false}'))
assert code == 0, out
n += 1
code, out = hook(entries=verify('{"status": "invalid"}'))
assert code == 3 and "ravi.k@zesty.in" in out["problems"][0] and "invalid" in out["problems"][0], out
n += 1
code, out = hook(entries=verify('{"status": "invalid"}') + [
    {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "t2", "name": "mcp__hunter__Email-Verifier",
                                                   "input": {"email": "ravi.k@zesty.in"}}]}},
    {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "t2", "content": [{"type": "text", "text": '{"status": "valid"}'}]}]}}])
assert code == 0, out
n += 1
code, out = hook(entries=verify('{"status": "invalid", "result": "undeliverable", "accept_all": false, "smtp_check": false}'))
assert code == 3, out
n += 1
code, out = hook(entries=verify('{"status": "unknown", "accept_all": false}'))
assert code == 0, out
n += 1
code, out = hook(entries=verify('{"status": "accept_all", "accept_all": true}'))
assert code == 0, out
n += 1
code, out = hook(entries=verify('Status: valid. Score 89.'))
assert code == 0, out
n += 1
code, out = hook(subject="Re: Product Analyst at Zesty", entries=verify('{"status": "invalid"}'))
assert code == 0, out
n += 1
code, out = hook(tool="mcp__Gmail__create_draft", entries=verify('{"status": "invalid"}'))
assert code == 0, out
n += 1
code, out = hook(subject="Re: Product Analyst at Zesty")
assert code == 0, out
n += 1
code, out = hook(transcript=False)
assert code == 0, out
n += 1
code, out = hook(tool="mcp__Gmail__create_draft")
assert code == 0, out
n += 1

# ---- LinkedIn (0.2.61) ----
NOTE = "Hi Ravi, I'm Asha, a product intern at Lumo Labs where I cut report time from 14 hours to 3. Interested in the APM role at Zesty."


def note(body, **kw):
    return with_(msg(body, "linkedin-note", subject="", job_link=""), **kw)


ok(note(NOTE), True)
ok(note("x" * 300), True)
ok(note("x" * 301), False, "too long for LinkedIn")
ok(note("Hi Ravi, I'm {my_role} at Lumo Labs."), False, "placeholder")
ok(note("Hi Ravi, I'm [your name] at Lumo Labs."), False, "placeholder")
ok(note("Hi Ravi, I'm <role> at Lumo Labs."), False, "placeholder")
ok(note("Hi Ravi, I'm Asha. Great post on onboarding."), False, "great")
ok(note("Hi Ravi, I'm Asha. I cut costs by 45%."), False, "number 45")
ok(note("Hi Ravi, I'm Asha, my resume is attached."), False, "no file goes on LinkedIn")
ok(note("Hi Ravi, see J003."), False, "J003")
ok(note("Hi Ravi, can we talk? Or call?"), False, "question")
ok(note(""), False, "empty")
ok(note(NOTE, person_title="", job_title=""), True)


def li(body, typ="pitch", **kw):
    m = {k: kw.pop(k) for k in ("linkedin", "job_link") if k in kw}
    return with_(with_(msg(body, typ, subject="", **m), channel="linkedin"), **kw)


LIP = ("Hi Ravi,\nThanks for connecting. I am writing about the Associate Product Manager role at Zesty: " + JL + "\n"
       "At Lumo Labs I built a billing dashboard that cut report time from 14 hours to 3 hours. Happy to share my resume.\n"
       + ASK)
ok(li(LIP), True)
ok(li(LIP, linkedin=""), True)
ok(li(LIP + SIG), True)
ok(li(LIP, job_link=""), False, "no job link")
ok(li(LIP.replace(JL, "https://other.example/x")), False, "job link missing")
ok(li(LIP.replace("Happy to share my resume.", "My resume is attached.")), False, "no file goes on LinkedIn")
ok(li(LIP.replace("Happy to share my resume.", "Please find my resume.")), False, "no file goes on LinkedIn")
ok(li(LIP.replace("Happy to share my resume.", "I attach my resume.")), False, "no file goes on LinkedIn")
ok(li(LIP.replace("Happy to share my resume.", "Happy to share my resume. " + "More words here. " * 30)), False, "too long for LinkedIn")
ok(li("Hi Ravi,\n" + "word " * 130 + JL, "peer"), False, "too long for LinkedIn")
ok(li(LIP, person_title="Account Executive", company_size=400), False, "wrong person for a pitch")
ok(li(LIP, "peer", person_title="Account Executive", company_size=400), False, "wrong person for a peer")
ok(li(LIP, "peer", person_title="Associate HR Manager"), False, "HR gets")
ok(li(LIP.replace("Zesty", "Zesty 2024"), "pitch"), False, "number 2024")
ok(li(LIP.replace(ASK, ASK + " Or call?")), False, "question mark")
ok(li(LIP.replace("I am writing", "Congrats on the launch. I am writing")), False, "congrats")
ok(li(LIP.replace("Hi Ravi,", "Hi Ravi, J004")), False, "J004")
ok(li(LIP.replace("Hi Ravi,\n", "Hi Ravi,\nYour post on 12 Nov caught my eye.\n")), False, "12 Nov")
ok(li("Hi Ravi,\nFollowing up on my previous message. Please let me know if this aligns with you.", "followup", job_link=""), True)
ok(li("Hi Ravi,\nFollowing up on my previous message. Please send the file attached.", "followup", job_link=""), False, "fixed text")
# a subject is not needed on LinkedIn, but is still needed to be a clean subject for email (signature check still on)
ok(msg(LIP, subject=""), False, "signature is missing the name")
# 0.2.65: the one LinkedIn message to someone who accepted after the emails
LATE = ("Hi Ravi,\nThanks for connecting. I emailed you about the Associate Product Manager role at Zesty: " + JL + "\n"
        "Happy to share my resume here too. No worries if the timing isn't right.")
ok(li(LATE, "linkedin-late", company="Zesty"), True)
ok(li(LATE + " Any update?", "linkedin-late", company="Zesty"), False, "must be exactly")
ok(li(LATE, "linkedin-late", company="Zesty", job_link=""), False, "required")
ok(with_(msg(LATE + SIG, "linkedin-late"), company="Zesty"), False, 'needs "channel"')
# hook mode for a LinkedIn tool call (JOBSOR_LINKEDIN_KIND is set by linkedin-guard.sh)


def li_hook(kind, text, key="message"):
    env = {k: v for k, v in os.environ.items() if k != "JOBSOR_LINKEDIN_KIND"}
    if kind:
        env["JOBSOR_LINKEDIN_KIND"] = kind
    r = subprocess.run([sys.executable, "-I", SCRIPT, "--hook"], capture_output=True, text=True, env=env,
                       input=json.dumps({"tool_name": "mcp__plugin_jobsor_gtm-api__call_tool",
                                         "tool_input": {"name": "send_message", "arguments": {"recipient": "abc", key: text}}}))
    return r.returncode, json.loads(r.stdout)


code, out = li_hook("message", "Hi Ravi, a short note. Happy to share my resume.")
assert code == 0 and out["pass"], out
n += 1
code, out = li_hook("message", "x" * 601)
assert code == 3 and "too long for LinkedIn" in out["problems"][0], out
n += 1
code, out = li_hook("connect", "x" * 301, "note")
assert code == 3 and "at most 300" in out["problems"][0], out
n += 1
code, out = li_hook("connect", "x" * 300, "note")
assert code == 0, out
n += 1
code, out = li_hook("message", "My resume is attached.")
assert code == 3 and "no file goes on LinkedIn" in out["problems"][0], out
n += 1
code, out = li_hook("message", "Hi Ravi, you are amazing.")
assert code == 3 and "banned phrase" in out["problems"][0], out
n += 1
code, out = li_hook("message", "Hi {first_name}, hello.")
assert code == 3 and "placeholder" in out["problems"][0], out
n += 1
code, out = li_hook("", "x" * 900)  # no kind: no length rule (not a LinkedIn call)
assert code == 0, out
n += 1
# ---- a message for each kind of person (0.2.63) ----
LINK = "https://brightpay.example/jobs/77"
PFACTS = ("F1. At Beta, I found that half of new users stopped at the address step. Cutting it to one field took activation from 31% to 44%.\n"
          "F2. I have about 1 year of experience.\n"
          "F3. I built the weekly activation dashboard in SQL that the growth team used.\n"
          "F4. At Beta, I interviewed 12 users who had dropped off to learn why they stopped.")
F3 = "I built the weekly activation dashboard in SQL that the growth team used."
F4 = "At Beta, I interviewed 12 users who had dropped off to learn why they stopped."
PSIG = "\n\nRegards,\nAsha Rao\nlinkedin.com/in/asharao"
ROLE = "Product Analyst"
CPP = "Analyst (Growth) / C++"


def p(body, typ, **kw):
    d = {"type": typ, "subject": "s", "body": body, "facts": PFACTS, "job_text": ROLE + " at Brightpay. " + CPP + ". 2 years. Job id JR-4821.",
         "name": "Asha Rao", "linkedin": "https://www.linkedin.com/in/asharao", "first_name": "Priya", "job_link": LINK,
         "job_title": ROLE, "company": "Brightpay", "person_title": "Head of Product", "company_size": 40}
    d.update(kw)
    return d


PITCH = ("Hi Priya,\n\nI saw your post about the Product Analyst role at Brightpay: " + LINK + "\n\n"
         "You wrote that most users quit at the PAN step. At Beta, I found that half of new users stopped at the address step. "
         "Cutting it to one field took activation from 31% to 44%.\n\n"
         "I'd start with the PAN step: finding exactly where users stop and what they are asked just before it.\n\n"
         "To be upfront, I have about 1 year of experience, below the 2 listed; " + F3 + "\n\n"
         "My resume is attached. " + ASK + PSIG)
LPITCH = (PITCH.replace("I saw your post about the", "I'd like to apply for the").replace("You wrote", "The job post says")
          .replace(ASK, "Could we grab 15 minutes to discuss the role, or could you point me to the right person?"))
CURLY = lambda t: t.replace("'", "\u2019")
WRAP = lambda t: t.replace(" to ", " to\n")
for body in (PITCH, CURLY(PITCH), WRAP(PITCH), PITCH.replace("hi ", "Hi ")):
    ok(p(body, "pitch"), True)
ok(p(LPITCH, "pitch", likely=True), True)
ok(p(WRAP(CURLY(LPITCH)), "pitch", likely=True), True)
ok(p(PITCH.replace("15 minutes", "20 minutes"), "pitch"), False, "must ask exactly")
ok(p(PITCH.replace(ASK, "Can we have a quick chat?"), "pitch"), False, "must ask exactly")
ok(p(LPITCH, "pitch"), False, "must ask exactly")
ok(p(PITCH, "pitch", likely=True), False, "you wrote")
ok(p(LPITCH.replace("The job post says", "Your post says"), "pitch", likely=True), False, "your post")
ok(p(PITCH.replace("My resume", "I have 15 ideas. My resume"), "pitch"), False, "number 15")
ok(p(PITCH.replace("My resume", "I'd start with the sign-up form. My resume"), "pitch"), False, "only once")
ok(p(PITCH.replace("I'd start with the PAN step:", "I'd start with a 31% lift on the PAN step:"), "pitch"), False, "never promise")
ok(p(PITCH.replace("just before it.", "just before it, to add\n2 points."), "pitch"), False, "never promise")
ok(p(CURLY(PITCH).replace("just before it.", "just before it, for 5%."), "pitch"), False, "never promise")
ok(p(PITCH.replace("My resume", "word " * 60 + "My resume"), "pitch"), False, "at most 140")
THX = "Thanks for connecting. "
LPI = (PITCH.replace("Hi Priya,\n\n", "Hi Priya,\n\n" + THX).replace(PSIG, "").replace("My resume is attached.", "Happy to share my resume.")
       .replace("To be upfront, I have about 1 year of experience, below the 2 listed; " + F3 + "\n\n", ""))
ok(p(LPI, "pitch", channel="linkedin", subject=""), True)
ok(p(LPI.replace(ASK, "Can we talk?"), "pitch", channel="linkedin", subject=""), False, "must ask exactly")

# peer ask
PME = "I'm a product intern at Beta, where I took activation from 31% to 44%."
PEERB = ("Hi Priya,\n\nI saw Brightpay is hiring for a Product Analyst: " + LINK + "\n\n" + PME + "\n\n"
         "Could you please point me to the right person to contact for this role, or the HR handling it? "
         "Their name and email would really help. My resume is attached in case it helps." + PSIG)
RED = "Meera pointed me to you about this role."
for body in (PEERB, CURLY(PEERB), WRAP(PEERB), PEERB.replace("for a Product", "for Product"), PEERB.replace("for a Product", "for an Product"),
             PEERB.replace("Hi Priya,\n\n", "Hi Priya,\n\n" + RED + "\n\n"), PEERB.replace("Hi Priya,", "hi priya,")):
    ok(p(body, "peer"), True)
ok(p(PEERB.replace(ROLE, CPP), "peer", role=CPP), True)
ok(p(PEERB.replace(ROLE, CPP), "peer"), False, "fixed text")
ok(p(PEERB, "peer", company=""), False, "company is required for peer")
ok(p(PEERB.replace("I saw Brightpay", "I saw Beta"), "peer"), False, "fixed text")
ok(p(PEERB.replace("would really help.", "would help."), "peer"), False, "fixed text")
ok(p(PEERB.replace("My resume", "Also hire me. My resume"), "peer"), False, "fixed text")
ok(p(PEERB.replace(PME, "I'm new. Please hire me."), "peer"), False, "one sentence")
ok(p(PEERB.replace(PME, "I'm new, can you hire me?"), "peer"), False, "fixed text")
ok(p(PEERB.replace("Their name", "Are you the hiring manager? Their name"), "peer"), False, "hiring manager")
ok(p(PEERB.replace(LINK, LINK + "/x"), "peer"), False, "fixed text")
ok(p(PEERB.replace(PME, "I'm " + "very " * 30 + "new."), "peer"), False, "at most 70")
ok(p(LPI.replace(THX, ""), "pitch", channel="linkedin", subject=""), False, "Thanks for connecting")
ok(p(LPI.replace(THX, ""), "pitch", channel="linkedin", subject="", already_connected=True), True)
ok(p(LPI, "pitch", channel="linkedin", subject="", already_connected=True), False, "already a connection")
ok(p(PITCH.replace("Hi Priya,\n\n", "Hi Priya,\n\n" + THX), "pitch"), False, "only for a LinkedIn message")
LPEER = PEERB.replace("Hi Priya,\n\n", "Hi Priya,\n\n" + THX).replace(PSIG, "").replace("My resume is attached in case it helps.", "Happy to share my resume.")
ok(p(LPEER, "peer", channel="linkedin", subject=""), True)
ok(p(LPEER.replace(THX, THX + RED + " "), "peer", channel="linkedin", subject=""), True)
ok(p(LPEER.replace(THX, ""), "peer", channel="linkedin", subject=""), False, "Thanks for connecting")
ok(p(LPEER.replace(THX, ""), "peer", channel="linkedin", subject="", already_connected=True), True)
ok(p(PEERB.replace("Hi Priya,\n\n", "Hi Priya,\n\n" + THX), "peer"), False, "only for a LinkedIn message")
ok(p(PEERB.replace(PSIG, ""), "peer", channel="linkedin", subject=""), False, "fixed text")

# referral ask
REFB = ("Hi Priya,\n\nI'd like to apply for the Product Analyst role at Brightpay (JR-4821): " + LINK + "\n\n" + PME + "\n\n"
        "Would you be open to referring me for this role, or sharing this with the hiring team? I know a referral is a real favour, "
        "so I'll keep it simple. If the job link and my attached resume give you enough to go on, that's all I need. "
        "And if you can't do it right now, that's completely fine." + PSIG)
for body in (REFB, CURLY(REFB), WRAP(REFB), REFB.replace(" (JR-4821)", ""),
             REFB.replace("Hi Priya,\n\n", "Hi Priya,\n\n" + RED + "\n\n")):
    ok(p(body, "referral"), True)
ok(p(REFB.replace(ROLE, CPP).replace(PME, "I'm a product intern at Beta."), "referral", role=CPP), True)
ok(p(REFB, "referral", company=""), False, "company is required for referral")
ok(p(REFB.replace("real favour", "big favour"), "referral"), False, "fixed text")
ok(p(REFB.replace("completely fine.", "completely fine. Thanks a lot."), "referral"), False, "fixed text")
ok(p(REFB.replace(PME, "I'm " + "very " * 30 + "new."), "referral"), False, "at most 100")

# follow-ups
OLD = "Following up on my previous message. Please let me know if this aligns with you."


def fu(text, persona, no, **kw):
    return p("Hi Priya,\n\n" + text + PSIG, "followup", persona=persona, followup_no=no, job_link="", **kw)


FRESH = "One more thing that fits this role: " + F4[0].lower() + F4[1:] + " Happy to share what I learned."
for who in ("manager", "likely"):
    for no in (1, 2):
        ok(fu(FRESH, who, no, fact_used=F4, earlier_facts=[F3]), True)
        ok(fu(OLD, who, no), True)
ok(fu(WRAP(CURLY(FRESH)), "manager", "1", fact_used=F4), True)
ok(p("Hi Priya,\n" + FRESH + "\nRegards,\nAsha Rao\nlinkedin.com/in/asharao", "followup", persona="manager", followup_no=1,
     fact_used=F4), True)
ok(fu(FRESH, "manager", 1), False, "fact_used is required")
ok(fu(FRESH, "manager", 1, fact_used="I led a team of users."), False, "not in the facts word for word")
ok(fu(FRESH, "manager", 2, fact_used=F4, earlier_facts=[F3, F4]), False, "already used")
ok(fu(FRESH, "manager", 2, fact_used=F4, earlier_facts=[F3 + " | " + F4]), False, "already used")
ok(fu(FRESH + " Can we talk?", "manager", 1, fact_used=F4), False, "no question")
ok(fu(FRESH + " word" * 40, "likely", 1, fact_used=F4), False, "at most 50")
ok(fu(FRESH + " I cut 45%.", "manager", 1, fact_used=F4), False, "number 45")
ok(fu(FRESH + " You are the hiring manager.", "likely", 1, fact_used=F4), False, "never call a likely manager")
ok(fu(FRESH, "manager", 3, fact_used=F4), False, "must be exactly")
M3 = ("Last note from me on the Product Analyst role. My resume is in my first email if it's useful later. "
      "No worries if the timing isn't right.")
L3 = ("Last note from me on the Product Analyst role. If someone else is looking after it, their name and email would help. "
      "No worries if the timing isn't right.")
P1 = ("Following up on the Product Analyst role at Brightpay. Could you share the name and email of the right person to contact, "
      "or of the HR handling it?")
P2 = "If you're not sure who handles the Product Analyst role, an HR email I can write to would help too."
P3 = "Last note from me on this. If you don't know, or would rather not share it, that's completely fine."
R1 = ('In case it makes a referral easier, here are two lines you can paste:\n\n'
      '"Asha Rao, ' + F3 + ' Applying for Product Analyst (JR-4821)."')
R2 = "If a referral isn't possible, passing my resume to the hiring team for the Product Analyst role would help too."
R3 = "Last note from me on the Product Analyst role. If it isn't something you can do, that's completely fine."
FIXED = [("manager", 3, M3), ("likely", 3, L3), ("peer", 1, P1), ("peer", 2, P2), ("peer", 3, P3), ("referral", 1, R1),
         ("referral", 2, R2), ("referral", 3, R3)] + [("recruiter", i, OLD) for i in (1, 2, 3)]
for who, no, text in FIXED:
    ok(fu(text, who, no), True)
    ok(fu(CURLY(WRAP(text)), who, no), True)
    ok(fu(text + " One more line.", who, no), False)
for who, no, text in (("peer", 1, P1), ("manager", 3, M3), ("referral", 2, R2)):
    ok(fu(text.replace(ROLE, CPP), who, no, role=CPP), True)
ok(fu(R1.replace(ROLE, CPP), "referral", 1, role=CPP), True)
ok(fu(R1.replace(" (JR-4821)", ""), "referral", 1), True)
ok(fu(OLD, "manager", 3), False, "must be exactly")
ok(fu(OLD, "peer", 1), False, "must be exactly")
ok(fu(FRESH, "recruiter", 1, fact_used=F4), False, "must be exactly")
ok(fu(P1, "peer", 1, company=""), False, "company is required")
ok(fu(R1.replace('"Asha Rao, ', '"Hi, '), "referral", 1), False, "quoted text")
ok(fu(R1.replace("Applying for Product Analyst", "Applying"), "referral", 1), False, "quoted text")
ok(fu(R1.replace('"', ""), "referral", 1), False, "quoted text")
ok(fu(R1.replace("Applying", "word " * 40 + "Applying"), "referral", 1), False, "under 60")
ok(fu(R1.replace("Applying", "I cut 45%. Applying"), "referral", 1), False, "number 45")
ok(fu(R1.replace("Applying", "I am passionate. Applying"), "referral", 1), False, "passionate")
# the name inside the quote is not the signature
ok(p("Hi Priya,\n" + R1 + "\nAsha Rao\nlinkedin.com/in/asharao", "followup", persona="referral", followup_no=1), True)
ok(p("Hi Priya,\n" + R1, "followup", persona="referral", followup_no=1, linkedin=""), False, "missing the name")
ok(p("Hi Priya,\n" + M3 + "\nRegards,\nAsha Rao\nlinkedin.com/in/asharao\nAlso hire me", "followup", persona="manager",
     followup_no=3), False, "only Regards")
ok(fu(OLD, "boss", 1), False, "persona must be")
ok(fu(OLD, "recruiter", 4), False, "followup_no")
ok(fu(OLD, "recruiter", None), False, "followup_no")


def lfu(text, persona, no, **kw):
    return p("Hi Priya,\n" + text, "followup", persona=persona, followup_no=no, job_link="", channel="linkedin", subject="", **kw)


ok(lfu(FRESH, "manager", 1, fact_used=F4), True)
ok(lfu(P1, "peer", 1), True)
ok(lfu(P2, "peer", 2), False, "must be exactly")
ok(lfu(P2 + " If not, that's completely fine.", "peer", 2), True)
ok(fu(P2 + " If not, that's completely fine.", "peer", 2), False, "must be exactly")
ok(lfu(FRESH, "manager", 2, fact_used=F4), False, "timing isn't right")
ok(lfu(FRESH + " No worries if the timing isn\u2019t right.", "manager", 2, fact_used=F4), True)
ok(lfu(OLD, "manager", 2), True)
ok(lfu(M3, "manager", 3), False, "no follow-up 3 on LinkedIn")
ok(lfu(P3, "peer", 3), False, "no follow-up 3 on LinkedIn")
ok(lfu(OLD, "likely", 1), False, "only for a hiring manager")
# ---- the write skill's templates, for every persona, with many names, companies and roles (none may be refused) ----

full = check


def hooked(subject, body, key="body", **ti):
    return run(["--hook"], json.dumps({"tool_name": "mcp__Gmail__send_message", "tool_input": dict(
        {"to": "x@y.example", "subject": subject, key: body, "attachments": [{"content": "JVBERi0="}]}, **ti)}))


PEOPLE = [("Priya", "Brightpay", "Product Analyst"), ("R.", "K. S. Infotech", "SDE-2"), ("Md. Faizan", "Dr. Reddy's Laboratories", "Data Analyst"),
          ("Anne-Marie", "Larsen & Toubro (L&T)", "Product Manager, Growth"), ("Sai Kiran", "Great Learning", "Associate Product Manager (AI/ML)"),
          ("Neha", "Impressive Labs", "Backend Engineer [Remote]"), ("Arjun", "Loved Foods", "ML-Engineer"), ("Zoë", "Nestlé", "QA-Lead"),
          ("प्रिया", "Yes! Bank", "Business Analyst"), ("Harpreet", "Booking.com", "Full-Stack Developer"),
          ("Lakshmi", "Awesome Enterprise", "Customer Success Associate"), ("Venkatesh", "3M", "Forward-Deployed Engineer")]
MINE = "I'm a product intern at Beta, where I took activation from 31% to 44%."
BULLETS = ("- At Beta, I found that half of new users stopped at the address step.\n- " + F3)
TEMPLATES = {
    "pitch": "I saw your post about the {role} role at {company}: {link}\n\nYou wrote that most users quit at the PAN step. At Beta, I "
             "found that half of new users stopped at the address step. Cutting it to one field took activation from 31% to 44%.\n\n"
             "I'd start with the PAN step: finding where users stop.\n\nMy resume is attached. " + ASK,
    "likely": "I'd like to apply for the {role} role at {company}: {link}\n\nThe job post says most users quit at the PAN step. At Beta, "
              "I found that half of new users stopped at the address step. " + F3 + "\n\nMy resume is attached. "
              "Could we grab 15 minutes to discuss the role, or could you point me to the right person?",
    "recruiter": "I'd like to apply for the {role} role at {company} (JR-4821): {link}\n\nWhy I think I fit:\n" + BULLETS +
                 "\n\nTo be upfront, I have about 1 year of experience, below the 2 listed; " + F3 +
                 "\n\nMy resume is attached. Would you be open to a quick chat about this role?",
    "peer": "I saw {company} is hiring for a {role}: {link}\n" + MINE + "\n" + PEER_Q + " My resume is attached in case it helps.",
    "referral": "I'd like to apply for the {role} role at {company} (JR-4821): {link}\n" + MINE + "\n"
                "Would you be open to referring me for this role, or sharing this with the hiring team? I know a referral is a real "
                "favour, so I'll keep it simple. If the job link and my attached resume give you enough to go on, that's all I need. "
                "And if you can't do it right now, that's completely fine.",
}
TITLES = {"pitch": "Head of Product", "likely": "Head of Product", "recruiter": "Talent Acquisition Lead"}
goods = []


def make(typ, first, company, role, body, **kw):
    subject = {"peer": f"Quick question about the {role} role"}.get(typ, f"{role} at {company} – Asha Rao")
    d = p("Hi " + first + ",\n\n" + body + PSIG, typ, first_name=first, company=company, job_title=role, subject=subject,
          job_text=f"{role} at {company}. 2 years. Job id JR-4821.", person_title=TITLES.get(typ, "Head of Product"))
    d.update(kw)
    return d


for first, company, role in PEOPLE:
    for kind, text in TEMPLATES.items():
        typ = "pitch" if kind == "likely" else kind
        extra = {"likely": True, "person_title": "Head of Product"} if kind == "likely" else {}
        if kind in ("pitch", "likely"):
            extra["posted_job"] = kind == "pitch"
            extra["person_title"] = "Head of " + ("Product" if "Product" in role or "Business" in role else "Engineering")
        if kind in ("peer", "referral"):
            extra["person_title"] = role
        if kind == "likely" and not any(w in role for w in ("Product", "Backend", "Developer")):
            continue
        goods.append((kind, make(typ, first, company, role, text.format(role=role, company=company, link=LINK), **extra)))
    for persona, no, text in (("manager", 1, FRESH), ("manager", 3, M3), ("likely", 3, L3), ("peer", 1, P1), ("peer", 2, P2), ("peer", 3, P3),
                              ("recruiter", 1, OLD), ("referral", 1, R1), ("referral", 2, R2), ("referral", 3, R3)):
        body = text.replace(ROLE, role).replace("Brightpay", company)
        m = make("followup", first, company, role, body, persona=persona, followup_no=no, job_link="")
        if body.startswith("One more"):
            m["fact_used"] = F4
        m["subject"] = "Re: " + m["subject"]
        goods.append(("followup", m))
    for body in (f"Thank you, {first}. I'll write to Meera.",
                 f"Thank you, {first}. Could you share Meera Shah's email address so I can write to them?"):
        goods.append(("thankyou", make("thankyou", first, company, role, body, job_link="")))
goods.append(("reply", make("reply", "Priya", "Brightpay", ROLE, "Yes, happy to talk. I am free at [your free times, IST].", job_link="")))
goods.append(("reply", make("reply", "Priya", "Brightpay", ROLE, "My expected CTC is [your expected CTC].", job_link="")))
assert len(goods) >= 60
for kind, m in goods:
    code, out = full(m)
    assert code == 0, (kind, m["first_name"], m["company"], out, m["body"])
    n += 1
    if kind not in ("reply",):
        code, out = hooked(m["subject"], m["body"])
        assert code == 0, ("hook", kind, m["company"], out)
        n += 1
# hook mode: ordinary words that must not be refused
for text in ("I built a typed List<T> helper.", "I shipped the XXL size filter.", "I tested the Sony P100 camera.", "I flew the M100 drone.",
             "My gist has fn() {} in it.", "I handled revenue <5 and >3 cases.", "I used arr[i] and Map<String, Integer> daily.",
             "I reconciled outstanding invoices.", "I grew impressions on the blog.", "I wrote a to-do list app.",
             "I saw the role at Great Learning.", "The role at Loved Co is open.", "I work near Greater Noida.", "I'd love to hear from you.",
             "The <b>bold</b> part."):
    code, out = hooked("Role", "Hi Ravi,\n" + text)
    assert code == 0, (text, out)
    n += 1
code, out = hooked("Great Learning: Product Analyst", "Hi Ravi,\nA short note.")
assert code == 0, out
n += 1
# words that are the user's own stay
for fact, said in (("Won the Great Place to Work award at Beta.", "I won the Great Place to Work award at Beta."),
                   ("Cleared outstanding claims for Beta.", "I cleared outstanding claims for Beta."),
                   ("Known for excellent written communication.", "I am known for excellent written communication.")):
    m = make("reply", "Priya", "Brightpay", ROLE, said, job_link="")
    m["facts"] = fact
    code, out = full(m)
    assert code == 0, (said, out)
    n += 1

# ---- bad messages ----
base_pitch = make("pitch", "Priya", "Brightpay", ROLE, TEMPLATES["pitch"].format(role=ROLE, company="Brightpay", link=LINK))
bads = []


def bad(label, extra=None, **kw):
    m = dict(base_pitch)
    if extra is not None:
        m["body"] = m["body"].replace("My resume", extra + " My resume")
    m.update(kw)
    bads.append((label, m))


for x in ("{name}", "{{company}}", "[Name]", "[First Name]", "[Company Name]", "[your name]", "[role]", "[job link]", "[insert result]",
          "[X]%", "<name>", "<Company>", "<first name>", "<<first_name>>", "<add link>", "TODO", "todo: add result", "XXXX", "___", "%NAME%",
          "$first_name", "INSERT COMPANY HERE", "(your name)", "TBD", "lorem ipsum", "FIXME", "｛name｝", "{\u200bname}"):
    bad("placeholder " + x, f"Note {x} here.")
for x in ("J001", "P002", "M003", "j001", "J-001", "J1000", "J\uff10\uff10\uff11"):
    bad("id " + x, f"Ref {x}.")
for x in ("Great post.", "This is amazing.", "Truly inspiring work.", "I was impressed by your launch.", "I love what you are building.",
          "I really enjoyed your talk.", "Your post resonates with me.", "Congratulation on the raise.", "Congrats on the funding.",
          "Huge fan of your work.", "Your journey is remarkable.", "Awesome product.", "What an outstanding launch.", "Kudos to you.",
          "Fantastic growth.", "Your talk was excellent.", "I admire the team.", "As we discussed earlier.", "Priya recommended I contact you.",
          "Ravi suggested that I reach out.", "A friend referred I contact you.", "I hope this mail finds you well.", "I hope you are doing well.",
          "This is \u0430mazing.", "Your work is gr\u200beat.", "I am passionate about it."):
    bad("praise " + x, x)
bad("wrong name", first_name="Rahul")
bad("longer link", body=base_pitch["body"].replace(LINK, LINK + "456"))
bad("link with more path", body=base_pitch["body"].replace(LINK, LINK + "/apply"))
bad("other link", body=base_pitch["body"].replace(LINK, "https://other.example/jobs/77"))
bad("empty subject", subject="")
bad("placeholder subject", subject="{role} at {company}")
bad("praise subject", subject="Amazing role at Brightpay")
bad("unknown type", type="newsletter")
bad("missing type", type="")
bad("follow-up 4", type="followup", followup_no=4)
bad("bad size", company_size="about 40")
bad("HR-Manager", person_title="HR-Manager", posted_job=True)
bad("Head of People", person_title="Head of People")
assert len(bads) >= 60
for label, m in bads:
    code, out = full(m)
    assert code == 3, (label, out)
    n += 1
code, out = full(dict(base_pitch, named_in_reply=True, body=base_pitch["body"].replace("My resume", "Meera suggested I contact you. My resume")))
assert code == 0, out
n += 1
# hook mode: every body-like field, HTML and entities; no facts needed
for key, value in (("htmlBody", "<p>Hi [Name],</p>"), ("htmlBody", "<p>Hi &lt;first name&gt;,</p>"), ("html", "<div>Hi {name}</div>"),
                   ("text", "Hi TBD,"), ("forwardText", "Hi ___,"), ("message", "Great post."), ("htmlBody", "<ul><li>Hi J001</li></ul>"),
                   ("html_body", "I was impr&#101;ssed."), ("body", "Ref P014."), ("body", "See [your name] below.")):
    code, out = hooked("Role", value, key=key)
    assert code == 3, (key, value, out)
    n += 1
    code, out = hooked("Role", "Hi Ravi,\nA short note.", **({key: value} if key != "body" else {"htmlBody": value}))
    assert code == 3, ("second field", key, value, out)
    n += 1
code, out = hooked("Role", '<p>Hi Ravi,</p><p><a href="%s">The job</a>. My resume is attached.</p>' % LINK, key="htmlBody")
assert code == 0, out
n += 1
for said in ("PFA resume.", "Please find enclosed my CV.", "PFA my CV.", "Attached is my profile."):
    code, out = run(["--hook"], json.dumps({"tool_name": "mcp__g__send_message", "tool_input": {
        "to": "x@y.example", "subject": "Role", "body": "Hi Ravi,\n%s %s" % (said, LINK)}}))
    assert code == 3 and "no file is attached" in " ".join(out["problems"]), (said, out)
    n += 1
with open(os.path.join(TMP, "inv.jsonl"), "w") as f:
    for e in verify('{"status": "invalid"}'):
        f.write(json.dumps(e) + "\n")
for field, subj in (("cc", "Role"), ("bcc", "Role"), ("cc", "Re: Role"), ("bcc", "Re: Role")):
    code, out = run(["--hook"], json.dumps({"tool_name": "mcp__g__send_message", "transcript_path": os.path.join(TMP, "inv.jsonl"),
                                            "tool_input": {"to": "ok@y.example", field: ["ravi.k@zesty.in"], "subject": subj, "body": CLEAN}}))
    assert code == 3 and "invalid" in out["problems"][0], (field, out)
    n += 1
# no company in message.json (a pitch need not carry it): a company's name still passes, praise still fails
for kind, m in goods:
    if m["company"] in ("Great Learning", "Impressive Labs", "Loved Foods", "Awesome Enterprise") and m["type"] in ("pitch", "recruiter"):
        m = dict(m)
        del m["company"]
        code, out = full(m)
        assert code == 0, (kind, out)
        n += 1
m = dict(base_pitch, body=base_pitch["body"].replace("My resume", "Great post on this. My resume"))
del m["company"]
assert full(m)[0] == 3
n += 1
# a "?" inside a job link is not a second question; a person named in a reply may have no known title
q = "https://in.indeed.example/viewjob?jk=77"
m = next(dict(g) for k, g in goods if g["type"] == "recruiter")
m["body"], m["job_link"] = m["body"].replace(m["job_link"], q), q
assert full(m)[0] == 0, full(m)
m = dict(base_pitch, person_title="")
assert full(m)[0] == 3 and full(dict(m, named_in_reply=True))[0] == 0, full(dict(m, named_in_reply=True))
n += 3
# ---- claims with no digits: invented ones are refused, honest rewordings pass ----
CF = ("Built a billing dashboard at Lumo Labs that cut report time from 14 hours to 3 hours. I interviewed 12 users who had dropped off "
      "to learn why they stopped. Managed a team of 2 interns. Doubled weekly signups with an onboarding email. "
      "Wrote SQL scripts to automate the weekly report. Handled 200-300 tickets a week.")
CJ = JOB + " Zesty works with Razorpay."


def claim(text, **kw):
    m = make("reply", "Priya", "Brightpay", ROLE, text, job_link="")
    m.update(facts=CF, job_text=CJ)
    m.update(kw)
    return m


INVENTED = [
    "I was an analyst at TCS.",
    "I doubled activation for two million users.", "I led a team of engineers at Google.", "I tripled revenue last year.",
    "I halved churn at Lumo Labs.", "I founded a startup in college.", "I have five years of experience.",
    "I have shipped products to thousands of users.", "I've mentored several analysts.", "I also launched a mobile app.",
    "At Lumo Labs, I negotiated vendor contracts.", "I spoke at a product conference.", "I won a national hackathon.",
    "I'm a former analyst at Flipkart.", "My work at Microsoft taught me a lot.", "- Launched a payments product",
    "- Hired and coached a sales team", "I built dashboards and sold them to clients.", "I raised lakhs for my college fest.",
    "I have worked with Stripe.", "I used Figma daily.", "My dashboard served a dozen crore users.",
]
for text in INVENTED:
    code, out = full(claim(text))
    assert code == 3 and "in a claim is not in the facts" in " ".join(out["problems"]), (text, out)
    n += 1
code, out = full(claim("I led a team of engineers at Google."))
assert '"Google" in a claim' in " ".join(out["problems"]), out
n += 1
HONEST = [
    "I have two questions about the role.", "I have two quick questions.",
    "I created a billing dashboard at Lumo Labs.", "I developed a dashboard that cut report time.", "I led two interns.",
    "I managed a team of two.", "I reduced report time at Lumo Labs.", "I lowered report time from 14 hours to 3 hours.",
    "I grew weekly signups 2x.", "I increased weekly signups with an onboarding email.", "I doubled weekly signups.",
    "I saved the team hours every week.", "I automated the weekly report in SQL.", "I spoke to 12 users, and I learned why they stopped.",
    "I've handled hundreds of tickets a week.", "I handled two hundred tickets a week.", "I interviewed a dozen users.",
    "I'm a former intern at Lumo Labs.", "My SQL script replaced a manual report.", "I know Razorpay is important to Zesty.",
    "- Built a billing dashboard at Lumo Labs that cut report time from 14 hours to 3 hours.", "- Managed a team of 2 interns.",
    "I'd start with two funnels at Google.", "I can share five ideas.", "I saw Stripe launched a new product and hired thousands.",
    "Have you led teams at Google?", 'My old manager at Lumo Labs called it "a million dollar dashboard".',
    "I have not yet founded a company.", "I am based in Bengaluru and my Product Management interest is real.",
    "In March my team at Lumo Labs\nshipped nothing new, but I\nbuilt the dashboard.".replace("shipped nothing new, but I", "kept going, and I"),
    "You launched in five cities.",
]
for text in HONEST:
    code, out = full(claim(text))
    assert code == 0, (text, out)
    n += 1
# the same check on a connection note; no facts: no claim check; hook mode: never
ok(note("Hi Ravi, I'm Asha. I led a team at Google."), False, "Google")
code, out = full(claim("I led a team at Google.", facts=""))
assert code == 0, out
n += 1
assert hooked("Role", "Hi Ravi,\nI led a team of engineers at Google.")[0] == 0
n += 1
for text in ("", "- ", "I ", "my", "\u201c" * 50, "I led " * 2000):
    assert full(claim(text))[0] in (0, 3), text
    n += 1
print(f"ok {n} tests ({len(goods)} good and {len(bads)} bad template messages)")
