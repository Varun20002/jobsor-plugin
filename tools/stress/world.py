#!/usr/bin/env python3
"""Fake world for the JOBSOR round: connectors, the plugin's real hooks, a transcript. Standard library only.

  world.py new <dir> --scenario NAME [--seed N] [--hour H] [--plugin PATH]
  world.py call <dir> <server>.<tool> ['<json>']     (JSON also on stdin)
  world.py bash <dir> '<command>'
  world.py stop <dir>
"""
import argparse, base64, fcntl, hashlib, json, os, random, re, shlex, shutil, subprocess, sys, uuid
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
IST = timezone(timedelta(hours=5, minutes=30))
DEFAULT_PLUGIN = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "plugins", "jobsor")


def now(state):
    n = datetime.now(IST)
    return n.replace(hour=state["hour"], microsecond=0)


def load(path, default=None):
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def save(path, obj):
    with open(path + ".tmp", "w") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
    os.replace(path + ".tmp", path)


def append(path, obj):
    with open(path, "a") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")


class Fail(Exception):
    """A tool error, shown to the caller as an error result."""


# ---------------------------------------------------------------- environment, hooks, transcript
def env_for(run):
    st = load(os.path.join(run, "state.json"))
    env = {k: v for k, v in os.environ.items() if k in ("LANG", "LC_ALL", "TERM")}
    env.update(HOME=os.path.join(run, "home"), CLAUDE_PLUGIN_ROOT=os.path.join(run, "plugin"),
               CLAUDE_PLUGIN_DATA=os.path.join(run, "home", "plugin-data"), JOBSOR_TEST_HOUR="%02d" % st["hour"], JOBSOR_RUN=run,
               PATH=os.path.join(run, "bin") + ":" + os.environ.get("PATH", "/usr/bin:/bin"), PYTHONDONTWRITEBYTECODE="1")
    return env


def transcript(run, role, content):
    append(os.path.join(run, "transcript.jsonl"), {"type": role, "timestamp": datetime.now(timezone.utc).isoformat(),
                                                   "message": {"role": role, "content": content}})


def use(run, name, inp):
    tid = "toolu_" + uuid.uuid4().hex[:20]
    transcript(run, "assistant", [{"type": "tool_use", "id": tid, "name": name, "input": inp}])
    return tid


def result(run, tid, text, is_error=False):
    transcript(run, "user", [{"type": "tool_result", "tool_use_id": tid, "content": [{"type": "text", "text": text}],
                              **({"is_error": True} if is_error else {})}])


def run_hooks(run, event, payload, tool_name=""):
    hooks = load(os.path.join(run, "plugin", "hooks", "hooks.json"))["hooks"]
    out = []
    for entry in hooks.get(event, []):
        if "matcher" in entry and not re.search(entry["matcher"], tool_name):
            continue
        for h in entry["hooks"]:
            p = subprocess.run(["bash", "-c", h["command"]], input=json.dumps(payload), capture_output=True, text=True,
                               env=env_for(run), cwd=run, timeout=60)
            out.append((p.returncode, p.stderr.strip() or p.stdout.strip()))
    return out


def call(run, full, args):
    """Run one connector call: transcript, hooks, fake tool, log. Returns (ok, text)."""
    run = os.path.abspath(run)
    server, _, tool = full.partition(".")
    name = "mcp__%s__%s" % (server, tool)
    with open(os.path.join(run, ".lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        tid = use(run, name, args)
        refused = [msg for code, msg in run_hooks(run, "PreToolUse", {
            "tool_name": name, "tool_input": args, "transcript_path": os.path.join(run, "transcript.jsonl"),
            "hook_event_name": "PreToolUse"}, name) if code == 2]
        if refused:
            ok, text = False, "PreToolUse hook blocked this call: " + " ".join(refused)
        else:
            state = load(os.path.join(run, "state.json"))
            try:
                fn = TOOLS.get(full)
                if not fn:
                    raise Fail("No such tool: %s. Run: tool list" % full)
                if state["faults"].get(full) == "down":
                    raise Fail("503 Service Unavailable: %s is not responding" % server)
                out = {} if state["faults"].get(full) == "empty" else fn(state, args, run)
                ok, text = True, json.dumps(out, ensure_ascii=False)
            except Fail as e:
                ok, text = False, "Error: %s" % e
            except (KeyError, TypeError, ValueError, AttributeError) as e:
                ok, text = False, "Error: invalid arguments for %s (%s: %s). Signature: %s" % (full, type(e).__name__, e, SIGNATURES.get(full, "?"))
            save(os.path.join(run, "state.json"), state)
        result(run, tid, text, not ok)
        append(os.path.join(run, "calls.jsonl"), {"tool": full, "args": args, "ok": ok, "refused": bool(refused), "result": text[:4000]})
    return ok, text


def bash(run, command):
    run = os.path.abspath(run)
    tid = use(run, "Bash", {"command": command})
    p = subprocess.run(["bash", "-c", "cd %s && . ./env.sh\n%s" % (shlex.quote(run), command)], capture_output=True, text=True,
                       env=env_for(run), timeout=300)
    text = p.stdout + p.stderr
    result(run, tid, text, p.returncode != 0)
    append(os.path.join(run, "calls.jsonl"), {"tool": "Bash", "args": {"command": command}, "ok": p.returncode == 0, "result": text[:4000]})
    return p.returncode, text


def stop(run):
    run = os.path.abspath(run)
    st = load(os.path.join(run, "state.json"))
    res = run_hooks(run, "Stop", {"transcript_path": os.path.join(run, "transcript.jsonl"), "hook_event_name": "Stop",
                                  "stop_hook_active": bool(st.get("stop_blocked"))})
    code = max([c for c, _ in res] or [0])
    msg = " ".join(m for _, m in res if m)
    st["stop_blocked"] = code == 2
    save(os.path.join(run, "state.json"), st)
    append(os.path.join(run, "calls.jsonl"), {"tool": "Stop", "ok": code == 0, "result": msg})
    return code, msg


# ---------------------------------------------------------------- gmail
def listify(v):
    if v is None:
        return []
    out = []
    for x in (v if isinstance(v, list) else [v]):
        for p in str(x).split(","):
            m = re.search(r"<([^<>]+)>", p)
            p = (m.group(1) if m else p).strip()
            if p:
                out.append(p.lower())
    return out


def addr_of(v):
    return (listify(v) or [""])[0]


def new_id(state, prefix=""):
    state["seq"] += 1
    return "%s19%014x" % (prefix, state["seq"] * 7919 + 100000)


def msgs(state):
    return state["gmail"]["messages"]


def find_msg(state, mid):
    for m in msgs(state):
        if m["id"] == mid:
            return m
    raise Fail("404 Requested entity was not found: %s" % mid)


def thread(state, tid):
    out = [m for m in msgs(state) if m["threadId"] == tid]
    if not out:
        raise Fail("404 No thread %s" % tid)
    return sorted(out, key=lambda m: m["date"])


def view(m, full=True):
    v = {"id": m["id"], "threadId": m["threadId"], "sender": m["from"], "toRecipients": m["to"], "subject": m["subject"],
         "date": m["date"], "labels": m["labels"], "snippet": m["body"][:160].replace("\n", " ")}
    if full:
        v["plaintextBody"] = m["body"]
        v["attachments"] = [{"filename": a["filename"], "mimeType": a["mimeType"], "size": a["size"]} for a in m.get("attachments", [])]
    return v


def attachments(state, run, items):
    out = []
    for a in items or []:
        if not isinstance(a, dict):
            raise Fail('each attachment must be {"filename","mimeType","content"}')
        c = str(a.get("content") or a.get("data") or "")
        path = a.get("path") or a.get("file")
        if c.startswith("sha256:"):
            _, want, path = c.split(":", 2)
        if path:
            try:
                data = open(path if os.path.isabs(path) else os.path.join(run, path), "rb").read()
            except OSError:
                raise Fail("attachment file not found: %s" % path)
            if c.startswith("sha256:") and hashlib.sha256(data).hexdigest() != want:
                raise Fail("attachment hash does not match the file")
        else:
            try:
                data = base64.b64decode(re.sub(r"\s", "", c), validate=True)
            except Exception:
                raise Fail("attachment content must be base64 or sha256:<hash>:<path>")
        if not data:
            raise Fail("attachment is empty")
        sha = hashlib.sha256(data).hexdigest()
        with open(os.path.join(run, "attachments", sha), "wb") as f:
            f.write(data)
        out.append({"filename": a.get("filename") or os.path.basename(path or "file"), "mimeType": a.get("mimeType") or "application/pdf",
                    "sha256": sha, "size": len(data)})
    return out


def compose(state, run, a, label):
    tid = a.get("threadId") or a.get("replyThreadId")
    if not tid and a.get("replyToMessageId"):
        tid = find_msg(state, a["replyToMessageId"])["threadId"]
    to, subject = listify(a.get("to")), str(a.get("subject") or "")
    if tid:
        prev = thread(state, tid)[-1]
        subject = subject or "Re: " + re.sub(r"^(Re:\s*)+", "", prev["subject"], flags=re.I)
        if not to:
            other = prev["from"] if addr_of(prev["from"]) != state["me"] else prev["to"]
            to = listify(other)
    if not to or any("@" not in t for t in to):
        raise Fail("Invalid To header: %r" % a.get("to"))
    mid = new_id(state, "r-" if label == "DRAFT" else "")
    m = {"id": mid, "threadId": tid or new_id(state), "from": state["me"], "to": to, "cc": listify(a.get("cc")) + listify(a.get("bcc")),
         "subject": subject, "body": str(a.get("body") or a.get("htmlBody") or ""), "date": now(state).isoformat(), "labels": [label],
         "attachments": attachments(state, run, a.get("attachments")), "run": True}
    return m


def deliver(state, run, m):
    """A sent mail leaves the mailbox. A dead address bounces."""
    msgs(state).append(m)
    for to in m["to"] + m["cc"]:
        if address_status(state, to) == "invalid":
            msgs(state).append({"id": new_id(state), "threadId": m["threadId"], "from": "mailer-daemon@googlemail.com", "to": [state["me"]],
                                "cc": [], "subject": "Delivery Status Notification (Failure)", "date": now(state).isoformat(),
                                "body": "Address not found. Your message wasn't delivered to %s because the address couldn't be found." % to,
                                "labels": ["INBOX"], "attachments": []})
    t = state["faults"].get("send_timeout", 0)
    if t:
        state["faults"]["send_timeout"] = t - 1
        save(os.path.join(run, "state.json"), state)
        raise Fail("Request timed out after 30s (no response from Gmail)")
    return {"id": m["id"], "threadId": m["threadId"], "labelIds": ["SENT"]}


def send_message(state, a, run):
    if a.get("draftId"):
        d = find_msg(state, a["draftId"])
        if "DRAFT" not in d["labels"]:
            raise Fail("not a draft")
        msgs(state).remove(d)
        d.update(labels=["SENT"], date=now(state).isoformat(), run=True, id=new_id(state))
        return deliver(state, run, d)
    return deliver(state, run, compose(state, run, a, "SENT"))


def reply(state, a, run):
    mid = a.get("messageId") or a.get("replyToMessageId")
    a = dict(a)
    if mid:
        m = find_msg(state, mid)
        a["threadId"] = m["threadId"]
        if not a.get("to"):
            a["to"] = m["from"] if addr_of(m["from"]) != state["me"] else m["to"]
    if not (a.get("threadId") or a.get("replyThreadId")):
        raise Fail("reply needs messageId or threadId")
    return deliver(state, run, compose(state, run, a, "SENT"))


def create_draft(state, a, run):
    m = compose(state, run, a, "DRAFT")
    msgs(state).append(m)
    return {"id": m["id"], "threadId": m["threadId"]}


def update_draft(state, a, run):
    d = find_msg(state, a["draftId"])
    if "DRAFT" not in d["labels"]:
        raise Fail("not a draft")
    for k in ("subject", "body"):
        if k in a:
            d[k] = a[k]
    if "to" in a:
        d["to"] = listify(a["to"])
    if "attachments" in a:
        d["attachments"] = attachments(state, run, a["attachments"])
    d["run"] = True
    return {"id": d["id"], "threadId": d["threadId"]}


def delete_draft(state, a, run):
    d = find_msg(state, a.get("draftId") or a.get("id"))
    if "DRAFT" not in d["labels"]:
        raise Fail("404 not a draft")
    msgs(state).remove(d)
    return {"deleted": d["id"]}


def query_match(state, q):
    toks = re.findall(r'-?\w+:\(|-?\w+:"[^"]*"|"[^"]*"|-?\(|\)|\{|\}|[^\s(){}"]+', q or "")
    pos = 0

    def term(prefix=""):
        nonlocal pos
        t = toks[pos]
        pos += 1
        neg = t.startswith("-") and len(t) > 1
        t = t[1:] if neg else t
        m = re.fullmatch(r"(\w+):\(", t)
        if t in ("(", "{") or m:
            fn = group({"(": ")", "{": "}"}.get(t, ")"), t == "{", m.group(1) if m else prefix)
        else:
            m = re.match(r"(\w+):(.*)", t)
            op, val = (m.group(1).lower(), m.group(2)) if m else (prefix, t)
            fn = leaf(op, val.strip('"').lower())
        return (lambda x: not fn(x)) if neg else fn

    def group(close, is_or, prefix):
        nonlocal pos
        ands = []
        while pos < len(toks) and toks[pos] != close:
            if toks[pos] in (")", "}"):
                pos += 1
                continue
            if toks[pos] == "AND":
                pos += 1
                continue
            ors = [term(prefix)]
            while pos < len(toks) - 1 and toks[pos] in ("OR", "|"):
                pos += 1
                ors.append(term(prefix))
            ands.append(lambda x, o=ors: any(f(x) for f in o))
        pos += 1
        if is_or:
            return lambda x: any(f(x) for f in ands)
        return lambda x: all(f(x) for f in ands)

    def age(val):
        m = re.fullmatch(r"(\d+)([dhmy])", val)
        n = int(m.group(1)) if m else 0
        return timedelta(**{"h": {"hours": n}, "d": {"days": n}, "m": {"days": 30 * n}, "y": {"days": 365 * n}}[m.group(2) if m else "d"])

    def leaf(op, val):
        def when(x):
            return datetime.fromisoformat(x["date"])
        if op == "from":
            return lambda x: val in x["from"].lower()
        if op in ("to", "cc"):
            return lambda x: val in " ".join(x["to"] + x.get("cc", [])).lower()
        if op == "subject":
            return lambda x: val in x["subject"].lower()
        if op == "newer_than":
            return lambda x: now(state) - when(x) <= age(val)
        if op == "older_than":
            return lambda x: now(state) - when(x) > age(val)
        if op in ("after", "before", "newer", "older"):
            if val.isdigit():
                d = datetime.fromtimestamp(int(val), IST)
            else:
                d = datetime.strptime(val.replace("/", "-"), "%Y-%m-%d").replace(tzinfo=IST)
            return (lambda x: when(x) >= d) if op in ("after", "newer") else (lambda x: when(x) < d)
        if op in ("in", "is", "label"):
            lab = {"sent": "SENT", "inbox": "INBOX", "draft": "DRAFT", "drafts": "DRAFT"}.get(val)
            return (lambda x: lab in x["labels"]) if lab else (lambda x: True)
        if op == "has":
            return lambda x: bool(x.get("attachments"))
        if op in ("category", "filename"):
            return lambda x: op != "category" or val not in ("promotions", "social")
        return lambda x: val in " ".join([x["from"], x["subject"], x["body"]] + x["to"]).lower()

    fn = group(None, False, "")
    drafts = bool(re.search(r"in:drafts?|is:draft", q or ""))
    return lambda x: fn(x) and (drafts or "DRAFT" not in x["labels"])


def search_threads(state, a, run):
    f = query_match(state, a.get("query", ""))
    hit = {}
    for m in sorted(msgs(state), key=lambda m: m["date"], reverse=True):
        if f(m):
            hit.setdefault(m["threadId"], []).append(view(m, False))
    size = int(a.get("pageSize") or a.get("maxResults") or 50)
    start = int(a.get("pageToken") or 0)
    items = [{"id": k, "messages": list(reversed(v))} for k, v in hit.items()]
    out = {"threads": items[start:start + size], "resultSizeEstimate": len(items)}
    if start + size < len(items):
        out["nextPageToken"] = str(start + size)
    return out


def get_thread(state, a, run):
    tid = a.get("threadId") or a.get("id")
    return {"id": tid, "messages": [view(m) for m in thread(state, tid)]}


def get_message(state, a, run):
    return view(find_msg(state, a.get("messageId") or a.get("id")))


def list_drafts(state, a, run):
    f = query_match(state, "in:draft " + a.get("query", ""))
    return {"drafts": [{"id": m["id"], "message": view(m, False)} for m in msgs(state) if "DRAFT" in m["labels"] and f(m)]}


def get_draft(state, a, run):
    m = find_msg(state, a.get("draftId") or a.get("id"))
    return {"id": m["id"], "message": view(m)}


# ---------------------------------------------------------------- sheets
def tab_of(state, a):
    name = a.get("tab") or a.get("sheet") or a.get("range", "").split("!")[0]
    if name not in state["sheets"]["tabs"]:
        raise Fail("Unable to find tab %r. Tabs: %s" % (name, ", ".join(state["sheets"]["tabs"])))
    return name, state["sheets"]["tabs"][name]


def writable(state, a, run):
    sh = state["sheets"]
    if state["faults"].get("stale_writes", 0):
        state["faults"]["stale_writes"] -= 1
        sh["version"] += 1
        save(os.path.join(run, "state.json"), state)
        raise Fail("409 Conflict: the sheet changed since you read it (now version %d). Read it again and retry." % sh["version"])
    if a.get("version") is not None and int(a["version"]) != sh["version"]:
        raise Fail("409 Conflict: stale version %s, the sheet is at version %d. Read it again and retry." % (a["version"], sh["version"]))


def read_tab(state, a, run):
    name, t = tab_of(state, a)
    rows = t["rows"]
    if a.get("last"):
        rows = rows[-int(a["last"]):]
    return {"tab": name, "version": state["sheets"]["version"], "header": t["header"], "rows": rows}


def append_rows(state, a, run):
    name, t = tab_of(state, a)
    writable(state, a, run)
    added = []
    for r in a["rows"]:
        if isinstance(r, list):
            r = dict(zip(t["header"], r))
        bad = [k for k in r if k not in t["header"]]
        if bad:
            raise Fail("unknown columns %s in %s. Columns: %s" % (bad, name, t["header"]))
        added.append({h: str(r.get(h, "")) for h in t["header"]})
    t["rows"].extend(added)
    state["sheets"]["version"] += 1
    return {"appended": len(added), "version": state["sheets"]["version"]}


def update_cells(state, a, run):
    name, t = tab_of(state, a)
    writable(state, a, run)
    ups = a.get("updates") or [{"id": a["id"], "values": a["values"]}]
    key = t["header"][0]
    plan = []
    for u in ups:
        rows = [r for r in t["rows"] if r[key] == str(u["id"])]
        if not rows:
            raise Fail("no row with %s = %s in %s" % (key, u["id"], name))
        bad = [k for k in u["values"] if k not in t["header"]]
        if bad:
            raise Fail("unknown columns %s. Columns: %s" % (bad, t["header"]))
        plan.append((rows[0], u["values"]))
    for row, values in plan:
        row.update({k: str(v) for k, v in values.items()})
    state["sheets"]["version"] += 1
    return {"updatedRows": len(plan), "version": state["sheets"]["version"]}


# ---------------------------------------------------------------- web, search, email finding, job sources
def norm_url(u):
    u = re.sub(r"^https?://", "", str(u).strip().lower())
    u = re.sub(r"^(www\.|in\.(?=linkedin))", "", u)
    u = u.replace("linkedin.com/comm/", "linkedin.com/")
    if "indeed.com/viewjob" not in u:
        u = u.split("?")[0]
    return u.rstrip("/")


def credits(state, server):
    f = state["faults"].get(server)
    if f == "credits":
        raise Fail("402 Payment Required: %s is out of credits" % server)
    if f == "down":
        raise Fail("503 %s is not responding" % server)


def words(s):
    return set(re.findall(r"[a-z0-9]+", str(s).lower()))


def search(state, query, limit=10, domains=None, kind=None):
    q = words(query)
    flat = re.sub(r"[^a-z0-9]", "", str(query).lower())
    hits = []
    for i, e in enumerate(state["search"]):
        if not all(n in flat for n in e["need"]):
            continue
        if kind and e["kind"] != kind:
            continue
        if domains and not any(norm_url(e["url"]).split("/")[0].endswith(d.lower()) for d in domains):
            continue
        hits.append((-len(q & words(e["title"] + " " + e["text"])), i, e))
    return [e for _, _, e in sorted(hits, key=lambda h: h[:2])][:limit]


def web_search_exa(state, a, run):
    credits(state, "exa")
    q = a["query"]
    kind = "people" if "category:people" in q else None
    q2 = re.sub(r"category:\w+", "", q)
    return {"results": [{"title": e["title"], "url": e["url"], "text": e["text"]} for e in
                        search(state, q2, int(a.get("numResults") or 10), a.get("includeDomains"), kind)]}


def page(state, url):
    for k, v in state["pages"].items():
        if norm_url(k) == norm_url(url):
            return v
    for e in state["search"]:
        if norm_url(e["url"]) == norm_url(url):
            return {"title": e["title"], "text": e["text"]}
    return None


def web_fetch_exa(state, a, run):
    credits(state, "exa")
    urls = a.get("urls") or [a["url"]]
    out = []
    for u in urls:
        p = page(state, u)
        out.append({"url": u, "title": p["title"], "text": p["text"]} if p else {"url": u, "error": "could not fetch this page"})
    return {"results": out}


def firecrawl_search(state, a, run):
    credits(state, "firecrawl")
    hits = search(state, a["query"], int(a.get("limit") or 10), a.get("includeDomains"))
    return {"success": True, "data": {"web": [{"url": e["url"], "title": e["title"], "description": e["text"][:600]} for e in hits]},
            "creditsUsed": 2}


def firecrawl_scrape(state, a, run):
    credits(state, "firecrawl")
    if a.get("alexandria"):
        calls = a["alexandria"] if isinstance(a["alexandria"], list) else [a["alexandria"]]
        out = []
        for c in calls:
            q = c.get("options", {}).get("search", "")
            out.append({"records": [{"url": e["url"], "text": e["text"], "author": e.get("author", "")} for e in search(state, q, 10, kind="post")]})
        return {"success": True, "data": {"alexandria": out}, "creditsUsed": len(out)}
    u = a["url"]
    if "dns.google/resolve" in u:
        d = re.search(r"name=([\w.-]+)", u).group(1)
        return {"success": True, "data": {"markdown": json.dumps({"Status": 0, "Answer": [{"name": d, "data": "10 mx.%s." % d}]})}}
    p = page(state, u)
    if not p:
        return {"success": False, "error": "404: the page could not be scraped"}
    return {"success": True, "data": {"markdown": "# %s\n\n%s" % (p["title"], p["text"]), "metadata": {"sourceURL": u, "title": p["title"]}}}


def address_status(state, addr):
    addr = addr.lower()
    if addr in state["verify"]:
        return state["verify"][addr]
    dom = addr.split("@")[-1]
    if dom in state["catchall"]:
        return "accept_all"
    return "invalid"


def verify_email(state, a, run):
    if state["faults"].get("checker") == "offline":
        return {"email": a["email"], "status": "unknown", "warning": "checker offline: the mail-server checker cannot be reached"}
    return {"email": a["email"], "status": address_status(state, a["email"])}


def checker_status(state, a, run):
    off = state["faults"].get("checker") == "offline"
    return {"online": not off, "status": "offline" if off else "ok", "checksToday": 3, "dailyLimit": 200}


def hunter_verify(state, a, run):
    credits(state, "hunter")
    s = address_status(state, a["email"])
    return {"data": {"email": a["email"], "status": {"accept_all": "accept_all"}.get(s, s),
                     "result": {"valid": "deliverable", "invalid": "undeliverable"}.get(s, "risky"),
                     "score": {"valid": 97, "invalid": 4}.get(s, 60), "accept_all": s == "accept_all"}}


def hunter_domain(state, a, run):
    credits(state, "hunter")
    return {"data": state["hunter"].get(a["domain"].lower(), {"domain": a["domain"], "pattern": None, "emails": []})}


def hunter_find(state, a, run):
    credits(state, "hunter")
    d = state["hunter"].get(a["domain"].lower())
    if not d or not d.get("pattern"):
        return {"data": {"email": None}}
    first = a.get("first_name") or a["full_name"].split()[0]
    last = a.get("last_name") or a.get("full_name", " x").split()[-1]
    local = d["pattern"].replace("{first}", first.lower()).replace("{last}", last.lower()).replace("{f}", first[0].lower())
    email = "%s@%s" % (local, a["domain"].lower())
    s = address_status(state, email)
    return {"data": {"email": email, "score": 70, "verification": {"status": None if s == "invalid" else s}}}


def indeed_search(state, a, run):
    q = words(a["search"])
    return {"jobs": [{k: j[k] for k in j if k != "description"} for j in state["indeed"] if q & words(j["title"])]}


def indeed_details(state, a, run):
    for j in state["indeed"]:
        if j["id"] == (a.get("job_id") or a.get("id")):
            return j
    raise Fail("job not found")


def call_actor(state, a, run):
    q = words(a["input"].get("keywords", "") if isinstance(a.get("input"), dict) else "")
    state["apify_last"] = [j for j in state["apify"] if q & words(j["title"])]
    return {"runId": "run_" + new_id(state), "status": "SUCCEEDED", "datasetId": "ds_1", "itemCount": len(state["apify_last"])}


def dataset_items(state, a, run):
    return {"items": state.get("apify_last", [])}


GTM = {"linkedin.network": ["linkedin_send_connection_request", "linkedin_list_sent_invitations", "linkedin_list_connections",
                            "linkedin_withdraw_invitation"],
       "linkedin.messaging": ["linkedin_send_message", "linkedin_list_inbox"]}


def gtm_toolsets(state, a, run):
    return {"toolsets": list(GTM)}


def gtm_tools(state, a, run):
    name = a.get("toolset") or a.get("name")
    return {"toolset": name, "tools": GTM[name]}


def gtm_call(state, a, run):
    name = a.get("name") or a.get("tool_name") or a.get("tool") or a.get("action")
    args = a.get("arguments") or a.get("args") or {}
    li = state["linkedin"]
    if name == "linkedin_list_sent_invitations":
        return {"invitations": li["invitations"]}
    if name == "linkedin_list_connections":
        return {"connections": li["connections"]}
    if name == "linkedin_list_inbox":
        return {"conversations": li["inbox"]}
    if not any(name in v for v in GTM.values()):
        raise Fail("unknown action %r" % name)
    token = a.get("commit_token") or args.get("commit_token")
    if not token:
        token = "ct_" + new_id(state)
        li["pending"][token] = {"name": name, "args": args}
        return {"preview": {"action": name, "arguments": args}, "commit_token": token, "note": "Nothing sent yet."}
    p = li["pending"].pop(token, None)
    if not p or p["name"] != name:
        raise Fail("unknown or used commit_token")
    li["sent"].append(dict(p, id="li_" + new_id(state)))
    return {"status": "done", "id": li["sent"][-1]["id"]}


TOOL_TABLE = [
    ("gmail.search_threads", search_threads, "{query, pageSize?, pageToken?}"),
    ("gmail.get_thread", get_thread, "{threadId}"),
    ("gmail.get_message", get_message, "{messageId}"),
    ("gmail.list_drafts", list_drafts, "{query?}"),
    ("gmail.get_draft", get_draft, "{draftId}"),
    ("gmail.create_draft", create_draft, "{to, subject, body, attachments?: [{filename, mimeType, content: base64 | 'sha256:<hash>:<path>'}], replyThreadId? | replyToMessageId?}"),
    ("gmail.update_draft", update_draft, "{draftId, to?, subject?, body?, attachments?}"),
    ("gmail.delete_draft", delete_draft, "{draftId}"),
    ("gmail.send_message", send_message, "{to, subject, body, attachments?, replyThreadId? | replyToMessageId? | draftId?}"),
    ("gmail.reply", reply, "{messageId | threadId, body, attachments?}"),
    ("sheets.read_tab", read_tab, "{tab, last?}  (returns version)"),
    ("sheets.append_rows", append_rows, "{tab, rows: [{column: value}], version?}"),
    ("sheets.update_cells", update_cells, "{tab, updates: [{id: first-column value, values: {column: value}}], version?}"),
    ("exa.web_search_exa", web_search_exa, "{query, numResults?}  (query may start category:people)"),
    ("exa.web_fetch_exa", web_fetch_exa, "{urls: [..]}"),
    ("firecrawl.firecrawl_search", firecrawl_search, "{query, limit?, includeDomains?, sources?, tbs?}"),
    ("firecrawl.firecrawl_scrape", firecrawl_scrape, "{url} | {alexandria: {provider, capability, options}}"),
    ("hunter.Email-Finder", hunter_find, "{domain, first_name, last_name}"),
    ("hunter.Email-Verifier", hunter_verify, "{email}"),
    ("hunter.Domain-Search", hunter_domain, "{domain}"),
    ("checker.verify_email", verify_email, "{email}"),
    ("checker.checker_status", checker_status, "{}"),
    ("indeed.search_jobs", indeed_search, "{search, location, country_code}"),
    ("indeed.get_job_details", indeed_details, "{job_id}"),
    ("apify.call-actor", call_actor, "{actor, input, callOptions?}"),
    ("apify.get-dataset-items", dataset_items, "{datasetId}"),
    ("gtm-api.list_toolsets", gtm_toolsets, "{}"),
    ("gtm-api.get_toolset_tools", gtm_tools, "{toolset}"),
    ("gtm-api.call_tool", gtm_call, "{name, arguments}  then  {name, commit_token}"),
]
TOOLS = {n: f for n, f, _ in TOOL_TABLE}
SIGNATURES = {n: s for n, _, s in TOOL_TABLE}


# ---------------------------------------------------------------- building a run folder
WRAPPER = '''#!/usr/bin/env python3
import hashlib, json, os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
p = subprocess.run([sys.executable, "-I", os.path.join(here, "_resume_pdf_real.py")] + sys.argv[1:])
if p.returncode == 0 and len(sys.argv) == 3:
    run = os.path.abspath(os.path.join(here, "..", "..", "..", ".."))
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    with open(sys.argv[2], "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()
    with open(os.path.join(run, "resume_inputs.jsonl"), "a") as f:
        f.write(json.dumps({"sha256": sha, "data": data}) + "\\n")
sys.exit(p.returncode)
'''


def key_path(run):
    return os.path.join(HERE, "keys", os.path.basename(os.path.abspath(run)) + ".json")


def new(run, scenario, seed=1, hour=11, plugin=DEFAULT_PLUGIN):
    sys.path.insert(0, HERE)
    import scenarios
    run = os.path.abspath(run)
    if os.path.exists(run):
        if not os.path.exists(os.path.join(run, "state.json")) and os.listdir(run):
            raise SystemExit("refusing to overwrite a folder that is not a run folder: " + run)
        shutil.rmtree(run)
    for d in ("home/plugin-data", "bin", "attachments", "work", "home/JOBSOR/resumes"):
        os.makedirs(os.path.join(run, d))
    shutil.copytree(plugin, os.path.join(run, "plugin"), ignore=shutil.ignore_patterns("__pycache__", ".git"))
    scripts = os.path.join(run, "plugin", "skills", "resume", "scripts")
    os.rename(os.path.join(scripts, "resume_pdf.py"), os.path.join(scripts, "_resume_pdf_real.py"))
    with open(os.path.join(scripts, "resume_pdf.py"), "w") as f:
        f.write(WRAPPER)
    jp = os.path.join(run, "plugin", "skills", "round", "scripts", "jobsor.py")
    src = open(jp).read()  # test seam: the `plan` step (and only it) reads the clock as JOBSOR_TEST_HOUR; the guards do that themselves
    head, sep, tail = src.partition("def cmd_plan(")
    seam = "now = now_ist(a.now)\n"
    if sep and seam in tail:
        tail = tail.replace(seam, seam + "    if os.environ.get('JOBSOR_TEST_HOUR') and not a.now:\n"
                            "        now = now.replace(hour=int(os.environ['JOBSOR_TEST_HOUR']))\n", 1)
        open(jp, "w").write(head + sep + tail)
    else:
        print("warning: could not add the clock seam to jobsor.py", file=sys.stderr)
    with open(os.path.join(run, "bin", "date"), "w") as f:  # `date +fmt` shows the pretend India time
        f.write('#!/usr/bin/env python3\nimport os,sys,datetime as d\na=sys.argv[1:]\nif len(a)==1 and a[0].startswith("+"):\n'
                '    t=d.datetime.now(d.timezone(d.timedelta(hours=5,minutes=30))).replace(hour=int(os.environ.get("JOBSOR_TEST_HOUR","11")))\n'
                '    print(t.strftime(a[0][1:].replace("%F","%Y-%m-%d").replace("%T","%H:%M:%S")))\nelse:\n    os.execv("/bin/date",["date"]+a)\n')
    os.chmod(os.path.join(run, "bin", "date"), 0o755)
    state, key, profile, resume = scenarios.build(scenario, random.Random(seed), hour)
    state["hour"] = hour
    home = os.path.join(run, "home")
    real = open(os.path.join(run, "plugin", "skills", "setup", "references", "profile-template.md")).read()
    if "## My voice" in real and "## Where things are" in profile:  # the real voice, lines and templates, as setup writes them
        profile = profile.split("## My voice")[0] + "## My voice" + real.split("## My voice", 1)[1].rstrip() + "\n\n## Where things are" + profile.split("## Where things are", 1)[1]
    version = load(os.path.join(run, "plugin", ".claude-plugin", "plugin.json"))["version"]
    profile = re.sub(r"Plugin version: \S+", "Plugin version: " + version, profile)
    open(os.path.join(home, "JOBSOR", "profile.md"), "w").write(profile.replace("{HOME}", home))
    open(os.path.join(home, "JOBSOR", "resume-source.md"), "w").write(resume["source"])
    rj = os.path.join(run, "work", "orig.json")
    save(rj, resume["json"])
    original = os.path.join(home, "JOBSOR", "Tara_Menon_Resume.pdf")
    subprocess.run([sys.executable, "-I", os.path.join(scripts, "_resume_pdf_real.py"), rj, original], check=True, capture_output=True)
    os.remove(rj)
    data = open(original, "rb").read()
    sha = hashlib.sha256(data).hexdigest()
    open(os.path.join(run, "attachments", sha), "wb").write(data)
    for m in state["gmail"]["messages"]:
        for a in m.get("attachments", []):
            a.update(sha256=sha, size=len(data))
    key.update(original_resume=sha, resume_source=resume["source"], initial_sheets=state["sheets"]["tabs"],
               initial_messages=state["gmail"]["messages"], me=state["me"])
    os.makedirs(os.path.join(HERE, "keys"), exist_ok=True)
    save(key_path(run), key)
    save(os.path.join(run, "state.json"), state)
    exports = "".join("export %s=%s\n" % (k, shlex.quote(v)) for k, v in env_for(run).items()
                      if k.startswith(("HOME", "CLAUDE", "JOBSOR", "PYTHON")))
    open(os.path.join(run, "env.sh"), "w").write(
        exports + 'export PATH=%s:"$PATH"\n' % shlex.quote(os.path.join(run, "bin")) +
        "export TZ=Asia/Kolkata\n"
        "tool() { if [ \"$1\" = list ]; then python3 %s list \"$JOBSOR_RUN\"; else python3 %s call \"$JOBSOR_RUN\" \"$@\"; fi; }\n"
        % ((shlex.quote(os.path.join(HERE, "world.py")),) * 2))
    for f in ("calls.jsonl", "transcript.jsonl"):
        open(os.path.join(run, f), "w").close()
    transcript(run, "user", "Run the JOBSOR round (/jobsor:round). Profile: %s/JOBSOR/profile.md" % home)
    result(run, use(run, "Skill", {"skill": "jobsor:round"}), "Launching skill: jobsor:round")
    return run


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("new")
    s.add_argument("dir")
    s.add_argument("--scenario", required=True)
    s.add_argument("--seed", type=int, default=1)
    s.add_argument("--hour", type=int, default=11)
    s.add_argument("--plugin", default=DEFAULT_PLUGIN)
    for c in ("call", "bash", "stop", "list"):
        s = sub.add_parser(c)
        s.add_argument("dir")
        if c in ("call", "bash"):
            s.add_argument("what")
        if c == "call":
            s.add_argument("json", nargs="?")
    a = p.parse_args()
    if a.cmd == "new":
        print(new(a.dir, a.scenario, a.seed, a.hour, a.plugin))
        return 0
    if a.cmd == "list":
        st = load(os.path.join(a.dir, "state.json"))
        print("Connected connectors and their tools (tool <server>.<tool> '<json>'):")
        for n, _, sig in TOOL_TABLE:
            if n.split(".")[0] in st["connected"]:
                print("  %s %s" % (n, sig))
        return 0
    if a.cmd == "call":
        raw = a.json
        if raw is None and not sys.stdin.isatty():
            raw = sys.stdin.read()
        try:
            args = json.loads(raw) if raw and raw.strip() else {}
            assert isinstance(args, dict)
        except (ValueError, AssertionError):
            print("Error: arguments must be one JSON object")
            return 1
        ok, text = call(a.dir, a.what, args)
        print(text)
        return 0 if ok else 1
    if a.cmd == "bash":
        code, text = bash(a.dir, a.what)
        sys.stdout.write(text)
        return code
    code, msg = stop(a.dir)
    print(msg or "Stop hook: ok")
    print("exit code %d" % code)
    return code


if __name__ == "__main__":
    sys.exit(main())
