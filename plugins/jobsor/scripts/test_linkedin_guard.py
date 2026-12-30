#!/usr/bin/env python3
"""Tests for linkedin-guard.sh and linkedin_action.py. Run: python3 -I test_linkedin_guard.py
No network, no real LinkedIn: fake tool calls on stdin, a temporary data folder, JOBSOR_TEST_HOUR for the clock."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GUARD = os.path.join(HERE, "linkedin-guard.sh")
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import linkedin_action as la  # noqa: E402

N = 0


def eq(a, b, msg=""):
    global N
    assert a == b, (a, b, msg)
    N += 1


# ---- the classifier ----
K = lambda name, confirm=False: la.classify(name, confirm)[0]
for name in ("get_conversations", "linkedin.messaging.list_chats", "search_people", "get_profile", "list_sent_invitations",
             "get_pending_invitations", "getConnections", "check_invitation_status", "get_inmail_credits", "get_post", "fetch_comments",
             "linkedin.network.get_connections", "list_messages", "get_message_thread", "view_profile"):
    eq(K(name), "read", name)
for name in ("send_connection_request", "linkedin.network.send_invitation", "invite_to_connect", "connect", "sendConnectionRequest",
             "linkedin.network.send_request", "create_invitation", "invite_person_with_note"):
    eq(K(name), "connect", name)
for name in ("send_message", "linkedin.messaging.send_message", "reply_to_chat", "send_followup", "send_follow_up", "sendMessage",
             "start_conversation", "linkedin.messaging.send", "message_person", "send_dm"):
    eq(K(name), "message", name)
for name in ("withdraw_invitation", "cancel_connection_request", "linkedin.network.withdraw_request"):
    eq(K(name), "withdraw", name)
for name in ("send_inmail", "linkedin.messaging.send_inmail", "create_post", "publish_post", "comment_on_post", "add_comment", "react_to_post",
             "like_post", "endorse_skill", "create_endorsement", "repost", "share_post", "follow_company", "accept_invitation",
             "create_article"):
    eq(K(name), "forbidden", name)
for name in ("update_profile", "delete_message", "remove_connection", "edit_headline", "send_something", "create_note", "upload_file"):
    eq(K(name), "unknown-send", name)
eq(K("profile_overview"), "read", "unknown read-like names pass")
eq(K("confirm", True), "unclassified-confirm")
eq(K("", True), "unclassified-confirm")
eq(K("commit", True), "unclassified-confirm")
eq(K("send_message", True), "message")
eq(la.tokens_of("sendConnectionRequest"), ["send", "connection", "request"])
eq(la.tokens_of("send_follow-up"), ["send", "followup"])
eq(la.action_name({"name": "send_message", "arguments": {"name": "John"}}), "send_message")
eq(la.action_name({"arguments": {"name": "linkedin.messaging.send_message", "arguments": {}}}), "linkedin.messaging.send_message")
eq(la.action_name({"name": "John Smith", "tool": "send_message"}), "send_message")
eq(la.action_name("nope"), "")


# ---- the guard ----
def call(name, text=None, token=None, key="message", nested=True):
    ti = {"name": name, "arguments": {"profile": "https://www.linkedin.com/in/ravi"}}
    if text is not None:
        ti["arguments"][key] = text
    if token:
        ti["arguments"]["commit_token"] = token
    if not nested:
        ti["arguments"]["name"] = name
        ti.pop("name")
    return {"tool_name": "mcp__plugin_jobsor_gtm-api__call_tool", "tool_input": ti}


def guard(data, data_dir, hour="10"):
    env = {k: v for k, v in os.environ.items() if not k.startswith("JOBSOR_")}
    env.update(CLAUDE_PLUGIN_ROOT=ROOT, CLAUDE_PLUGIN_DATA=data_dir, JOBSOR_TEST_HOUR=hour)
    r = subprocess.run(["bash", GUARD], input=json.dumps(data), capture_output=True, text=True, env=env)
    return r.returncode, r.stderr


def logs(data_dir):
    out = {}
    for f in os.listdir(data_dir):
        if f.startswith("li-"):
            out[f.split("-")[1]] = len(open(os.path.join(data_dir, f)).read().splitlines())
    return out


OK_MSG = "Hi Ravi, I saw the Zesty APM role: https://zesty.example/jobs/1. Happy to share my resume. Can we have a quick chat?"
D = tempfile.mkdtemp()
# reads pass, at any hour
c, _ = guard(call("get_conversations"), D, "3")
eq(c, 0)
c, _ = guard(call("list_sent_invitations"), D, "23")
eq(c, 0)
c, _ = guard(call("withdraw_invitation", token="abc"), D, "10")
eq(c, 0)
eq(logs(D), {}, "reads and withdrawals count nothing")
# a send at night is refused, preview and confirm
for h in ("0", "3", "8"):
    c, e = guard(call("send_connection_request"), D, h)
    eq((c, "9 AM" in e), (2, True), h)
    c, e = guard(call("send_message", OK_MSG), D, h)
    eq(c, 2, h)
c, _ = guard(call("send_message", OK_MSG, token="t1"), D, "8")
eq(c, 2)
eq(logs(D), {})
# in the day: a preview passes and counts nothing; the confirm counts once
c, _ = guard(call("send_connection_request"), D, "9")
eq(c, 0)
eq(logs(D), {})
c, _ = guard(call("send_connection_request", token="t1"), D, "9")
eq(c, 0)
eq(logs(D), {"req": 1})
c, _ = guard(call("send_message", OK_MSG), D, "10")
eq(c, 0)
eq(logs(D), {"req": 1})
c, _ = guard(call("send_message", OK_MSG, token="t2"), D, "10")
eq(c, 0)
eq(logs(D), {"req": 1, "msg": 1})
# caps: 5 requests, 10 messages in an India day
D2 = tempfile.mkdtemp()
for i in range(5):
    c, _ = guard(call("send_connection_request", token="t%d" % i), D2, "11")
    eq(c, 0, i)
c, e = guard(call("send_connection_request"), D2, "11")
eq((c, "5 connection requests" in e and "email" in e), (2, True))
c, e = guard(call("send_connection_request", token="t9"), D2, "11")
eq(c, 2)
eq(logs(D2), {"req": 5})
c, _ = guard(call("send_message", OK_MSG, token="m0"), D2, "11")
eq(c, 0, "the message cap is separate")
for i in range(1, 10):
    c, _ = guard(call("send_message", OK_MSG, token="m%d" % i), D2, "11")
    eq(c, 0, i)
c, e = guard(call("send_message", OK_MSG), D2, "11")
eq((c, "10 LinkedIn messages" in e), (2, True))
c, e = guard(call("send_follow_up", "Hi Ravi,\nFollowing up on my previous message. Please let me know if this aligns with you.", token="f1"), D2, "11")
eq(c, 2, "follow-ups count as messages")
eq(logs(D2), {"req": 5, "msg": 10})
# InMail, posts, comments, reactions, endorsements are refused at any hour
D3 = tempfile.mkdtemp()
for name in ("send_inmail", "linkedin.messaging.send_inmail", "create_post", "comment_on_post", "react_to_post", "endorse_skill",
             "follow_company", "accept_invitation"):
    c, e = guard(call(name, "Hi"), D3, "12")
    eq((c, "JOBSOR" in e), (2, True), name)
c, e = guard(call("send_something_new", "Hi"), D3, "12")
eq(c, 2, "unknown action that sends is refused")
c, e = guard(call("update_profile"), D3, "12")
eq(c, 2)
c, e = guard(call("confirm", token="zzz"), D3, "12")
eq((c, "same action name" in e), (2, True), "a confirm that does not say what it sends")
c, _ = guard(call("profile_overview"), D3, "12")
eq(c, 0, "unknown read-like names pass")
eq(logs(D3), {})
# the message check: banned phrase, placeholder, resume attached, too long, a connect note over 300 characters
D4 = tempfile.mkdtemp()
c, e = guard(call("send_message", "Hi Ravi, great post. " + OK_MSG), D4, "13")
eq((c, "banned phrase" in e), (2, True))
c, e = guard(call("send_message", "Hi {first_name}, " + OK_MSG), D4, "13")
eq((c, "placeholder" in e), (2, True))
c, e = guard(call("send_message", "Hi Ravi, my resume is attached. https://zesty.example/jobs/1"), D4, "13")
eq((c, "no file goes on LinkedIn" in e), (2, True))
c, e = guard(call("send_message", "Hi Ravi, " + "x" * 600), D4, "13")
eq((c, "too long" in e), (2, True))
c, e = guard(call("send_connection_request", "x" * 301, key="note"), D4, "13")
eq((c, "at most 300" in e), (2, True))
c, _ = guard(call("send_connection_request", "Hi Ravi, I'm Asha. Interested in the APM role at Zesty.", key="note", token="n1"), D4, "13")
eq(c, 0)
c, _ = guard(call("send_connection_request"), D4, "13")
eq(c, 0, "a connection request with no note is fine")
c, _ = guard(call("send_message", nested=False, text=OK_MSG), D4, "13")
eq(c, 0, "the name inside arguments is read too")
eq(logs(D4), {"req": 1})
# garbage in: never crashes, never blocks a read
c, _ = guard({"tool_input": "oops"}, D4, "13")
eq(c, 0)
r = subprocess.run(["bash", GUARD], input="not json", capture_output=True, text=True,
                   env=dict(os.environ, CLAUDE_PLUGIN_ROOT=ROOT, CLAUDE_PLUGIN_DATA=D4, JOBSOR_TEST_HOUR="13"))
eq(r.returncode, 0)

# ---- 0.2.66: InMail in any spelling, bulk and group sends, one recipient, locked counts, fail closed ----
D5 = tempfile.mkdtemp()
for name in ("sendInMail", "sendInMailMessage", "send_in_mail_message", "invite_to_event", "broadcast_message", "bulk_send_message",
             "send_group_message", "send_bulk_connection_requests"):
    eq(guard(call(name, "Hi", token="t"), D5, "12")[0], 2, name)


def args(name, extra, token="t"):
    d = call(name, OK_MSG, token=token)
    d["tool_input"]["arguments"].update(extra)
    return d


for extra in ({"message_type": "INMAIL"}, {"inmail": True}, {"api": "x", "type": "in_mail"}, {"recipients": ["a", "b"]},
              {"attendees_ids": ["a", "b"]}, {"to": "a, b"}, {"profile_urls": ["x", "y"]}):
    eq(guard(args("send_message", extra), D5, "12")[0], 2, extra)
eq(guard(args("send_message", {"inmail": False, "recipients": ["a"]}), D5, "12")[0], 0, "one recipient, inmail false")
eq(logs(D5), {"msg": 1})
for key in ("message_text", "msg", "messageBody"):
    eq(guard(call("send_message", "Hi {first_name}", key=key), D5, "12")[0], 2, key)
    eq(guard(call("send_message", "a" * 900, key=key), D5, "12")[0], 2, key)
eq(guard(call("search_people", token="tok"), D5, "12")[0], 2, "a confirm under a read's name")
eq(guard({"tool_name": "mcp__gtm__call_tool", "tool_input": {"toolName": "send_message", "arguments": {}}}, D5, "3")[0], 2, "toolName")
# other connectors' call_tool is left alone, at any hour; a uuid connector is judged by what is in the call
other = {"tool_name": "mcp__abc__call_tool", "tool_input": {"name": "send_sms", "arguments": {"text": "hi"}}}
eq(guard(other, D5, "3")[0], 0, "not LinkedIn")
eq(guard({"tool_name": "mcp__abc__call_tool", "tool_input": {"name": "linkedin.messaging.send_message", "arguments": {}}}, D5, "3")[0], 2)
eq(guard(dict(other, transcript_path="/x/linkedin/t.jsonl", cwd="/x/linkedin"), D5, "3")[0], 0, "folder names do not count")
# 30 parallel confirms at cap - 1: one passes
for name, kind, cap in (("send_connection_request", "req", 5), ("send_message", "msg", 10)):
    D6 = tempfile.mkdtemp()
    for i in range(cap - 1):
        guard(call(name, "Hi Ravi", token="a%d" % i), D6, "11")
    with ThreadPoolExecutor(30) as ex:
        codes = list(ex.map(lambda i: guard(call(name, "Hi Ravi", token="b%d" % i), D6, "11")[0], range(30)))
    eq((codes.count(0), logs(D6)[kind]), (1, cap), "race " + name)
# broken or missing checks: reads pass, everything else is refused
D7 = tempfile.mkdtemp()
NOPY = os.path.join(D7, "nopy")
os.makedirs(NOPY)
for tool in ("bash", "cat", "date", "mkdir", "wc", "tr", "find", "grep", "sed", "cut"):
    os.symlink(shutil.which(tool), os.path.join(NOPY, tool))


def broken_copy(path):
    d = os.path.join(tempfile.mkdtemp(), "p")
    shutil.copytree(ROOT, d, ignore=shutil.ignore_patterns("__pycache__"))
    with open(os.path.join(d, path), "a") as f:
        f.write("\n(((\n")
    return d


def broken(data, root=ROOT, path=None, hour="12"):
    env = dict(os.environ, CLAUDE_PLUGIN_ROOT=root, CLAUDE_PLUGIN_DATA=D7, JOBSOR_TEST_HOUR=hour)
    if path:
        env["PATH"] = path
    return subprocess.run(["bash", GUARD], input=json.dumps(data), capture_output=True, text=True, env=env).returncode


for how in ({"path": NOPY}, {"root": broken_copy("scripts/linkedin_action.py")}, {"root": "/nonexistent"}):
    for name in ("send_message", "send_inmail", "create_post", "react_to_post", "withdraw_and_send", "update_profile"):
        eq(broken(call(name, "Hi"), **how), 2, (how, name))
    for name in ("get_conversations", "linkedin.messaging.list_chats", "search_people"):
        eq(broken(call(name), **how), 0, (how, name))
    eq(broken(call("search_people", token="t"), **how), 2, how)
    eq(broken(other, **how), 0, how)
for part in ("skills/send/scripts/check_message.py", "skills/round/scripts/jobsor.py"):
    root = broken_copy(part)
    eq(broken(call("send_message", "Hi {first_name}", token="t"), root=root), 2, part)
    eq(broken(call("get_conversations"), root=root), 0, part)
print("ok %d tests" % N)
