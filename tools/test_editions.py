"""Tests for the Antigravity, ChatGPT and Cursor versions: python3 -B tools/test_editions.py [folder with saved schemas]
Nothing is sent: only the check that runs before a send is started, with made-up calls in each app's own shape."""
import json
import os
import re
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


def ed(host):
    return os.path.join(TOP, "editions", host, "jobsor")


def shape(host, server, tool, args):
    if host == "antigravity":
        return {"hookEventName": "PreToolUse", "conversationId": "c", "toolCall": {"name": "call_mcp_tool", "args": {
            "ServerName": server, "ToolName": tool, "Arguments": args}}}
    if host == "chatgpt":
        return {"hook_event_name": "PreToolUse", "tool_name": f"mcp__{server}__{tool}", "tool_input": args}
    return {"hook_event_name": "preToolUse", "tool_name": f"MCP:{tool}", "tool_input": args, "mcp_server_name": server}


def run(host, what, data, box, hour="11"):
    env = dict(os.environ, JOBSOR_GUARD_DIR=box, JOBSOR_TEST_HOUR=hour)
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
    return r.returncode != 2, r.stderr


BODY = "Hi Ravi,\nMy resume is attached. Job: https://zesty.com/careers/apm\nThanks"
MAIL = {"to": "r@zesty.com", "subject": "Role at Zesty", "body": BODY, "attachments": [{"filename": "r.pdf", "content": "JVBERi0="}]}
NOFILE = {k: v for k, v in MAIL.items() if k != "attachments"}
for host in ("antigravity", "chatgpt", "cursor"):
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
        ok(host + " a good mail passes", a, w)
        ok(host + " and is counted once", sent() == 1, sent())
        a, w = go("gmail", "send_message", NOFILE)
        ok(host + " no file is refused", not a and "no file is attached" in w, w)
        a, w = go("gmail", "send_message", MAIL, "03")
        ok(host + " 3 AM is refused", not a and "9 AM" in w, w)
        for tool in ("send_email", "gmail_send_email", "send_draft", "reply", "reply_to_email", "forward", "forward_message", "send-email"):
            ok(f"{host} {tool} is judged", not go("codex_apps", tool, MAIL, "03")[0])
        ok(host + " Slack is left alone", go("slack", "send_message", {"channel": "C1", "text": "hi"}, "03")[0])
        ok(host + " making a draft is allowed at night", go("gmail", "create_draft", MAIL, "03")[0])
        ok(host + " LinkedIn read passes", go("gtm-api", "call_tool", {"name": "linkedin.network.list_connections"})[0])
        ok(host + " InMail is refused", not go("gtm-api", "call_tool", {"name": "linkedin.messaging.send_inmail", "arguments": {"text": "x"}})[0])
        ok(host + " LinkedIn request at night is refused", not go("gtm-api", "call_tool", {
            "name": "linkedin.network.send_connection_request", "arguments": {"commit_token": "t"}}, "03")[0])
        ok(host + " an Indeed search with a level word is refused", not go("indeed", "search_jobs", {"search": "entry level product manager"})[0])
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
    # Antigravity's eager name form, and arguments given as text
    root = ed(host)
    names = [f for d, _, fs in os.walk(root) for f in fs]
    ok(host + " has no test files or caches", not [f for f in names if f.startswith("test_") or f.endswith(".pyc")])
    man = json.load(open(os.path.join(root, {"antigravity": ".antigravity-plugin", "chatgpt": ".codex-plugin", "cursor": ".cursor-plugin"}[host],
                                      "plugin.json")))
    ok(host + " version is the Claude version's", man["version"] == json.load(open(os.path.join(TOP, "plugins/jobsor/.claude-plugin/plugin.json")))["version"])
    ok(host + " has 11 skills", len(os.listdir(os.path.join(root, "skills"))) == 11)
    for s in os.listdir(os.path.join(root, "skills")):
        t = open(os.path.join(root, "skills", s, "SKILL.md")).read()
        ok(f"{host} {s} starts with its front matter and points to platform.md", re.match(r"---\nname: " + s + r"\n[\s\S]*?\n---\n\n\*\*First read", t))
    pf = open(os.path.join(root, "skills/round/references/platform.md")).read()
    ok(host + " platform page is filled in", "@" not in re.sub(r"jobsor@jobsor", "", pf) and f"host_hook.py {host} ready" in pf)
with tempfile.TemporaryDirectory() as box:
    e = {"toolCall": {"name": "mcp_gmail_send_message", "args": json.dumps(NOFILE)}}
    ok("antigravity direct tool name is judged", not verdict("antigravity", run("antigravity", "tool", e, box))[0])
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
    e = valid("s_ag.json", os.path.join(ed("antigravity"), ".antigravity-plugin/plugin.json"))
    ok("Antigravity's own manifest schema", not e, e)
print(f"{n - bad} of {n} passed")
sys.exit(1 if bad else 0)
