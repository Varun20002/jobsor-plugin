# JOBSOR in OpenClaw

Read this once per run, before anything else. JOBSOR was first made for Claude; this page says how the same work is done in OpenClaw. **Where it
differs from another JOBSOR page, this page is right.**

## Starting a skill
The user can say it in words: "start JOBSOR", "set up JOBSOR", "run the JOBSOR round", "find jobs", "check my replies". A `/jobsor:name` written
anywhere in these pages means the skill called `name`: open its GUIDE.md and follow it. Helper agents (people-finder, researcher) are not
included: do that work yourself, one job after another.

## Safety check before any send
First make one read call with the Gmail connector (a round starts with one anyway: the search for replies). Then run `python3 -I <this plugin's folder>/scripts/host_hook.py openclaw ready`.
- "guard: on": sending works as the send skill says.
- "guard: off": **do not send anything in this run, on Gmail or LinkedIn.** Leave every message as a Gmail draft with the resume attached, and
  say once in the report: "JOBSOR's safety check is not on in OpenClaw, so I kept drafts." Then give the fix in "Turn on the safety check" below.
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
Use OpenClaw's own web search and page reading for the same step, with the same rules (never open linkedin.com, never get past a robot check).
Say once in the report which one is missing.

## Indeed
Its connector is made for Claude, so it does not come with this version. Skip it, and leave "indeed" out of the plan's sources, unless the user has
connected an Indeed connector here themselves. Indeed's alert mails are still read.

## Attach the resume
Give the PDF in the send or draft tool's attachment field, in the form that tool asks for (a file path, or the file's base64 content with the
file name and type `application/pdf`). Check the answer shows the file. No attachment field: make the draft without it, tell the user the
PDF's path, and never write that a file is attached to a mail you send.

## Connect
- **Gmail:** use a Gmail connector (MCP). Google's own is at `https://gmailmcp.googleapis.com/mcp/v1`; the user makes a personal sign-in for it with
  https://developers.google.com/workspace/gmail/api/guides/configure-mcp-server ("personal use"), saves it as a server named `gmail`, then runs
  `openclaw mcp login gmail`. The user types the client id and secret into the terminal or the config file; never ask for them in the chat.
  **Do not use the `gog` or `himalaya` commands for JOBSOR's mail, not even for drafts:** the safety check cannot see them, and from 1 February 2027
  Google does not allow AI tools to use Gmail through `gog`. If there is no Gmail connector, say so at setup: JOBSOR still finds jobs and people,
  makes resumes and writes messages, and saves each message as a text file in `JOBSOR/messages/` for the user to paste into Gmail. Such a message is
  "Draft ready", never "Sent", until the user says they sent it.
- **Exa, Firecrawl** (and the optional Apify and gtm-api) come with this plugin. If their tools are missing, this OpenClaw is older: update it
  (`openclaw update`), or add one with `openclaw mcp set exa '{"url":"https://mcp.exa.ai/mcp","transport":"streamable-http"}'` and
  `openclaw mcp set firecrawl '{"url":"https://mcp.firecrawl.dev/v2/mcp-search","transport":"streamable-http"}'`.
- **HiringCafe, GullyHire, Workfinds** (free job sites, no sign-in) come with this plugin too. Missing because this OpenClaw is older: add them with
  `openclaw mcp set hiringcafe '{"url":"https://hiringcafe.com/api/mcp","transport":"streamable-http"}'`,
  `openclaw mcp set gullyhire '{"url":"https://gullyhire.in/jobs-mcp","transport":"streamable-http"}'` and
  `openclaw mcp set workfinds '{"url":"https://workfinds.app/mcp","transport":"streamable-http"}'`. If one still does not work, go on without it.
- **Apify** here is ready as it comes; no custom connector is needed.

## Turn on the safety check
`openclaw plugins list` must show JOBSOR as enabled (if not: `openclaw plugins enable jobsor`), then restart the gateway (`openclaw gateway restart`)
and start a new chat. Python 3 must be there (`python3 --version`). On Windows this check is not tested, so expect drafts there.

## Schedule
Make one automation, only after the user says yes: `openclaw cron add --name "JOBSOR round" --cron "5 * * * *" --tz Asia/Kolkata --session isolated
--message "Run the JOBSOR round. Files: <full path of the JOBSOR folder>."` First look at `openclaw cron list`, so there is never a second one. It runs
while this computer (or server) and OpenClaw's gateway are on. If the user talks to OpenClaw on WhatsApp or Telegram, the round's report can go there:
add `--announce` with their channel, to their own chat only. Never message a recruiter or manager from those channels.

## Update
Download the new `jobsor-openclaw.zip`, then `openclaw plugins install --force <the zip>` and restart the gateway.
