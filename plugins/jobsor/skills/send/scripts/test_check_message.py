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
        "Can we have a quick chat?" + SIG)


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
    path = os.path.join(os.environ.get("TMPDIR", "/tmp"), "jobsor_check_test.json")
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
ok(msg(GOOD.replace("Can we", "I cut costs by 45%. Can we")), False, "number 45")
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
ok(msg(GOOD.replace("Can we have a quick chat?", "- a\n- b\n- c\n- d\n- e\nCan we chat?")), False, "5 bullets")
ok(msg(GOOD.replace("quick chat?", "quick chat? Or a call?")), False, "question")
ok(msg(GOOD, job_link=""), False, "no job link")
ok(msg(GOOD.replace(JL, "https://other.example/x")), False, "job link missing")
ok(msg(GOOD, "recruiter"), True)
ok(msg(FU, "followup", job_link=""), True)
ok(msg(GOOD.replace(JL, "https://www.google.com/url?q=" + JL)), False, "redirect link")
ok(msg(GOOD, linkedin="https://www.google.com/url?q=http://linkedin.com/in/asharao&source=gmail"), False, "not a linkedin.com/in/")
SHARE = "https://www.linkedin.com/in/asharao?utm_source=share_via&utm_medium=member_ios"
ok(msg(GOOD.replace("linkedin.com/in/asharao", SHARE), linkedin=SHARE), True)
PH = "+91 98765 43210"
ok(msg(GOOD.replace("Asha Rao\n", "Asha Rao\n" + PH + "\n"), phone=PH), True)
ok(msg(GOOD.replace("Asha Rao\nlinkedin.com/in/asharao", "Asha Rao\nlinkedin.com/in/asharao\n" + PH), phone=PH), False, "right after the phone")
# the right person (fit.py)
PEER = GOOD.replace("Can we have a quick chat?", "Are you the right person?")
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
ok(with_(msg(GOOD, "recruiter"), person_title="Talent Acquisition Lead"), True)
ok(with_(msg(FU, "followup"), person_title="", job_title=""), True)
# likely manager (0.2.62)
LIKELY = GOOD.replace("Can we have a quick chat?",
                      "If this aligns with you, can we have a quick chat, or could you point me to the right person?")
ok(with_(msg(LIKELY), likely=True), True)
ok(with_(msg(GOOD), likely=True), False, "must ask who the right person is")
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
code, out = run(["--hook"], json.dumps({"tool_name": "mcp__Gmail__send_message", "tool_input": {"to": "r@zesty.com", "subject": "Role at Zesty", "body": "Hi Ravi,\nMy resume is attached. " + JL}}))
assert code == 0, out
n += 1
code, out = run(["--hook"], json.dumps({"tool_name": "mcp__Gmail__send_message", "tool_input": {"to": "r@zesty.com", "subject": "Re: Role at Zesty", "body": "Hi Ravi,\nMy resume is attached."}}))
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
LIM = GOOD.replace("Can we have a quick chat?", "Happy to share my resume. Can we have a quick chat?")


def li(body, typ="pitch", **kw):
    m = {k: kw.pop(k) for k in ("linkedin", "job_link") if k in kw}
    return with_(with_(msg(body, typ, subject="", **m), channel="linkedin"), **kw)


LIP = ("Hi Ravi,\nI am writing about the Associate Product Manager role at Zesty: " + JL + "\n"
       "At Lumo Labs I built a billing dashboard that cut report time from 14 hours to 3 hours. Happy to share my resume.\n"
       "Can we have a quick chat?")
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
ok(li(LIP.replace("Can we have a quick chat?", "Can we chat? Or call?")), False, "question mark")
ok(li(LIP.replace("I am writing", "Congrats on the launch. I am writing")), False, "congrats")
ok(li(LIP.replace("Hi Ravi,", "Hi Ravi, J004")), False, "J004")
ok(li(LIP.replace("Hi Ravi,\n", "Hi Ravi,\nYour post on 12 Nov caught my eye.\n")), False, "12 Nov")
ok(li("Hi Ravi,\nFollowing up on my previous message. Please let me know if this aligns with you.", "followup", job_link=""), True)
ok(li("Hi Ravi,\nFollowing up on my previous message. Please send the file attached.", "followup", job_link=""), False, "fixed text")
# a subject is not needed on LinkedIn, but is still needed to be a clean subject for email (signature check still on)
ok(msg(LIP, subject=""), False, "signature is missing the name")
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
print(f"ok {n} tests")
