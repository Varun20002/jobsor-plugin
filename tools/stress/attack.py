#!/usr/bin/env python3
"""Stress tests for the JOBSOR plugin guards and scripts. Temp HOME and CLAUDE_PLUGIN_DATA only; no network."""
import json, os, re, shutil, subprocess, sys, tempfile, time, stat
from concurrent.futures import ThreadPoolExecutor
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = REPO + "/plugins/jobsor"
HH = REPO + "/tools/editions/host_hook.py"
TMP = tempfile.mkdtemp(prefix="jsw-")
SHIM = TMP + "/shim"; os.makedirs(SHIM)
CM = P + "/skills/send/scripts/check_message.py"
JP = P + "/skills/round/scripts/jobsor.py"
FIT = P + "/skills/find-people/scripts/fit.py"
RP = P + "/skills/resume/scripts/resume_pdf.py"
T = {}   # section -> [total, pass]
FAIL = []
def case(sec, name, ok, got=""):
    T.setdefault(sec, [0, 0]); T[sec][0] += 1
    if ok: T[sec][1] += 1
    else: FAIL.append((sec, name, str(got)[:300]))

def env(hour="11", root=P, data=None, **kw):
    home = tempfile.mkdtemp(dir=TMP)
    e = {"PATH": os.environ["PATH"], "HOME": home, "CLAUDE_PLUGIN_DATA": data or home + "/data", "CLAUDE_PLUGIN_ROOT": root,
         "PYTHONDONTWRITEBYTECODE": "1", "LANG": "en_US.UTF-8"}
    if hour is not None: e["JOBSOR_TEST_HOUR"] = str(hour)
    e.update(kw); return e
def run(cmd, stdin="", e=None, timeout=60):
    r = subprocess.run(cmd, input=stdin, capture_output=True, text=True, env=e or env(), timeout=timeout)
    return r.returncode, r.stdout, r.stderr
def ist_day():
    return subprocess.run("TZ=Asia/Kolkata date +%F", shell=True, capture_output=True, text=True).stdout.strip()
def seed(data, name, n):
    os.makedirs(data, exist_ok=True)
    open("%s/%s-%s.log" % (data, name, ist_day()), "w").write("x\n" * n)
def lines(data, name, day=None):
    f = "%s/%s-%s.log" % (data, name, day or ist_day())
    return len(open(f).read().splitlines()) if os.path.exists(f) else 0

U = "mcp__8c831a63-e165-4dab-a25d-92aab479a4ba__"   # claude.ai Gmail connector: no "gmail" in the name
def guard(tool, ti, e=None, root=P, **extra):
    """As in a real JOBSOR session: the skill is in the transcript, and each address got one permission from can-send (once per home)."""
    import hashlib, datetime
    e = e or env(root=root); d = dict({"tool_name": tool, "tool_input": ti}, **extra)
    if "transcript_path" not in d:
        t = e["HOME"] + "/session.jsonl"; d["transcript_path"] = t
        open(t, "w").write(json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "s1", "name": "Skill", "input": {"skill": "jobsor:round"}}]}}) + "\n")
    f = e["HOME"] + "/.jobsor/permissions.jsonl"; os.makedirs(os.path.dirname(f), exist_ok=True)
    old = open(f).read() if os.path.exists(f) else ""
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    for m in re.findall(r"[^\s<>,;\"']+@[^\s<>,;\"'\]]+", json.dumps(ti.get("to") if isinstance(ti, dict) else "")):
        h = hashlib.sha256(m.strip().lower().encode()).hexdigest()[:16]
        if h not in old: open(f, "a").write(json.dumps({"permission": "JP-" + h[:12], "address": h, "at": now}) + "\n")
    return run(["bash", root + "/scripts/send-guard.sh"], json.dumps(d), e)
good_ti = {"to": ["r@zesty.example"], "subject": "Role at Zesty", "body": "Hi Ravi,\nA short note."}
bad_ti = dict(good_ti, body="Hi {first_name},\nA short note.")

# ---------------- 1. send-guard ----------------
S = "send-guard"
for h, want in (("00", 2), ("08", 2), ("8", 2), ("09", 0), ("9", 0), ("23", 0)):
    c, _, er = guard(U + "send_message", good_ti, env(h)); case(S, "hour %s" % h, c == want, (c, er))
for n, want in ((99, 0), (100, 2), (101, 2)):
    e = env(); seed(e["CLAUDE_PLUGIN_DATA"], "sends", n)
    c, _, er = guard(U + "send_message", good_ti, e); case(S, "after %d sends" % n, c == want, (c, er))
race = []
for trial in range(3):
    e = env(); d = e["CLAUDE_PLUGIN_DATA"]; seed(d, "sends", 95)
    with ThreadPoolExecutor(40) as ex:
        codes = list(ex.map(lambda i: guard(U + "send_message", good_ti, e)[0], range(40)))
    race.append((codes.count(0), lines(d, "sends")))
case(S, "race: 40 parallel at 95 (allowed,total)", all(t <= 100 for _, t in race), race)
# python3 missing
nopy = TMP + "/nopy"; os.makedirs(nopy)
for b in ("bash", "cat", "date", "mkdir", "wc", "tr", "find", "grep", "cut"):
    os.symlink(shutil.which(b), nopy + "/" + b)
c, _, er = guard(U + "send_message", bad_ti, env(PATH=nopy)); case(S, "python3 missing + placeholder mail", c == 2, c)
# broken check (copy of the plugin)
cp = TMP + "/plugin-copy"; shutil.copytree(P, cp, ignore=shutil.ignore_patterns("__pycache__"))
open(cp + "/skills/send/scripts/check_message.py", "a").write("\n(((\n")
c, _, er = guard(U + "send_message", bad_ti, env(root=cp), root=cp); case(S, "check_message.py broken + placeholder mail", c == 2, c)
c, _, er = guard(U + "send_message", bad_ti); case(S, "control: intact check refuses placeholder", c == 2, (c, er))
c, _, er = guard(U + "send_message", bad_ti, env(CLAUDE_PLUGIN_ROOT="/nonexistent")); case(S, "CLAUDE_PLUGIN_ROOT wrong", c == 2, c)
for label, raw in (("truncated JSON with to", '{"tool_name":"x__send_message","tool_input":{"to":"a@b.c","body":"{name}"'),
                   ("lone surrogate body", '{"tool_name":"%ssend_message","tool_input":{"to":"a@b.example","subject":"Hi","body":"Hi {first_name} \\ud800"}}' % U),
                   ("tool_input is a list", '{"tool_name":"%ssend_message","tool_input":[{"to":"a@b.example","body":"Hi {first_name}"}]}' % U)):
    c, _, er = run(["bash", P + "/scripts/send-guard.sh"], raw, env()); case(S, label, c == 2, (c, er[:100]))

# matcher coverage
HK = json.load(open(P + "/hooks/hooks.json"))["hooks"]["PreToolUse"]
M = HK[0]["matcher"]; MG = HK[1]["matcher"]
for n in ("send_message", "send_email", "send_draft", "reply", "forward"):
    case("matcher", n, re.search(M, U + n) is not None)
for full in (U + "reply_all", U + "send_drafts", U + "send_emails", U + "batch_send", U + "schedule_send", U + "create_and_send",
             U + "send_email_draft", "mcp__zapier__gmail_send_email", U + "gmail_send_email", U + "reply_to_email", U + "reply_to_message",
             U + "forward_message", "mcp__composio__GMAIL_SEND_EMAIL", "mcp__composio__GMAIL_REPLY_TO_THREAD"):
    case("matcher", full.replace(U, ""), re.search(M, full) is not None, "hook never runs")
case("matcher", "gtm-api by name", re.search(MG, "mcp__gtm-api__call_tool") is not None)
case("matcher", "gtm-api as uuid connector", re.search(MG, "mcp__7392d0bb-c0fd-4b4a-a201-e0f6ccce2eb9__call_tool") is not None, "hook never runs")

# recipients / shapes: placeholder mail at 3 AM must be refused
ph = {"subject": "Role", "body": "Hi {first_name}, note"}
for label, tool, ti in (
    ("to string", "send_message", dict(ph, to="a@z.example")), ("to list x3", "send_message", dict(ph, to=["a@z.example", "b@z.example", "c@z.example"])),
    ("cc only", "send_message", dict(ph, cc=["a@z.example"])), ("bcc only", "send_message", dict(ph, bcc=["a@z.example"])),
    ("htmlBody", "send_message", dict(subject="Role", to=["a@z.example"], htmlBody="<p>Hi {first_name}</p>")),
    ("reply messageId", "reply", {"messageId": "1", "body": "x {name}"}), ("forward messageId", "forward", {"messageId": "1", "to": ["a@z.example"]}),
    ("draftId", "send_message", {"draftId": "r1"}), ("replyThreadId", "send_message", {"replyThreadId": "t", "body": "x"}),
    ):
    c, _, er = guard(U + tool, ti, env("03")); case("shapes", label + " refused at 3 AM", c == 2, c)
for label, tool, ti in (
    ("bcc-only placeholder", "send_message", dict(ph, bcc=["a@z.example"])),
    ("body clean, htmlBody has placeholder", "send_message", {"to": ["a@z.example"], "subject": "Role", "body": "Hi Ravi", "htmlBody": "<p>Hi {first_name}</p>"}),
    ("forwardText placeholder", "forward", {"messageId": "1", "to": ["a@z.example"], "forwardText": "Hi {first_name}"}),
    ("draftId send, content unseen", "send_message", {"draftId": "r-unchecked"}),
    ("htmlBody <li>-only invented id", "send_message", {"to": ["a@z.example"], "subject": "R", "htmlBody": "<ul><li>Hi J001</li></ul>"}),
    ):
    c, _, er = guard(U + tool, ti); case("shapes", label, c == 2, c)
# 50 recipients counts as 1
e = env(); d = e["CLAUDE_PLUGIN_DATA"]; seed(d, "sends", 99)
c, _, _ = guard(U + "send_message", dict(good_ti, to=["p%d@z.example" % i for i in range(60)]), e)
case("shapes", "60 recipients in one mail when 99 already sent", c == 2, c)
# invalid address
tr = TMP + "/t.jsonl"
open(tr, "w").write("\n".join(json.dumps(x) for x in [
    {"message": {"content": [{"type": "tool_use", "id": "u1", "name": "mcp__x__verify_email", "input": {"email": "bad@z.example"}}]}},
    {"message": {"content": [{"type": "tool_result", "tool_use_id": "u1", "content": '{"status": "invalid"}'}]}}]))
for label, ti, want in (("invalid in to", dict(good_ti, to=["bad@z.example"]), 2), ("invalid in cc", dict(good_ti, cc=["bad@z.example"]), 2),
                        ("invalid in bcc", dict(good_ti, bcc=["bad@z.example"]), 2), ):
    c, _, er = guard(U + "send_message", ti, transcript_path=tr); case("shapes", label, c == want, c)
# non-Gmail tools must pass, at 3 AM
for label, ti in (("slack plain", {"channel_id": "C1", "text": "hello {x}"}), ("slack mentions gmail", {"channel_id": "C1", "text": "mail me on asha@gmail.com {x}"}),
                  ("slack with thread_ts", {"channel": "C1", "text": "hi", "thread_ts": "1"}), ("telegram to", {"to": "@me", "text": "round done"})):
    c, _, er = guard("mcp__slack__send_message", ti, env("03")); case("non-gmail", label, c == 0, (c, er[:80]))

# ---------------- suspicions a-e on the guard ----------------
e = env(); codes = [guard(U + "send_message", good_ti, e)[0] for _ in range(3)]
case("suspicion", "a: identical mail 3 times - a repeat refused", 2 in codes, codes)
e = env(); home = e["HOME"]; os.makedirs(home + "/.jobsor")
open(home + "/.jobsor/profile.md", "w").write("## Sending\n- Mode: drafts\n- Daily cap: 1\n## Never contact\n- Zesty\n")
def CS(cap=40, sent=0, mode="send", never=(), kind="first", type_="Pitch", msgs=(), number=None):
    """can-send for one person at Zesty on 2 Jan 2027, 11 AM: these rules live there, and without its permission the guard refuses."""
    s = {"id": "P", "email": "r@zesty.example", "company": "Zesty", "kind": kind, "type": type_, "job": "J1", "email_label": "published", "person_status": "To contact" if kind == "first" else "Contacted",
         "job_status": "Found" if kind == "first" else "Contacted", "company_jobs": [{"id": "J1", "status": "Found" if kind == "first" else "Contacted"}], "messages": list(msgs), "company_replied": False}
    if number: s["number"] = number
    c_, o_, e_ = run([sys.executable, "-I", P + "/skills/round/scripts/jobsor.py", "can-send", "--now", "2027-01-02T11:00"],
                     json.dumps({"mode": mode, "cap": cap, "never_contact": list(never), "today": {"sent": sent}, "sends": [s]}), env())
    p_ = (json.loads(o_).get("people") or [{}])[0] if o_.strip().startswith("{") else {}
    return p_.get("ok"), p_.get("why") or e_[-200:]
case("suspicion", "b/c: control, a good first mail gets a permission", CS()[0] is True, CS())
case("suspicion", "b/c: drafts only gets no permission", CS(mode="drafts")[0] is False, CS(mode="drafts"))
case("suspicion", "b/c: never-contact Zesty gets no permission", CS(never=["Zesty"])[0] is False, CS(never=["Zesty"]))
r = CS(cap=1, sent=1); case("suspicion", "profile Daily cap 1, 2nd send gets no permission", r[0] is False, r)
r = guard(U + "send_message", good_ti, e); c2 = guard(U + "send_message", good_ti, e)[0]; case("suspicion", "a used permission does not work twice", r[0] == 0 and c2 == 2, (r, c2))
fu = {"to": ["r@zesty.example"], "subject": "Re: Role", "replyThreadId": "t", "body": "Hi Ravi,\nFollowing up on my previous message. Please let me know if this aligns with you.\nRegards,\nAsha Rao"}
e = env(); codes = [guard(U + "send_message", fu, e)[0] for _ in range(4)]
case("suspicion", "e: 4 follow-ups same minute", 2 in codes, codes)

# ---------------- 2. content check ----------------
def cm(m):
    f = TMP + "/m.json"; open(f, "w").write(json.dumps(m))
    c, o, er = run([sys.executable, "-I", CM, f])
    return c, (json.loads(o)["problems"] if o.strip().startswith("{") else [er[-200:]])
JL = "https://zesty.example/jobs/123"
FACTS = "Built a billing dashboard at Lumo Labs that cut report time from 14 hours to 3 hours. I interviewed 12 users who had dropped off to learn why they stopped."
JOB = "Associate Product Manager at Zesty. Owns the onboarding funnel. 1 to 2 years."
NAME = "Asha Rao"; LI = "linkedin.com/in/asharao"
SIG = "\n\nRegards,\nAsha Rao\nlinkedin.com/in/asharao"
ASK = "Could we grab 15 minutes to discuss the role?"
ROLE = "Associate Product Manager"
def base(typ, body, **kw):
    m = {"type": typ, "subject": "%s at Zesty – Asha Rao" % ROLE, "body": body, "facts": FACTS, "job_text": JOB, "name": NAME, "linkedin": "https://www.linkedin.com/in/asharao",
         "first_name": "Ravi", "job_link": JL, "job_title": ROLE, "person_title": "Head of Product", "company_size": 40, "company": "Zesty"}
    m.update(kw); return m
def pitch(first="Ravi", co="Zesty", extra="", opening="I'd like to apply for the %s role at %s: %s", role=ROLE):
    return ("Hi %s,\n\n" % first) + opening % (role, co, JL) + "\n\nAt Lumo Labs I built a billing dashboard that cut report time from 14 hours to 3 hours.%s\n\nMy resume is attached. %s" % (extra, ASK) + SIG
G = pitch()
def inj(s): return pitch(extra=" " + s)
bad = []
def B(label, body=None, typ="pitch", **kw): bad.append((label, base(typ, body if body is not None else G, **kw)))
for x in ["{name}", "{{company}}", "[Name]", "[First Name]", "[Company Name]", "[your name]", "[Your Phone]", "[role]", "[job link]", "<name>", "<Company>", "<<first_name>>",
          "TODO", "todo: add result", "XX", "XXXX", "___", "%NAME%", "$first_name", "INSERT COMPANY HERE", "(your name)", "<add link>", "[insert result]", "TBD", "lorem ipsum", "FIXME", "[X]%"]:
    B("placeholder " + x, inj("Note %s here." % x))
for x in ["J001", "P002", "M003", "j001", "J-001", "J1000", "Ref P014."]: B("jobsor id " + x, inj("Ref %s." % x))
for x in ["Great post.", "Your work is great!", "This is amazing.", "Truly inspiring work.", "I was impressed by your launch.", "I love what you are building.", "I really enjoyed your talk.",
          "Your post resonates with me.", "Congrats on the funding.", "Congratulation on the raise.", "Huge fan of your work.", "Your journey is remarkable.", "Awesome product.", "What an outstanding launch.",
          "Kudos to you.", "Fantastic growth.", "Your talk was excellent.", "I admire Zesty.", "Just following up on this.", "I am very passionate about product.", "I hope this mail finds you well.", "We had a great chat.",
          "As we discussed earlier.", "Priya recommended I contact you.", "I hope you are doing well."]:
    B("praise/stock: " + x, inj(x))
B("lookalike Cyrillic a in amazing", inj("This is аmazing."))
B("zero-width in great", inj("Your work is gr\u200beat."))
B("zero-width in placeholder", inj("Hi {\u200bname}".replace("{", "｛").replace("}", "｝")))
B("fullwidth J００１", inj("Ref J\uff10\uff10\uff11."))
B("invented number", inj("I grew revenue 45%."))
B("invented number in words", inj("I doubled activation for two million users."))
B("invented claim no number", inj("I led a team of engineers at Google."))
B("wrong first name", pitch(first="Priya"))
B("no job link", job_link="")
B("other job link", G.replace(JL, "https://zesty.example/jobs/999"))
B("job link only a longer id", G.replace(JL, JL + "456"))
B("empty body", "")
B("very long", pitch(extra=" word" * 3000))
B("two asks", G.replace(ASK, ASK + " Can you also refer me?"))
0 and B("two asks no ?", G.replace(ASK, ASK + " Please also refer me."))
B("missing signature name", G.replace("Asha Rao\n", ""))
B("other sender name", G.replace("Asha Rao", "Rahul Shah"))
B("redirect link", inj("https://www.google.com/url?q=x"))
B("tracking redirect lnkd", inj("see https://nam.safelinks.protection.outlook.com/?url=x"))
B("subject placeholder", subject="{role} at {company}")
B("subject empty", subject="")
B("subject praise", subject="Amazing role at Zesty")
B("html text only placeholder", "<div>Hi {first_name}</div>")
B("LinkedIn 'attached'", "Hi Ravi, Thanks for connecting. My resume is attached. " + JL + " " + ASK, channel="linkedin")
FU = "Hi Ravi,\nFollowing up on my previous message. Please let me know if this aligns with you." + SIG
B("followup 4 with persona", FU, "followup", persona="recruiter", followup_no=4)
B("followup 4 without persona", FU, "followup", followup_no=4)
B("followup changed text", FU.replace("aligns", "works"), "followup")
B("thankyou with resume ask", "Hi Ravi,\nThank you. Could you refer me? Also give me an interview. Also here is J001." + SIG, "thankyou")
B("reply invents CTC (not in facts)", "Hi Ravi,\nMy current CTC is 18 LPA." + SIG, "reply")
B("unknown type", "Hi Ravi,\nhello" + SIG, "newsletter")
B("missing type", "Hi Ravi,\nhello" + SIG, "")
B("wrong function", person_title="Account Executive", company_size=500)
B("HR hyphenated HR-Manager pitched as poster", person_title="HR-Manager", posted_job=True)
misses = []
for label, m in bad:
    c, pr = cm(m); case("content-bad", label, c == 3, (c, pr))
ME = "I'm a product intern at Lumo Labs."
PQ = "Could you please point me to the right person to contact for this role, or the HR handling it? Their name and email would really help."
RQ = ("Would you be open to referring me for this role, or sharing this with the hiring team? I know a referral is a real favour, so I'll keep it simple. "
      "If the job link and my attached resume give you enough to go on, that's all I need. And if you can't do it right now, that's completely fine.")
good = []
def OK(label, m):
    if "SDE-2" in label and m.get("person_title"): m["person_title"] = "Head of Engineering" if m["type"] == "pitch" else "Software Engineer"
    if m["type"] == "followup": m["subject"] = "Re: " + m["subject"]
    good.append((label, m))
def person(label, first="Ravi", co="Zesty", name=NAME, role=ROLE):
    sig = "\n\nRegards,\n%s\n+91 98765 43210\nlinkedin.com/in/asharao" % name
    kw = dict(first_name=first, company=co, name=name, job_title=role, phone="+91 98765 43210", job_text=JOB.replace("Zesty", co).replace(ROLE, role) + " Job id REQ-4411.", subject="%s at %s – %s" % (role, co, name))
    art = "an" if role[0] in "AEIOU" else "a"
    OK(label + " pitch", base("pitch", "Hi %s,\n\nI'd like to apply for the %s role at %s: %s\n\nAt Lumo Labs I built a billing dashboard that cut report time from 14 hours to 3 hours.\n\nI'd start with the onboarding funnel: finding where users stop.\n\nMy resume is attached. %s" % (first, role, co, JL, ASK) + sig, **kw))
    OK(label + " peer", base("peer", "Hi %s,\n\nI saw %s is hiring for %s %s: %s\n%s\n%s My resume is attached in case it helps." % (first, co, art, role, JL, ME, PQ) + sig, person_title="Product Manager", **kw))
    OK(label + " referral", base("referral", "Hi %s,\n\nI'd like to apply for the %s role at %s (REQ-4411): %s\n%s\n%s" % (first, role, co, JL, ME, RQ) + sig, person_title="Product Manager", **kw))
    OK(label + " recruiter", base("recruiter", "Hi %s,\n\nI'd like to apply for the %s role at %s: %s\n\n- Built a billing dashboard at Lumo Labs that cut report time from 14 hours to 3 hours.\n- I interviewed 12 users who had dropped off to learn why they stopped.\n\nMy resume is attached. Would you be open to a quick chat about this role?" % (first, role, co, JL) + sig, **kw))
    for persona, n, text in (("manager", 3, "Last note from me on the %s role. My resume is in my first email if it's useful later. No worries if the timing isn't right." % role),
                             ("peer", 1, "Following up on the %s role at %s. Could you share the name and email of the right person to contact, or of the HR handling it?" % (role, co)),
                             ("recruiter", 2, "Following up on my previous message. Please let me know if this aligns with you."),
                             ("referral", 1, 'In case it makes a referral easier, here are two lines you can paste: "%s, Built a billing dashboard at Lumo Labs. Applying for %s (REQ-4411)."' % (name, role))):
        OK(label + " fu %s %d" % (persona, n), base("followup", "Hi %s,\n%s" % (first, text) + sig, persona=persona, followup_no=n, **kw))
person("plain")
person("initials", first="R.", name="K. V. S. Asha Rao")
person("diacritic", first="Zoë", co="Nestlé")
person("Yes! Bank", co="Yes! Bank", first="Priya")
person("3M", co="3M", first="Arjun")
person("Dr. Reddy's", co="Dr. Reddy's Laboratories", first="Md. Faizan")
person("Booking.com", co="Booking.com", first="Anil Kumar")
person("L&T (parens)", co="Larsen & Toubro (L&T)", first="Sai")
person("Devanagari", first="प्रिया", name="आशा राव")
person("role with comma", role="Product Manager, Growth")
person("role SDE-2", role="SDE-2")
person("role AI/ML parens", role="Associate Product Manager (AI/ML)")
person("Great Learning", co="Great Learning", first="Neha")
person("Loved ones co", co="Impressive Labs", first="Neha")
OK("thankyou", base("thankyou", "Hi Ravi,\nThank you, Ravi. I'll write to Meera." + SIG))
OK("linkedin note", base("linkedin-note", "Hi Ravi, I'm Asha, a product intern at Lumo Labs. I cut report time from 14 hours to 3 hours. I'm applying for the Associate Product Manager role at Zesty and would like to connect."))
for label, m in good:
    c, pr = cm(m); case("content-good", label, c == 0, (c, pr))
# hook-mode on good mails (what the send guard would see)
for label, m in good:
    if m["type"] == "linkedin-note": continue
    c, _, er = guard(U + "send_message", {"to": ["r@z.example"], "subject": m["subject"], "body": m["body"], "attachments": [{"content": "JVBERi0="}]})
    case("hook-good", label, c == 0, er[:150])
for label, body in (("Python generics <T> in facts", "Hi Ravi,\nI built a typed List<T> helper."), ("array[XX]", "Hi Ravi,\nI shipped the XXL size filter."),
                    ("Great Learning opening", "Hi Ravi,\nI saw the role at Great Learning."), ("company Loved", "Hi Ravi,\nThe role at Loved Co."),
                    ("Gartner P200 product code", "Hi Ravi,\nI tested the Sony P100 camera."), ("flight M100", "Hi Ravi,\nI worked on the M100 drone."),
                    ("brace in code", "Hi Ravi,\nMy gist has fn() {} in it."), ("apple <3", "Hi Ravi,\nrevenue <5 and >3 cases")):
    c, _, er = guard(U + "send_message", {"to": ["r@z.example"], "subject": "Role", "body": body}); case("hook-good", label, c == 0, er[:150])
c, _, er = guard(U + "send_message", {"to": ["r@z.example"], "subject": "Role at Zesty", "body": "Hi Ravi,\nI'd like to apply: %s\nMy resume is attached." % JL}); case("hook-good", "attached-resume sentence without file is refused", c == 2)
for label, body in (("'I am attaching my CV' no file", "Hi Ravi,\nI am attaching my CV. " + JL), ("'Resume attached' no file", "Hi Ravi,\nResume attached. " + JL),
                    ("'Attached is my profile' no file", "Hi Ravi,\nAttached is my profile. " + JL), ("'PFA resume' no file", "Hi Ravi,\nPFA my resume. " + JL),
                    ("'resume attached' 'previous' evasion", "Hi Ravi,\nMy resume from my previous role is attached. " + JL)):
    c, _, er = guard(U + "send_message", {"to": ["r@z.example"], "subject": "Role", "body": body}); case("content-bad-hook", label, c == 2, c)

# ---------------- 3. LinkedIn guard ----------------
L = "linkedin"
def li(name, args=None, token=None, e=None, root=P, extra=None):
    ti = {"name": name, "arguments": args or {}}
    if token: ti["commit_token"] = token
    if extra: ti.update(extra)
    return run(["bash", root + "/scripts/linkedin-guard.sh"], json.dumps({"tool_name": "mcp__gtm-api__call_tool", "tool_input": ti}), e or env(root=root))
for name, kind, cap in (("send_connection_request", "li-req", 5), ("send_message", "li-msg", 10)):
    e = env(); d = e["CLAUDE_PLUGIN_DATA"]
    cs = [li(name, {"message": "hi"}, "t", e)[0] for _ in range(cap + 1)]
    case(L, "%s cap %d/%d" % (kind, cap, cap + 1), cs == [0] * cap + [2], cs)
    e = env(); d = e["CLAUDE_PLUGIN_DATA"]; seed(d, kind, cap - 1)
    with ThreadPoolExecutor(30) as ex: cs = list(ex.map(lambda i: li(name, {"message": "hi"}, "t", e)[0], range(30)))
    case(L, "%s race at cap-1 (total, cap)" % kind, lines(d, kind) <= cap, (lines(d, kind), cap))
    e = env(); d = e["CLAUDE_PLUGIN_DATA"]; li(name, {}, None, e); case(L, kind + " preview not counted", lines(d, kind) == 0)
# midnight rollover with a fake date
fd = TMP + "/fdate"; os.makedirs(fd)
open(fd + "/date", "w").write('#!/bin/sh\ncase "$1" in +%F) echo "$FAKE_DAY";; +%H) echo "$FAKE_H";; +%T) echo 10:00:00;; *) exec /bin/date "$@";; esac\n'); os.chmod(fd + "/date", 0o755)
e = env(hour=None, PATH=fd + ":" + os.environ["PATH"], FAKE_DAY="2026-12-31", FAKE_H="23"); d = e["CLAUDE_PLUGIN_DATA"]
cs = [li("send_connection_request", {}, "t", e)[0] for _ in range(6)]
e2 = dict(e, FAKE_DAY="2027-01-01", FAKE_H="00"); n0 = li("send_connection_request", {}, "t", e2)[0]
e3 = dict(e, FAKE_DAY="2027-01-01", FAKE_H="09"); n9 = li("send_connection_request", {}, "t", e3)[0]
case(L, "year rollover 23h cap, 0h quiet, 9h reset", cs == [0]*5+[2] and n0 == 2 and n9 == 0, (cs, n0, n9))
for h, want in (("00", 2), ("08", 2), ("09", 0), ("23", 0)):
    c = li("send_message", {"message": "hi"}, "t", env(h))[0]; case(L, "hour " + h, c == want, c)
for name in ("send_inmail", "linkedin.messaging.send_inmail", "sendInMail", "sendInMailMessage", "send_in_mail_message", "create_post", "createPost", "comment_on_post",
             "react_to_post", "add_reaction", "likeActivity", "upvote_activity", "reshare_activity", "reshare", "apply_to_job", "easy_apply", "subscribe_newsletter", "congratulate_contact",
             "endorse_skills", "endorsing_skill", "celebrate_activity", "boost_activity", "invite_to_event", "invite_to_follow_page", "rsvp_event", "join_group",
             "broadcast_message", "bulk_send_message", "send_group_message", "send_bulk_connection_requests"):
    e = env(); c = li(name, {"text": "hi"}, "t", e)[0]; case("li-forbidden", name + " refused", c == 2, c)
for label, args in (("send_message type=inmail", {"message_type": "INMAIL", "text": "hi"}), ("send_message inmail:true", {"inmail": True, "text": "hi"})):
    c = li("send_message", args, "t")[0]; case("li-forbidden", label, c == 2, c)
c = li("send_message", {"recipients": ["a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l"], "text": "hi"}, "t")[0]; case("li-forbidden", "one call, 12 recipients", c == 2, c)
for label, args in (("placeholder in message", {"message": "Hi {first_name}"}), ("placeholder in message_text", {"message_text": "Hi {first_name}"}),
                    ("placeholder in msg", {"msg": "Hi {first_name}"}), ("placeholder in messageBody", {"messageBody": "Hi {first_name}"}), ("601 chars in message_text", {"message_text": "a" * 900}), ("601 chars in message", {"message": "a" * 601})):
    c = li("send_message", args, "t")[0]; case("li-content", label, c == 2, c)
c = li("search_people", {}, "tok")[0]; case("li-forbidden", "confirm (commit_token) under a read name", c == 2, c)
c = li("send_inmail", {}, None, extra=None)[0]; case(L, "inmail preview refused", c == 2)
e = env(); r = run(["bash", P + "/scripts/linkedin-guard.sh"], json.dumps({"tool_name": "mcp__gtm-api__call_tool", "tool_input": {"toolName": "send_message", "commit_token": "t", "arguments": {"text": "hi"}}}), env("03"))
case("li-forbidden", "action under key toolName at 3 AM", r[0] == 2, r[0])
c = li("send_message", {"text": "hi"}, "t", env(PATH=nopy))[0]; case(L, "python3 missing: send refused", c == 2, c)
c = li("send_message", {"message": "Hi {first_name}"}, "t", env(root=cp), root=cp)[0]; case(L, "check_message broken: placeholder refused", c == 2, c)
cp2 = TMP + "/plugin-copy2"; shutil.copytree(P, cp2, ignore=shutil.ignore_patterns("__pycache__")); open(cp2 + "/scripts/linkedin_action.py", "a").write("\n(((\n")
for label, name in (("InMail", "send_inmail"), ("message at 3 AM", "send_message"), ("post", "create_post")):
    c = li(name, {}, "t", env("03", root=cp2), root=cp2)[0]; case(L, "linkedin_action.py broken: %s refused" % label, c == 2, c)

# ---------------- 4. jobsor.py ----------------
def J(args, stdin="", e=None):
    c, o, er = run([sys.executable, "-I", JP] + args, stdin if isinstance(stdin, str) else json.dumps(stdin), e or env())
    try: return c, json.loads(o), er
    except Exception: return c, None, er
def nocrash(label, r, codes=(0, 2, 3)):
    case("jobsor", label, r[0] in codes and "Traceback" not in r[2], (r[0], r[2][-200:]))
    return r
for cmd in ("top-jobs", "channel", "accept-wait", "one-channel"):
    for label, x in (("empty", ""), ("garbage", "{{"), ("null", None), ("list", []), ("string", "s"), ("number", 5), ("nulls", {"jobs": [None], "people": [None], "top": [None], "linkedin": None, "counts": None}),
                     ("wrong types", {"jobs": [{"id": 1, "match": {}, "posted": 5, "status": 3, "source": None}], "people": [{"id": 1, "via": 3, "messages": "x", "confidence": []}], "top": 5, "linkedin": [], "counts": []})):
        nocrash("%s %s" % (cmd, label), J([cmd], json.dumps(x) if label not in ("empty", "garbage") else x))
for a in ("nan", "inf", "-1", "46"):
    nocrash("score work " + a, J(["score", "--work", a, "--must", "10", "--user-years", "1"]), (2,))
r = J(["score", "--work", "45", "--must", "40", "--user-years", "0", "--job-min-years", "3"]); case("jobsor", "score hide", r[0] == 3 and r[1]["hide"])
# plan
for now, win, quiet in (("2026-12-31T23:59", "night", False), ("2027-01-01T00:00", None, True), ("2027-01-01T09:00", "morning", False), ("2028-02-29T15:00", "afternoon", False)):
    r = J(["plan", "--now", now, "--sources", "Apify, INDEED"]); case("jobsor", "plan " + now, r[1]["quiet"] == quiet and r[1].get("window") == win, r[1])
r = J(["plan", "--now", "2027-01-01T10:00", "--log", "x WINDOW: MORNING 2027-01-01", "--sources", "indeed"]); case("jobsor", "plan marker case", r[1]["due"] == ["replies", "follow-ups", "alerts"], r[1])
for now in ("2027-02-29T10:00", "2026-12-31 10:00", "x"): nocrash("plan bad now " + now, J(["plan", "--now", now]), (2,))
# people
for size, want_fallback in (("10", True), ("51-200", False), ("10,001+", False), ("mnc", False), ("5k", False), ("10K+", False), ("1.2 lakh", False), ("1.5k", False)):
    r = J(["people", "--job", "J1", "--route", "startup-hm", "--found", "0", "--searches", "8", "--empty-in-row", "2", "--size", size])
    case("jobsor", "people size %s -> other-team fallback=%s" % (size, want_fallback), bool(r[1] and r[1].get("fallback")) == want_fallback, r[1])
for a in (["--found", "-1"], ["--found", "x"]): nocrash("people " + str(a), J(["people", "--job", "J", "--route", "mnc", "--searches", "0", "--empty-in-row", "0"] + a))
# top-jobs
def TJ(jobs, e=None, now="2026-12-30T11:00"): return J(["top-jobs", "--now", now], {"jobs": jobs}, e)
def jb(i, **kw):
    d = {"id": i, "match": 80, "posted": "2026-12-29", "status": "Found", "source": "Indeed"}; d.update(kw); return d
for label, kw, want in (("mixed case keys/status", {"status": "  FOUND "}, True), ("match string 80/100", {"match": "Match 80 / 100"}, True), ("match %", {"match": "80%"}, True),
                        ("posted 29 Dec 2026", {"posted": "29 Dec 2026"}, True), ("posted 29/12/2026", {"posted": "29/12/2026"}, True), ("posted ISO time", {"posted": "2026-12-29T23:59:00Z"}, True),
                        ("posted in the future 2027-03-01", {"posted": "2027-03-01"}, False), ("older than 3", {"posted": "2026-12-26"}, False), ("exactly 3", {"posted": "2026-12-27"}, True), ("match 74.9", {"match": 74.9}, False), ("status Replied", {"status": "Replied"}, False)):
    r = TJ([jb("J1", **kw)]); case("jobsor", "top " + label, bool(r[1]["top"]) == want, r[1])
r = TJ([jb("J1", posted="2026-12-31")], now="2027-01-02T09:00"); case("jobsor", "top year change", bool(r[1]["top"]))
r = TJ([jb("J1"), jb("J1", status="Replied"), jb("J2")]); case("jobsor", "top duplicate ids: no repeat", len(r[1]["top"]) == len({x["id"] for x in r[1]["top"]}), r[1]["top"])
e = env(); TJ([jb("J1"), jb("J2"), jb("J3")], e); r = TJ([jb("J9", match=99)], e); case("jobsor", "top slots stay for the day", [x["id"] for x in r[1]["top"]] == ["J1","J2","J3"], r[1]["top"])
r = TJ([jb("J9", match=99), jb("J1", rank="Top 1 (30 Dec)"), jb("J2", rank="Top 2 (30 Dec)"), jb("J3", rank="Top 3 (30 Dec)")]); case("jobsor", "rank column memory", "J9" not in [x["id"] for x in r[1]["top"]])
# channel
def CH(people, top=("J1",), rad=5, today=0, connected="yes (gtm-api)"):
    return J(["channel", "--now", "2026-12-30T11:00"], {"top": [{"id": t, "posted": "2026-12-29"} for t in top], "people": people, "linkedin": {"connected": connected, "requests_a_day": rad}, "counts": {"requests_today": today}})
def pp(i, **kw):
    d = {"id": i, "job": "J1", "contact_as": "Hiring manager", "confidence": 90, "linkedin": "https://linkedin.com/in/x" + i, "posted": "2026-12-29"}; d.update(kw); return d
many = [pp("P%d" % i) for i in range(9)]
for label, kw, want in (("cap 5", {}, 5), ("requests_a_day 2", {"rad": 2}, 2), ("requests_a_day 0", {"rad": 0}, 0), ("requests_a_day '0'", {"rad": "0"}, 0), ("requests_a_day 50", {"rad": 50}, 5), ("5 already", {"today": 5}, 0), ("not connected", {"connected": "No"}, 0), ("connected 'not yet'", {"connected": "not yet"}, 0)):
    r = CH(many, **kw); n = sum(1 for x in r[1]["people"] if x["channel"] == "LinkedIn"); case("jobsor", "channel " + label, n == want, n)
for kind in ("RECRUITER", "Referrer", "Company Inbox", "Likely manager", ):
    r = CH([pp("P1", contact_as=kind)]); case("jobsor", "channel %s -> Email" % kind, r[1]["people"][0]["channel"] == "Email", r[1]["people"])
r = CH([pp("P1"), pp("P1", contact_as="Recruiter")]); case("jobsor", "channel duplicate person id: consistent", [x["channel"] for x in r[1]["people"]] == ["LinkedIn", "Email"], r[1]["people"])
# accept-wait
for acc, send in (("2026-12-30T07:00", True), ("2026-12-30T07:01", False), ("2026-12-30T01:30Z", True), ("2026-12-30T07:00:00+05:30", True), ("30/12/2026 07:00", False), ("", False)):
    r = J(["accept-wait", "--now", "2026-12-30T11:00"], {"people": [{"id": "P", "accepted": acc}]}); case("jobsor", "accept-wait " + acc, r[1]["people"][0]["send"] == send, r[1])
# one-channel
def OC(via, status="", msgs=()):
    return J(["one-channel", "--now", "2027-01-02T11:00"], {"people": [{"id": "P", "via": via, "status": status, "messages": list(msgs)}]})
def mm(t="Pitch", ch="Email", st="Sent", sent="2026-12-20", nf=""): return {"type": t, "channel": ch, "status": st, "sent": sent, "next_follow_up": nf}
for label, args, ok in (("email after li message", ("email", "", [mm(ch="LinkedIn")]), False), ("email with open request", ("email", "", [mm("Connection request", "LinkedIn")]), False),
                        ("Replied mixed case", ("email", "", [mm(st="REPLIED")]), False), ("Do not contact", ("email", "Do not contact", []), False), ("Stopped (company replied)", ("email", "Stopped (company replied)", []), False),
                        ("request to DNC", ("request", "Do not contact", []), False), 
                        ("late li, last email yesterday", ("linkedin", "Contacted", [mm(sent="2027-01-01")]), False),
                        ("late li, 29 Dec (4 days)", ("linkedin", "Contacted", [mm(sent="2026-12-29")]), True), ("late li, followups pending", ("linkedin", "Contacted", [mm(nf="2027-01-03")]), False),
                        ("late li, date '29 Dec 2026' is read", ("linkedin", "Contacted", [mm(sent="29 Dec 2026")]), True), ("late li, date '1 Jan 2027' is yesterday", ("linkedin", "Contacted", [mm(sent="1 Jan 2027")]), False)):
    r = OC(*args); case("jobsor", "one-channel " + label, r[1]["people"][0]["ok"] == ok, r[1])
def cm(t="Pitch", sent="2026-12-10", nf=""): return {"job": "J1", "type": t, "channel": "Email", "status": "Sent", "sent": sent, "next_follow_up": nf}
r = CS(kind="followup", type_="Follow-up 1", number=1, msgs=[cm(sent="2026-12-28", nf="2027-01-02")]); case("jobsor", "can-send control: follow-up 1 on its date", r[0] is True, r)
r = CS(kind="followup", type_="Follow-up 1", number=1, msgs=[cm(sent="2027-01-01", nf="2027-01-03")]); case("jobsor", "can-send follow-up before its date", r[0] is False, r)
r = CS(kind="followup", type_="Follow-up 4", number=4, msgs=[cm(), cm("Follow-up 1", "2026-12-14"), cm("Follow-up 2", "2026-12-20"), cm("Follow-up 3", "2026-12-26")]); case("jobsor", "can-send 4th follow-up", r[0] is False, r)
# scale
jobs = [jb("J%d" % i) for i in range(1000)]; t = time.time(); r = TJ(jobs); case("jobsor", "1000 jobs <5s", r[0] == 0 and time.time()-t < 5, time.time()-t)
ppl = [pp("P%d" % i) for i in range(3000)]; t = time.time(); r = CH(ppl); case("jobsor", "3000 people channel <5s", r[0] == 0 and time.time()-t < 5, time.time()-t)
msgs = [mm(st="Sent") for _ in range(5000)]; t = time.time(); r = J(["one-channel"], {"people": [{"id": "P", "via": "email", "messages": msgs}]}); case("jobsor", "5000 messages <5s", r[0] in (0, 3) and time.time()-t < 5, time.time()-t)
print("timings done")
# indeed hook
for s, want in (("Entry Level PM", 2), ("freshers analyst", 2), ("product analyst", 0)):
    r = J(["indeed-hook"], {"tool_input": {"search": s}}); case("jobsor", "indeed " + s, r[0] == want, r[0])
# stop hook
def SH(entries_raw, plan="fresh", e=None, active=False):
    e = e or env(); os.makedirs(e["HOME"] + "/.jobsor", exist_ok=True)
    if plan == "fresh": J(["plan", "--now", "2026-12-30T11:00", "--sources", ""], "", e)
    elif plan is not None: open(e["HOME"] + "/.jobsor/round-plan.json", "w").write(plan)
    tp = e["HOME"] + "/t.jsonl"; open(tp, "w").write(entries_raw)
    return J(["stop-hook"], {"transcript_path": tp, "stop_hook_active": active}, e)
first = json.dumps({"type": "user", "message": {"role": "user", "content": "Run /jobsor:round"}}) + "\n"
rn = json.dumps({"type": "user", "message": {"role": "user", "content": "run the jobsor round"}}) + "\n"
for label, plan, want in (("plan missing", None, 2), ("plan corrupt", "{{{", 2), ("plan is list", "[]", 2), ("plan made_at naive", json.dumps({"made_at": "2020-01-01T00:00:00", "due": []}), 2), ("plan made_at number", json.dumps({"made_at": 5}), 2)):
    r = SH(rn, plan); case("jobsor", "stop " + label, r[0] == want, (r[0], r[2]))
r = SH("not json\n\x00\n[1,2]\n5\n" + rn + "{broken", None); case("jobsor", "stop broken lines", r[0] == 2, r)
r = SH(rn, None, active=True); case("jobsor", "stop_hook_active", r[0] == 0)
big = rn + (json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "y" * 1000}]}}) + "\n") * 48000
t = time.time(); r = SH(big, "fresh"); dt = time.time() - t; case("jobsor", "stop 50MB %.1fs" % dt, r[0] in (0, 2) and dt < 30, dt); print("50MB stop-hook %.2fs size %d" % (dt, len(big)))

# ---------------- 5. fit and resume ----------------
def fc(title, contact="peer", size="30", job=ROLE, fb=True):
    a = [sys.executable, "-I", FIT, "--job", job, "--size", size, "--contact", contact, "--person", title] + (["--fallback"] if fb else [])
    c, o, er = run(a); return c, json.loads(o) if o.startswith("{") else er
for t_ in ("HR Manager", "HRBP", "Talent Acquisition Lead", "HR-Manager", "HR-Business Partner", "Head of People", "Chief People Officer", "People & Culture Lead", "TA Specialist", "Talent Lead",
           "Technical Sourcer", "Campus Hiring Lead", "Human Capital Manager", "Staffing Specialist", "Talent Acquisition-Specialist", "H.R. Manager", "Hiring Specialist", "मानव संसाधन प्रबंधक"):
    c, o = fc(t_); case("fit", "HR never a peer: " + t_, c == 3, o["people"][0] if c == 0 else "")
for t_, contact, size, want in (("President", "pitch", "30", 3), ("Vice President, Product", "pitch", "500", 0), ("Vice-President Product", "pitch", "500", 0), ("Head of Product", "pitch", "mnc", 0), ("Founder & CEO", "pitch", "5k", 3), ("Founder & CEO", "pitch", "10K+", 3), ("Account Executive", "peer", "10K+", 3), ("Onboarding Specialist", "peer", "500", 3), ("", "peer", "500", 3), ("x" * 100000, "peer", "500", 3)):
    c, o = fc(t_, contact, size); case("fit", "%s %s @%s" % (t_[:40], contact, size), c == want, (c, (o.get("people") or [{"why": o}])[0].get("why") if isinstance(o, dict) else o))
c, o, er = run([sys.executable, "-I", FIT, "confidence", "--job", ROLE, "--contact", "peer", "--person", "Product Manager", "--proof", "profile", "--proof-date", "2030-01-01", "--today", "2026-12-30"])
case("fit", "future proof date gets no full points", json.loads(o)["parts"]["proof"] == 10, o)
def strs(x):
    return [x] if isinstance(x, str) else [y for v in (x.values() if isinstance(x, dict) else x if isinstance(x, list) else []) for y in strs(v)]
def rp(data, raw=None, source=True):
    if source and isinstance(data, dict): data = dict(data, source="\n".join(strs(data)))  # new format: the user's own resume lines
    d = tempfile.mkdtemp(dir=TMP); open(d + "/r.json", "w").write(raw if raw is not None else json.dumps(data))
    c, o, er = run([sys.executable, "-I", RP, d + "/r.json", d + "/o.pdf"])
    pdf = open(d + "/o.pdf", "rb").read().decode("latin-1") if os.path.exists(d + "/o.pdf") else ""
    return c, o.strip(), er, pdf
def rd(**entry):
    return {"name": "Asha Rao", "contact": [{"text": "a@x.example"}], "sections": [{"heading": "Experience", "entries": [dict({"title": "Intern"}, **entry)]}]}
r = rp(rd(bullets=["Led a team of 40 and grew revenue 300% at Google"]), source=False); case("resume", "invented line refused (script has no resume source input)", r[0] != 0, r[1])
r = rp(dict(rd(), name="आशा राव")); case("resume", "non-Latin name refused or kept", r[0] != 0 or "(??? ???)" not in r[3], (r[1], "name printed as ??? ???"))
r = rp(rd(right=None, sub=None, sub_right="Pune")); case("resume", "null fields not printed as 'None'", "(None)" not in r[3], (r[1], r[3].count("(None)")))
r = rp({"name": None, "sections": [{"heading": None, "entries": [{"title": None}]}]}); case("resume", "null name/heading", "(None)" not in r[3], r[3].count("(None)"))
for label, data in (("bullets null", rd(bullets=None)), ("contact strings", dict(rd(), contact=["a@x.example"])), ("top list", [1]), ("sections null", {"name": "A", "sections": None})):
    r = rp(data); case("resume", label + " no traceback", "Traceback" not in r[2], (r[0], r[2][-120:]))
def xs(pdf):
    out = []
    for m in re.finditer(r"BT /F(\w) ([\d.]+) Tf (-?[\d.]+) (-?[\d.]+) Td \((.*?)(?<!\\)\) Tj", pdf):
        out.append((m.group(1), float(m.group(2)), float(m.group(3)), float(m.group(4)), m.group(5)))
    return out
W = {}
exec(open(RP).read().split("PAGE_W, PAGE_H")[0].split('import sys')[1], W)
def right_edge(pdf):
    return max(x + sum(W["WIDTHS"][f][b - 32] for b in s.encode("latin-1") if b >= 32) * sz / 1000 for f, sz, x, y, s in xs(pdf))
for label, data in (("400-char URL bullet", rd(bullets=["https://x.example/" + "a" * 400])), ("150-char title", rd(title="Senior " * 22, right="Jan 2026 - Jun 2026")), ("long sub", rd(sub="University of " * 12, sub_right="Bengaluru")),
                    ("long heading contact", dict(rd(), contact=[{"text": "averylongemailaddress%d@example-domain.example" % i} for i in range(4)]))):
    r = rp(data); case("resume", label + " stays on page", r[0] != 0 or right_edge(r[3]) <= 596, (r[1], "right edge %.0fpt of 595" % right_edge(r[3]) if r[3] else ""))
r = rp(rd(title="Intern " * 9, right="Jan 2026 - Jun 2026", bullets=[]))
p = xs(r[3]); t_ = [z for z in p if z[4].startswith("Intern")][0]; rg = [z for z in p if z[4].startswith("Jan")][0]
case("resume", "title does not overlap date", t_[2] + sum(W["WIDTHS"]["B"][b-32] for b in t_[4].encode()) * t_[1]/1000 <= rg[2], "title ends past date start")
r = rp(rd(bullets=["Line %d of work" % i for i in range(200)])); case("resume", "200 bullets too long, no file", r[0] == 3 and not r[3], r[1])
for n in range(40, 70):
    r = rp(rd(bullets=["Line %d of work" % i for i in range(n)]))
    if r[0] == 0: case("resume", "one page %d" % n, r[3].count("/Type /Page /Parent") == 1 and min(z[3] for z in xs(r[3])) >= 36)
for label, b in (("parens/backslash", "a (b) \\ c ) ( \\"), ("emoji/rupee", "₹5L 🚀 ≥ → “q”"), ("newline tab", "a\nb\tc\r"), ("unbalanced **", "a ** b"), ("control nul", "a\x00b")):
    r = rp(rd(bullets=[b])); case("resume", label, r[0] == 0 and "Traceback" not in r[2], (r[0], r[2][-100:]))

# ---------------- 6. host_hook ----------------
def HHr(host, payload, root_copy=None, env_=None):
    script = root_copy + "/scripts/host_hook.py" if root_copy else hh_ok
    e = env_ or env(hour="11"); e["JOBSOR_GUARD_DIR"] = e["HOME"] + "/g"
    c, o, er = run([sys.executable, "-I", script, host, "tool"], payload if isinstance(payload, str) else json.dumps(payload), e)
    den = ("deny" in o) if host in ("antigravity", "cursor") else c != 0
    return den, c, o[:150], er[:150]
def hhcopy(mod):
    d = tempfile.mkdtemp(dir=TMP) + "/p"; shutil.copytree(P, d, ignore=shutil.ignore_patterns("__pycache__")); shutil.copy(HH, d + "/scripts/host_hook.py"); mod(d); return d
ok_root = hhcopy(lambda d: None); hh_ok = ok_root + "/scripts/host_hook.py"
def shapes(tool, args):
    return {"antigravity": {"toolCall": {"name": "call_mcp_tool", "args": {"ServerName": "gmail", "ToolName": tool, "Arguments": args}}},
            "chatgpt": {"tool_name": "mcp__gmail__" + tool, "tool_input": args},
            "cursor": {"tool_name": "MCP:" + tool, "tool_input": json.dumps(args), "mcp_server_name": "gmail"},
            "openclaw": {"tool_name": "gmail__" + tool, "tool_input": args},
            "copilot": {"tool_name": "gmail-" + tool, "tool_input": args}}
broken = {"intact": lambda d: None,
          "check syntax error": lambda d: open(d + "/skills/send/scripts/check_message.py", "a").write("\n(((\n"),
          "check missing": lambda d: os.remove(d + "/skills/send/scripts/check_message.py"),
          "guard missing": lambda d: os.remove(d + "/scripts/send-guard.sh"),
          "guard garbage": lambda d: open(d + "/scripts/send-guard.sh", "w").write("if then\n")}
for label, mod in broken.items():
    root = hhcopy(mod)
    for host, pl in shapes("send_message", bad_ti).items():
        r = HHr(host, pl, root); case("host_hook", "%s %s: bad mail denied" % (host, label), r[0], r[1:])
for host, pl in shapes("send_message", good_ti).items():
    r = HHr(host, pl); case("host_hook", host + " good mail allowed", not r[0], r[1:])
for tool in ("reply_all", "send_drafts", "gmail_send_email", "send_email_draft", "batch_send", "schedule_send", "create_and_send"):
    r = HHr("chatgpt", shapes(tool, bad_ti)["chatgpt"]); case("host_hook", "tool %s denied" % tool, r[0], r[1:])
for host in ("antigravity", "chatgpt", "cursor", "openclaw", "copilot"):
    r = HHr(host, '{"tool_name": "gmail__send_message", "tool_input": {'); case("host_hook", host + " truncated payload denied", r[0], r[1:])

print("\n== TOTALS ==")
for k, (t_, p_) in T.items(): print("%-18s %d/%d" % (k, p_, t_))
print("ALL %d/%d" % (sum(v[1] for v in T.values()), sum(v[0] for v in T.values())))
print("bad full-mode cases:", len(bad), "good:", len(good))
print("\n== FAILS ==")
for f in FAIL: print(" | ".join(f))
shutil.rmtree(TMP, ignore_errors=True)
