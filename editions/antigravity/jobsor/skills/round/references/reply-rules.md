# Reading a reply

Ported from the JOBSOR website (`lib/mail.ts` classifier, `lib/mail-domain.ts`, MASTER Journey 7). Check in this order; the first that
fits wins. Read only the new part of a reply: drop the quoted earlier mail ("On ... wrote:", "-----Original Message-----", lines starting
with ">"), so the user's own words are never read as theirs.

| # | It is | When | Do |
|---|---|---|---|
| 1 | Not a person | From a no-reply, alerts, notifications, digest, newsletter address, or a job site's bulk mail (naukri.com, instahyre.com, cutshort.io, wellfound.com, hirist, foundit.in, internshala.com, indeed.com, glassdoor.com (glassdoor.co.in), jobsora.com); an unsubscribe link with a "view in browser" or "manage preferences" footer; "You applied to ..." receipts; LinkedIn "accepted your invitation" (read only by the round's LinkedIn accept check, never as a reply) | Ignore. Follow-ups go on |
| 2 | Auto-reply | "Out of office", "automatic reply", "thank you for your interest", "thank you for applying", "application has been received" | Ignore; never answer it. Follow-ups go on. If an out-of-office gives a return date, move the next follow-up to the day after it |
| 3 | Bounce | From mailer-daemon or postmaster, naming one of the user's sent addresses | Bounced: clear the address, try the next format or person |
| 4 | Do not contact | "stop messaging", "do not contact", "don't email me", "remove me", "not interested in this role", "not hiring" | Person: Do not contact on every job. Job: Rejected if they say the job is closed to the user, else Replied |
| 5 | Rejection | "regret to inform", "not moving forward", "application unsuccessful", "decided to go with other candidates" | Job: Rejected. Stop follow-ups. No draft |
| 6 | Asks for the resume | "share/send/attach your resume or CV" | Job: Replied. Reply draft with the resume attached |
| 7 | Asks CTC | "current/expected CTC or salary", "salary expectation" | Job: Replied. Reply draft with the reply facts |
| 8 | Asks notice | "notice period", "when can you start/join" | Job: Replied. Reply draft with the reply facts |
| 9 | Referral done | "submitted/made the referral", "referred you" | Job: Replied. Thank-you draft; tell the user to apply only through the referral link |
| 10 | Redirected | The sender points to another person or address for this role: "<Name> is the hiring manager", "reach out to <Name>", "I'm not the right person, contact <Name>", "please write to hr@...", "<Name> handles hiring" | Add the named person or address to People for this job with proof "Named by <sender> in a reply" (the email if written in the reply, labelled `published`). If the reply gives an address: first check it once with find-email step 5 (invalid: do not send, no thank-you saying you will write to them, People Status "Address invalid", dated note, tell the user in the report; any other answer: as the send skill's address rules say), then write and send. If it names a person with no address: do not guess or run find-email yet; send the sender one short reply in the thread asking for the address ("Thank you, {sender first name}. Could you share {full name}'s email address so I can write to them?"), People Status "Waiting for address", Notes "Asked <sender> for the address <date>"; when the sender answers with an address, read it as row 10 again (no second thank-you); no answer in 3 days: look for the address yourself (find-people for the full name and proof, then find-email) and send only to a `published` or checked address; an unchecked guess stays a Gmail draft; nothing found: People Status "No address given", stop. Contact as by who they are (route): a company inbox (hr@, careers@, jobs@, talent@, recruitment@) or a recruiter or HR person -> Recruiter; a hiring manager or founder -> researched pitch; anyone else -> peer ask at a startup, referral ask at an MNC. Send one new email to them (not in the old thread); send the sender a short thank-you reply in the thread ("Thank you, {sender first name}. I'll write to {named first name or the address}.") |
| 11 | Wants a call | "schedule/book an interview or call", "your availability", "time slot" | Job: Interview. Reply draft in the same thread, saying yes to the call; times only if the user gave them, otherwise a clear blank "[your free times, IST]". Tell the user to fill the blank and send |
| 12 | Anything else from a person | A real reply that fits none of the above | Job: Replied. Stop follow-ups. Tell the user to read it; no guessing what it means |

Any real reply (4 to 12) from **anyone at the company**, not only the person written to, stops **all** outreach to that company, on every
job at it: no new messages, no drafts, no follow-ups. In the same round every Messages row for that company with Status "Draft ready"
becomes "Stopped (company replied)" and its Gmail draft is deleted, every People row there with Status "To contact" or "Draft made" (except the contact named in a row 10 reply)
becomes "Stopped (company replied)", and every job there gets Status Replied (or Interview, Rejected). The reply draft for the user is
still made.

**Redirect exception (row 10):** the person or address named in that reply is still written to: one first message and its
follow-ups, even if the job is older than 3 days. Everyone else at the company stays stopped. A reply from the named contact is read
with these same rules. The thank-you and the address ask are the only replies JOBSOR ever sends itself; every other reply stays a
Gmail draft for the user. If the sender's reply also asks something (rows 6 to 8, 11), make the reply draft for the user instead, with
the thank-you or address ask inside it.

Each reply draft is a Messages row of type "Reply draft", Status "Draft ready". Reply drafts use only the profile's reply facts (current and expected CTC, notice period, city, relocation) and confirmed facts. If the
reply asks for something the profile does not have, the draft leaves a clear blank ("[your expected CTC]") and the report tells the user.
