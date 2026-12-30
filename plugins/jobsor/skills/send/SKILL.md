---
name: send
description: Send JOBSOR messages from the user's Gmail, or leave them as Gmail drafts with the resume attached, within the user's daily cap and hours, and send LinkedIn connection requests and messages through gtm-api for the best jobs, then log each one and report. Use when the user says "send them", "make the drafts", "send my JOBSOR messages", or when the JOBSOR round has messages marked Draft ready.
---

# Send or draft

Read the profile's Sending section (mode: send for me unless it says drafts; daily cap, hours) and the Messages rows with Status "Draft ready", except type "Reply draft" and any other draft that answers a reply: those are
only for the user to send. "Notes" in this skill means the Notes of that person's People row.

## Before each message (skip it, with the reason in Notes, if any check fails)
1. **Stop rules:** no reply from anyone at the company since the last message (check Gmail now, not only the tracker); the person is not
   "Do not contact"; the company is not on the never-contact list; the job is not Replied, Interview, Rejected, Skipped or No response; and **no job at the same company is Replied, Interview or
   Rejected** (a reply from anyone at a company stops everything to that company).
2. **Address:** `published`, `checked`, `checked (accept-all)` or `guessed (not checked)` (no check was possible) may be sent. Before
   sending to a guess, run find-email step 5 on it. An address a checker said is invalid is never sent; a hook refuses it.
   **Draft instead of send** (the message stays "Draft ready" with a Gmail draft, Notes says why) when: the address is `guessed (checker
   offline)`, or a connected email checker is offline now and this is a first message (check it once per run with its status tool before the first send; a follow-up goes to an address that already got mail, so it is sent), or the person was only named in a reply
   (no address given there) and their address is an unchecked guess: that one is sent only after a checker calls it valid or accept-all. A later run sends
   that draft once the reason is gone (see "A message that already has a Gmail draft").
3. **Not twice:** no message of the same type to the same person for the same job was already sent: look at Messages, and
   right before each send search Gmail's Sent for that address (`in:sent to:<address>`), because another round may be running on another device.
   Found there but not in Messages: write the row, do not send.
4. **Permission to send (code, before every email):** right before sending, run `python3 -I <round skill folder>/scripts/jobsor.py can-send`
   with this JSON on stdin (many people in one call is fine):
   `{"mode": "send" or "drafts" (the profile), "cap": the daily cap, "never_contact": [the profile's list], "today": {"sent": Messages rows Sent
   today}, "sends": [{"id", "email", "company", "kind": "first", "followup", "thankyou" or "address-ask", "number" (1 to 3, only for a follow-up),
   "type", "job", "named_in_reply" (true only for the person a reply named), "email_label", "person_status", "job_status", "company_jobs":
   [{"id", "status"}] (every job at this company), "messages": [{"job", "type", "channel", "status", "created", "sent", "next_follow_up"}] (every
   Messages row of this person **on any job**; the same person is the same LinkedIn link or email, also under another Person ID),
   "company_replied": true if the Gmail search in step 1 found any reply from the company}]}`.
   Copy the values from the tracker as they are; never change one to get a yes. `ok` true: send that one mail now (the permission is for one mail, for 60 minutes). `ok` false: do not
   send; `why` says the reason, write it in Notes. **A hook refuses every JOBSOR email without a permission.**
   For a LinkedIn request or message run `jobsor.py one-channel` instead, with `{"people": [{"id", "via": "request" or "linkedin", "status",
   "messages"}]}`.
   Every send, a reply in a thread too, names its one recipient in `to`, with no cc, bcc or reply-all (the hook refuses
   it otherwise). Run `can-send` as a plain Bash command of its own, so the hook can see its answer; `type` is the Messages tab's word: "Pitch", "Recruiter",
   "Peer ask", "Referral ask", "Follow-up 1" to "Follow-up 3", "Thank-you" or "Address ask" (not the message check's `pitch` or `referral`).
   **An unclear send** (a timeout, an error, no answer): never just send again. Look in Gmail's Sent for that address and subject. Found: write
   the row as Sent. Not found: run `can-send` once more with `"in_sent": false`, then send. Still unclear: leave it as a draft and tell the user.
5. **Cap and hours** (send mode): fewer than the daily cap sent today (count the Messages rows Sent today), and the time is between 9 AM and
   12 midnight India time.

## The address is the tracker's address
Use the People tab's Email exactly as written, character for character (dots, hyphens, case). Never retype or "clean" it. After
sending (or making a draft), read the sent message's To address from Gmail. If it differs from the People tab's Email, write the address
actually used into the People tab's Email and add a dated note "Sent to <address>, tracker had <old>"; log it in the debug log with
Result "Failed" and Why "address changed".

## Drafts (only if the profile says drafts, or it is a reply)
In drafts mode run `can-send` too, with mode "drafts": its answer is no (make the draft), and it tells the end-of-round check which people are not new. A row "Draft
ready" with no Gmail id has no draft yet: make it.
The redirect thank-you and address ask (reply-rules row 10) are not drafted: they are sent, as a reply in the sender's thread, nothing attached.
Create a Gmail draft to the person with the subject and body, the resume attached, and for a follow-up as a reply in the same thread
(its subject "Re: " + the thread's subject, so the send guard sees a reply).

**Which resume:** the job's tailored PDF, made by the resume skill in this same run (run it first if this job has none yet). If no PDF
can be made, attach the original resume file from the profile and add the note "original resume attached". Follow-ups are replies in
the same thread and attach nothing. Filename `<Name>_Resume_<Company>.pdf`, type `application/pdf`. How to attach:
- In Cowork or Claude Code: a file reference, `sha256:<hash>:<full path>` (hash from `shasum -a 256 "<path>"`).
- On claude.ai (web, mobile, cloud schedule): the file's base64 as the attachment content (`base64 -w0 "<path>"`; the PDF is a few KB).
The same attachment goes on a message sent in send-for-me mode. **A hook refuses an email that says the resume is attached when the call has no
file:** attach the PDF and send again (it never means "remove the sentence"). The hook cannot see inside an existing Gmail draft, so always
send as a new email with the file, never by draft id.
Set Status "Draft ready", Gmail id = the draft id, and the person's People Status "Draft made" (same batch of writes; after a drafted follow-up it stays "Contacted" and the earlier row keeps its Next follow-up date until the follow-up is sent). Tell the user how many
drafts are waiting and that they send them from Gmail.

**A message that already has a Gmail draft** (Status "Draft ready" with a Gmail id from an earlier round) and is now allowed to be sent: send it
as a new email with the same subject and body and the job's resume (the tailored PDF; make it first if the Resume column is blank), then delete that old draft (the Gmail connector's `delete_draft`) so the user is
never left with a duplicate to send by mistake.

## Check every message before it goes out (code, not judgement)
- Before each send or draft, write `message.json` (type, subject, body, facts = the profile's Confirmed facts and Resume source (for a reply draft also its reply facts), job_text =
  the job's row (role, must-haves, notes) plus the description read this round and the person's post if the message uses it, name,
  linkedin, first_name, job_link = the job's link (for a message from a hiring post, the post link is enough), phone = the profile's phone if it has one; for a peer ask, referral ask or pitch also job_title, person_title, company_size (the job's Size: a number, "mnc" or "unknown"), posted_job (true if this person posted the job), fallback (true only if the people command said to try other teams), likely (true for a person with Contact as "Likely manager"), company (the company's name, always), named_in_reply (true only when this person was named in a reply), role (only when the message writes the title differently from job_title); for a follow-up also persona (manager, likely, recruiter, peer or referral, as followups.md says), followup_no (1, 2 or 3), job_title, and for a freshly written one fact_used (the confirmed fact line, word for word) and earlier_facts (the lines in Facts used of this person's earlier rows); job_text includes the company's job id; for a company inbox first_name is "{company} team") and run `python3 -I <this skill's folder>/scripts/check_message.py message.json`.
- Pass: send. Fail: fix exactly the problems it prints (the write skill's rules), run it again; at most 3 tries, then leave the message as
  a draft with the problems in Notes. Never send a message that failed, and never edit the script's output.
- Every run writes a debug row (Step "Check", Item the message id, Result Pass/Fail, Why the problems).
- If Python cannot run at all, send nothing that round and write a debug row "Check: Python unavailable".
- The daily cap: count today's Messages rows with Status Sent (the round's own count); the hook's file count does not survive between
  cloud runs.

## Send for me
- The redirect thank-you and address ask go the same way a follow-up does: as a reply in the sender's thread (the Gmail connector's reply tool if it has one, else send_message in the thread with "Re: " + the thread's subject), nothing attached, type "thankyou" in the message check, and the send guard applies.
- Send every ready message in the same run, one after another, up to the daily cap and the hours. Wait a random 1 to 5 seconds between
  two sends (different each time; on a computer, `python3 -c "import random,time; time.sleep(random.uniform(1,5))"`). After each send,
  write the row (Status "Sent", Sent time, Gmail id, Next follow-up as in `skills/write/references/followups.md` (the next day after a first message or follow-up 1, 2 days later after follow-up 2, blank after follow-up 3)) and set the person's People Status "Contacted" and the job's Status "Contacted" (after a thank-you or address ask both stay "Replied") in the same
  batch; write the rows in batches if there are many.
- After every 20 sends, and at the end: search Gmail for bounce notices (`from:mailer-daemon` or `from:postmaster`, newer than today) that
  name one of today's addresses. For each bounce: the message becomes "Bounced", the person's email is cleared with a dated note, and the
  person goes back to find-email for the next format, or is replaced by the next person found for that job.
- Stop at the cap; the rest wait for tomorrow (say so).

## LinkedIn (only when the profile says `Connected: yes (gtm-api)`; otherwise nothing goes on LinkedIn)
For a person whose People Channel is LinkedIn (round section 3a) or a Connected person due a message (round section 1b). Never for a recruiter,
referrer, likely manager or company inbox, never an InMail, post, comment, reaction or endorsement. Claude never opens linkedin.com: only gtm-api acts.
1. **Find the action names once per run, never guess them:** call gtm-api's `list_toolsets`, then `get_toolset_tools` for `linkedin.network`
   and `linkedin.messaging`, and note the exact names for: send a connection request, send a message, read sent invitations and connections,
   read the inbox, withdraw a request. If a name is missing, do not send; write a debug row and leave the person on email.
2. **Before each send** all the usual stop rules above apply (no reply from anyone at the company, not Do not contact, not the never-contact list,
   job still open, not twice). Also: today's LinkedIn rows (Channel LinkedIn, Status Sent, today) are fewer than the profile's Requests a day
   (never above 5) or Messages a day (never above 10), and the time is between 9 AM and 12 midnight India time. In the cloud the hook's file
   count does not survive, so this count of rows is the cap.
3. **The text:** a connection request goes without a note on a free LinkedIn account (profile Premium: no). With Premium a note of at most 300
   characters is allowed: write `message.json` with type `linkedin-note` (facts, job_text, body) and run
   `python3 -I <this skill's folder>/scripts/check_message.py message.json`. A LinkedIn message is the pitch, peer ask or
   follow-up (numbers 1 and 2 only) with `"channel": "linkedin"` in `message.json` (no subject; the job link or post link; at most 600 characters; no
   "attached": it says "Happy to share my resume."; a first message opens "Thanks for connecting." unless `already_connected` is true, and goes 4 hours after the accept (round section 1b); the function check still applies; fix and re-check at most 3 times as for email).
4. **Send in two calls (preview, then confirm):** call gtm-api's `call_tool` with the action's exact name and its arguments; it returns a
   preview and a `commit_token`. Check the preview shows the right person and the same text, then call `call_tool` again with the same action
   name and the `commit_token` to confirm. A preview sends nothing. The hook counts a send only on the confirm call. Never confirm a
   preview you did not check. Wait a random 3 to 8 seconds between two LinkedIn sends.
5. **After a confirmed send:** write the Messages row (Channel LinkedIn, Status Sent, Sent time, Gmail id = the thread or invitation id from
   gtm-api; type Connection request or LinkedIn message; Next follow-up = 3 to 4 days later for a message, blank for a request, a `linkedin-late` message or follow-up 2) and set the
   person's Status: "Request sent" after a request, "Contacted" after a message. Never write the message text into the tracker.
6. **A refusal** (the hook, or gtm-api saying a daily or weekly limit is reached): stop LinkedIn sends for this run, leave the rest as they
   are ("LinkedIn tomorrow" or email as the round decides), tell the round for the report, and carry on with email. Never try the same call again.
7. **Withdraw** an old request with the action found in step 1 (round section 1b steps 3 and 6).

## Report
One line of counts (sent, drafts, bounced, skipped), then at most 2 lines the user must act on. Nothing else.

## Never
- Never send outside the hours, above the cap, or when the user chose drafts. Sending is the default: do not leave a checked, published or guessed address as a draft.
- Never answer a recruiter or anyone who replied; replies are drafts for the user (the round makes them), except the redirect thank-you and address ask (reply-rules row 10).
- Never send from any address other than the user's own Gmail.
- Never send on LinkedIn unless the profile says `Connected: yes (gtm-api)`, and never above 5 connection requests or 10 messages a day.

## Rules
- **Shared rules:** follow `skills/round/references/shared-rules.md` (read it once per run; a round has already read it).
