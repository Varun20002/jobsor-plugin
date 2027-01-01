# JOBSOR in the ChatGPT desktop app or Codex

Read this once per run, before anything else. JOBSOR was first made for Claude; this page says how the same work is done in the ChatGPT desktop app or Codex. **Where it
differs from another JOBSOR page, this page is right.**

## Starting a skill
The user can say it in words: "start JOBSOR", "set up JOBSOR", "run the JOBSOR round", "find jobs", "check my replies". A `/jobsor:name` written
anywhere in these pages means the skill called `name`: open its SKILL.md and follow it. Helper agents (people-finder, researcher) are not
included: do that work yourself, one job after another.

## Safety check before any send
First make one read call with the Gmail connector (a round starts with one anyway: the search for replies). Then run `python3 -I <this plugin's folder>/scripts/host_hook.py chatgpt ready`.
- "guard: on": sending works as the send skill says.
- "guard: off": **do not send anything in this run, on Gmail or LinkedIn.** Leave every message as a Gmail draft with the resume attached, and
  say once in the report: "JOBSOR's safety check is not on in the ChatGPT desktop app or Codex, so I kept drafts." Then give the fix in "Turn on the safety check" below.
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
Use the ChatGPT desktop app or Codex's own web search and page reading for the same step, with the same rules (never open linkedin.com, never get past a robot check).
Say once in the report which one is missing.

## Indeed
Its connector is made for Claude, so it does not come with this version. Skip it, and leave "indeed" out of the plan's sources, unless the user has
connected an Indeed connector here themselves. Indeed's alert mails are still read.

## Attach the resume
Give the PDF in the send or draft tool's attachment field, in the form that tool asks for (a file path, or the file's base64 content with the
file name and type `application/pdf`). Check the answer shows the file. No attachment field: make the draft without it, tell the user the
PDF's path, and never write that a file is attached to a mail you send.

## Connect
- **Gmail:** in the ChatGPT desktop app open **Plugins**, install **Gmail**, and sign in.
- **Exa, Firecrawl** (and the optional Apify and gtm-api) come with this plugin; sign in when ChatGPT asks, or in **Settings > MCP servers**.
- **HiringCafe, GullyHire, Workfinds** (free job sites, no sign-in) come with this plugin too. If one is missing or off, go on without it.
- **Apify** here is ready as it comes; no custom connector is needed.

## Turn on the safety check
ChatGPT runs a plugin's check only after the user has trusted it: **Settings > Hooks** (or **Review hooks** near the message box), then trust
JOBSOR's check and start a new chat. In the Codex terminal, type `/hooks`. After every JOBSOR update it must be trusted again.
On Windows this check is not tested, so expect drafts there.

## Schedule
Ask ChatGPT to make a scheduled task in this app: name "JOBSOR round", every hour, in the JOBSOR folder, text `Run the JOBSOR round. Files: <full path of
the JOBSOR folder>.` Tell the user: keep the computer on and the ChatGPT app open, and look at the first few runs under **Scheduled**. If Gmail
refuses to send in a scheduled run because it needs the user's OK, leave a draft and carry on; never look for a way around the OK.

**ChatGPT on the website:** JOBSOR works there, with limits. The safety check does not run, so never send from it: drafts only. The connectors inside
this plugin cannot be called in a chat there. The user adds the same ones from ChatGPT's own list instead: **Plugins**, search the name, press **+**:
**Gmail**, **Exa** and **Firecrawl** (each asks for a sign-in), **HiringCafe Job Search** and **workfinds.app** (one click, no sign-in). GullyHire is not in that list:
go on without it. HiringCafe's tools have longer names there: `search_hiringcafe_jobs` is `search_jobs` and `get_hiringcafe_job_details` is `get_job_details`.
Use the built-in web search only in place of one that is not connected, and say so in the report. The user's JOBSOR folder on their computer is not there: keep the files in the chat's own storage and give the user a zip of them at
the end. The phone app is not tested.

## Update
In the desktop app, in the Codex terminal: `codex plugin marketplace upgrade jobsor`, then `codex plugin add jobsor@jobsor`. Trust the check again, and
start a new chat.
On the website these commands do not work. There: open **Plugins**, open JOBSOR, press **⋯**, choose **Edit with ChatGPT**, and send: "Replace every file with the
newest ones from the folder editions/chatgpt/jobsor in https://github.com/Varun20002/jobsor-plugin, exactly as they are." Then start a new chat.
