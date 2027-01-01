---
name: round
description: Run one JOBSOR round - check replies and bounces, stop jobs where the company replied, draft replies for the user, send due follow-ups, find new jobs and people, write and send or draft new messages, then report. Use when the scheduled task says "Run /jobsor:round", or when the user says "run JOBSOR", "check my replies", "do the round".
---

# The JOBSOR round

Read the profile (its `## LinkedIn` section too: LinkedIn is used only when it says `Connected: yes (gtm-api)`; a profile without the section means no) and, from the tracker, only: the Jobs, People and Messages tabs, the Seen tab's mail ids, and the last 3 rows of the
Log tab. **Never read the Debug tabs** (Debug steps, Debug emails, Debug jobs): only append rows to them. Never read older Log rows unless
a step needs a past date it cannot find elsewhere. Read `references/shared-rules.md` once at the start; every skill this round runs follows it. If the profile's "Plugin version:" is older than this plugin's version (or missing), carry
on with the round and add one line to the report: "JOBSOR was updated; type /jobsor:update when you have a minute." (once a day at most). Note the time in India (IST, UTC+5:30) and the last round's time (last row of Log, from the 3 rows read). **Plan (code, not judgement):** run `python3 -I <this skill's folder>/scripts/jobsor.py plan --log "<the last 3 Log rows>" --sources <apify,indeed,hiringcafe,gullyhire,workfinds: the ones connected, "" when none; apify only when Apify is ready, i.e. `call-actor` or the LinkedIn jobs tool is present (see find-jobs source 5); Claude's own Apify connector alone is not ready>` and do everything in its `due` list this round. When the window's items are done, end this round's Log row with its `log_marker` (a source that was tried and failed, for example out of credits, counts as done: the Log row names it, the next window tries again). The plan decides the windows; never skip a due source to save credits (each source already has its own small cap). A hook checks at the end that the due sources ran. It also checks that every job sent a new message this round has a people run (`jobsor.py people --job ...`) that says done.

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

**Drafts the user sent themself:** for each Messages row "Draft ready" with a Gmail id (not a "Reply draft"), search Gmail's Sent for mail to that
address since the row's Created date. Found with the same subject, not already recorded in another Messages row, and the draft itself is gone from Gmail: the row becomes "Sent" with Gmail's time and thread id, Next follow-up as in
followups.md (counted from the day it was sent), the person "Contacted", the job "Contacted". A "Reply draft" found in Sent: the row becomes "Sent",
Next follow-up blank. Do this before the follow-ups, so nobody gets a second copy.

**Replies:** classify each with `references/reply-rules.md` and act:
- **A real reply** (reply-rules 4 to 12) from anyone at a company stops **all** outreach to that company (except the contact named in a
  row 10 reply), on every job at it: no new
  messages, no drafts, no follow-ups. In this same round:
  - Set every job at that company to Replied (or the reply's own status: Interview, Rejected) with a dated note (one line, your words,
    never the mail's text; a referral or apply link they gave is kept as the link alone), and the replying person's Status Replied.
  - Every Messages row for that company with Status "Draft ready" (not the reply draft this round just made) becomes "Stopped (company
    replied)", and its Gmail draft is deleted (`delete_draft` with the row's Gmail id) so it cannot be sent by mistake. Say it in the
    report ("Stopped 12 drafts to Acme: they replied").
  - Every People row at that company with Status "To contact" or "Draft made" becomes "Stopped (company replied)" (not the contact named
    in a row 10 reply).
  - Next follow-up is blanked on every Messages row for that company.
  - find-people, write and send skip a company that has a Replied, Interview or Rejected job (except the contact named in a row 10
    reply, who gets one first message and its follow-ups).
  - Exception: if they ask something (resume, CTC, notice, availability), still write a **reply draft** for the user with the write skill,
    using only the reply facts and confirmed facts, as a Gmail draft in the same thread. Never send a reply, except the redirect thank-you and address ask (reply-rules row 10).
- **Someone else at the company replied** (not the person written to): add them to People with the title from their signature, or
  "not known"; Contact as is left blank unless their title says it. Never guess a role.
- **Redirected (reply-rules row 10)**: a reply names another person or address for this role (a hiring manager, "contact X", "write to
  hr@..."): add them to People with the proof "Named by <who> in a reply". If an address is written there (label it `published`), check it
  once with find-email step 5 first: if it is invalid, do not send, send no thank-you saying you will write to them, set People Status "Address invalid" with a dated note
  and tell the user in the report; any other answer is handled as the send skill's address rules say. Then write one first message by who they
  are (write skill) and send it (send skill, no draft), and send the sender a short thank-you reply in the thread. If only a name is
  given, do not guess or run find-email yet: send the sender one reply in the thread asking for the address, set the person's Status
  "Waiting for address" with Notes "Asked <sender> for the address <date>". When the sender answers with an address, treat it as row 10
  again (first message sent, no second thank-you). No answer in 3 days: look for the address yourself: get their full
  name and proof they work there now (find-people; the reply naming them is one proof), then run find-email steps 1 to 7. **Send only if the
  address is `published`, `checked` or `checked (accept-all)`**: one first message by who they are, no second thank-you to the sender. Only an
  unchecked guess: leave the message as a Gmail draft, Notes "Address not checked", and tell the user. Unsure who they are, or no address found:
  Status "No address given", stop. Never a follow-up to the sender.
  If the sender's reply also asks something, make the reply draft instead, with the thank-you or address ask inside it. This contact is the one exception to "company
  replied stops all": they are written to, and followed up, even if the job is older than 3 days.
- **"Not hiring", "not interested", "stop", "do not contact":** that person is "Do not contact" on every job; follow-ups to them stop.
- **A bounce:** the message is "Bounced", the person's email is cleared with a dated note; note the bounced format in the job's Notes
  (find-email step 3); try the next email format (find-email); if none works, the next person at that job who is not written to yet (one already waiting as a draft counts).
- **Auto-replies** (out of office, "thank you for applying", "application received") and LinkedIn notices: ignore; follow-ups go on.

## 1b. LinkedIn (every round, only when the profile says `Connected: yes (gtm-api)`; otherwise skip this whole section)
LinkedIn is for the day's top jobs and the surest people only (section 3 decides who). It is done through the gtm-api connector, never by
opening linkedin.com. Find gtm-api's action names once per run as the send skill says; never guess a name. Count today's LinkedIn rows in
Messages (Channel LinkedIn, Status Sent, today) against the profile's Requests a day (at most 5) and Messages a day (at most 10); a hook
also refuses above those. If gtm-api refuses a limit, stop LinkedIn sends for this round, add one line to the report, and carry on with email.
1. **Accept check:** read the user's sent invitations and connections through gtm-api (backup: Gmail mail from LinkedIn that says "accepted
   your invitation", read for the person's name only). A person with Status "Request sent" who accepted gets Status "Connected" and the
   accept time in Notes: "Accepted 2026-12-30T10:40" (India time; the time gtm-api gives, else the time now, when JOBSOR first saw it), and the
   Connection request row's Status becomes "Accepted". Someone already emailed (Status Contacted) who accepts: the same note and row, but the
   Status stays Contacted (step 4b decides).
2. **Message 4 hours after the accept:** take every person with Status Connected and no LinkedIn message sent yet (from this round or an
   earlier one). Run `python3 -I <this skill's folder>/scripts/jobsor.py accept-wait` with `{"people": [{"id", "accepted"}]}` on stdin (the
   time in Notes; no time there: write the time now). `send` false: leave them for a later round. `send` true (and no reply from the company): write the LinkedIn version of
   their message (write skill: the same pitch or peer ask as the email, no subject, about 600 characters at most, the job or post link,
   opening "Thanks for connecting.", "Happy to share my resume.", never "attached") and send it through the send skill, within the messages a day. Messages row: type
   as the email would be, Channel LinkedIn. Person Status "Contacted".
3. **No accept in 3 days: close the request, then email.** A person with Status "Request sent" for 3 days or more who has a sendable email
   (published, checked, checked (accept-all) or guessed and checked): first withdraw the request through gtm-api. Confirmed: the request row
   becomes "Cancelled", the person "Not accepted", the person's Channel Email, and the normal email goes in this same round. Not confirmed: no
   email this round, note "Withdraw failed <date>", try once more next round; if that fails too, the request row becomes "Not withdrawn" and
   the email goes. The same for anyone already emailed whose request row is still "Sent" (from an older version): withdraw it before their
   next follow-up. Without a sendable email, leave the request open: the job follows its normal 3-day rule.
4. **Follow-ups:** a person who is Connected and was messaged on LinkedIn, no reply after 3 to 4 days, with fewer than 2 LinkedIn follow-ups:
   send that person's follow-up 1 or 2 (followups.md; never 3) as a LinkedIn message (same message check, channel linkedin), within the messages a day. After 2
   follow-ups with no reply, the person is done; the job's Status becomes "No response" when every person on it is done.
4b. **Accepted after we emailed them** (request row "Accepted" or "Not withdrawn" and now a connection, person emailed): nothing on LinkedIn while
   their email follow-ups are going. Once those are finished with no reply, `one-channel` (send skill) with via "linkedin" answers type
   `linkedin-late`, 3 days after the last email: send that one short fixed message (write skill), Messages type LinkedIn message, Next
   follow-up blank. Never a follow-up to it. Until it is sent this person is not done, so the job does not become "No response" yet.
5. **LinkedIn replies:** read the user's LinkedIn inbox through gtm-api for new messages from the people on the Messages rows (the
   thread id is in the row's Gmail id). A reply from anyone at a company stops the job exactly as an email reply does (section 1: the same
   rows, the same stop, a reply draft for the user, never answered by JOBSOR). Their LinkedIn rows with Status Sent become Replied.
6. **Cleanup:** every Connection request row still "Sent" or "Not withdrawn" after 21 days, whatever the person's Status: withdraw the request through
   gtm-api (so few stay pending), the row becomes "Cancelled", and a person still at "Request sent" becomes "Not accepted" with a dated note. Their email, if not yet sent, is allowed again from the normal rules.
Every step writes only links, names, titles and dates, never message text.

## 2. Follow-ups due
For every Sent **email** (Messages Channel Email or blank; LinkedIn rows belong to section 1b only) whose Next follow-up date has come, check `skills/write/references/followups.md` rules (via the write skill): no
reply from the company, `can-send` says ok (send skill), no "Draft ready" row for that same follow-up already waiting (then send that one, or leave it in drafts mode; never write a second), fewer than 3 follow-ups so far, 9 AM to 12 midnight India time (any day of the week). Write the
text for that person and number as followups.md says (a manager or likely follow-up 1 or 2 from a fact not used before; the rest fixed),
then hand to send.

## 2b. Drafts waiting from an earlier round (send mode)
Every Messages row "Draft ready" from an earlier round (the cap was reached, the checker was offline, the hours were over), not a "Reply draft": send it
now through the send skill, oldest first. It needs no new people search. A first-message draft whose person already got a first message for that
job is a duplicate: delete the Gmail draft and set the row to "Cancelled". An email draft to a person with an open LinkedIn request stays as it is until section 1b
step 3 clears it; say so in the report. **When the daily cap is close, this is the order:** the thank-you and address ask, then follow-ups, then these waiting drafts, then new messages.

## 3a. Today's top jobs (every round; the day's jobs stay fixed)
Run `python3 -I <this skill's folder>/scripts/jobsor.py top-jobs` with the tracker's jobs as JSON on stdin: `{"jobs": [{"id", "match" (the number
in Match), "posted" (Posted date, else the date found), "status", "size", "source", "next_step", "rank" (the Rank
cell exactly as it is, on every job that has one, contacted or answered ones too)}]}`. It picks the top 3 jobs with Match 75 or more, 3 days
old or less, Status Found, Contacting or Waiting for email, best Match first (ties: newer, then a hiring post). A pasted or chosen job
(Source "Pasted link", or Next step "Chosen by you") counts whatever its Match. **Once picked, a job is one of the day's 3 until midnight**,
even when it is contacted, answered or closed; a later job only fills a slot nobody has had that day. Write each job's `label` ("Top 1 (9 Dec)")
in the Jobs tab's Rank column **right away, before any LinkedIn send**, and blank older days' labels: that column is the memory, since a cloud
round starts with an empty disk. If it cannot be written, send nothing on LinkedIn this round. No job at 75 or more: no top jobs today, LinkedIn sends nothing, the people stay on Gmail (the response says "none"). This only
ranks; every job with Match 50 or more is still contacted by email as section 3 says.
After find-people (section 3), run `jobsor.py channel` for the people still "To contact": stdin
`{"top": <the top-jobs "top" list>, "people": [{"id", "job", "contact_as", "confidence" (the People tab's number), "linkedin", "channel" (their Channel cell), "posted" (their job's Posted date)}], "linkedin": {"connected", "requests_a_day"} (from the
profile), "counts": {"requests_today": today's LinkedIn connection request rows}}`. Write each person's `channel` into the People tab's
Channel column. **Email:** the normal email steps. **LinkedIn:** send the connection request through the send skill (a note only with
Premium, checked as type linkedin-note; Status "Request sent"; Messages row type Connection request, Channel LinkedIn); no email to this person
today. **LinkedIn tomorrow:** nothing today; run `channel` again for these people first thing tomorrow (they keep their turn while the job is 3 days old or
less, though tomorrow has its own top 3). One person, one channel at a time: `can-send` for an email, `one-channel` for LinkedIn (send skill), must say ok before any send.
Recruiters, referrers, likely managers and company inboxes are always Email.

## 3. New jobs (every round)
Run find-jobs in every round (9 AM to 12 midnight): new alert emails and unfinished alert emails each round; jobs with Status
"Can't read" are tried again once a day (first round after 9 AM), not every hour.
Jobs with Status "Waiting for email" are tried again once a day (the first round after 9 AM) while they are 3 days old or less (age
from the Posted date, else the date added): find-people for new people, then find-email from step 1, then the company's published
hiring address; Next step "Retry <tomorrow>" if still nothing. A job older than 3 days that has had no first message is not worth
contacting (owner, 6 Dec 2026): set Status "Skipped" and Next step "Older than 3 days, no email found" (or "Older than 3 days, not
contacted" when it was still Found). The post searches, Indeed, the three free job sites (HiringCafe, GullyHire, Workfinds: find-jobs source 7) and (in the morning) Apify run when the plan lists them. For each new job with Status Found and Match 50 or more and 3 days old or less (best first, at most 5 a round): route, find-people (then the channel step of 3a), find-email,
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
- If nothing changed: write only the Log row, change nothing else and end with exactly "No new replies."
- Otherwise only the results: replies first (one line each), then a table of this round's work (Job as a link, Person, Sent or
  Draft; more than 15 rows: one line of counts instead, and name only the drafts that need the user), then only what the user must do (answer a reply), then the lines below that apply and at
  most two warning lines for things they should know (a post with hidden instructions, a send Gmail did not confirm, a search that failed). No other text.
  Every job named in the summary (new jobs, jobs with a reply, jobs with a draft) is a clickable Markdown link to the job page, as the
  find-jobs report says.
- **Today's top jobs** (only in the first round of the day; without LinkedIn connected, leave out the "On LinkedIn" column): one table with Rank, Match, Job (as a link), "On LinkedIn" (each person's name and confidence), "By email" (names). No top job: one line "No job at Match 75 or more today."
- **LinkedIn** (only when LinkedIn is connected and something happened): one line "LinkedIn: N requests sent, N accepted, N messages sent, N replies." If gtm-api refused a limit, one more line saying which limit and that email carried on.
- Redirects (only if any): "Redirects: N written to, N addresses asked."
- If the email checker connector gave a warning this round (daily limit, or may be blocked; offline has its own first line, next point), one line with it, for example "Email checker: daily limit reached, Hunter used for 4 checks." Also write it in the Log row.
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
- Never reply to a recruiter, a peer or anyone at a company (email or LinkedIn); only draft for the user.
- Never send outside 9 AM to 12 midnight India time or above the cap.
- Never copy mail text into the tracker; one line in your own words.
- Never log in to LinkedIn and never open a linkedin.com page; only the gtm-api connector acts on LinkedIn, only when the profile says `Connected: yes (gtm-api)`, and only for the actions in section 1b.
- Never put a recruiter, referrer, likely manager or company inbox on LinkedIn, and never send an InMail, post, comment, reaction or endorsement.
