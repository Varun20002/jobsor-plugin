# Follow-ups

From the JOBSOR website (MASTER Journey 7, `lib/engine.ts`, `lib/outreach-channel.ts`, `docs/PITCH_FRAMEWORK.md`).

- **When (owner, 6 Dec 2026):** follow-up 1 the day after the first message, follow-up 2 the day after that, nothing on day 3, follow-up 3
  on day 4. Example: first message day 0, follow-ups on day 1, day 2 and day 4. At most 3 follow-ups by email, each only if there is no
  reply from anyone at the company, and sent only between 9 AM and 12 midnight India time. Weekends
  count: there is no weekday-only rule.
- **Next follow-up** is set when a message is sent, and the date on that person's earlier row for this job is cleared in the same write (only the
  newest row carries a date):

  | Sent | Next follow-up |
  |---|---|
  | First message | the next day |
  | Follow-up 1 | the next day |
  | Follow-up 2 | 2 days later (one day skipped) |
  | Follow-up 3 | blank (none) |

- **The same for every kind of message**: pitches, recruiter notes, referral asks and peer asks all get up to 3 follow-ups (day 1, day 2 and day 4).
- **The text depends on who the person is and the number** (1 = day 1, 2 = day 2, 3 = day 4; count the follow-ups already sent to this
  person for this job). Each is "Hi {first_name},", the text, then the sign-off, sent as a reply in the same Gmail thread. No link.

  | Persona (Contact as) | Follow-up | Text |
  |---|---|---|
  | manager (Hiring manager, Founder) and likely (Likely manager) | 1 and 2 | Written fresh from ONE confirmed fact not used before with this person, under 50 words, no question. With no unused fact that fits: the old text below |
  | manager | 3 | "Last note from me on the {role} role. My resume is in my first email if it's useful later. No worries if the timing isn't right." |
  | likely | 3 | "Last note from me on the {role} role. If someone else is looking after it, their name and email would help. No worries if the timing isn't right." |
  | recruiter (Recruiter, Company inbox) | 1, 2, 3 | The old text: "Following up on my previous message. Please let me know if this aligns with you." |
  | peer (Peer (to ask)) | 1 | "Following up on the {role} role at {company}. Could you share the name and email of the right person to contact, or of the HR handling it?" |
  | peer | 2 | "If you're not sure who handles the {role} role, an HR email I can write to would help too." |
  | peer | 3 | "Last note from me on this. If you don't know, or would rather not share it, that's completely fine." |
  | referral (Referrer) | 1 | "In case it makes a referral easier, here are two lines you can paste:" then a quoted text "{user name}, {one confirmed fact or two}. Applying for {role} ({company_job_id})." (no brackets with no id; under 60 words in all) |
  | referral | 2 | "If a referral isn't possible, passing my resume to the hiring team for the {role} role would help too." |
  | referral | 3 | "Last note from me on the {role} role. If it isn't something you can do, that's completely fine." |

  A fresh follow-up looks like: "One more thing that fits this role: at Beta, I interviewed 12 users who had dropped off to learn why they
  stopped. Happy to share what I learned."
- **Facts used:** the confirmed fact lines a message used are written word for word in the Messages row's **Facts used** column, separated
  by " | ". The next follow-up uses another one. For a message sent before 0.2.63 the column is blank: read the sent message in Gmail to see.
- **A person named in a reply** (redirect) follows their own persona.
- **On LinkedIn** (manager, founder and peer only): numbers 1 and 2 only, 3 to 4 days apart, never 3 (3 mentions the first email).
  Number 1 is the text above. Number 2 is the last one there, so it closes politely:
  - manager: the fresh text, ending "No worries if the timing isn't right." For example "One more from Beta: I ran the test that compared the old
    address step with the one-field version. No worries if the timing isn't right." (no unused fact: the old text alone)
  - peer: "If you're not sure who handles the {role} role, an HR email I can write to would help too. If not, that's completely fine."
- **After follow-up 3** with no reply: the job's Status becomes "No response" when every person on it is done.
- **Stop at once** when anyone at the company replies (any person, any address at the company's domain), when the person says "not
  hiring", "not interested", "stop", or "do not contact" (then Status "Do not contact" for that person on every job), when the job is
  closed, or when the user pauses it.
- Follow-ups go in the same Gmail thread (reply to the last message), so the subject stays.
