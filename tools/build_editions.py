#!/usr/bin/env python3
"""Makes the versions of JOBSOR for other apps (APPS below) from plugins/jobsor (the Claude version, the only one edited by hand).

  python3 -B tools/build_editions.py            writes editions/<app>/jobsor
  python3 -B tools/build_editions.py --check    exit 1 if editions/ is not what this script would write
  python3 -B tools/build_editions.py --zip DIR  also writes DIR/jobsor-<app>.zip

Each version = the same skills and scripts + references/platform.md (what is different in that app) + that app's manifest, connectors and
hooks. The apps in ONE get a single skill called "jobsor" with the 11 pages inside it (skills/<name>/GUIDE.md): there a skill called "send" or
"update" would clash with the user's other skills, or each skill is uploaded alone and could not find the shared scripts.
A sentence that is only true in Claude is swapped below; if its text changed, the build stops instead of shipping the wrong words.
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
APPS = {"antigravity": "Antigravity", "chatgpt": "the ChatGPT desktop app or Codex", "cursor": "Cursor",
        "openclaw": "OpenClaw", "copilot": "GitHub Copilot in VS Code (or the Copilot CLI)", "grokbot": "Grok Bot", "manus": "Manus"}
ONE = {"openclaw": "skills/jobsor", "copilot": "skills/jobsor", "grokbot": "", "manus": ""}  # where the one skill sits in the package
CLOUD = ("grokbot", "manus")  # the app runs no check of ours before a send, so these only ever make drafts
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

## 0.2.66
- Note: before every email, code checks the tracker's facts and gives a permission for that one mail (no second copy, no early follow-up, nothing to a
  company that replied or is on your never-contact list). If the check cannot run, the mail stays a draft.
- Note: every resume line must come from your own resume. Hidden instructions inside mails and pages are not followed.

## 0.2.67
- Note: a claim about you in a message must come from your confirmed facts, also when it has no digit in it.
- Note: an email call that arrives cut off is not sent. Emoji are left out of the resume PDF; company sizes like "5k" are understood.

## 0.2.68
- Note: three free job sites are searched three times a day: HiringCafe, GullyHire and Workfinds. They need no sign-in. The same job found on two sites is added once.

## 0.2.69
- Note: JOBSOR now has an icon and a privacy policy. Nothing in how it works has changed.
"""
# What a marketplace shows. These apps may only draft, so the text does not promise sending.
SHOWN = "Built to get you interviews. Finds jobs in India that fit you, writes to the people who are hiring, and keeps your follow-ups ready."
REPO = "https://github.com/Varun20002/jobsor-plugin"
PRIVACY = REPO + "/blob/main/PRIVACY.md"
PROMPTS = ["Start JOBSOR", "Set up JOBSOR with my resume", "Run the JOBSOR round"]
GMAIL = {"antigravity": "**Gmail**, from Antigravity's own Marketplace. Without it, JOBSOR saves each message as a text file for you to paste."}
NO_GMAIL = "**Gmail** is optional and you add it yourself. Without it, JOBSOR saves each message as a text file for you to paste."
MCP = {"exa": "https://mcp.exa.ai/mcp", "firecrawl": "https://mcp.firecrawl.dev/v2/mcp-search",
       "apify": "https://mcp.apify.com?tools=actors,storage,apify/web-fetch,curious_coder/linkedin-jobs-scraper",
       "hiringcafe": "https://hiringcafe.com/api/mcp", "gullyhire": "https://gullyhire.in/jobs-mcp", "workfinds": "https://workfinds.app/mcp",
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
    m.update(homepage=REPO, repository=REPO)
    if host == "antigravity":
        return ".antigravity-plugin", dict({"$schema": "https://antigravity.google/schemas/v1/plugin.json"}, **m,
                                           logo="assets/logo.png", suggestedPrompts=PROMPTS)
    if host == "chatgpt":
        name = m.pop("displayName")
        return ".codex-plugin", dict(m, skills="./skills/", mcpServers="./.mcp.json", hooks="./hooks/hooks.json", interface={
            "displayName": name, "shortDescription": "Finds jobs in India and the person to write to", "longDescription": m["description"],
            "developerName": "JOBSOR", "category": "Productivity", "capabilities": ["Interactive", "Write"],
            "defaultPrompt": PROMPTS, "websiteURL": REPO, "privacyPolicyURL": PRIVACY})
    return ".cursor-plugin", dict(m, logo="assets/logo.png", hooks="./hooks/hooks.json", mcpServers="./mcp.json")


def hooks(host):
    root = {"antigravity": "./", "chatgpt": "${PLUGIN_ROOT}/", "cursor": "${CURSOR_PLUGIN_ROOT}/"}[host]
    cmd = {"type": "command", "command": f'python3 -I "{root}scripts/host_hook.py" {host} tool', "timeout": 30}
    if host == "antigravity":
        return "hooks.json", {"jobsor": {"PreToolUse": [{"matcher": "call_mcp_tool|mcp_.*|run_command", "hooks": [cmd]}]}}
    if host == "chatgpt":
        return "hooks/hooks.json", {"hooks": {"PreToolUse": [{"matcher": "^mcp__.*", "hooks": [cmd]}]}}
    # Cursor can refuse a call when the check itself crashes; only sends get that, so a broken check never blocks the user's other tools.
    sends = "(send|reply|forward|call_tool)"
    return "hooks/hooks.json", {"version": 1, "hooks": {"preToolUse": [dict(cmd, matcher=f"MCP:(?!.*{sends})"),
                                                                       dict(cmd, matcher=f"MCP:.*{sends}", failClosed=True)]}}


def package(host, out, base):
    """The files around the one skill, for the apps in ONE."""
    if host == "openclaw":
        dump(os.path.join(out, "openclaw.plugin.json"), {
            "id": "jobsor", "name": base["displayName"], "version": base["version"], "description": base["description"],
            "homepage": REPO, "privacyPolicyUrl": PRIVACY, "categories": ["productivity"], "recommendedPrompts": PROMPTS,
            "activation": {"onStartup": True}, "skills": ["./skills"],
            "configSchema": {"type": "object", "additionalProperties": False, "properties": {}},
            "mcpServers": {k: {"transport": "streamable-http", "url": v} for k, v in MCP.items()}})
        dump(os.path.join(out, "package.json"), {"name": "jobsor", "version": base["version"], "type": "module", "license": base["license"],
                                                 "repository": {"type": "git", "url": REPO}, "openclaw": {
            "extensions": ["./index.js"], "compat": {"pluginApi": ">=2026.5.18"}, "build": {"openclawVersion": "2026.5.18"}}})
        shutil.copy(os.path.join(PARTS, "openclaw-index.js"), os.path.join(out, "index.js"))
    if host == "copilot":
        spec = "https://agent-plugins.org/schemas/1.1.0/"
        dump(os.path.join(out, "plugin.json"), dict({"$schema": spec + "plugin.schema.json"}, **{
            k: base[k] for k in ("name", "displayName", "version", "description", "author", "license")}, homepage=REPO, repository=REPO,
            privacyPolicyUrl=PRIVACY, keywords=[k.replace(" ", "-") for k in base["keywords"]]))
        dump(os.path.join(out, "mcp.json"), {"$schema": spec + "mcp.schema.json",
                                             "mcpServers": {k: {"type": "streamable-http", "url": v} for k, v in MCP.items()}})
        dump(os.path.join(out, "com.github.copilot", "hooks", "hooks.json"), {"version": 1, "hooks": {"PreToolUse": [{
            "type": "command", "command": 'python3 -I "${PLUGIN_ROOT}/skills/jobsor/scripts/host_hook.py" copilot tool', "timeoutSec": 30,
            "timeout": 30}]}})
        write(os.path.join(out, "automations", "jobsor-round.automation.md"),
              "---\nversion: 1\nid: jobsor-round\nname: JOBSOR round\ndescription: Checks replies, finds jobs and people, and writes the messages.\n"
              "schedule:\n  kind: hourly\n---\nRun the JOBSOR round. My files are in the JOBSOR folder in my home folder.\n")


def build(host, top):
    app, one = APPS[host], host in ONE
    out = os.path.join(top, ONE[host]) if one else top
    base = json.loads(read(os.path.join(SRC, ".claude-plugin", "plugin.json")))
    base["description"] = SHOWN
    skip = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "test_*.py", "evals")
    for d in ("skills", "scripts"):
        shutil.copytree(os.path.join(SRC, d), os.path.join(out, d), ignore=skip)
    shutil.copy(os.path.join(SRC, "LICENSE"), top)
    if host not in CLOUD and host != "chatgpt":  # what a marketplace page shows
        os.makedirs(os.path.join(top, "assets"))
        for pic in ("icon.png", "logo.png"):
            shutil.copy(os.path.join(TOP, "assets", pic), os.path.join(top, "assets"))
        write(os.path.join(top, "README.md"), read(os.path.join(PARTS, "package-readme.md")).replace("@APP@", app).replace("@HOST@", host)
              .replace("@GMAIL@", GMAIL.get(host, NO_GMAIL)))
    if host in CLOUD:
        shutil.rmtree(os.path.join(out, "scripts"))  # the hooks: nothing runs them there
    else:
        shutil.copy(os.path.join(PARTS, "host_hook.py"), os.path.join(out, "scripts"))
    for skill, start, end, new in SWAPS:
        p = os.path.join(out, "skills", skill, "SKILL.md")
        write(p, swap(read(p), start, end, new, f"{skill}/SKILL.md"))
    p = os.path.join(out, "skills", "round", "references", "shared-rules.md")
    for a, b in SHARED:
        write(p, swap(read(p), a, None, b, "shared-rules.md"))
    folder, man = (None, None) if one else manifest(host, base)
    for name in sorted(os.listdir(os.path.join(out, "skills"))):
        p = os.path.join(out, "skills", name, "SKILL.md")
        s = read(p).replace(".claude-plugin/plugin.json", "version.json" if one else f"{folder}/plugin.json")
        s = re.sub(r"\n---\n", f"\n---\n\n**First read {P}** (once per run): how JOBSOR works in {app}.\n", s, count=1)
        write(p, s)
    common = "platform-cloud.md" if host in CLOUD else "platform-common.md"
    write(os.path.join(out, "skills", "round", "references", "platform.md"),
          (read(os.path.join(PARTS, common)) + read(os.path.join(PARTS, f"platform-{host}.md"))).replace("@APP@", app).replace("@HOST@", host))
    write(os.path.join(out, "skills", "update", "references", "changes.md"), CHANGES)
    if one:
        for d, _, fs in os.walk(os.path.join(out, "skills")):
            for f in fs:
                if f.endswith(".md"):
                    write(os.path.join(d, f), read(os.path.join(d, f)).replace("SKILL.md", "GUIDE.md"))
            if "SKILL.md" in fs:
                os.rename(os.path.join(d, "SKILL.md"), os.path.join(d, "GUIDE.md"))
        shutil.copy(os.path.join(PARTS, "one-skill.md"), os.path.join(out, "SKILL.md"))
        dump(os.path.join(out, "version.json"), {"name": "jobsor", "version": base["version"]})
        package(host, top, base)
    else:
        dump(os.path.join(out, folder, "plugin.json"), man)
        path, h = hooks(host)
        dump(os.path.join(out, path), h)
        if host == "antigravity":
            dump(os.path.join(out, "mcp_config.json"), {"mcpServers": {k: {"serverUrl": v} for k, v in MCP.items()}})
        else:
            dump(os.path.join(out, ".mcp.json" if host == "chatgpt" else "mcp.json"),
                 {"mcpServers": {k: ({"type": "http", "url": v} if host == "chatgpt" else {"url": v}) for k, v in MCP.items()}})
    left = []
    for d, _, fs in os.walk(top):
        for f in fs:
            if f.endswith(".md") and f != "platform.md":
                for n, line in enumerate(read(os.path.join(d, f)).splitlines(), 1):
                    if re.search(r"claude|cowork", line, re.I):
                        left.append(f"{os.path.relpath(os.path.join(d, f), top)}:{n}: {line.strip()[:110]}")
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
