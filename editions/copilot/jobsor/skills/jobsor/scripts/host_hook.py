#!/usr/bin/env python3
"""Runs JOBSOR's own guards (send-guard.sh, linkedin-guard.sh) inside another app (HOSTS below).

  python3 -I host_hook.py <host> tool    before a tool call: JSON on stdin, the app's own answer on stdout
  python3 -I host_hook.py <host> ready                         prints "guard: on" or "guard: off (why)" for the send skill

It runs before every connector call, so the Gmail search that starts a round already proves the app runs it; "ready" reads that proof.

Each app names tools and answers hooks differently. This file turns the call into the shape the guards read ({tool_name, tool_input}) and
turns their answer (exit 2 + stderr) into the app's. A send that cannot be checked is refused; any other tool is never touched. These apps give no transcript, so the permission a JOBSOR
email needs (jobsor.py can-send) is looked up in ~/.jobsor/permissions.jsonl.
"""
import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("JOBSOR_GUARD_DIR") or os.path.join(os.path.expanduser("~"), ".jobsor", "guard")
HOSTS = ("antigravity", "chatgpt", "cursor", "openclaw", "copilot")
FRESH = 30 * 60  # the proof must come from this run
KINDS = [
    ("send_draft", r"send_drafts?$"),
    ("send_message", r"(?:send_(?:e?mails?|messages?|gmail_message|email_draft)|batch_send|schedule_send|create_and_send)$"),
    ("reply", r"reply(?:_all|_to_\w+)?$"),
    ("forward", r"forward(?:_\w+)?$"),
]


def as_dict(v):
    if isinstance(v, str):
        try:
            v = json.loads(v)
        except ValueError:
            return {"text": v}
    return v if isinstance(v, dict) else {}


def call_of(d):
    """(server, tool, input) of the tool call, whatever the app calls its fields."""
    tc = d.get("toolCall")
    if isinstance(tc, dict):  # Antigravity
        name, args = str(tc.get("name", "")), as_dict(tc.get("args"))
        if name == "call_mcp_tool":
            return str(args.get("ServerName", "")), str(args.get("ToolName", "")), as_dict(args.get("Arguments"))
        return "", name, args
    name, args = str(d.get("tool_name", "")), as_dict(d.get("tool_input"))
    if name.startswith("mcp__"):  # Codex: mcp__server__tool
        parts = name.split("__")
        return "__".join(parts[1:-1]), parts[-1], args
    server, tool = str(d.get("mcp_server_name", "")), name.split(":", 1)[-1]  # Cursor: MCP:tool
    if not server and "__" in tool:  # OpenClaw: server__tool
        server, tool = tool.split("__", 1)
    return server, tool, args  # Copilot: server-tool or mcp_server_tool, judged by how the name ends


MAIL_KEYS = {"subject", "draftid", "messageid", "threadid", "replythreadid", "replytomessageid", "htmlbody", "cc", "bcc"}
TO_KEYS = {"to", "recipient", "recipients", "toemail", "recipientemail"}


def is_mail(server, tool, args):
    """False for a send in another kind of app (Slack and others): JOBSOR's email rules are not for those. Judged by field names."""
    fields = {str(k).lower().replace("_", "").replace("-", ""): v for k, v in args.items()}
    if set(fields) & {"channel", "channelid", "chatid"}:
        return False
    if "mail" in (server + tool).lower() or set(fields) & MAIL_KEYS:
        return True
    return any(re.search(r"[^\s@]+@[^\s@]+\.[a-zA-Z]{2,}", str(fields[k])) for k in TO_KEYS & set(fields))


def guard_for(server, tool, args):
    t = tool.lower().replace("-", "_")
    if re.search(r"(?:^|_)call_tool$", t) and (not server or "gtm" in server.lower()):
        return "linkedin-guard.sh", "mcp__gtm-api__call_tool"
    for kind, rx in KINDS:
        if re.search(r"(?:^|[_.])" + rx, t) and is_mail(server, tool, args):
            return "send-guard.sh", "mcp__gmail__" + kind
    if re.search(r"(?:^|_)search_jobs$", t):
        return "indeed", "mcp__indeed__search_jobs"
    return None, None


def check(d):
    """None = go ahead, else why not."""
    server, tool, args = call_of(d)
    guard, name = guard_for(server, tool, args)
    if not guard:
        return None
    cmd = [sys.executable, "-I", os.path.join(ROOT, "skills", "round", "scripts", "jobsor.py"), "indeed-hook"] if guard == "indeed" \
        else ["bash", os.path.join(ROOT, "scripts", guard)]
    # STRICT: when the message check cannot run, nothing is sent from here.
    env = dict(os.environ, CLAUDE_PLUGIN_ROOT=ROOT, CLAUDE_PLUGIN_DATA=DATA, JOBSOR_STRICT="1")
    try:
        r = subprocess.run(cmd, input=json.dumps({"tool_name": name, "tool_input": args}), capture_output=True, text=True, env=env,
                           timeout=20)
    except Exception:
        return None if guard == "indeed" else "JOBSOR could not check this message, so it is not sent. Leave it as a draft."
    if r.returncode == 0:
        return None
    if r.returncode == 2:
        return r.stderr.strip() or "JOBSOR refused this message."
    return None if guard == "indeed" else "JOBSOR could not check this message, so it is not sent. Leave it as a draft."


def answer(host, why):
    if host == "antigravity":  # always exit 0: any other code counts as "no opinion" there
        print(json.dumps({"decision": "deny", "reason": why} if why else {}))
        return 0
    if host == "cursor":
        print(json.dumps({"permission": "deny", "user_message": why, "agent_message": why} if why else {"permission": "allow"}))
        return 0
    if why:
        if host == "copilot":  # exit 2 refuses in VS Code and in the CLI; the JSON carries the reason to the CLI
            deny = {"permissionDecision": "deny", "permissionDecisionReason": why}
            print(json.dumps(dict(deny, hookSpecificOutput=dict(deny, hookEventName="PreToolUse"))))
        print(why, file=sys.stderr)
        return 3 if host == "openclaw" else 2  # 2 is also Python's own code for a missing file, and OpenClaw must tell them apart
    return 0


def version():
    for p in ("version.json", ".antigravity-plugin/plugin.json", ".codex-plugin/plugin.json", ".cursor-plugin/plugin.json"):
        try:
            with open(os.path.join(ROOT, p), encoding="utf-8") as f:
                return json.load(f)["version"]
        except (OSError, ValueError, KeyError):
            pass
    return ""


def mark_file(host):
    return os.path.join(DATA, "seen-%s.json" % host)


def is_mail_call(raw):
    """Only a call to the mail connector counts as proof: an app may check some connectors and not others."""
    try:
        server, tool, _ = call_of(json.loads(raw))
    except Exception:
        return False
    return "mail" in (server + tool).lower() or re.search(r"threads|drafts", tool.lower()) is not None


def prove(host):
    try:
        os.makedirs(DATA, exist_ok=True)
        with open(mark_file(host), "w", encoding="utf-8") as f:
            json.dump({"at": time.time(), "version": version()}, f)
    except OSError:
        pass


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in HOSTS or sys.argv[2] not in ("tool", "ready"):
        print(__doc__, file=sys.stderr)
        return 1
    host, what = sys.argv[1:]
    if what == "ready":
        try:
            with open(mark_file(host), encoding="utf-8") as f:
                m = json.load(f)
            if m.get("version") != version():
                print("guard: off (it last ran for another JOBSOR version)")
            elif time.time() - m["at"] > FRESH:
                print("guard: off (it has not run in the last 30 minutes)")
            else:
                print("guard: on")
        except (OSError, ValueError, KeyError, TypeError):
            print("guard: off (this app has not run JOBSOR's safety check yet)")
        return 0
    raw = sys.stdin.read()
    if is_mail_call(raw):
        prove(host)
    try:
        why = check(json.loads(raw))
    except Exception:
        # Unreadable call: refuse only what looks like a send, never the user's other tools.
        why = "JOBSOR could not read this call, so it is not sent." if re.search(r"(?i)send|reply|forward|call_tool", raw[:4000]) else None
    return answer(host, why)


if __name__ == "__main__":
    sys.exit(main())
