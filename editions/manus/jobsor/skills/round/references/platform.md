# JOBSOR in Manus

Read this once per run, before anything else. JOBSOR was first made for Claude; this page says how the same work is done in Manus. **Where it
differs from another JOBSOR page, this page is right.**

## Never send
In other apps JOBSOR's own check stops a wrong message before it goes. Manus has no place for that check, so here **the answer to "guard" is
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
Use Manus's own web search and page reading for the same step, with the same rules (never open linkedin.com, never get past a robot check).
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
A new Manus task may start with an empty computer, so nothing may live only there. Keep three files in the user's Google Drive, in a folder named
`JOBSOR`: the profile (a Google Doc or `profile.md`), the tracker (a Google Sheet with the tabs and the exact column names in
`skills/setup/references/tracker-columns.md`) and the resume PDFs. This needs the **Google Workspace** connector. At the start of a run read the profile
and the tracker from there; write every change back before the run ends, and read one changed row back to be sure. If Drive is not connected or a
write fails, stop, make no drafts and say so: without a tracker the same person could be written to twice.

## Connect
**Connectors** in the left menu: add **Gmail** and **Google Workspace** and sign in. **Exa** and **Firecrawl:** pick them if they are listed, or add a custom MCP
server with `https://mcp.exa.ai/mcp` and `https://mcp.firecrawl.dev/v2/mcp-search`. Optional free job sites, no sign-in, added the same way: `https://hiringcafe.com/api/mcp`, `https://gullyhire.in/jobs-mcp` and `https://workfinds.app/mcp`. If the Gmail connector cannot make a draft, save each message as a text
file in the Drive folder for the user to paste into Gmail.

## Schedule
**Automations > Create > Schedule**, time zone India, text `/jobsor Run the JOBSOR round. Profile: <link>. Tracker: <link>. Make drafts only, never send.` It runs in
the cloud with the laptop closed. Every run costs Manus credits, so do not suggest every hour: start with once a day at 9:30 AM, and tell the user to
look at what the first run cost before adding more.

## Update
**Skills > jobsor**: delete it, then **+ Add > Upload a skill** with the new `jobsor-manus.zip`. The files in Drive stay as they are.
