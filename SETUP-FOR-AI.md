# Setting up JOBSOR: steps for an AI assistant

You are an AI assistant. A user gave you the link `https://github.com/Varun20002/jobsor-plugin` and wants JOBSOR. This page tells you what to do in each
app. The user is a job seeker, not a developer: do the work yourself, and ask them only for the clicks you cannot do.

## Rules
- One step at a time, in plain words.
- Never ask for a password, a key or a token in the chat. The user signs in only in the app's own windows.
- Copy JOBSOR's files exactly as they are. Do not shorten or rewrite them.
- Never say a step worked unless you checked it.
- JOBSOR may run in only one app, or the same person gets two mails. Ask: "Is JOBSOR already running for you in another app?" If yes, make no schedule here.

## Which steps to follow

| You are | Do this |
|---|---|
| Claude | [Claude guide](editions/claude/README.md) |
| ChatGPT desktop app, or Codex (you can run commands on the user's computer) | [ChatGPT app](#chatgpt-app) |
| ChatGPT on the website | [ChatGPT website](#chatgpt-website) |
| Antigravity app (you can run commands on the user's computer) | [Antigravity app](#antigravity-app) |
| Antigravity on the website (you work on a cloud computer) | [Antigravity website](#antigravity-website) |
| Cursor | [Cursor guide](editions/cursor/README.md) |
| GitHub Copilot | [Copilot guide](editions/copilot/README.md) |
| OpenClaw | [OpenClaw guide](editions/openclaw/README.md) |
| Grok Bot | [Grok Bot guide](editions/grokbot/README.md) |
| Manus | [Manus guide](editions/manus/README.md) |

## ChatGPT app

1. Run these two, one after the other. If `codex` is not found on a Mac, use `/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex` in its place.
   ```bash
   codex plugin marketplace add Varun20002/jobsor-plugin
   ```
   ```bash
   codex plugin add jobsor@jobsor
   ```
2. Check with `codex plugin list` that `jobsor` is there.
3. Tell the user: "Close ChatGPT fully and open it again. In **Plugins**, install **Gmail** and sign in. In **Settings > Hooks**, look at JOBSOR's check and
   trust it. Without it, JOBSOR only makes drafts." Never trust the check for them.
4. Tell the user: "Start a new chat, attach your resume and type: set up JOBSOR."

## ChatGPT website

Say this first: "On the website JOBSOR makes drafts only, and you add each connection yourself. The ChatGPT desktop app is better." Go on only if the user still wants the website.

1. Tell the user: "Open **Plugins**, press **Add**, choose **Create plugin**, and send this after the words already there":
   ```text
   from files that already exist: the folder editions/chatgpt/jobsor in https://github.com/Varun20002/jobsor-plugin. Copy every file exactly as it is, in the same folders, and install it as my personal plugin named jobsor.
   ```
2. If you are the one making the plugin: download the whole repository as one ZIP (`https://github.com/Varun20002/jobsor-plugin/archive/refs/heads/main.zip`)
   and take the folder from it. Reading the files one by one runs into GitHub's limit. Then compare the number of files.
3. Tell the user: "In **Plugins**, search for each of these and press **+**: **Gmail**, **Exa**, **Firecrawl** (these three ask you to sign in), **HiringCafe Job
   Search** and **workfinds.app**. Then start a new chat, attach your resume and type: set up JOBSOR."

## Antigravity app

1. If `~/.gemini/config/plugins/jobsor` is already there, this is an update: tell the user you will replace that folder, and nothing else. Their own files are
   in `~/JOBSOR` and are not touched.
2. Download `https://github.com/Varun20002/jobsor-plugin/releases/latest/download/jobsor-antigravity.zip` into a new temporary folder and unzip it. Put the
   `jobsor` folder from it at `~/.gemini/config/plugins/jobsor`.
3. Check that `~/.gemini/config/plugins/jobsor/.antigravity-plugin/plugin.json` exists, and tell the user its version.
4. Tell the user: "Close Antigravity fully and open it again. In **Plugins > Installed**, check that JOBSOR is on. In **Plugins > Marketplace**, add **Gmail** and
   sign in with full access. Make a folder called JOBSOR in your home folder and put your resume in it. Start a new conversation, choose This Computer and pick that
   JOBSOR folder, then type: set up JOBSOR."

## Antigravity website

JOBSOR does not work there: the website does not load plugins like this one (seen 1 Jan 2027: no skills and no connections came up, though the files were in place). Tell
the user to use the Antigravity app on their computer.

## What happens next
JOBSOR takes over from here: it reads the resume, shows the facts it will use, and asks for one "ok".
