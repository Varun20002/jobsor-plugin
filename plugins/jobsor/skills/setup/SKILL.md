---
name: setup
description: Set up JOBSOR for a job seeker. Use when the user types /jobsor:setup, sends their resume to start JOBSOR, says "set me up", or wants to change their JOBSOR profile (roles, cities, facts, sending, alerts). Builds the profile and tracker every other JOBSOR skill reads.
---

# Set up JOBSOR

Setup turns the user's resume and a few answers into two files every JOBSOR skill reads first:
1. **"JOBSOR profile"**: a document. Layout in `references/profile-template.md`.
2. **"JOBSOR tracker"**: a spreadsheet with tabs Jobs, People, Messages, Seen, Log. Columns in `references/tracker-columns.md`.

It ends with a scheduled task, "JOBSOR round", so the work runs without the user.

If a profile already exists, read it first and change only what the user asks; never start over without asking.

## Steps (fast: two messages from the user, then everything runs by itself)

Setup is quick and leads straight into autopilot. Ask nothing that can be read from the resume, the inbox or a sensible default.

1. **Get the resume** (if it is not attached yet): one line, "Attach your resume PDF (or paste it) and I'll set everything up."
2. **Read it yourself, silently:**
   - Split it into numbered **fact lines** (each role, project, result, skill, degree), in the user's own words, numbers exactly as written.
   - Take every link out of it yourself, including links hidden behind words (PDF: `pypdf` `/Annots` `/URI` or `pdfplumber`
     `page.hyperlinks`; DOCX: its relationships file). Never ask for links; never guess one.
     The one exception: if the LinkedIn link starts with google.com/url or is not a linkedin.com/in/ link, ask for the real one
     (LinkedIn app: your profile, Share, Copy link) and save it exactly as pasted.
   - Save the resume line for line (summary included) as the profile's **Resume source**; tailored resumes use only it.
   - Fill the rest from the resume with defaults: roles = the 2 or 3 titles it fits, related titles = 4 to 8 other titles
     used for the same work in the user's field (any field: engineering, design, data, sales, finance, operations...), level and years from the dates, cities = the city on
     the resume (plus "Remote"), company kinds = startup, product MNC, GCC, never contact = current employer.
   - Find the connected Gmail address and check which alert senders reached it in the last 30 days (Naukri, LinkedIn, Wellfound,
     Instahyre, Cutshort, Hirist, Foundit, Internshala, Jack & Jill, Indeed, Glassdoor, Jobsora). Never show mail text.
3. **One confirm message** (the only real question), short, in this shape:
   ```
   Facts I'll use (only these, ever):
   1. ... 2. ... (one short line each)
   Roles: A, B (also: related titles) · Level: Entry · Cities: Bengaluru, Remote · Skip: <current employer>
   Sending: send for me, up to 100 a day, 9 AM to midnight (or say "drafts")
   Reply "ok", or fix anything (for example "remove 4, add Pune").
   ```
   Any line the user removes is removed from the Resume source too. "ok" means everything as shown. **Sending is "send for me" unless
   the user said "drafts".** Guessed emails are checked first and then sent; replies stay drafts.
4. **Apify for LinkedIn jobs** (optional, asked once, never blocks setup). After "ok" and before the schedule, look at the tools
   in this session. Apify is **ready** if a tool named `call-actor` from an Apify server is present (with `get-dataset-items`), or a tool
   whose name ends `curious_coder--linkedin-jobs-scraper` is present.
   - Ready: say only "Apify: ready (LinkedIn jobs)".
   - An Apify connector is connected but not ready (tools like `apify--rag-web-browser` or `apify--web-fetch`, but no `call-actor` and no
     LinkedIn jobs tool): that is Claude's own Apify connector. Say: "Optional, for LinkedIn jobs: Claude's own Apify connector can't
     run the LinkedIn jobs search. Add Apify as a custom connector instead: on claude.ai open Settings > Connectors > Add custom
     connector. Name: Apify JOBSOR. URL:
     https://mcp.apify.com?tools=actors,storage,apify/web-fetch,curious_coder/linkedin-jobs-scraper
     Leave the OAuth fields empty, click Add, then Connect and sign in to your Apify account (free; about $0.20 a day at most). Then
     turn it on for this chat (the + menu > Connectors), or say skip."
   - No Apify at all: the same message without its first sentence (start from "Optional, for LinkedIn jobs: add Apify as a custom
     connector ...").
   - "skip" is fine: JOBSOR works without Apify (LinkedIn jobs then come only from alert mails and hiring posts). Never ask again in setup
     after a skip. Do not wait for the answer: go on with the schedule and the first round. Never ask for an Apify token and never put
     a token in the address.
4b. **LinkedIn through gtm-api** (optional, asked once, never blocks setup; the same words as the update step `linkedin-061`). Say it in
   three lines: (1) it is free and sends at most 5 connection requests and 10 messages a day; (2) LinkedIn's rules forbid automation, so
   there is a small risk to the LinkedIn account; (3) gtm-api holds the LinkedIn sign-in, JOBSOR never sees the password. Ask: "Use LinkedIn
   for the best jobs and the surest people? yes, or skip." (Everything else, and recruiters always, stays on Gmail.)
   - **yes:** tell the user to make a free account at app.gtm-api.com and connect their LinkedIn there, then click Allow when Claude
     first calls gtm-api (the `gtm-api` connector comes with the plugin; no key, no token is ever typed here). Ask once: "Do you have LinkedIn
     Premium? yes or no" (a free account has only about 3 connection notes a month, so a free account sends requests with no note). Write the
     profile's LinkedIn section: `Connected: yes (gtm-api)` only after one harmless read through gtm-api worked (`list_toolsets`); if it did
     not work yet, write `Connected: no` and say what is missing. Until the profile says `Connected: yes (gtm-api)`, nothing goes on LinkedIn.
   - **skip or no answer:** write `Connected: no`; everything stays on Gmail. Never ask again in setup.
   Do not wait for the answer: go on with the schedule and the first round.
5. **Then do everything without asking again:** write the files, create the schedule, run the first round now.

Never ask for sample messages, a writing voice, template changes, reply facts (CTC, notice period; ask only later, when a reply needs
them) or anything already shown. Every user gets the same templates and voice from `references/profile-template.md`.

## Write the files

- Keep both files **online**, so the round can run in the cloud with the laptop closed: the **Claude Docs** connector (a doc and a
  sheet) first, else the **Google Drive** connector (a Google Doc and a Google Sheet). Only if neither is there, use a folder `JOBSOR/`
  with `profile.md` and `tracker.xlsx` (Cowork or Claude Code), and then the round needs the computer on.
- Nothing else needs saving: tailored resumes are built fresh from the profile's Resume source in each round (resume skill).
- Fill the profile from `references/profile-template.md`, copying the voice and templates exactly as written and the "Plugin version:" line (the `version`
  in this plugin's `.claude-plugin/plugin.json`). Create the tracker with the exact tab and
  column names in `references/tracker-columns.md`, empty except the header rows, and the Log tab's first row: today's date, "Setup done".

## The scheduled task

Create it right away (the user only clicks to approve if Claude asks). **Prefer a cloud schedule**: it runs on Anthropic's servers, so
it keeps going with the laptop closed and the report reaches the phone.
- **Name:** JOBSOR round
- **When:** every hour (the round does nothing between midnight and 9 AM India time and reads new alert emails every round; the LinkedIn post
  search runs three times a day).
- **Instructions** (self-contained, so a fresh cloud run needs nothing else): `Run the JOBSOR round (/jobsor:round). Profile: <profile
  link>. Tracker: <tracker link>.`
Where:
1. **Cloud (best):** if this Claude has cloud scheduling tools (for example `create_trigger` / `list_triggers`, as on claude.ai), create
   the round there, hourly. First check `list_triggers` so there is never a second JOBSOR round.
2. **Desktop (only if there is no cloud scheduling):** the desktop app's scheduled task (Scheduled > New task > Set up manually > name
   "JOBSOR round", the instructions above, Hourly > Save). Tell the user in one line: "This one runs only while your computer is on;
   set JOBSOR up once on claude.ai to run it with the laptop closed."
Each round's report reaches the user as a Claude notification (phone and computer); nothing else is needed.

## Finish

Run the first round now (round skill), without asking. Then reply with only the results, for example:
```
Done. Profile, tracker and hourly round are set; JOBSOR now runs by itself.
First round: 6 jobs, 6 emails sent, 0 drafts.
To do once: turn on Naukri and LinkedIn alerts for <your roles> to you@gmail.com.
Files: <link>
```
Name only alert sites that are missing. No other explanations.

## Rules
- **Shared rules:** follow `skills/round/references/shared-rules.md` (read it once per run; a round has already read it).
