#!/usr/bin/env python3
"""Makes the Antigravity, ChatGPT (Codex) and Cursor versions of JOBSOR from plugins/jobsor (the Claude version, the only one edited by hand).

  python3 -B tools/build_editions.py            writes editions/<app>/jobsor
  python3 -B tools/build_editions.py --check    exit 1 if editions/ is not what this script would write
  python3 -B tools/build_editions.py --zip DIR  also writes DIR/jobsor-<app>.zip

Each version = the same skills and scripts + references/platform.md (what is different in that app) + that app's manifest, connectors and
hooks. A sentence that is only true in Claude is swapped below; if its text changed, the build stops instead of shipping the wrong words.
"""
import filecmp
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(TOP, "plugins", "jobsor")
OUT = os.path.join(TOP, "editions")
PARTS = os.path.join(TOP, "tools", "editions")
APPS = {"antigravity": "Antigravity", "chatgpt": "the ChatGPT desktop app or Codex", "cursor": "Cursor"}
P = "`skills/round/references/platform.md`"

# (file, start text, end text, new text): everything from start up to (not including) end is replaced. end None = only the start text.
SWAPS = [
    ("start", "   Gmail is **Claude's own Gmail connector**", "   If two Gmail connectors answer",
     f"   If one is missing, give the steps under \"Connect\" in {P}. Then run its \"Safety check\"; if it is off, add one line with the fix.\n"),
    ("start", 'say: "This chat may have the old copy: on claude.ai', " Otherwise, if a profile exists",
     f"give the steps under \"Update\" in {P}."),
    ("start", "; added as a custom connector, not from Claude's own Apify", ", Hunter (find and check emails)", ")"),
    ("start", ", from Claude's own Connectors", None, ""),
    ("start", "click Allow when Claude asks", None, "click Allow when asked"),
    ("setup", "   - An Apify connector is connected but not ready", '   - "skip" is fine',
     '   - Not ready: say "Optional, for LinkedIn jobs: connect Apify (it comes with this plugin) and sign in to your Apify account (free; about '
     '$0.20 a day at most), or say skip."\n'),
    ("setup", "click Allow when Claude\n     first calls gtm-api", None, "click Allow when\n     gtm-api is first used"),
    ("setup", "- Keep both files **online**", "- Nothing else needs saving",
     f"- Keep both files where {P} says (\"Files\").\n"),
    ("setup", "Create it right away (the user only clicks", "## Finish",
     f"Follow \"Schedule\" in {P}. If that app has no schedule for JOBSOR, make none and say so.\n\n"),
    ("setup", "JOBSOR now runs by itself.", None, "<one line on how the round runs in this app>."),
    ("update", "If you installed a newer JOBSOR and still see X here", " Your profile and tracker are kept.",
     f"To get a newer one: <the steps under \\\"Update\\\" in {P}>.".replace('\\"', "'")),
    ("send", "- In Cowork or Claude Code: a file reference", "The same attachment goes on a message", f"see \"Attach the resume\" in {P}.\n"),
    ("send", "Claude never", None, "JOBSOR never"),
    ("resume", "so it runs on Claude's cloud computer as well as on a laptop", None, "so it runs on any computer with Python 3"),
    ("resume", "Anywhere Claude can run Python: Cowork", "Only if Python cannot run at all", "Anywhere Python 3 can run. "),
    ("find-jobs", "   Claude's own Apify connector alone is NOT ready", "   Once a day, when the round's plan", ""),
    ("find-jobs", "(the plugin's Indeed connector or Claude's own Indeed connector; either\n   works)", None, "(an Indeed connector)"),
    ("find-jobs", ", present in Claude's\n      own connector and the custom one)", None, ")"),
    ("round", "; Claude's own Apify connector alone is not ready", None, ""),
    ("round", "add Apify as a custom connector (see /jobsor:start)", None, "connect Apify"),
    ("round", "; Claude's own notification brings it to the user's phone and computer", None, ""),
    ("round", "(check `list_triggers` where it exists)", None, "(where this app can have one)"),
    ("round", "(a cloud schedule first, so it runs with the laptop closed)", None, f"(\"Schedule\" in {P})"),
]
SHARED = [("Claude itself never logs in", "JOBSOR never logs in"),
          ("- Send by default (up to", f"- Send by default, but only when the safety check in {P} says \"guard: on\" (up to")]
CHANGES = """# JOBSOR changes that touch the user's setup

Newest last. **Step** means the update skill runs it with the user; **Note** means it is only told in one line.

## 0.2.65
- Note: the first version for this app.
"""
MCP = {"exa": "https://mcp.exa.ai/mcp", "firecrawl": "https://mcp.firecrawl.dev/v2/mcp-search",
       "apify": "https://mcp.apify.com?tools=actors,storage,apify/web-fetch,curious_coder/linkedin-jobs-scraper",
       "gtm-api": "https://mcp.gtm-api.com/mcp"}


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)


def dump(p, o):
    write(p, json.dumps(o, indent=2, ensure_ascii=False) + "\n")


def swap(s, start, end, new, where):
    if s.count(start) != 1:
        sys.exit(f"build_editions: {where}: found {s.count(start)} times, expected once: {start[:70]!r}")
    i = s.index(start)
    j = i + len(start) if end is None else s.find(end, i)
    if j < 0:
        sys.exit(f"build_editions: {where}: end text missing: {end[:70]!r}")
    return s[:i] + new + s[j:]


def manifest(host, base):
    m = {k: base[k] for k in ("name", "displayName", "version", "description", "author", "license", "keywords")}
    if host == "antigravity":
        return ".antigravity-plugin", dict({"$schema": "https://antigravity.google/schemas/v1/plugin.json"}, **m,
                                           suggestedPrompts=["Start JOBSOR", "Set up JOBSOR with my resume", "Run the JOBSOR round"])
    if host == "chatgpt":
        name = m.pop("displayName")
        return ".codex-plugin", dict(m, skills="./skills/", mcpServers="./.mcp.json", hooks="./hooks/hooks.json", interface={
            "displayName": name, "shortDescription": "Finds jobs in India and the person to write to", "longDescription": m["description"],
            "developerName": "JOBSOR", "category": "Productivity", "capabilities": ["Interactive", "Write"],
            "defaultPrompt": ["Start JOBSOR", "Set up JOBSOR with my resume", "Run the JOBSOR round"]})
    return ".cursor-plugin", dict(m, hooks="./hooks/hooks.json", mcpServers="./mcp.json")


def hooks(host):
    root = {"antigravity": "./", "chatgpt": "${PLUGIN_ROOT}/", "cursor": "${CURSOR_PLUGIN_ROOT}/"}[host]
    cmd = {"type": "command", "command": f'python3 -I "{root}scripts/host_hook.py" {host} tool', "timeout": 30}
    if host == "antigravity":
        return "hooks.json", {"jobsor": {"PreToolUse": [{"matcher": "call_mcp_tool|mcp_.*", "hooks": [cmd]}]}}
    if host == "chatgpt":
        return "hooks/hooks.json", {"hooks": {"PreToolUse": [{"matcher": "^mcp__.*", "hooks": [cmd]}]}}
    # Cursor can refuse a call when the check itself crashes; only sends get that, so a broken check never blocks the user's other tools.
    sends = "(send|reply|forward|call_tool)"
    return "hooks/hooks.json", {"version": 1, "hooks": {"preToolUse": [dict(cmd, matcher=f"MCP:(?!.*{sends})"),
                                                                       dict(cmd, matcher=f"MCP:.*{sends}", failClosed=True)]}}


def build(host, out):
    app = APPS[host]
    skip = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "test_*.py", "evals")
    for d in ("skills", "scripts"):
        shutil.copytree(os.path.join(SRC, d), os.path.join(out, d), ignore=skip)
    shutil.copy(os.path.join(SRC, "LICENSE"), out)
    shutil.copy(os.path.join(PARTS, "host_hook.py"), os.path.join(out, "scripts"))
    for skill, start, end, new in SWAPS:
        p = os.path.join(out, "skills", skill, "SKILL.md")
        write(p, swap(read(p), start, end, new, f"{skill}/SKILL.md"))
    p = os.path.join(out, "skills", "round", "references", "shared-rules.md")
    for a, b in SHARED:
        write(p, swap(read(p), a, None, b, "shared-rules.md"))
    folder, man = manifest(host, json.loads(read(os.path.join(SRC, ".claude-plugin", "plugin.json"))))
    for name in sorted(os.listdir(os.path.join(out, "skills"))):
        p = os.path.join(out, "skills", name, "SKILL.md")
        s = read(p).replace(".claude-plugin/plugin.json", f"{folder}/plugin.json")
        s = re.sub(r"\n---\n", f"\n---\n\n**First read {P}** (once per run): how JOBSOR works in {app}.\n", s, count=1)
        write(p, s)
    write(os.path.join(out, "skills", "round", "references", "platform.md"),
          (read(os.path.join(PARTS, "platform-common.md")) + read(os.path.join(PARTS, f"platform-{host}.md")))
          .replace("@APP@", app).replace("@HOST@", host))
    write(os.path.join(out, "skills", "update", "references", "changes.md"), CHANGES)
    dump(os.path.join(out, folder, "plugin.json"), man)
    path, h = hooks(host)
    dump(os.path.join(out, path), h)
    if host == "antigravity":
        dump(os.path.join(out, "mcp_config.json"), {"mcpServers": {k: {"serverUrl": v} for k, v in MCP.items()}})
    else:
        dump(os.path.join(out, ".mcp.json" if host == "chatgpt" else "mcp.json"),
             {"mcpServers": {k: ({"type": "http", "url": v} if host == "chatgpt" else {"url": v}) for k, v in MCP.items()}})
    left = []
    for d, _, fs in os.walk(out):
        for f in fs:
            if f.endswith(".md") and f != "platform.md":
                for n, line in enumerate(read(os.path.join(d, f)).splitlines(), 1):
                    if re.search(r"claude|cowork", line, re.I):
                        left.append(f"{os.path.relpath(os.path.join(d, f), out)}:{n}: {line.strip()[:110]}")
    if left:
        sys.exit(f"build_editions: {host}: words that are only true in Claude are left:\n" + "\n".join(left))


def same(a, b):
    def files(r):
        return sorted(os.path.relpath(os.path.join(d, f), r) for d, _, fs in os.walk(r) for f in fs if "__pycache__" not in d and f != ".DS_Store")
    fa, fb = files(a), files(b)
    return sorted(set(fa) ^ set(fb)) + [f for f in fa if f in fb and not filecmp.cmp(os.path.join(a, f), os.path.join(b, f), shallow=False)]


def main():
    args = sys.argv[1:]
    bad = 0
    for host in APPS:
        dest = os.path.join(OUT, host, "jobsor")
        with tempfile.TemporaryDirectory() as t:
            new = os.path.join(t, "jobsor")
            os.makedirs(new)
            build(host, new)
            if args[:1] == ["--check"]:
                diff = same(new, dest)
                bad += len(diff)
                print(f"{host}: " + ("up to date" if not diff else f"{len(diff)} files differ, run tools/build_editions.py: {diff[:4]}"))
                continue
            shutil.rmtree(dest, ignore_errors=True)
            shutil.copytree(new, dest)
        print(f"{host}: written")
        if args[:1] == ["--zip"]:
            z = os.path.join(args[1], f"jobsor-{host}.zip")
            with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
                for d, _, fs in os.walk(dest):
                    for n in sorted(fs):
                        full = os.path.join(d, n)
                        f.write(full, os.path.join("jobsor", os.path.relpath(full, dest)))
            print(f"  {z}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
