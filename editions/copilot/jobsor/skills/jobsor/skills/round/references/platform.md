# JOBSOR in GitHub Copilot in VS Code (or the Copilot CLI)

Read this once per run, before anything else. JOBSOR was first made for Claude; this page says how the same work is done in GitHub Copilot in VS Code (or the Copilot CLI). **Where it
differs from another JOBSOR page, this page is right.**

## Starting a skill
The user can say it in words: "start JOBSOR", "set up JOBSOR", "run the JOBSOR round", "find jobs", "check my replies". A `/jobsor:name` written
anywhere in these pages means the skill called `name`: open its GUIDE.md and follow it. Helper agents (people-finder, researcher) are not
included: do that work yourself, one job after another.

## Safety check before any send
First make one read call with the Gmail connector (a round starts with one anyway: the search for replies). Then run `python3 -I <this plugin's folder>/scripts/host_hook.py copilot ready`.
- "guard: on": sending works as the send skill says.
- "guard: off": **do not send anything in this run, on Gmail or LinkedIn.** Leave every message as a Gmail draft with the resume attached, and
  say once in the report: "JOBSOR's safety check is not on in GitHub Copilot in VS Code (or the Copilot CLI), so I kept drafts." Then give the fix in "Turn on the safety check" below.
Never write or change the file this command reads. Send only with a Gmail connector's send tool, never through a terminal command (unless this page has a part "Gmail here is a command"), a
browser page or a script. If the Gmail connector has no send tool, or no way to attach a file, keep drafts and say so once.
The check at the end of a round (that all due sources ran) does not exist here: before the report, go through the plan's `due` list yourself.
An address a checker called invalid is not caught by code here: look at the check's result again before each send.

## Files
Keep the profile and the tracker in the user's home folder, in `JOBSOR/`:
- `profile.md`: the layout in the setup skill's `references/profile-template.md`.
- `tracker/`: one CSV file per tab (`Jobs.csv`, `People.csv`, `Messages.csv`, `Seen.csv`, `Log.csv`), first row = the exact column names in the setup
  skill's `references/tracker-columns.md`. Read and write them with Python's `csv` module, UTF-8. Before each write, copy the file to
  `tracker/backup/`. Write a changed file to a new name first, then rename it over the old one, so a stopped run never leaves half a file.
- `resumes/`: the PDFs.
If the user already has a JOBSOR profile and tracker from another app, ask for them once instead of making new ones. **Only one app may run the
hourly round**, or people get the same mail twice: ask "Is JOBSOR already running in another app?" during setup, and if yes, do not make a schedule here.

## If Exa or Firecrawl is not connected
Use GitHub Copilot in VS Code (or the Copilot CLI)'s own web search and page reading for the same step, with the same rules (never open linkedin.com, never get past a robot check).
Say once in the report which one is missing.

## Indeed
Its connector is made for Claude, so it does not come with this version. Skip it, and leave "indeed" out of the plan's sources, unless the user has
connected an Indeed connector here themselves. Indeed's alert mails are still read.

## Attach the resume
Give the PDF in the send or draft tool's attachment field, in the form that tool asks for (a file path, or the file's base64 content with the
file name and type `application/pdf`). Check the answer shows the file. No attachment field: make the draft without it, tell the user the
PDF's path, and never write that a file is attached to a mail you send.

## Connect
- **Gmail:** Copilot has no Gmail of its own. If a Gmail connector (MCP server) is present and can search and draft, use it. Google's own is at
  `https://gmailmcp.googleapis.com/mcp/v1` (steps: https://developers.google.com/workspace/gmail/api/guides/configure-mcp-server, "personal use"); add
  it with **MCP: Add Server** and call it `gmail`. The user types the client id and secret into VS Code's own box; never ask for them in the chat.
  If there is none, say so at setup: JOBSOR still finds jobs and people, makes resumes and writes messages, and saves each message as a text file in
  `JOBSOR/messages/` for the user to paste into Gmail. Such a message is "Draft ready", never "Sent", until the user says they sent it.
- **Exa, Firecrawl** (and the optional Apify and gtm-api) come with this plugin; sign in where asked.
- **HiringCafe, GullyHire, Workfinds** (free job sites, no sign-in) come with this plugin too. If one is missing or off, go on without it.
- **Apify** here is ready as it comes; no custom connector is needed.

## Turn on the safety check
In VS Code open **Agent Customizations > Plugins**; JOBSOR must be on. Then start a new chat. In the Copilot CLI: `copilot plugin list`. Python 3 must
be there (`python3 --version`). A company or college account may have hooks switched off; then it stays off and JOBSOR keeps drafts. On Windows this
check is not tested, so expect drafts there.

## Schedule
VS Code can run it every hour: open **Automations**, pick **JOBSOR round** under **Templates from Plugins**, look at it, tick **Enabled** and save. Tell
the user: keep the computer on and VS Code open, and look at the first runs. Only a local automation, never a GitHub cloud one: the user's files and
the safety check are not there. In the Copilot CLI there is no schedule: the user says "run the JOBSOR round".

## Update
VS Code: download the new `jobsor-copilot.zip`, replace the old `jobsor` folder with the new one, and open VS Code again. Copilot CLI: `copilot plugin update jobsor`. Then start a new chat.
