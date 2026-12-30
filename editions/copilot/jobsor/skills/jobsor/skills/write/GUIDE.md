---
name: write
description: Write the message to a person in the JOBSOR tracker (researched pitch to a founder or hiring manager, recruiter note, peer ask, referral ask, follow-up, thank-you, or a draft reply) from the user's confirmed facts only. Use when the user asks "write to them", "draft a message", "write a follow-up", or when the JOBSOR round has a person ready to contact.
---

**First read `skills/round/references/platform.md`** (once per run): how JOBSOR works in GitHub Copilot in VS Code (or the Copilot CLI).

# Write the message

Read the profile (confirmed facts, voice, templates, gap and location lines), the job's row, the person's row and earlier messages to
them. Pick the type from the person's Contact as and the history:

| Contact as | First message | Rules |
|---|---|---|
| Hiring manager, Founder | **Researched pitch** (`references/pitch-framework.md`) | Research first; their problem, one confirmed result, "I'd start with ...", the 15-minute ask |
| Likely manager | **Researched pitch**, same rules, with the ask changed to exactly: "Could we grab 15 minutes to discuss the role, or could you point me to the right person?" | Never call them the hiring manager; first line "I'd like to apply for the {role} role at {company}: {job link}"; problem from the job post; Messages Type stays Pitch; email only |
| Recruiter, Company inbox | Recruiter template from the profile (a company inbox: "Hi {company} team,") | 2 to 4 proof bullets matched to the job's needs; company's job id |
| Peer (to ask) | Peer ask: point me to the right person or the HR, with their name and email | The profile's fixed text with one line about the user; never a pitch, never a referral ask |
| Referrer (MNC, or a startup peer once the hiring manager is confirmed) | Referral ask template: refer me, or share this with the hiring team | The profile's fixed text; company job id and link; one line about the user |
| Anyone, no reply after 1 day | Follow-up (`references/followups.md`) | The text for that person and number; same thread |
| Person who named who to contact, or a referrer who referred | Thank-you | One or two lines, no new ask. Redirect: a thank-you reply in the thread, sent; or, with no address given, the one-question address ask, sent |
| Person or address named in a reply (Redirect, reply-rules row 10) | First message by who they are: company inbox or recruiter/HR -> recruiter note; hiring manager or founder -> researched pitch; anyone else -> peer ask at a startup, referral ask at an MNC | Check the address first (reply-rules row 10). Sent automatically (send skill), not left as a draft. New email, not in the old thread; may open with "{sender first name} pointed me to you about this role." only because that reply says so |
| A reply from the company | Reply draft for the user | Uses reply facts; never sent by JOBSOR (the redirect thank-you and address ask are the exception) |

## The LinkedIn version (0.2.61: only for a person whose People Channel is LinkedIn, after they accepted the connection request)
The same pitch (Hiring manager, Founder) or peer ask (Peer) as the email, written for a LinkedIn message: no subject; the same problem and
result, shorter, at most about 600 characters; the job link or post link kept; **no attachment**, so the resume line becomes "Happy to share my
resume."; no sign-off block (no phone, no profile link: the profile is the sender); `"channel": "linkedin"` in `message.json`. It opens
"Hi {first_name}," then "Thanks for connecting." (only because they just accepted; if they were a connection before any request, leave it out and
set `already_connected` true). The gap line is short here: "I have about {my_years} years of experience, below the {asked} listed." If a pitch is still
over 600 characters, shorten the "I'd start with" sentence, then drop it. Every rule
below still applies (facts only, no praise, one ask, the research for a pitch). The connection request itself has no text on a free LinkedIn
account; with Premium (profile) a note of at most 300 characters: who the user is, the role and one confirmed fact (type `linkedin-note`; no
link needed, never a question). Follow-ups on LinkedIn are numbers 1 and 2, never 3, and number 2 closes politely (followups.md). Recruiters, referrers and company
inboxes and likely managers are never written for LinkedIn: email only.

**Accepted after JOBSOR had already emailed them** (type `linkedin-late`, channel linkedin; only when `one-channel` answers that type): one fixed
message, nothing added, sent once: "Hi {first_name}, Thanks for connecting. I emailed you about the {role} role at {company}: {job_link} Happy to
share my resume here too. No worries if the timing isn't right."

## Steps
1. **Facts only.** Pick the confirmed fact lines that fit this job (the must-haves met). Every claim about the user in the message must be
   one of those lines, in its meaning and numbers. Nothing else about the user: no salary, notice period, visa, team size, impact, skill
   or tool that is not a confirmed line. If the user has no work experience, never imply any.
2. **Write** the message for its type. Fill template placeholders only from the job, the person and the facts; drop a line whose
   placeholder has nothing true to fill. The job link line is never dropped: every pitch, recruiter note, peer ask and referral ask has it.
3. **Gap line** when the job asks for more years than the user has (from the profile). **Location line** when the job is in another city;
   for a foreign company hiring remotely, ask whether they would hire remotely from India.
4. **Subject** for email: pitch "{role} at {company} – {user name}"; recruiter or referral "{role} ({company job id}) – {user name}" (drop the
   brackets with no id);
   peer ask "Quick question about the {role} role"; follow-ups keep the thread's subject.
5. **Run every check** in `references/message-checks.md`. The send skill's `message.json` for the code check carries job_title, person_title,
   company_size, posted_job, fallback and company as well (`role` too when the message writes the title differently; `likely` true for
   a Likely manager; for a follow-up `persona`, `followup_no`, and for a freshly written one `fact_used` and `earlier_facts`), so a message to the wrong function or to HR is refused. Fix and re-check until all pass. If one cannot pass (for example a line it needs has
   no confirmed fact), keep it as a draft with the reason in Notes, never send it.
6. **Write a Messages row**: type, subject, the opening fact with its date and link, Facts used (the confirmed fact lines, word for
   word, separated by " | "), Status "Draft ready". Then hand over to send.

Follow-ups (`references/followups.md`): a manager or likely follow-up 1 or 2 goes through steps 1, 5 and 6 (facts, checks, row, with
Facts used). The others are fixed texts: fill them, run the check (step 5), write the row and hand to send.

Redirect replies (fixed text, no AI, type "thankyou", sent in the sender's thread):
- Address given: "Thank you, {sender first name}. I'll write to {named first name or the address}." + sign-off.
- No address given: "Thank you, {sender first name}. Could you share {named full name}'s email address so I can write to them?" + sign-off.

## Never
- Never invent warmth ("we met", "X suggested", "as discussed", "following our chat") unless the user typed it for this person (the Redirect opener above is the one exception, only when a reply really named this person).
- Never praise ("great post", "inspiring", "loved your talk", "hit home").
- Never cut a message at a character count; write it short from the start.
- Never write JOBSOR's own ids (J001, P002, M003) in any message or subject.
- Never open by telling the person something only about their own job post or company that gives them nothing new.
- Never mention reply facts (CTC, notice period) in a first message.

## Rules
- **Shared rules:** follow `skills/round/references/shared-rules.md` (read it once per run; a round has already read it).
