"""Tests for the versions for other apps: python3 -B tools/test_editions.py [folder with saved schemas]
Nothing is sent: only the check that runs before a send is started, with made-up calls in each app's own shape."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
n = bad = 0


def ok(what, cond, note=""):
    global n, bad
    n += 1
    if not cond:
        bad += 1
        print("FAIL", what, str(note)[:300])


HOSTS = ("antigravity", "chatgpt", "cursor", "openclaw", "copilot")
ONE = {"openclaw": "skills/jobsor", "copilot": "skills/jobsor", "grokbot": "", "manus": ""}



def ed(host):
    """The folder that holds skills/ and scripts/."""
    return os.path.join(TOP, "editions", host, "jobsor", ONE.get(host, ""))


def shape(host, server, tool, args):
    if host == "antigravity":
        return {"hookEventName": "PreToolUse", "conversationId": "c", "toolCall": {"name": "call_mcp_tool", "args": {
            "ServerName": server, "ToolName": tool, "Arguments": args}}}
    if host == "chatgpt":
        return {"hook_event_name": "PreToolUse", "tool_name": f"mcp__{server}__{tool}", "tool_input": args}
    if host == "openclaw":
        return {"tool_name": f"{server}__{tool}", "tool_input": args}
    if host == "copilot":
        return {"hook_event_name": "PreToolUse", "tool_name": f"{server}-{tool}", "tool_input": args}
    return {"hook_event_name": "preToolUse", "tool_name": f"MCP:{tool}", "tool_input": args, "mcp_server_name": server}


def run(host, what, data, box, hour="11"):
    env = dict(os.environ, HOME=box, JOBSOR_GUARD_DIR=box, JOBSOR_TEST_HOUR=hour)
    r = subprocess.run([sys.executable, "-I", os.path.join(ed(host), "scripts", "host_hook.py"), host, what],
                       input=data if isinstance(data, str) else json.dumps(data), capture_output=True, text=True, env=env)
    return r


def verdict(host, r):
    """(allowed, why) read the way that app reads it."""
    if host == "antigravity":
        o = json.loads(r.stdout) if r.returncode == 0 else {}
        return o.get("decision") != "deny", o.get("reason", "")
    if host == "cursor":
        o = json.loads(r.stdout) if r.returncode == 0 else {}
        return r.returncode != 2 and o.get("permission") != "deny", o.get("agent_message", "")
    return r.returncode != (3 if host == "openclaw" else 2), r.stderr


def permit(host, box):
    """What the send skill does right before a send: these apps give no transcript, so the guard reads the permissions file."""
    row = {"id": "P1", "email": "r@zesty.com", "company": "Zesty", "kind": "first", "type": "Pitch", "job": "J1", "email_label": "published",
           "person_status": "To contact", "job_status": "Found", "company_jobs": [], "messages": [], "company_replied": False}
    return subprocess.run([sys.executable, "-I", os.path.join(ed(host), "skills", "round", "scripts", "jobsor.py"), "can-send"],
                          input=json.dumps({"mode": "send", "cap": 40, "never_contact": [], "today": {"sent": 0}, "sends": [row]}),
                          capture_output=True, text=True, env=dict(os.environ, HOME=box, JOBSOR_TEST_HOUR="11"))


BODY = "Hi Ravi,\nMy resume is attached. Job: https://zesty.com/careers/apm\nThanks"
MAIL = {"to": "r@zesty.com", "subject": "Role at Zesty", "body": BODY, "attachments": [{"filename": "r.pdf", "content": "JVBERi0="}]}
NOFILE = {k: v for k, v in MAIL.items() if k != "attachments"}
for host in HOSTS:
    with tempfile.TemporaryDirectory() as box:
        def go(server, tool, args, hour="11"):
            return verdict(host, run(host, "tool", shape(host, server, tool, args), box, hour))
        sent = lambda: sum(len(open(os.path.join(box, f)).readlines()) for f in os.listdir(box) if f.startswith("sends-"))
        ok(host + " ready is off before the app ran the check", "guard: off" in run(host, "ready", "", box).stdout)
        go("exa", "web_search_exa", {"query": "x"})
        ok(host + " another connector is no proof", "guard: off" in run(host, "ready", "", box).stdout)
        ok(host + " a Gmail read passes", go("gmail", "search_threads", {"query": "x"})[0])
        ok(host + " ready is on after a real call", run(host, "ready", "", box).stdout.strip() == "guard: on")
        a, w = go("gmail", "send_message", MAIL)
        ok(host + " a JOBSOR mail without a permission is refused", not a and "can-send" in w, w)
        for tool, args in (("send_draft", {"draft_id": "r1"}), ("gmail_send_draft", {"draftId": "r1"}), ("send_email", {"draft_id": "r1"}),
                           ("send_draft", {"id": "r1"})):
            a, w = go("gmail", tool, args)
            ok(f"{host} {tool} {args} (a draft nobody can read) is refused", not a and "draft id" in w, w)
        permit(host, box)
        a, w = go("gmail", "send_message", MAIL)
        ok(host + " a good mail passes", a, w)
        ok(host + " and is counted once", sent() == 1, sent())
        a, w = go("gmail", "send_message", MAIL)
        ok(host + " the same mail again is refused", not a and "already sent or tried" in w, w)
        a, w = go("gmail", "send_message", NOFILE)
        ok(host + " no file is refused", not a and "no file is attached" in w, w)
        a, w = go("gmail", "send_message", MAIL, "03")
        ok(host + " 3 AM is refused", not a and "9 AM" in w, w)
        for tool in ("send_email", "gmail_send_email", "send_draft", "reply", "reply_to_email", "forward", "forward_message", "send-email",
                     "send_email_draft", "batch_send", "schedule_send", "create_and_send", "reply_all", "GMAIL_SEND_EMAIL"):
            ok(f"{host} {tool} is judged", not go("codex_apps", tool, MAIL, "03")[0])
        ok(host + " Slack is left alone", go("slack", "send_message", {"channel": "C1", "text": "hi"}, "03")[0])
        ok(host + " making a draft is allowed at night", go("gmail", "create_draft", MAIL, "03")[0])
        ok(host + " LinkedIn read passes", go("gtm-api", "call_tool", {"name": "linkedin.network.list_connections"})[0])
        ok(host + " InMail is refused", not go("gtm-api", "call_tool", {"name": "linkedin.messaging.send_inmail", "arguments": {"text": "x"}})[0])
        ok(host + " LinkedIn request at night is refused", not go("gtm-api", "call_tool", {
            "name": "linkedin.network.send_connection_request", "arguments": {"commit_token": "t"}}, "03")[0])
        ok(host + " an Indeed search with a level word is refused", not go("indeed", "search_jobs", {"search": "entry level product manager"})[0])
        ok(host + " a HiringCafe search is left alone", go("hiringcafe", "search_jobs", {"search": "entry level product manager"})[0])
        ok(host + " an Indeed search passes", go("indeed", "search_jobs", {"search": "product manager"})[0])
        ok(host + " an unreadable send is refused", not verdict(host, run(host, "tool", '{"tool_name": "send_message', box))[0])
        ok(host + " an unreadable other call passes", verdict(host, run(host, "tool", "{oops", box))[0])
        log = [f for f in os.listdir(box) if f.startswith("sends-")][0]
        with open(os.path.join(box, log), "w") as f:
            f.write("x\n" * 100)
        a, w = go("gmail", "send_message", MAIL)
        ok(host + " the 101st mail is refused", not a and "100" in w, w)
        m = os.path.join(box, f"seen-{host}.json")
        d = json.load(open(m))
        json.dump(dict(d, at=d["at"] - 3600), open(m, "w"))
        ok(host + " old proof is off", "guard: off" in run(host, "ready", "", box).stdout)
        json.dump(dict(d, version="0.0.1"), open(m, "w"))
        ok(host + " another version's proof is off", "guard: off" in run(host, "ready", "", box).stdout)
VERSION = json.load(open(os.path.join(TOP, "plugins/jobsor/.claude-plugin/plugin.json")))["version"]
MANIFEST = {"antigravity": ".antigravity-plugin/plugin.json", "chatgpt": ".codex-plugin/plugin.json", "cursor": ".cursor-plugin/plugin.json",
            "openclaw": "openclaw.plugin.json", "copilot": "plugin.json", "grokbot": "version.json", "manus": "version.json"}
for host in MANIFEST:
    top, root = os.path.join(TOP, "editions", host, "jobsor"), ed(host)
    names = [os.path.join(d, f) for d, _, fs in os.walk(top) for f in fs]
    ok(host + " has no test files or caches", not [f for f in names if os.path.basename(f).startswith("test_") or f.endswith(".pyc")])
    ok(host + " version is the Claude version's", json.load(open(os.path.join(top, MANIFEST[host])))["version"] == VERSION)
    skills = os.listdir(os.path.join(root, "skills"))
    ok(host + " has 11 skills", len(skills) == 11)
    page = "GUIDE.md" if host in ONE else "SKILL.md"
    for k in skills:
        t = open(os.path.join(root, "skills", k, page)).read()
        ok(f"{host} {k} starts with its front matter and points to platform.md", re.match(r"---\nname: " + k + r"\n[\s\S]*?\n---\n\n\*\*First read", t))
    pf = open(os.path.join(root, "skills/round/references/platform.md")).read()
    ok(host + " platform page is filled in", not re.search(r"@(APP|HOST)@", pf))
    ok(host + " says how to check the guard, or never to send",
       "do not send anything" in pf and "Never send" in pf if host in ("grokbot", "manus") else f"host_hook.py {host} ready" in pf)
    if host in ONE:
        ok(host + " has exactly one skill", len([f for f in names if f.endswith("SKILL.md")]) == 1)
        main = open(os.path.join(root, "SKILL.md")).read()
        head = re.match(r"---\nname: jobsor\ndescription: (.+)\n---\n", main)
        ok(host + " skill's front matter is valid", head and len(head.group(1)) <= 1024 and ": " not in head.group(1))
        ok(host + " skill lists every page", sorted(re.findall(r"`skills/([a-z-]+)/GUIDE.md`", main)) == sorted(skills))
        ok(host + " no page still names SKILL.md", not [f for f in names if f.endswith("GUIDE.md") and "SKILL.md" in open(f).read()])
    if host in ("grokbot", "manus"):
        ok(host + " has no hook files", not [f for f in names if "guard" in f or "hook" in os.path.basename(f)])
for page in ["README.md"] + [f"editions/{h}/README.md" for h in list(MANIFEST) + ["claude"]]:
    ok(page + " exists", os.path.exists(os.path.join(TOP, page)))
    text = open(os.path.join(TOP, page)).read()
    for link in re.findall(r"\]\(([^)#]+)[^)]*\)", text):
        if not link.startswith("http"):
            ok(f"{page} link {link}", os.path.exists(os.path.join(TOP, os.path.dirname(page), link)))
        elif "/releases/latest/download/" in link:
            ok(f"{page} zip {link}", re.search(r"/jobsor(-(%s))?\.zip$" % "|".join(MANIFEST), link))
for h in list(MANIFEST) + ["claude"]:
    ok("main README links to the guide for " + h, f"(editions/{h}/README.md)" in open(os.path.join(TOP, "README.md")).read())
mk = json.load(open(os.path.join(TOP, ".github/plugin/marketplace.json")))["plugins"][0]
cmk = json.load(open(os.path.join(TOP, ".cursor-plugin/marketplace.json")))["plugins"][0]
ok("Cursor's marketplace points to its version", os.path.exists(os.path.join(TOP, cmk["source"], ".cursor-plugin/plugin.json")))
ok("there is a privacy policy", "jobsor" in open(os.path.join(TOP, "PRIVACY.md")).read().lower())
for h in ("antigravity", "cursor", "openclaw", "copilot"):
    d = os.path.join(TOP, "editions", h, "jobsor")
    readme = open(os.path.join(d, "README.md")).read()
    ok(h + " has its page and pictures", all(os.path.exists(os.path.join(d, "assets", x)) for x in ("icon.png", "logo.png")))
    ok(h + "'s page has nothing left to fill in and links the privacy policy", "@" not in readme and "PRIVACY.md" in readme)
ok("Copilot's marketplace points to its version", mk["version"] == VERSION and os.path.exists(os.path.join(TOP, mk["source"], "plugin.json")))
with tempfile.TemporaryDirectory() as box:
    for name in ("mcp_gmail_send_message", "gmail-send_message", "my-mail-send_email"):
        r = run("copilot", "tool", {"tool_name": name, "tool_input": NOFILE}, box)
        ok(f"copilot {name} is refused with the reason in both forms", r.returncode == 2 and "no file is attached" in r.stderr
           and json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny")
    for name in ("Bash", "Edit", "github-mcp-server-reply_to_comment", "send_to_terminal"):
        ok(f"copilot {name} is left alone", run("copilot", "tool", {"tool_name": name, "tool_input": {"command": "ls", "body": "x"}}, box, "03").returncode == 0)
for host in HOSTS:  # the message check cannot run: nothing is sent from these apps
    for how in ("broken", "missing"):
        with tempfile.TemporaryDirectory() as box:
            copy = os.path.join(box, "plugin")
            shutil.copytree(ed(host), copy)
            check = os.path.join(copy, "skills", "send", "scripts", "check_message.py")
            if how == "broken":
                with open(check, "a") as f:
                    f.write("\n(((\n")
            else:
                os.remove(check)
            r = subprocess.run([sys.executable, "-I", os.path.join(copy, "scripts", "host_hook.py"), host, "tool"],
                               input=json.dumps(shape(host, "gmail", "send_message", MAIL)), capture_output=True, text=True,
                               env=dict(os.environ, HOME=box, JOBSOR_GUARD_DIR=box, JOBSOR_TEST_HOUR="11"))
            ok(f"{host} check {how}: the send is refused", not verdict(host, r)[0], r.stdout + r.stderr)
with tempfile.TemporaryDirectory() as box:
    e = {"toolCall": {"name": "mcp_gmail_send_message", "args": json.dumps(NOFILE)}}
    ok("antigravity direct tool name is judged", not verdict("antigravity", run("antigravity", "tool", e, box))[0])
# Antigravity's Gmail is a terminal command: a send through it is judged like a connector's, other commands are left alone.
with tempfile.TemporaryDirectory() as box:
    pdf, txt = os.path.join(box, "Asha_Resume.pdf"), os.path.join(box, "m.txt")
    open(pdf, "w").write("%PDF-1.4"), open(txt, "w").write(BODY)
    def cli(line, hour="11", cwd=box):
        e = {"toolCall": {"name": "run_command", "args": {"CommandLine": line, "Cwd": cwd}}}
        return verdict("antigravity", run("antigravity", "tool", e, box, hour))
    is_on = lambda: run("antigravity", "ready", "", box).stdout.strip() == "guard: on"
    for line in ("ls -la", "python3 send.py --reply x", "echo 'send the mail; reply'", "git commit -m 'it's broken send'"):
        ok("antigravity command left alone: " + line, cli(line, "03")[0])
    ok("other commands are no proof", not is_on())
    ok("gmail read passes", cli('gmail readonly search "newer_than:1d send" --max 5', "03")[0])
    ok("gmail read is the proof", is_on())
    ok("gmail draft passes", cli(f'gmail mutate create-draft --to r@zesty.com --subject "send" --body-file {txt} --file {pdf}', "03")[0])
    good = f'AGY_ACCOUNT=me@example.com gmail mutate send-with-attachment --to r@zesty.com --subject "Role at Zesty" --body-file {txt} --file {pdf}'
    a, w = cli(good)
    ok("gmail send without a permission is refused", not a and "can-send" in w, w)
    permit("antigravity", box)
    for what, line, why in (
            ("no file", good.split(" --file")[0], "no file is attached"), ("a draft id", "gmail mutate send-draft r1", "draft id"),
            ("a cc", good + " --cc b@zesty.com", "one recipient"), ("two commands", "cd /tmp && " + good, "one plain command"),
            ("a pipe", good + " | cat", "one plain command"), ("a second line", good + "\n" + good, "one plain command"),
            ("a variable", good.replace("r@zesty.com", '"$TO"'), "variables"), ("inside bash", f"bash -c '{good}'", "another command"),
            ("an unknown flag", good + " --later 5", "not known"), ("a missing body file", good.replace("m.txt", "no.txt"), "body-file"),
            ("a missing attachment", good.replace("Asha_", "No_"), "not found"), ("open quotes", good + ' "x', "quotes")):
        a, w = cli(line)
        ok("gmail send refused: " + what, not a and why in w, w)
    a, w = cli(good, "03")
    ok("gmail send at 3 AM is refused", not a and "9 AM" in w, w)
    a, w = cli(good.replace(box + "/", "").replace("mutate ", ""))
    ok("gmail send with a permission passes (short paths, old form)", a, w)
    a, w = cli(good)
    ok("the same gmail send again is refused", not a and "already sent or tried" in w, w)
    hook = os.path.join(ed("antigravity"), "scripts", "host_hook.py")
    a, w = cli(f"python3 -I {hook} antigravity ready")
    ok("the running check answers ready itself", not a and w.startswith("guard: on"), w)
with tempfile.TemporaryDirectory() as box, tempfile.TemporaryDirectory() as work:
    # Antigravity locks ~/.jobsor for commands: the permission is then kept in the folder the command runs in, and the hook finds it there.
    work = os.path.realpath(work)
    pdf, txt = os.path.join(work, "Asha_Resume.pdf"), os.path.join(work, "m.txt")
    open(pdf, "w").write("%PDF-1.4"), open(txt, "w").write(BODY)
    open(os.path.join(box, ".jobsor"), "w").close()  # a file where the folder should be: nothing can be written there
    here = os.getcwd()
    os.chdir(work)
    p = permit("antigravity", box)
    os.chdir(here)
    os.remove(os.path.join(box, ".jobsor"))
    ok("can-send works with ~/.jobsor locked", p.returncode == 0 and os.path.isfile(os.path.join(work, ".jobsor", "permissions.jsonl")), p.stdout)
    line = f'gmail mutate send-with-attachment --to r@zesty.com --subject "Role at Zesty" --body-file {txt} --file {pdf}'
    send = lambda cwd: verdict("antigravity", run("antigravity", "tool", {"toolCall": {"name": "run_command", "args": {"CommandLine": line, "Cwd": cwd}}}, box))
    ok("a permission in another folder does not count", not send(box)[0])
    a, w = send(work)
    ok("the hook finds the permission in the work folder", a, w)
    a, w = send(work)
    ok("and it works only once", not a and "already sent or tried" in w, w)
# Cursor: every connector call matches exactly one of the two entries, so a send is never counted twice.
mm = [h["matcher"] for h in json.load(open(os.path.join(ed("cursor"), "hooks/hooks.json")))["hooks"]["preToolUse"]]
for t in ("search_threads", "send_message", "reply", "gmail_send_email", "call_tool", "create_draft", "firecrawl_search"):
    ok("cursor one matcher for " + t, sum(bool(re.search(m, "MCP:" + t)) for m in mm) == 1)
r = subprocess.run([sys.executable, "-B", os.path.join(TOP, "tools", "build_editions.py"), "--check"], capture_output=True, text=True)
ok("editions are up to date with plugins/jobsor", r.returncode == 0, r.stdout)
if len(sys.argv) > 1:
    import jsonschema
    def valid(schema, path):
        try:
            jsonschema.validate(json.load(open(path)), json.load(open(os.path.join(sys.argv[1], schema))))
            return ""
        except jsonschema.ValidationError as x:
            return x.message
    for schema, f in (("ap_plugin.json", "plugin.json"), ("ap_mcp.json", "mcp.json")):
        if os.path.exists(os.path.join(sys.argv[1], schema)):
            e = valid(schema, os.path.join(TOP, "editions/copilot/jobsor", f))
            ok("Agent Plugins schema for " + f, not e, e)
    e = valid("s_ag.json", os.path.join(ed("antigravity"), ".antigravity-plugin/plugin.json"))
    ok("Antigravity's own manifest schema", not e, e)
print(f"{n - bad} of {n} passed")
sys.exit(1 if bad else 0)
