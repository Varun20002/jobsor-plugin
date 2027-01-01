# JOBSOR in Grok Bot

Read this once per run, before anything else. JOBSOR was first made for Claude; this page says how the same work is done in Grok Bot. **Where it
differs from another JOBSOR page, this page is right.**

## Never send
In other apps JOBSOR's own check stops a wrong message before it goes. Grok Bot has no place for that check, so here **the answer to "guard" is
always off: do not send anything, on Gmail or LinkedIn**, not even if the profile says "send for me" or a sending tool is there. Make a Gmail
draft for every message, with the resume attached, and tell the user how many drafts are waiting. The user reads and sends them from Gmail.
At setup do not offer sending; write "drafts" in the profile. Leave the LinkedIn step (gtm-api) out.
Before a follow-up, look in Gmail's Sent folder: a draft counts as sent only if it is there. Write its real sent time in the tracker then.
Still run the message check (`skills/send/scripts/check_message.py`) before making each draft, as the send page says.

## Starting a page
The user can say it in words: "start JOBSOR", "set up JOBSOR", "run the JOBSOR round", "find jobs", "check my replies". A `/jobsor:name` written
in these pages means `skills/name/GUIDE.md`. Helper agents (people-finder, researcher) are not included: do that work yourself, one job after
another. The check at the end of a round (that all due sources ran) does not exist here: before the report, go through the plan's `due` list yourself.
If Python cannot run, make no drafts and say so.

## If Exa or Firecrawl is not connected
Use Grok Bot's own web search and page reading for the same step, with the same rules (never open linkedin.com, never get past a robot check).
Say once in the report which one is missing. Never ask for a key in the chat.

## Indeed
Skip it, and leave "indeed" out of the plan's sources, unless the user has connected an Indeed connector here. Indeed's alert mails are still read.

## Only one app
Only one app may run the hourly round, or people get the same mail twice. At setup ask "Is JOBSOR already running in another app?" and if yes,
make no schedule here.

## Attach the resume
Give the PDF in the draft tool's attachment field, in the form that tool asks for. Check the answer shows the file. If the tool takes no file: make
the draft without it, put "ATTACH: <file name>" in the draft's first line so it cannot be missed, and give the user the PDF in this chat.

## Files
Grok Bot's cloud computer keeps its files. Keep everything in one folder there, `JOBSOR/` in the shared workspace: `profile.md` (the layout in
`skills/setup/references/profile-template.md`), `tracker/` with one CSV file per tab (`Jobs.csv`, `People.csv`, `Messages.csv`, `Seen.csv`, `Log.csv`; first row
= the exact column names in `skills/setup/references/tracker-columns.md`; read and write with Python's `csv` module, UTF-8, copying the old file to
`tracker/backup/` first), and `resumes/`. All the user's Bots can see this folder; say that once at setup.

## Connect
- **Gmail:** **Connect apps** in the sidebar, find **Gmail**, add it and sign in. Any Bot can then use it.
- **Exa, Firecrawl:** **Connect apps > Add a custom connector > Remote HTTPS**, with `https://mcp.exa.ai/mcp` and
  `https://mcp.firecrawl.dev/v2/mcp-search`. **Apify** (optional, for LinkedIn jobs): the same way, with
  `https://mcp.apify.com?tools=actors,storage,apify/web-fetch,curious_coder/linkedin-jobs-scraper`, then sign in.
- **HiringCafe, GullyHire, Workfinds** (free job sites, no sign-in) optional: the same way, with
  `https://hiringcafe.com/api/mcp`, `https://gullyhire.in/jobs-mcp` and `https://workfinds.app/mcp`.
- Never open linkedin.com in the Bot's browser, even if the user is signed in there.

## Schedule
A routine on this Bot: name "JOBSOR round", every hour from 9 AM to 11 PM, time zone India, text `Run the JOBSOR round with the jobsor skill. My files
are in the JOBSOR folder in the shared workspace. Make drafts only, never send.` It runs in the cloud with the laptop closed. Every run uses the plan's
allowance, so ask the user first if they want it every hour or three times a day (9 AM, 2 PM, 7 PM).

## Update
Get the new `jobsor-grokbot.zip`, unzip it over the old skill and save the skill again. The JOBSOR folder stays as it is.
