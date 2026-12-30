#!/usr/bin/env python3
"""JOBSOR: what is this gtm-api call doing? Plain Python 3, no network, nothing written.

Reads a PreToolUse tool call's JSON on stdin and prints one line: KIND<TAB>CONFIRM<TAB>WHY
KIND: read (lets through) | withdraw (allowed, not counted) | connect | message (a send: the guard counts and checks it) |
      forbidden (InMail, bulk, group or event sends, more than one recipient, post, comment, reaction, endorsement, follow ...: JOBSOR never does these) |
      unknown-send (a write the guard does not know) | unclassified-confirm (a confirm whose action cannot be told).
CONFIRM: yes when the call carries a commit_token (the confirm step of a preview-then-confirm send), else no.
The action is judged from its name (never from message text), by words: get, list, search ... are reads. A send is also refused when a
field asks for InMail or names more than one person.
With --texts it prints instead one JSON line per message text in the call, in the shape check_message.py --hook reads.
"""
import json
import re
import sys

READ = {"get", "list", "search", "find", "read", "fetch", "view", "show", "check", "lookup", "count", "status", "describe", "retrieve",
        "query", "export", "inbox", "sync"}
ACTIVE_SEND = {"send", "create", "submit", "invite", "publish", "compose", "reply", "respond"}
STRICT = ACTIVE_SEND | {"post", "connect", "comment", "react", "endorse", "share", "repost", "like", "follow"}
FORBIDDEN = {"inmail", "comment", "comments", "react", "reaction", "reactions", "like", "likes", "endorse", "endorsement", "endorsements",
             "repost", "share", "publish", "post", "posts", "article", "poll", "recommend", "recommendation", "follow", "unfollow",
             "accept", "decline", "ignore"}
CONNECT = {"invite", "invitation", "invitations", "connect"}
CONNECT_WEAK = {"connection", "connections", "request", "requests", "network"}
MESSAGE = {"message", "messages", "dm", "chat", "messaging", "conversation", "conversations", "reply", "respond", "followup"}
WITHDRAW = {"withdraw", "cancel", "revoke", "rescind"}
BULK = {"bulk", "broadcast", "group", "groups", "event", "events", "mass", "batch", "campaign", "sequence"}
TO_KEYS = {"to", "profiles", "profileurls", "profileids", "publicids", "usernames", "urls", "linkedinurls", "userids", "memberids",
           "providerids", "people", "users"}
TEXT_KEYS = ("message", "msg", "note", "text", "body", "content")
DESTRUCTIVE = {"delete", "remove", "update", "edit", "set", "archive", "mute", "mark", "block", "report", "upload", "write", "add"}


def tokens_of(name):
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", str(name))
    t = [x for x in re.split(r"[^A-Za-z0-9]+", s.lower()) if x]
    out, i = [], 0
    while i < len(t):
        if t[i] == "follow" and i + 1 < len(t) and t[i + 1] == "up":
            out.append("followup")
            i += 2
        else:
            out.append(t[i])
            i += 1
    return out


def has_key(node, key):
    if isinstance(node, dict):
        for k, v in node.items():
            if str(k).lower() == key and v:
                return True
            if has_key(v, key):
                return True
    elif isinstance(node, list):
        return any(has_key(v, key) for v in node)
    return False


def pairs(node):
    """Every (key, value) in the call, the key lower-case without _ and -."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield re.sub(r"[_-]", "", str(k).lower()), v
            yield from pairs(v)
    elif isinstance(node, list):
        for v in node:
            yield from pairs(v)


def field_problem(ti):
    for k, v in pairs(ti):
        if "inmail" in k and v and str(v).strip().lower() not in ("false", "no", "0"):
            return "InMail"
        if (k.endswith("type") or k in ("kind", "channel", "via", "mode")) and isinstance(v, str) and "inmail" in re.sub(r"[_ -]", "", v.lower()):
            return "InMail"
        if k in TO_KEYS or "recipient" in k or "attendee" in k:
            many = v if isinstance(v, list) else [x for x in str(v).split(",") if x.strip()] if isinstance(v, str) else []
            if len(many) > 1:
                return "more than one recipient in one call"
    return ""


def action_name(ti):
    if not isinstance(ti, dict):
        return ""
    looks = lambda v: isinstance(v, str) and re.fullmatch(r"[A-Za-z0-9_.:/\-]+", v.strip() or " ") is not None
    keys = ("name", "tool", "tool_name", "action", "toolName", "actionName", "action_name")
    cands = [ti.get(k) for k in keys]
    args = ti.get("arguments")
    if isinstance(args, dict):
        cands += [args.get(k) for k in keys]
    for c in cands:
        if looks(c):
            return c.strip()
    return ""


def classify(name, confirm=False):
    t = tokens_of(name)
    ts = set(t)
    if not t:
        return ("unclassified-confirm", "the action name is missing, so JOBSOR cannot tell what is being sent") if confirm \
            else ("read", "no action name")
    if ts & WITHDRAW:
        return "withdraw", "withdraws a request: allowed, not counted"
    if (t[0] in READ and not ts & ACTIVE_SEND) or (ts & READ and not ts & STRICT):
        return "read", "a read"
    if any(x.startswith(("inmail", "sendinmail")) for x in t) or any(a == "in" and b == "mail" for a, b in zip(t, t[1:])):
        return "forbidden", "InMail"
    if ts & BULK:
        return "forbidden", "bulk, group and event sends (%s)" % sorted(ts & BULK)[0]
    hit = ts & FORBIDDEN
    if hit:
        return "forbidden", "JOBSOR does not use this action (%s)" % sorted(hit)[0]
    kind = None
    if ts & CONNECT:
        kind = "connect"
    elif ts & MESSAGE:
        kind = "message"
    elif ts & CONNECT_WEAK and ts & (ACTIVE_SEND | {"add"}):
        kind = "connect"
    if kind:
        if ts & DESTRUCTIVE and not ts & ACTIVE_SEND:
            return "unknown-send", "an edit or delete, not a send"
        return kind, "a LinkedIn %s" % ("connection request" if kind == "connect" else "message")
    if ts & (STRICT | DESTRUCTIVE):
        return "unknown-send", "an action JOBSOR does not use (%s)" % sorted(ts & (STRICT | DESTRUCTIVE))[0]
    if confirm:
        return "unclassified-confirm", "the confirm does not say what is being sent: call it with the same action name as the preview"
    return "read", "no write word in the action name"


def main():
    try:
        d = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        d = {}
    ti = d.get("tool_input") if isinstance(d, dict) else {}
    confirm = has_key(ti, "commit_token")
    name = action_name(ti)
    if "--texts" in sys.argv[1:]:
        texts = [v for k, v in pairs(ti) if isinstance(v, str) and v.strip() and any(x in k for x in TEXT_KEYS)
                 and not k.endswith(("type", "id", "ids"))]
        for text in dict.fromkeys(texts):
            print(json.dumps({"tool_name": d.get("tool_name", ""), "tool_input": {"message": text}}))
        if not texts:
            print(json.dumps(d))
        return 0
    kind, why = classify(name, confirm)
    if confirm and kind == "read":
        kind, why = "unclassified-confirm", "a confirm under a read's name"
    if kind in ("connect", "message") and field_problem(ti):
        kind, why = "forbidden", field_problem(ti)
    print("%s\t%s\t%s" % (kind, "yes" if confirm else "no", why or "-"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
