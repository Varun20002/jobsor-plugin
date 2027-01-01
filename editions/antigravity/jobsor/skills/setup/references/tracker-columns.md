# JOBSOR tracker: tabs and columns

Use these exact names. IDs are short and never reused: jobs J001, J002...; people P001...; messages M001...
Before writing, read the last filled row of the tab (to get the next ID and the sheet's current version); if a write is refused because
the sheet changed, read again and retry once.

## Jobs
| Column | What goes in it |
|---|---|
| Job ID | J001 |
| Found | Date and time found (India time) |
| Source | Pasted link, Naukri alert, LinkedIn alert, Wellfound alert, ..., Indeed alert, Glassdoor alert, Jobsora alert, LinkedIn post by <name>, X post by @<handle>, Company board, Indeed, HiringCafe, GullyHire, Workfinds |
| Company | |
| Role | |
| Location | |
| Job link | The job's own page: the company's own careers page when it has the job, else where it was found (LinkedIn links reduced to linkedin.com/jobs/view/<id>) |
| Apply link | A form or apply page, if different |
| Posted | Date as 2026-12-09, then how it is known: "page date", "Naukri job id", "alert date, not checked", "post date" |
| Size | Startup, MNC, Agency, Unknown (with the reason: "about 120 people (LinkedIn page)", "Workday careers page") |
| Match | Match N / 100 |
| Must-haves | "Met: SQL, Figma. Partly: Python. Missing: Tableau" |
| Status | Found, Can't read, Listed earlier, Contacting, Waiting for email, Contacted, Replied, Interview, Rejected, No response, Skipped |
| Next step | One plain line |
| Notes | Dated notes, newest last. Never mail text |
| Resume | Full path of this job's tailored resume PDF (blank until made; never remade once a message with it was sent) |
| Rank | "Top 1 (9 Dec)", "Top 2 (9 Dec)" or "Top 3 (9 Dec)" for one of the day's top jobs (round skill, `jobsor.py top-jobs`); blank for the others. Fixed for that India day once written, and read back by every round |

## People
| Column | What goes in it |
|---|---|
| Person ID | P001 |
| Job ID | |
| Name | |
| Title | |
| Contact as | Hiring manager, Likely manager, Founder, Recruiter, Referrer, Peer (to ask), Company inbox |
| LinkedIn | Profile link, if found |
| Proof | Why we know they work there now: "Posted about this job on 10 Nov", "Headline: PM at Acme", "On acme.com/team", "Named by P004 in a reply" |
| Email | |
| Email label | published, checked, checked (accept-all), guessed (not checked), guessed (checker offline) |
| Confidence | Hiring manager, Founder and Peer only: the score from `fit.py confidence`, then the reasons: "85: same function, profile shows company, India". Blank for someone a reply named, Recruiter, Referrer, Likely manager and Company inbox |
| Channel | Email, LinkedIn, or LinkedIn tomorrow (from `jobsor.py channel`). One channel per person at a time |
| Status | To contact, Draft made, Request sent, Connected, Not accepted, Contacted, Replied, Bounced, Do not contact, Stopped (company replied), Waiting for address, No address given, Address invalid, Skipped (other function) |
| Notes | |

## Messages
| Column | What goes in it |
|---|---|
| Message ID | M001 |
| Job ID | |
| Person ID | |
| Type | Pitch, Recruiter, Peer ask, Referral ask, Follow-up 1, Follow-up 2, Follow-up 3, Thank-you, Address ask, Reply draft, Connection request, LinkedIn message |
| Channel | Email (the default) or LinkedIn |
| Subject | |
| Opening fact | The post or news item of theirs that the problem line uses, with its date and link (blank when none) |
| Status | Draft ready, Sent, Bounced, Replied, Cancelled, Stopped (company replied); a connection request row also: Accepted, Not withdrawn |
| Created | |
| Sent | Date and time sent (by JOBSOR or seen in Gmail's Sent) |
| Gmail id | Draft id while it is a draft, the thread id once sent (for a LinkedIn row: the LinkedIn thread or invitation id from gtm-api) |
| Next follow-up | Date, or blank when none is due |
| Facts used | The confirmed fact lines this message used, word for word, separated by ' | '; the next follow-up must use another one |

People Status on LinkedIn: **Request sent** (connection request out), **Connected** (accepted: the message goes 4 hours later; Notes has "Accepted <time>"), **Not accepted** (no accept: the request was withdrawn, after 3 days when an email goes instead, else after 21). Message Status for a LinkedIn row uses the same words as email (Sent, Replied, Stopped (company replied)); a connection request row is Sent when gtm-api confirmed it, Accepted when they accept, Cancelled when it was withdrawn, Not withdrawn when gtm-api could not withdraw it.

## Seen
| Column | What goes in it |
|---|---|
| Mail id | Gmail message id of an alert mail already read (so it is read once), or a job from a free job site that was read and hidden: `hiringcafe:<id>`, `gullyhire:<id>`, `workfinds:<id>` |
| Read on | |

## Log
| Column | What goes in it |
|---|---|
| When | Date and time of the round |
| What happened | One line: "3 new jobs, 2 drafts, 1 reply (Acme, asks for a call), 0 bounces" |
