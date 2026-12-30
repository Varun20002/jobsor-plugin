# JOBSOR profile

Every JOBSOR skill reads this first. Change it by asking JOBSOR ("change my cities to ...") or by editing it.

## About me
- Plugin version: <the plugin's version at setup; /jobsor:update keeps it current>
- Name:
- Email used to send:
- Phone (only if they want it in signatures):
- Experience: <N years> | "No work experience yet" (then no message may claim experience)
- Level: Intern | Entry | Mid | Senior | Lead

## Confirmed facts (the ONLY claims allowed in any message)
Numbered, one per line, with where and when. Example shape:
F1. <Role>, <Company> (<from> to <to>): <what they did>; <the result with its number>.
F2. Project, <name> (<year>): <what it does>; demo: <link>.
F3. <Degree>, <College>, <City> (<year>).
F4. Skills: <as written on the resume>.

## Links
- Portfolio:
- GitHub:
- Demo per project: F2 -> <link>
- Resume file to attach: <where it is kept>

## Resume source (my resume, word for word; tailored resumes use only these lines)
Same sections and order as the resume. Example shape:
### Summary
- <the resume's own summary, word for word>
### Education
- <Degree> | <College>, <City> | <years> | <grade if shown>
### Experience
- <Title> | <Company>, <City> | <from> - <to>
  - <bullet, word for word>
### Projects
- <Project> | Demo: <link> | <year>
  - <bullet, word for word>
### Skills
- <skills, word for word>

## What I want
- Roles: (up to 5)
- Related titles: (other titles for the same work; jobs with these titles are read too. The description decides the fit, not the title)
- Cities: (Indian cities; "Remote" if remote is fine)
- Pay floor: <N LPA> | none
- Company kinds: startup, product MNC, GCC (IT services hidden unless listed)
- Target companies: (optional)

## Never contact
- <current employer>
- <others>

## Reply facts (private: only in draft replies for me, never in a first message)
- Current CTC:
- Expected CTC:
- Notice period:
- Current city / open to relocate:

## Job alerts I get
Naukri, LinkedIn, Wellfound, Instahyre, Cutshort, Hirist, Foundit, Internshala, Jack & Jill, Indeed, Glassdoor, Jobsora (keep only the ones that apply)

## Sending
- Mode: send for me (default) | drafts
- Daily cap: 100 (never above 100)
- Hours: 9 AM to 12 midnight India time

## LinkedIn (optional; everything stays on Gmail unless Connected says yes)
- Connected: no | yes (gtm-api)
- Premium: no | yes (a free LinkedIn account has only about 3 connection notes a month, so requests go without a note)
- Requests a day: 5 (never above the gtm-api plan's own cap)
- Messages a day: 10
Until the line above says `Connected: yes (gtm-api)`, nothing goes on LinkedIn. Only the best jobs and the surest people use it (see the round skill).

## My voice (the same for every user; setup does not ask about it)
- Opener: "Hi {first_name},"
- Sign-off: "Regards," then name, then phone (only if given above), then on the next line the LinkedIn profile link from Links, exactly as the user gave it (never a google.com/url or other redirect link)
- How I ask: the ask written in each template below
- Product-use hook allowed: no

## Lines used when needed
- Gap line (job asks for more years than I have): "To be upfront, I have about {my_years} years of experience, below the {asked} listed; {one confirmed fact that shows I can do the work}."
- Location line (job is in another city): "I'm in {my_city} and happy to move to {job_city}."
- Remote abroad: "Would you consider hiring remotely from India?"
- One line about me (a role that has ended is "I'm a former ..."; the templates already say "I'm", so it is written once): the user's latest role or project and its main result, from one confirmed fact, in one sentence ("I'm a product intern at Beta, where I took activation from 31% to 44%.").
- {company_job_id}: the company's own job id or requisition number from the job page or link; if there is none, drop the brackets. Never JOBSOR's tracker id (J001...).
- {job_link}: never empty and never dropped: if the job came from a hiring post, the post link is enough (it shows the context); else the company's own apply link if known, else the link where the job was found (Indeed, Naukri, LinkedIn are fine). Never "found on <site>" in place of the link.

## Templates (the same for every user; setup does not ask about them. Placeholders are filled only from the job, the person and the confirmed facts; a line whose placeholder is empty is dropped)
- Founder or hiring manager (80 to 140 words; subject "{role} at {company} – {user name}"): the researched pitch (JOBSOR write skill). In order:
  Hi {first_name},
  I saw your post about the {role} role at {company}: {job_link}  (only if this person posted the job; otherwise "I'd like to apply for the {role} role at {company}: {job_link}")
  {problem} {result}  (their problem in their own post's or the job post's words, then one confirmed result)
  I'd start with {one task or problem from the post or job description that I would look at first}.
  {gap_line}
  My resume is attached. Could we grab 15 minutes to discuss the role?
  {signoff}
- Likely manager (not confirmed as hiring): the same researched pitch, with the first line "I'd like to apply for the {role} role at {company}: {job_link}", a problem that starts "The job post says ...", and the ask "Could we grab 15 minutes to discuss the role, or could you point me to the right person?"
- Recruiter:
  Hi {first_name},
  I'd like to apply for the {role} role at {company} ({company_job_id}): {job_link}
  Why I think I fit:
  {2_to_4_proof_bullets}
  {gap_line}
  My resume is attached. Would you be open to a quick chat about this role?
  {signoff}
- Employee ask (startup, to find who to contact; subject "Quick question about the {role} role"):
  Hi {first_name},
  I saw {company} is hiring for a {role}: {job_link}
  I'm {one_line_about_me}.
  Could you please point me to the right person to contact for this role, or the HR handling it? Their name and email would really help. My resume is attached in case it helps.
  {signoff}
- Referral ask (MNC referrers; at a startup, peers once the hiring manager is confirmed):
  Hi {first_name},
  I'd like to apply for the {role} role at {company} ({company_job_id}): {job_link}
  I'm {one_line_about_me}.
  Would you be open to referring me for this role, or sharing this with the hiring team? I know a referral is a real favour, so I'll keep it simple. If the job link and my attached resume give you enough to go on, that's all I need. And if you can't do it right now, that's completely fine.
  {signoff}
- Follow-up (by who the person is and the number; 1 = day 1, 2 = day 2, 3 = day 4; same thread). Each is "Hi {first_name},", the text, then {signoff}:
  - Hiring manager or founder, 1 and 2: written fresh from one confirmed fact not used before with this person, under 50 words, no question, for example "One more thing that fits this role: at Beta, I interviewed 12 users who had dropped off to learn why they stopped. Happy to share what I learned." With no unused fact that fits: "Following up on my previous message. Please let me know if this aligns with you."
  - Likely manager, 1 and 2: as for a hiring manager.
  - Hiring manager or founder, 3: "Last note from me on the {role} role. My resume is in my first email if it's useful later. No worries if the timing isn't right."
  - Likely manager, 3: "Last note from me on the {role} role. If someone else is looking after it, their name and email would help. No worries if the timing isn't right."
  - Recruiter and company inbox, 1, 2 and 3: "Following up on my previous message. Please let me know if this aligns with you."
  - Employee ask (peer), 1: "Following up on the {role} role at {company}. Could you share the name and email of the right person to contact, or of the HR handling it?"
  - Peer, 2: "If you're not sure who handles the {role} role, an HR email I can write to would help too."
  - Peer, 3: "Last note from me on this. If you don't know, or would rather not share it, that's completely fine."
  - Referral ask, 1: "In case it makes a referral easier, here are two lines you can paste:" then a quoted text "{user name}, {one confirmed fact or two}. Applying for {role} ({company_job_id})." (no brackets with no id)
  - Referral, 2: "If a referral isn't possible, passing my resume to the hiring team for the {role} role would help too."
  - Referral, 3: "Last note from me on the {role} role. If it isn't something you can do, that's completely fine."
- LinkedIn version of a pitch or peer ask (hiring manager, founder and peer only): the same words as the email with no subject line, no sign-off and no "attached": the resume line becomes "Happy to share my resume.", at most about 600 characters, the job link (or the post link) kept; follow-ups there are numbers 1 and 2 only. After "Hi {first_name}," it says "Thanks for connecting." (only when they just accepted). Short gap line: "I have about {my_years} years of experience, below the {asked} listed." Follow-up 2 to a hiring manager or founder ends "No worries if the timing isn't right."; follow-up 2 to a peer is "If you're not sure who handles the {role} role, an HR email I can write to would help too. If not, that's completely fine." A connection note (Premium only, at most 300 characters): who the user is, the role and one confirmed fact; no link needed, for example "Hi Priya, I'm Asha, a product intern at Beta. I found the sign-up step where half of new users stopped, and activation went from 31% to 44%. I'm applying for the Product Analyst role at Brightpay and would like to connect."
- Thank-you (after someone names who to contact, or after a referral): one or two lines, no new ask. Redirects (fixed text, sent in the sender's thread):
  - Address given: "Thank you, {sender_first_name}. I'll write to {named_first_name_or_address}." + sign-off
  - No address given: "Thank you, {sender_first_name}. Could you share {named_full_name}'s email address so I can write to them?" + sign-off
