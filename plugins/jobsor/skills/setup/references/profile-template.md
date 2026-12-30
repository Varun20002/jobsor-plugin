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
- One line about me: the user's latest role or project and its main result, from one confirmed fact, in one sentence ("I'm a product intern at Beta, where I took activation from 31% to 44%.").
- {company_job_id}: the company's own job id or requisition number from the job page or link; if there is none, drop the brackets. Never JOBSOR's tracker id (J001...).
- {job_link}: never empty and never dropped: if the job came from a hiring post, the post link is enough (it shows the context); else the company's own apply link if known, else the link where the job was found (Indeed, Naukri, LinkedIn are fine). Never "found on <site>" in place of the link.

## Templates (the same for every user; setup does not ask about them. Placeholders are filled only from the job, the person and the confirmed facts; a line whose placeholder is empty is dropped)
- Founder or hiring manager: the researched pitch (JOBSOR write skill), ending "If this aligns with you, can we have a quick chat?"
- Likely manager (not confirmed as hiring): the same researched pitch, ending "If this aligns with you, can we have a quick chat, or could you point me to the right person?"
- Recruiter:
  Hi {first_name},
  I'd like to apply for the {role} role at {company} ({company_job_id}): {job_link}
  Why I think I fit:
  {2_to_4_proof_bullets}
  {gap_line}
  My resume is attached. Would you be open to a quick chat about this role?
  {signoff}
- Employee ask (startup, to find who to contact):
  Hi {first_name},
  I saw {company} is hiring for {role}: {job_link}
  I'm {one_line_about_me}.
  Are you the right person to contact about this role, or could you share the name of the person I should contact? My resume is attached in case it helps.
  {signoff}
- Referral ask (MNC referrers; at a startup, peers once the hiring manager is confirmed):
  Hi {first_name},
  I'd like to apply for the {role} role at {company} ({company_job_id}): {job_link}
  I'm {one_line_about_me}.
  Would you be open to referring me for this role, or sharing this with the hiring team? My resume is attached.
  {signoff}
- Follow-up (all types, fixed text, no AI):
  Hi {first_name},
  Following up on my previous message. Please let me know if this aligns with you.
  {signoff}
- LinkedIn version of a pitch, peer ask or referral ask: the same words as the email with no subject line, no sign-off and no "attached": the resume line becomes "Happy to share my resume.", at most about 600 characters, the job link (or the post link) kept. A connection note (Premium only, at most 300 characters): who the user is, the role and one confirmed fact; no link needed.
- Thank-you (after someone names who to contact, or after a referral): one or two lines, no new ask. Redirects (fixed text, sent in the sender's thread):
  - Address given: "Thank you, {sender_first_name}. I'll write to {named_first_name_or_address}." + sign-off
  - No address given: "Thank you, {sender_first_name}. Could you share {named_full_name}'s email address so I can write to them?" + sign-off
