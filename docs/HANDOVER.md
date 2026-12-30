# JOBSOR plugin: where things stand (30 Dec 2026)

Read `CLAUDE.md` first (rules, layout, release steps). This page is the state of play and what is next. Decisions and their reasons are
in `DECISIONS.md`; research notes in `RESEARCH.md`. Update this page at the end of every session.

## Versions
- **Repo is public** (github.com/Varun20002/jobsor-plugin, 12 Dec 2026): full `README.md`, top-level MIT `LICENSE`, description and topics set,
  each GitHub release carries that version's `jobsor.zip` (latest: `v0.2.67`). Local-only folders are listed in `.git/info/exclude` and are never committed. Skills
  refer only to "an email checker connector (a `verify_email` tool)" in general words.
- **Versions for other apps** (30 Dec 2026, made from 0.2.65; the Claude plugin itself did not change): ChatGPT desktop app/Codex, Google Antigravity,
  Cursor. Generated from `plugins/jobsor` into `editions/`. **Tested:** 139 checks with made-up calls in each app's shape; a real Codex 0.164 run with a fake
  model and a fake Gmail (11 skills, 4 connectors and the check load; with the check trusted a mail with no file was blocked and a good one passed;
  untrusted, `ready` says off). **Not tested:** Antigravity and Cursor themselves, any real Gmail in the three apps, ChatGPT's own Gmail plugin (tool
  names, attachments, sending in a scheduled run, whether the check sees its calls), schedules, a full round, Windows.
- **Four more apps** (30 Dec 2026, same 0.2.65): OpenClaw, GitHub Copilot (VS Code and CLI), Grok Bot, Manus. In these JOBSOR is one skill named `jobsor` that
  opens its 11 pages. **Tested:** `test_editions.py` (290 checks); a real OpenClaw 2026.5.18 in a throwaway home with a fake model and fake Gmail: it
  installs from the zip, the skill is listed, a mail with no file is blocked, a good one passes, and if the check cannot run only sends are stopped.
  **Not tested:** VS Code, Copilot CLI, Grok Bot and Manus themselves (the install steps and menu names come from their docs), OpenClaw with a real model,
  the connectors shipped in OpenClaw's manifest (older OpenClaw ignores them), any real Gmail, schedules, a full round, Windows.
- **Plugin 0.2.67** (30 Dec 2026) is the latest: it closes the gaps 0.2.66 left (claims without digits, cut-off mail calls). **Not tested:** any real Gmail or LinkedIn send, the real apps, a real
  schedule, rounds on two different devices at once, days of real use, Windows.
- **Plugin 0.2.66** (30 Dec 2026): the stress test and its fixes (below).
- **Plugin 0.2.65** (30 Dec 2026): six fixes from the 30 Dec audit (table below). **Unit tests only, no live round.** Whether gtm-api can
  withdraw a request is not seen live; the round has a fallback ("Not withdrawn").
- **Plugin 0.2.64** (30 Dec 2026): LinkedIn wording and the 4-hour wait. **No real LinkedIn call has been made yet.**
- **Plugin 0.2.63** (commit 3f8f1a0, 30 Dec 2026): pushed and released. It follows 0.2.62
  (commit 271a502, same day). What they changed is in the table below; why is in `DECISIONS.md`. **Not confirmed:** the zip upload on
  claude.ai and `/jobsor:update` (steps `templates-063`, `tracker-063`). **No live round has run on either version.**
- **Plugin 0.2.61** (commit 5a76156, pushed 9 Dec 2026; zip sent; docs and README commit cb4bdc0, 12 Dec 2026) is released. It adds LinkedIn through the gtm-api connector. **No real LinkedIn or gtm-api call has been made or tested** (all tests use fake calls);
  **whether Rahul has uploaded the zip and run `/jobsor:update` (steps `linkedin-061`, `tracker-061`) is not confirmed.** The first live test is one connection request to one person the owner picks, on Rahul's account, and needs the owner's yes. Until a
  profile says `Connected: yes (gtm-api)`, nothing goes on LinkedIn. gtm-api's real action names and its preview/confirm shape (the
  `commit_token` field) are taken from its published description, not yet seen live: the guard classifies actions by words in the name and
  refuses a confirm whose action it cannot tell.
- Versions 0.2.55 to 0.2.60 are listed in `plugins/jobsor/skills/update/references/changes.md` (this page's table stops at 0.2.54).
- **Plugin 0.2.54** is pushed and installed on the owner's Mac (6 Dec 2026; the user is now Rahul's account, the zip sent for upload). The zip was sent to the owner; **whether he uploaded 0.2.47 / 0.2.48 on
  claude.ai is not confirmed** (0.2.46 was uploaded on 27 Nov). Check by asking him, or by the version a cloud round reports.

## What the last versions did (newest last)
| Version | What changed |
|---|---|
| 0.2.42 | Code keeps the round's rules: `jobsor.py plan` (sources due per window: morning 9-15, afternoon 15-21, night 21-24), Indeed hook (no level words), stop hook (due sources must run), `score` script (Level only 15/12/8, stretch cap 60), `people` script (targets), agency with a named client is routed twice |
| 0.2.43 | Stop hook only in real rounds (the round skill ran, or the chat starts with "Run the JOBSOR round" or "/jobsor:round") |
| 0.2.44 | `people --job` keeps a log; the stop hook refuses to end a round while a job sent a NEW message has a people run not "done" |
| 0.2.45 | Every guessed address is checked before sending; label `checked (accept-all)`; profile line "Send to guessed, unchecked emails" retired; send hook refuses a new email to an unchecked address (reads the transcript: a verifier call with a valid/accept_all status, or the tracker row read as published/checked) |
| 0.2.46 | A connected `verify_email` tool (any email-verification connector) is tried before Hunter |
| 0.2.47 | The checker's reason and warnings (daily limit, offline, may be blocked) go into the debug log, the Log row and the report |
| 0.2.48 | Up to 5 email formats checked per person, at most 3 of them on Hunter |
| 0.2.49 | Unchecked guesses are sent when no check was possible (the hook refuses only addresses a checker called invalid); a company reply stops everything to that company and deletes its waiting drafts; People Status "Draft made"; debug rows only for what happened |
| 0.2.50 | Daily send limit 100 (guard and new profiles); the owner's profile set to 100 |
| 0.2.51 | Indeed, Glassdoor and Jobsora alert mails read (RoleIQ not) |
| 0.2.52 | Apify through a custom connector (call-actor + LinkedIn jobs actor), asked once in setup; stop hook accepts custom connector tools |
| 0.2.53 | Follow-ups on day 1, day 2 and day 4 after the first message (day 3 skipped), still at most 3 |
| 0.2.54 | marketplace.json carries the version; update and start tell how to replace a stale claude.ai copy (remove JOBSOR, add again, new chat) |
| 0.2.61 | LinkedIn through gtm-api for the best jobs and the surest people only: `jobsor.py top-jobs` (top 3 a day, Match 75+, 3 days old or less, Rank column), `fit.py confidence` (score out of 100 from function, proof, right person, place, shared college; 80+ goes on LinkedIn; Confidence column), `jobsor.py channel` (Email, LinkedIn, LinkedIn tomorrow; 5 requests a day), `check_message.py` types/channel for LinkedIn (note 300 characters, message 600, no "attached"), `scripts/linkedin-guard.sh` (hours, 5/10 a day, InMail and posts refused, counts only on confirm), profile `## LinkedIn`, update steps `linkedin-061` and `tracker-061` |
| 0.2.62 | A **Likely** level: one likely manager (`fit.py --contact likely`) on startup-no-hm and MNC routes when none is confirmed, email only, its own ask; `jobsor.py people --likely`; `check_message.py` "likely"; function check fixed for product and business analyst jobs and for unknown job functions. Tested by unit tests only, no live round yet |
| 0.2.63 | A message for each kind of person: a shorter pitch (their problem, one result, "I'd start with ...", a 15-minute ask), a peer ask for the right person's name and email, a new referral ask, follow-ups by person and number, a Facts used column in Messages (update steps `templates-063`, `tracker-063`), addresses given in replies checked once. **Tested by unit tests only, no live round yet** |
| 0.2.64 | LinkedIn messages in their own words: "Thanks for connecting." (required after an accept, refused otherwise), a short gap line, a polite last follow-up; the first message goes 4 hours after the accept (`jobsor.py accept-wait`); update step `templates-064`. **Unit tests only, no live LinkedIn call yet** |
| 0.2.65 | Audit fixes: the send hook accepts LinkedIn job and post links as the job link and refuses "resume attached" with no file; the day's top 3 are fixed and read back from the Rank column; `jobsor.py one-channel` (never email and LinkedIn at once); no accept in 3 days: withdraw, then email; a late accept gets one fixed message (`linkedin-late`) after the email follow-ups; a person named without an address is looked up after 3 days, sent only to a published or checked address. **Unit tests only** |
| 0.2.66 | Stress test: `jobsor.py can-send` (one permission per email) and `send-guard` (asks for it, counts under a lock, a broken check means a draft); unclear sends looked up in Sent; drafts the user sent are noticed; waiting drafts go out later; order at the cap; resume lines must be in the source; tracker words checked; the user's own mail left alone. No update step |
| 0.2.67 | `check_message.py` refuses claims without digits that are not in the facts (number words, names, achievement verbs); cut-off mail calls refused; an invalid address stopped in own mail; emoji left out of the resume; sizes like "5k" read. No update step |

## Stress test (30 Dec 2026, kit in `tools/stress/`, everything made up)
- **Attack on the code:** 474 of 680 passed on 0.2.65, 665 on 0.2.66, all 685 on 0.2.67. For 0.2.67, 10 of the last 15 were fixed in code; the other 5
  were rewritten: 3 tested a rule that moved to `can-send` (now tested there, with good controls), 1 expected "29 Dec 2026" not to be read, and
  1 used a LinkedIn call no real connector makes.
- **Replay:** 187 messages the AI wrote in the rounds: 0 refused by the new claim check; with one invented line added (first 168), all refused.
- **Rounds on 0.2.67:** new jobs 44/44, replies 95/95, follow-ups 31/31, heavy day 46/46.
- **Full rounds played by Sonnet:** nine situations, two to three runs each on the new version. No mail was sent that should not have been, and no copy twice.
  Small misses, each fixed: a wrong word in the tracker's Type column (three times), a referral link counted as mail text, a missing window mark when
  searches are out of credits, and the end-of-round check asking for a people search for old drafts.
- **Two rounds at once on one computer:** the hook stopped the second copy. On two devices only the look in Gmail's Sent protects, with a gap of seconds.
- **OpenClaw 2026.5.18** with a fake model and Gmail: no permission = blocked, no file = blocked, both right = sent.

## Measured facts worth knowing
- 24 Nov rounds: 19 messages sent, 0 replies by then; 10 Hunter-checked addresses all delivered; 2 of 10 unchecked guesses bounced
  (Zepto), which led to 0.2.45.
- Owner's Hunter free plan: 32.5 of 50 credits used between 20 and 25 Nov (resets on the 20th). A check costs 0.5, a find 1.
- Hunter free plan: `List-Job-Titles` and `Preview-People` are free (first name + last initial, title, an email-verification flag, no
  email, no city). Apollo free plan: people search API refused ("not included in your Free plan").

## Open items (in order)
1. **Confirm the 0.2.67 upload** on claude.ai and that `/jobsor:update` ran. Then read the first few pitches of the first live round: code
   cannot tell whether a sentence changes the meaning of a confirmed fact.
2. **Check the next real rounds** in the tracker's debug tabs:
   - each job sent a new message has a `jobsor.py people` row ending Done (0.2.44);
   - no new email went to a `guessed (not checked)` address; Find email rows say which checker answered ("Checker: valid" etc.);
   - any checker warning appears in the Log row and the report.
3. **Not tested live:** the verifier's "daily limit" and "may be blocked" warnings (unit tests only).
4. **Known gaps from the 24 Nov review, not fixed:** the stop hook counts any Firecrawl call as "post search" (the X search was
   skipped once); a Hirist alert mail waited 5 hours; one score was not run through the script; Hunter credits were spent on a job
   under Match 50.
5. **Known limits after the stress test:** the permission trusts the tracker rows the AI copies; it is tied to the address, not the text; a false claim
   made only of words that are in the facts passes; one reply stops every job at a large MNC; the LinkedIn guard needs "gtm" in the connector's name; late
   replies after "No response"; existing LinkedIn connections are not looked up.
6. **Ideas discussed, not approved to build:**
   - Free phone numbers: numbers published in hiring posts and Hunter's free `phone_number`, in two new People columns, listed in the
     report for the user to check in Truecaller/GPay by hand. Never automate Truecaller or GPay. Owner said "leave this" for now.
   - WhatsApp: best fit is a ready-to-send `wa.me` link in the report (the user taps Send). A linked-WhatsApp connector (like the main
     project's OpenWA) is possible but breaks WhatsApp's rules and risks bans; Meta's official API does not fit cold outreach.

## Cloud test routine
RemoteTrigger routine `trig_0139bWPgHvvgWpYUtoRdddpV` (disabled) was used for hook tests in the cloud. `RemoteTrigger run` ignores a
message body; it runs the stored prompt. Check the cloud's plugin version before any cloud test. Ask the owner before using it.
