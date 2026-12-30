# JOBSOR in @APP@

Read this once per run, before anything else. JOBSOR was first made for Claude; this page says how the same work is done in @APP@. **Where it
differs from another JOBSOR page, this page is right.**

## Never send
In other apps JOBSOR's own check stops a wrong message before it goes. @APP@ has no place for that check, so here **the answer to "guard" is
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
Use @APP@'s own web search and page reading for the same step, with the same rules (never open linkedin.com, never get past a robot check).
Say once in the report which one is missing. Never ask for a key in the chat.

## Indeed
Skip it, and leave "indeed" out of the plan's sources, unless the user has connected an Indeed connector here. Indeed's alert mails are still read.

## Only one app
Only one app may run the hourly round, or people get the same mail twice. At setup ask "Is JOBSOR already running in another app?" and if yes,
make no schedule here.

## Attach the resume
Give the PDF in the draft tool's attachment field, in the form that tool asks for. Check the answer shows the file. If the tool takes no file: make
the draft without it, put "ATTACH: <file name>" in the draft's first line so it cannot be missed, and give the user the PDF in this chat.
