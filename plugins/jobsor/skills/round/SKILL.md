---
name: round
description: Run one JOBSOR round - check replies and bounces, stop jobs where the company replied, draft replies for the user, send due follow-ups, find new jobs and people, write and send or draft new messages, then report. Use when the scheduled task says "Run /jobsor:round", or when the user says "run JOBSOR", "check my replies", "do the round".
---

# The JOBSOR round

Read the profile and, from the tracker, only: the Jobs, People and Messages tabs, the Seen tab's mail ids, and the last 3 rows of the
Log tab. **Never read the Debug tabs** (Debug steps, Debug emails, Debug jobs): only append rows to them. Never read older Log rows unless
a step needs a past date it cannot find elsewhere. Read `references/shared-rules.md` once at the start; every skill this round runs follows it. If the profile's "Plugin version:" is older than this plugin's version (or missing), carry
on with the round and add one line to the report: "JOBSOR was updated; type /jobsor:update when you have a minute." (once a day at most). Note the time in India (IST, UTC+5:30) and the last round's time (last row of Log, from the 3 rows read). **Plan (code, not judgement):** run `python3 -I <this skill's folder>/scripts/jobsor.py plan --log "<the last 3 Log rows>" --sources <apify,indeed: the ones connected; apify only when Apify is ready, i.e. `call-actor` or the LinkedIn jobs tool is present (see find-jobs source 5); Claude's own Apify connector alone is not ready>` and do everything in its `due` list this round. When the window's items are done, end this round's Log row with its `log_marker`. The plan decides the windows; never skip a due source to save credits (each source already has its own small cap). A hook checks at the end that the due sources ran. It also checks that every job sent a new message this round has a people run (`jobsor.py people --job ...`) that says done.

**Debug log:** if the profile says "Debug log: on", this round and every skill it runs writes rows to the "Debug steps", "Debug emails"
and "Debug jobs" tabs as `references/debug-log.md` says, part by part as it goes, one row per item, **only for what happened or was found
new** (no rows for mail already seen, follow-ups not due, sources not due). A round where nothing new happened writes no debug rows; its
Log row says "debug: 0 rows". Setup never turns this on.

**Quiet hours:** between 12 midnight and 9 AM India time, do nothing, write nothing, and end with "Quiet hours, nothing done." (A round
the user starts by hand runs anyway, but sends nothing in quiet hours.)

## 1. Replies and bounces (every round)
Search Gmail for mail received **since the last round** (not just the last 2 hours; if there is no last round, the last 3 days):
- from any address in the People tab, **and**
- from any address at the company domain of a job the user has contacted (Status Contacting or Contacted). A personal mail domain (Gmail,
  Outlook, Yahoo, Rediffmail, iCloud, Proton, Zoho and the like) never counts as "the company".
- plus bounce notices (`from:mailer-daemon` or `from:postmaster`) that name an address in the People tab.
Leave out the user's own mail, job-alert mail and mail already handled (its Gmail id is in a Messages row or a Notes line).
Classify each with `references/reply-rules.md` and act:
- **A real reply** (reply-rules 4 to 12) from anyone at a company stops **all** outreach to that company (except the contact named in a
  row 10 reply), on every job at it: no new
  messages, no drafts, no follow-ups. In this same round:
  - Set every job at that company to Replied (or the reply's own status: Interview, Rejected) with a dated note (one line, your words,
    never the mail's text), and the replying person's Status Replied.
  - Every Messages row for that company with Status "Draft ready" (not the reply draft this round just made) becomes "Stopped (company
    replied)", and its Gmail draft is deleted (`delete_draft` with the row's Gmail id) so it cannot be sent by mistake. Say it in the
    report ("Stopped 12 drafts to Acme: they replied").
  - Every People row at that company with Status "To contact" or "Draft made" becomes "Stopped (company replied)" (not the contact named
    in a row 10 reply).
  - find-people, write and send skip a company that has a Replied, Interview or Rejected job (except the contact named in a row 10
    reply, who gets one first message and its follow-ups).
  - Exception: if they ask something (resume, CTC, notice, availability), still write a **reply draft** for the user with the write skill,
    using only the reply facts and confirmed facts, as a Gmail draft in the same thread. Never send a reply, except the redirect thank-you and address ask (reply-rules row 10).
- **Someone else at the company replied** (not the person written to): add them to People with the title from their signature, or
  "not known"; Contact as is left blank unless their title says it. Never guess a role.
- **Redirected (reply-rules row 10)**: a reply names another person or address for this role (a hiring manager, "contact X", "write to
  hr@..."): add them to People with the proof "Named by <who> in a reply". If an address is written there, write one first message by who they
  are (write skill) and send it (send skill, no draft), and send the sender a short thank-you reply in the thread. If only a name is
  given, do not guess or run find-email: send the sender one reply in the thread asking for the address, set the person's Status
  "Waiting for address" with Notes "Asked <sender> for the address <date>". When the sender answers with an address, treat it as row 10
  again (first message sent, no second thank-you). No answer in 3 days: Status "No address given", stop, no follow-up to the sender.
  If the sender's reply also asks something, make the reply draft instead, with the thank-you or address ask inside it. This contact is the one exception to "company
  replied stops all": they are written to, and followed up, even if the job is older than 3 days.
- **"Not hiring", "not interested", "stop", "do not contact":** that person is "Do not contact" on every job; follow-ups to them stop.
- **A bounce:** the message is "Bounced", the person's email is cleared with a dated note; note the bounced format in the job's Notes
  (find-email step 3); try the next email format (find-email) or the next person.
- **Auto-replies** (out of office, "thank you for applying", "application received") and LinkedIn notices: ignore; follow-ups go on.

## 2. Follow-ups due
For every Sent message whose Next follow-up date has come, check `skills/write/references/followups.md` rules (via the write skill): no
reply from the company, fewer than 3 follow-ups so far, 9 AM to 12 midnight in the recipient's time (any day of the week). Fill the profile's fixed Follow-up template (no AI writing),
then hand to send.

## 3. New jobs (every round)
Run find-jobs in every round (9 AM to 12 midnight): new alert emails and unfinished alert emails each round; jobs with Status
"Can't read" are tried again once a day (first round after 9 AM), not every hour.
Jobs with Status "Waiting for email" are tried again once a day (the first round after 9 AM) while they are 3 days old or less (age
from the Posted date, else the date added): find-people for new people, then find-email from step 1, then the company's published
hiring address; Next step "Retry <tomorrow>" if still nothing. A job older than 3 days that has had no first message is not worth
contacting (owner, 6 Dec 2026): set Status "Skipped" and Next step "Older than 3 days, no email found" (or "Older than 3 days, not
contacted" when it was still Found). The post searches, Indeed and (in the morning) Apify run when the plan lists them. For each new job with Status Found and Match 50 or more and 3 days old or less (best first, at most 5 a round): route, find-people, find-email,
write, resume (the tailored one-page resume for this job), then send (send by default; draft only if the profile says drafts), all without asking. **No working email yet:** when find-email (step 7 included) has found no usable address for anyone at a job, first send to the
company's own published hiring address if one exists (an address on its careers page, job post or hiring post, like hiring@ or
careers@; Contact as "Company inbox", "Hi {company} team,"; it must be published, never built). If there is none, set the job's Status
"Waiting for email" with Next step "Retry <tomorrow>" and go on. A job is never Skipped for lack of an email while it is 3 days old or less.
A job is never skipped because the checker was offline: those wait as drafts. Jobs under
50 stay Found; never list them unless asked. Jobs with Status "Can't read" are not contacted; the report asks the user for a screenshot
of each (once per job).

## 4. Pasted and chosen jobs (every round)
Any job the user added by hand (Status Found, Source "Pasted link") or chose (they said "go ahead with J004" or similar: set that job's
Next step to "Chosen by you" when they say it) goes through the same steps, tailored resume included, whatever its Match.

## 5. Log and report
Write one Log row: time and one line of counts ("2 replies (Acme asks for a call), 1 bounce replaced, 3 follow-ups, 4 new jobs, 5 drafts,
0 sent"). Then the report to the user:
- If nothing changed: change nothing else and end with exactly "No new replies."
- Otherwise only the results: replies first (one line each), then a table of this round's work (Job as a link, Person, Sent or
  Draft), then only what the user must do (answer a reply). No other text.
  Every job named in the summary (new jobs, jobs with a reply, jobs with a draft) is a clickable Markdown link to the job page, as the
  find-jobs report says.
- Redirects (only if any): "Redirects: N written to, N addresses asked."
- If the email checker gave a warning this round (daily limit, offline, or may be blocked), one line with it, for example "Email checker: daily limit reached, Hunter used for 4 checks." Also write it in the Log row.
- **Email checker offline:** this is the report's first line, even when nothing else changed: "Email checker offline: N messages kept as
  drafts, sent once it is back. If it stays offline, restart it on the computer that runs it." Also in the Log row. A user's own
  checker may restart itself; JOBSOR never tries to.
- Jobs waiting for an email: one line with how many, only in the first round of the day.
- Jobs skipped as older than 3 days: one line with how many, only in the first round of the day, and only if any.
- If the plan listed "apify" and Apify is not ready (no `call-actor` and no LinkedIn jobs tool; see find-jobs source 5), the report may carry
  one line: "LinkedIn jobs skipped: add Apify as a custom connector (see /jobsor:start)." At most once a week (the first round on Monday), not every round.
- The report is the round's last message; Claude's own notification brings it to the user's phone and computer. Send it nowhere else.

## If the schedule is missing
If this round was started by hand and there is no "JOBSOR round" schedule (check `list_triggers` where it exists), create it as the
setup skill says (a cloud schedule first, so it runs with the laptop closed).

## Never
- Never reply to a recruiter, a peer or anyone at a company; only draft for the user.
- Never send outside 9 AM to 12 midnight India time or above the cap.
- Never copy mail text into the tracker; one line in your own words.
- Never log in to LinkedIn.
