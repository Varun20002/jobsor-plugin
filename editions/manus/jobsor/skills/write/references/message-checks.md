# Checks before any message is kept

Every message passes all of these. Ported from the JOBSOR website (`lib/compose.ts`, `lib/ai-draft.ts`, owner's rules).

1. **Facts:** re-read the message line by line against the profile's confirmed facts. Every claim about the user (a role, company, date,
   number, skill, tool, result, degree, link) is in a confirmed line with the same meaning and the same numbers. Remove anything that is
   not. Experience in years only as the profile states it.
   **No summary sentences about the user's work.** Never sum up what kind of work they do ("getting people through the first step of a
   flow is the work I've done", "sign-up is the part I can speak to", "this is exactly my area"): put the fact itself and let it speak.
   Linking words count too: "the problem I worked on most recently", "for years", "always", "many times" are claims; use them only if a
   fact says so.
   **Names:** the user's name, sign-off and contact details come only from the profile. With no profile, write "[your name]" and only show the text (it cannot be sent); never take
   a name from anywhere else (the computer, an email address, earlier chats).
   **Their side:** say about the person or company only what a source says (their post's words, the news item, the source's own words
   about what they build, as in the connecting line). No guesses about their product, users or problems ("this adds a step where users
   drop off").
   **No new promises** about what the user would do in the job ("I'd like to improve your funnels as your analyst"). The one exception:
   a pitch's single "I'd start with ..." sentence, naming a task or problem written in the post or job description as what the user would
   look at first, with no number, result or guess.
2. **No fake warmth:** none of "we met", "we spoke", "as discussed", "following our chat", "X suggested I reach out", "X referred me",
   "great to connect again", unless the user typed it for this person.
3. **No praise:** none of "great", "amazing", "inspiring", "impressive", "loved", "fascinating", "hit home", "resonated", "brilliant",
   "kudos", "congrats" about the person's work.
4. **No stock phrases** (the website's banned list): passionate, just checking in, just following up, touching base, circling back,
   express my interest, dear hiring, excited about the opportunity, thrilled at the prospect, results-driven, spearheaded, leveraged,
   delve, hope this email finds you well, hope this message finds you well.
5. **Length:** a pitch 80 to 140 words; a recruiter note about 80 to 180; a peer ask at most 70; a referral ask at most 100 (keep the
   "I'm ..." line short; the job link, job id and "pointed me to you" line are not counted); a manager or likely follow-up under 50;
   referral follow-up 1 under 60. Written short, never cut.
6. **One ask:** exactly one question asking for something. A pitch may say "My resume is attached." plus the one ask, exactly
   "Could we grab 15 minutes to discuss the role?"; for a Likely manager, exactly "Could we grab 15 minutes to discuss the role, or could you point me to the right person?" Never
   invent another ask. A peer ask, referral ask and follow-up are the profile's texts for that person (followups.md).
6b. **Proof:** 2 to 4 bullets, each one confirmed fact matched to one need the job states, in a recruiter note only. A pitch has no
   bullets: one result in plain sentences.
7. **The problem is real:** a pitch's problem line comes from their own post for this job, the job post, or a real item of theirs or
   company news from the last 90 days with a date and a link the user can open (in the Messages row). An item of the last kind must pass
   the "so what" test: the next sentence connects it to the job's work or a confirmed fact of the user's, and the reader would see why it
   is there. No made-up names or numbers in it, and **no date** in it ("your post on 2 Nov" becomes "your post"); the date is kept only in
   the Messages row. Otherwise there is no problem line and no "I'd start with".
8. **Reads as a person wrote it:** plain sentences, no headings, no bullet walls (at most 4 bullets, and only in a recruiter note), no emoji, no
   "In today's fast-paced world".
9. **Right person, right type:** a peer gets only the peer ask; a recruiter is not pitched as if they were the hiring manager; an MNC
   person is never asked who the hiring manager is or who to contact. One exception: an MNC likely manager may be asked to point the user to
   the right person, with the likely pitch's exact ask. A likely manager is never called the hiring manager or told they are hiring.
10. **Names:** the person's first name is spelled as in their own profile or post.
11. **No JOBSOR ids:** none of J001, P002, M003 (the tracker's ids) anywhere in a message or subject.
12. **Signature:** the user's name, then the phone if the profile has one, then the LinkedIn link on the next line; never a redirect link
    (google.com/url and the like).
13. **Job link:** every pitch, recruiter note, peer ask and referral ask has the job's link (if the job came from a hiring post, the post
    link is enough; else the company's apply link, else where it was found).
14. **LinkedIn (type linkedin-note or channel linkedin; follow-ups there are numbers 1 and 2 only):** a connection note is at most 300 characters; a LinkedIn message at most 600
    and carries the job or post link; neither says "attached" (say "Happy to share my resume."); no subject or signature is needed.
    A first message opens "Thanks for connecting." after the greeting, only when they just accepted (an email never says it).
