# JOBSOR

**A job-search agent for India that runs inside Claude and gets you to a person, not a portal.**

JOBSOR is a Claude plugin. Each round it:
- finds fresh jobs that fit you;
- works out who at the company should hear from you, with proof they work there now;
- finds their email;
- writes a short message using only facts you confirmed;
- sends it from your own Gmail, with a one-page resume tailored to that job;
- follows up until someone at the company replies.

You set it up once. After that it runs every hour on a schedule, even with your laptop closed, and reports what it did.

Version **0.2.65** · MIT licence · no server: everything stays in your own Claude account and your own Gmail.

---

## What it does

| Step | What happens |
|---|---|
| **Find jobs** | Reads your job-alert emails (LinkedIn, Naukri, Indeed, Instahyre, Hirist, Cutshort and more) and hiring posts on LinkedIn and X. It also checks company career boards. Each job gets a **Match score out of 100** against your own resume. Old, closed, wrong-city and wrong-level jobs are dropped. |
| **Route** | Decides whether the company is a startup, an MNC or a recruitment agency, and so who to contact: founder, hiring manager, recruiter or a referrer (plus one likely manager when none is confirmed). |
| **Find people** | Finds the right people with proof they work there **now**. Proof can be a hiring post, a team page or a recent profile. People who left, people abroad and people in the wrong team are dropped. Shared college or past company ranks first. |
| **Find email** | Finds or builds each person's email and checks it before use. Every address carries a label: `published`, `checked`, `checked (accept-all)` or `guessed`. A guess is never presented as found. |
| **Resume** | Makes a one-page PDF resume for each job, built only from your own resume lines. |
| **Write** | Writes one of these: a researched pitch to a founder or hiring manager (from their recent posts and company news), a recruiter note, a peer or referral ask, a follow-up (its text depends on who the person is), a thank-you, or a reply. It uses only facts you confirmed, and checks every message in code before it can go out. |
| **Send** | Sends from your Gmail within your daily limit (100 at most), 9 AM to midnight India time. If you choose drafts, it leaves Gmail drafts instead. Replies are always drafts for you to send. |
| **Follow up and stop** | Follows up by email on days 1, 2 and 4, with different text for each kind of person. The moment **anyone** at a company replies, it stops everything to that company. |
| **Report** | Ends each round with a short report: what was sent, what needs you, and any problem. |

### Who gets which message

| Person | When JOBSOR writes to them | What the message does | Follow-ups |
|---|---|---|---|
| **Hiring manager or founder** | Confirmed as hiring for this job: they posted it, the job page names them, or a colleague named them | Names a problem from the post, gives one result of yours that fits, says where you would start, and asks for 15 minutes | Days 1 and 2 each add a new fact; day 4 is a polite close |
| **Likely manager** | Nobody is confirmed. At most one per job: same function, above the job's level | The same pitch, but it also asks for the right person and never calls them the hiring manager | As above; day 4 asks for the right person's name and email |
| **Recruiter** | They hire for this kind of role, or posted the job | The job, 2 to 4 matching points and your resume | A short fixed reminder |
| **Peer** | A startup (up to 1,000 people) with no confirmed hiring manager | Asks for the name and email of the right person or HR | Each one makes the question easier to answer |
| **Referrer** | An MNC, or a startup where the hiring manager is confirmed | Asks for a referral and makes it easy to say no | Day 1 gives two lines they can paste |

If a reply gives someone's email, JOBSOR checks the address, then writes to that person. If it gives only a name, JOBSOR asks once for the email; with no answer in 3 days, it looks for the address itself and writes only if it is published or checked.

### LinkedIn (optional)
If you connect the optional **gtm-api** connector, JOBSOR also sends LinkedIn connection requests and messages, but only for the best fits:
- only the **day's top 3 jobs** (Match 75 or more), fixed for the day once picked;
- only to **hiring managers and peers it is sure of** (confidence 80 or more, scored in code);
- at most **5 requests and 10 messages a day**;
- never InMail, posts, comments or reactions.

When someone accepts, JOBSOR waits about 4 hours, then sends a short message: it thanks them for connecting, then makes the same pitch or peer ask as the email, in 600 characters or less. It follows up at most twice, 3 to 4 days apart.

Recruiters, referrers and likely managers stay on email. **Nobody is contacted on both at the same time:** if a request is not accepted in 3 days, JOBSOR withdraws it, then sends the email. If someone accepts after being emailed, they get one short LinkedIn message, only once the email follow-ups are over.

> LinkedIn's User Agreement forbids automation, so connecting LinkedIn carries a small risk to your account. Leave it off if you do not want that risk. JOBSOR works fully on email alone.

---

## Install

### claude.ai (Chat or Cowork), recommended
Rounds run in the cloud, so they keep going with your laptop closed.
1. Download `jobsor.zip` from [Releases](https://github.com/Varun20002/jobsor-plugin/releases/latest).
2. On claude.ai go to **Customize > Plugins > Upload** and choose the zip.

### Claude Code
```
/plugin marketplace add Varun20002/jobsor-plugin
```
```
/plugin install jobsor@jobsor
```
To update later:
```
/plugin marketplace update jobsor
```

---

## Set it up

1. **Connect Gmail** with Claude's own Gmail connector: claude.ai **Settings > Connectors > Gmail > Connect**.
   Gmail is not bundled in the plugin on purpose: Google's sign-in refuses connectors that register themselves.
2. **Connect Exa and Firecrawl** in the plugin's **Connectors** tab. Both are free to start.
3. Type **`/jobsor:start`**. It checks your connectors and tells you what is missing.
4. Type **`/jobsor:setup`** and send your resume. JOBSOR reads it and asks a few questions: roles, cities, level, daily limit, and send or drafts. Then it makes two things in your account:
   - your **profile** (the facts you confirmed and your settings);
   - your **tracker**, a spreadsheet with tabs Jobs, People, Messages, Seen and Log.

   It also creates the hourly **JOBSOR round** task, which is quiet from midnight to 9 AM India time.
5. After any plugin update, type **`/jobsor:update`** once. It runs only the steps that are new and never redoes setup.

### Connectors

| Connector | Needed? | Used for |
|---|---|---|
| Gmail (Claude's own) | **Required** | Reading alert emails and replies; sending or drafting your messages |
| Exa | **Required** | Web search for jobs, people, and pitch research |
| Firecrawl | **Required** | Reading public pages; LinkedIn's public post search (no LinkedIn login) |
| Hunter | Optional | Finding and checking emails (free plan works) |
| Apify | Optional | LinkedIn jobs search. Add it as a custom connector: `https://mcp.apify.com?tools=actors,storage,apify/web-fetch,curious_coder/linkedin-jobs-scraper` |
| Indeed | Optional | Indeed job search |
| Vibe Prospecting | Optional | Backup people and email lookup when Hunter runs out |
| gtm-api | Optional | LinkedIn requests and messages for the top jobs (see above) |
| Any `verify_email` connector | Optional | Checks guessed addresses before Hunter |

---

## Commands

| Command | What it does |
|---|---|
| `/jobsor:start` | What JOBSOR is, and a check of your connectors |
| `/jobsor:setup` | Build or change your profile and tracker |
| `/jobsor:round` | Run one full round now |
| `/jobsor:find-jobs` | Find new jobs. You can also paste a job link, a LinkedIn or X post, or a hiring-team screenshot |
| `/jobsor:route` | Startup, MNC or agency, and who to contact |
| `/jobsor:find-people` | Find people for a job |
| `/jobsor:find-email` | Find and check one person's email |
| `/jobsor:resume` | Tailored one-page resume for a job |
| `/jobsor:write` | Write a message |
| `/jobsor:send` | Send, or make drafts |
| `/jobsor:update` | Bring your setup up to date after an update |

You can also just say what you want: "find jobs", "who is the hiring manager at Razorpay", "write to them", "check my replies".

---

## Rules it always keeps

- **Nothing invented.** Messages and resumes use only facts you confirmed about yourself.
- **Guards in code, not just instructions.** Hooks refuse:
  - a Gmail send outside 9 AM to midnight India time, or above the daily limit;
  - an email to an address a checker called invalid;
  - a message that fails the message checks;
  - a LinkedIn action above its caps, or any LinkedIn action that is not a request or a message.
- **A reply stops everything to that company:** messages, drafts and follow-ups.
- **No contact databases bought or scraped.** People come from public pages, hiring posts and the connectors you choose.
- **Never** opens LinkedIn in your browser. LinkedIn sending happens only through gtm-api, and only if you connect it.

## Your data

JOBSOR has no server and sends nothing to its makers.
- **Your Claude account** holds your profile and tracker.
- **Your Gmail** is where alert emails are read and your messages are sent or drafted. Mail text is never copied into the tracker; only links, titles, companies, names and dates are kept.
- **Exa and Firecrawl** receive search queries (a company, a role, a person's name) and the addresses of public pages to read.
- **Optional connectors** receive only what their row in the table above says.

---

## For developers

```
.claude-plugin/marketplace.json   marketplace listing
plugins/jobsor/
  .claude-plugin/plugin.json      plugin manifest
  .mcp.json                       bundled connectors (Exa, Firecrawl, Apify, Indeed, gtm-api)
  skills/<name>/SKILL.md          one skill per command, with references/ and scripts/
  agents/                         people-finder and researcher (run several jobs side by side)
  hooks/hooks.json                send guard, LinkedIn guard, round stop hook
  scripts/                        guards and their tests
docs/                             handover, decisions, research notes
```

Rules that must hold every time are code, not prose:
- `jobsor.py`: plan, score, top jobs, channel, people;
- `fit.py`: person fit and confidence;
- `check_message.py`: message checks;
- `send-guard.sh`, `linkedin-guard.sh`: send caps.

Run the tests from `plugins/jobsor`. Each file runs as a script:

```bash
python3 -I skills/round/scripts/test_jobsor.py
```
```bash
python3 -I skills/send/scripts/test_check_message.py
```
```bash
python3 -I skills/find-people/scripts/test_fit.py
```
```bash
python3 -I scripts/test_linkedin_guard.py
```

At 0.2.65 these are 160, 278, 185 and 134 tests, all passing. Release steps and working rules are in [`CLAUDE.md`](CLAUDE.md); where things stand is in [`docs/HANDOVER.md`](docs/HANDOVER.md); what was decided and why is in [`docs/DECISIONS.md`](docs/DECISIONS.md).

## Licence

[MIT](plugins/jobsor/LICENSE)
