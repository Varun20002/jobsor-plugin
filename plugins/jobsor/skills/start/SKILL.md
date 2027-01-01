---
name: start
description: Start or check JOBSOR, the job-search plugin for India. Use when the user types /jobsor:start, says "start JOBSOR", asks what JOBSOR does or how to set it up, or asks whether their JOBSOR connectors are working.
---

# Start JOBSOR

JOBSOR helps a job seeker in India reach a real person for each job: it finds fresh jobs, finds the hiring manager, founder, recruiter or
referrer with proof they work at the company now, finds their email, writes a short researched message from facts the user confirmed,
sends it from the user's Gmail or leaves a draft, tracks everything, and follows up until someone at the company replies.

## What to do

1. **Say what JOBSOR does** in one short line: "JOBSOR finds jobs, finds the right person, writes and sends for you, every hour."

2. **Check the three connectors** (gtm-api is optional and is not checked here), one harmless read each. Do not send, draft, or change anything.
   - **Gmail:** search the user's mail for one message from the last day (any message). Report only "works" or the error. Do not show
     the message.
   - **Exa:** one web search for `jobs hiring in India this week`. Report "works" or the error.
   - **Firecrawl:** one search for `careers page Razorpay`. Report "works" or the error.
   Gmail is **Claude's own Gmail connector**, not one inside the plugin (Google's sign-in only works with the connector Claude itself
   registered with Google). If Gmail is missing, tell the user: on claude.ai open **Settings, then Connectors**, find **Gmail**, click
   Connect and sign in with Google; in Claude Code the same connector appears once they are signed in with that Claude account. If Exa or
   Firecrawl is missing, tell the user to add it on the plugin's **Connectors** tab (Customize, then Plugins, then JOBSOR, then
   Connectors), then sign in.
   If two Gmail connectors answer, use the one that works and ignore the other.

3. **Report in one line** if all work ("Gmail, Exa and Firecrawl work."); otherwise one line per broken one with the fix. No table.

4. **Next step:** when all three work and there is no profile, go straight into the setup skill: "Attach your resume PDF and I'll set
   everything up."  If a JOBSOR profile already exists and its "Plugin version:" is older than this plugin's version (or missing), say "JOBSOR was
   updated; type `/jobsor:update` to add what's new (a minute or two)." If the versions are the same but the user says they installed a newer JOBSOR, say: "This chat may have the old copy: on claude.ai open Customize > Plugins, remove JOBSOR, add it again, then start a new chat." Otherwise, if a profile exists, run a round now (`/jobsor:round`) without asking.

## What JOBSOR can do (for "what can you do")
- `/jobsor:update`: after JOBSOR is updated, runs only what is new for you.
- `/jobsor:setup`: your profile (confirmed facts, roles, cities, sending) and tracker, and the hourly round.
- `/jobsor:round`: replies and bounces, follow-ups, new jobs every round, people, messages, a report.
- `/jobsor:find-jobs`: jobs from links you paste, your job-alert emails, hiring posts, companies you name, and three free job sites (HiringCafe, GullyHire, Workfinds).
- `/jobsor:find-people`: the hiring manager, founder, recruiter or referrer for a job, each with proof they work there now.
- `/jobsor:resume`: a one-page resume tailored to one job, from your own resume lines only; the round makes one for every job it writes for.
- `/jobsor:write` and `/jobsor:send`: a short message from your confirmed facts, as a Gmail draft or sent for you, with that job's resume.
- HiringCafe, GullyHire and Workfinds (more jobs, free, no sign-in) come with the plugin. If their tools are missing, turn them on in the plugin's Connectors tab.
- Optional connectors that help: Apify (LinkedIn jobs, about $0.20 a day at most on your own Apify account; added as a custom connector, not from Claude's own Apify connector, which cannot run the LinkedIn jobs search. Setup shows the address: https://mcp.apify.com?tools=actors,storage,apify/web-fetch,curious_coder/linkedin-jobs-scraper), Hunter (find and check emails), Vibe Prospecting (a
  backup for people and emails when Hunter runs out, from Claude's own Connectors), Indeed
  (more jobs), Google Calendar (interviews), gtm-api (optional: sends LinkedIn connection requests and messages for the day's top 3 jobs and the
  surest people only, free, at most 5 requests and 10 messages a day; sign in at app.gtm-api.com and click Allow when Claude asks; setup or
  `/jobsor:update` asks once; until the profile says `Connected: yes (gtm-api)` nothing goes on LinkedIn).

## Rules
- **Shared rules:** follow `skills/round/references/shared-rules.md` (read it once per run; a round has already read it).
