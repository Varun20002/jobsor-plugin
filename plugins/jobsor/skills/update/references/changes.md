# JOBSOR changes that touch the user's setup

Newest last. Each entry is one version. **Step** means the update skill runs it with the user; **Note** means it is only told in one
line (the new rule already works by itself). A version with no entry changed only rules that work by themselves.

A profile with no "Plugin version" line was made before 0.2.8: treat it as 0.2.7.

## 0.2.5 and 0.2.7
- Note: LinkedIn jobs through Apify (optional; the user's own Apify account, about $0.15 a day at most) and Indeed jobs (optional,
  free) are new job sources. Connect them on the plugin's Connectors tab if wanted. Skip this note if both are already connected.

## 0.2.8
- Step **gmail-check**: Gmail now comes from Claude's own Gmail connector, not one inside the plugin. Do one harmless Gmail read (list
  labels, or search one message from the last day; show nothing). If it fails, tell the user: on claude.ai open Settings, then
  Connectors, find Gmail, click Connect and sign in. Then try once more.

## 0.2.9
- Step **resume-links**: links are now taken from the resume itself. If the profile's Links section is empty or has blanks, ask the
  user to attach the resume PDF once more, take every link out of it as the setup skill says, show them, and fill only the
  blanks after the user says ok. If the Links section is full, skip this step silently.

## 0.2.10
- Step **alerts**: find the connected Gmail address, check which of the 9 alert senders reached it in the last 30 days, save the list of
  sites in the profile, and tell the user in one line which sites to turn on alerts for (one alert per target role, sent to that address).

## 0.2.11
- Note: `/jobsor:update` exists. After each JOBSOR update, type it once; it runs only what is new.

## 0.2.14
- Step **resume-source**: each job now gets its own one-page tailored resume. If the profile has no "Resume source" section, read the
  resume file named in Links (or ask the user to attach the PDF once), and save it line for line in a new "Resume source" section as the
  setup skill says, leaving out lines the user removed from the confirmed facts. In Cowork or Claude Code, copy the PDF into the
  `JOBSOR/` folder if it is not there and note its full path.
- Step **resume-column**: add the column "Resume" at the end of the tracker's Jobs tab (header only).
- Note: say "go ahead with J004" to pick a job under Match 50; the next round writes for it and tailors the resume.

## 0.2.15
- Step **resume-summary**: tailored resumes now keep the professional summary. If the resume has a summary and the profile's Resume
  source has no "Summary" part, read the resume file named in Links (or ask for the PDF once) and add the summary word for word at the top
  of Resume source. If the resume has no summary, skip this step silently.

## 0.2.16
- Step **autopilot**: JOBSOR now runs on its own and keeps replies short. If the profile's Sending mode is "drafts", ask once, in one
  line: "Let JOBSOR send for you, up to 20 a day, 9 AM to midnight? (ok / keep drafts)". Save the answer. Guessed emails stay drafts.

## 0.2.18
- Step **cloud-round**: the round can now run in the cloud with the laptop closed. If this Claude has cloud scheduling (`list_triggers` /
  `create_trigger`, as on claude.ai) and there is no cloud "JOBSOR round": if the profile and tracker are files on the laptop, copy them
  to Claude Docs (or Google Drive) first; then create the cloud round as the setup skill says. Then tell the user in one line to turn off
  the old desktop "JOBSOR round" (Scheduled in the sidebar), so it never runs twice. If there is no cloud scheduling here, say in one
  line: "Open claude.ai and type /jobsor:update there to run JOBSOR with the laptop closed." Skip if a cloud round already exists.

## 0.2.20
- Note: Vibe Prospecting (optional, Settings > Connectors) is a backup for finding people and emails, used only after Exa, Firecrawl
  and Hunter. Skip this note if it is already connected.

## 0.2.21
- Step **send-default**: sending is now the default. If the profile's Sending mode is "drafts", set it to "send for me" (20 a day, 9 AM to
  midnight) and say so in one line; the user can say "drafts" to go back. Guessed emails and replies stay drafts.

## 0.2.22
- No step to run. Jobs: every job in an alert email is now read (not only the first), a job page that will not open goes through every
  reader (Firecrawl, Exa, the company page, Apify, Indeed, other job sites) and, if none works, is marked "Can't read" with a request for
  a screenshot instead of a guessed Match; the job search runs every round (the LinkedIn post search stays three times a day).

## 0.2.23
- No step to run. A hidden debug log for whoever runs or builds JOBSOR: with the profile line "Debug log: on", every round writes each
  step to "Debug steps" and each alert email to "Debug emails" in the tracker. Setup and update never add it.

## 0.2.24
- Step **related-titles**: matching now works for any field and is decided by the job description, not the title. If the profile's
  "What I want" has no "Related titles:" line, add one under Roles: 4 to 8 other titles used for the same work as the user's roles, from
  their resume. Do not ask; say in one line "Added related titles: ...; change them any time."

## 0.2.25
- No step to run. Only jobs posted in the last 3 days are kept; older or undated jobs are hidden ("older than 3 days") instead of
  being added as "Listed earlier" (a job the user pastes still goes ahead).

## 0.2.26
- No step to run. Job sources: searches use the roles plus the related titles; X posts are searched with Firecrawl (x.com only, recent)
  instead of Exa; Apify and Indeed add "entry level" for Intern or Entry users; Indeed (the plugin's or Claude's own connector) keeps only
  jobs posted in the last 3 days.

## 0.2.27
- No step to run. Startup or MNC: the line is now 1,000 people (listed companies are always MNC); the size comes from one Google-style
  search of the company's LinkedIn page; an unknown size is never assumed (contact the hiring manager and a recruiter); placement firms
  hiding the client are Agencies. Existing jobs keep their label.

## 0.2.28
- No step to run. People and email: the job poster is always checked first; at a startup the order is hiring manager, then founder,
  then a peer ask; a recruiter poster is contacted together with the hiring manager or founder; the company's website comes from its
  LinkedIn page (never a guessed domain); when no address is found or checked, the best guess is built and labelled; the address sent
  is exactly the one in the tracker, and any difference is logged.

## 0.2.29
- No step to run. A hiring manager is contacted only when confirmed (their own post, named in the post or job page, LinkedIn's hiring
  team box, or named by someone at the company); a title alone (founder, founding team, head) is never enough. Without a confirmed
  hiring manager, 2 peers are asked who it is (a founder only when no peer can be found).

## 0.2.30
- Step **referral-template**: in the profile's Templates, change the Referral ask's title line to "Referral ask (MNC referrers; at a
  startup, peers once the hiring manager is confirmed):" and its ask line to "Would you be open to referring me for {role} ({job_id}),
  or sharing this with the hiring team?". Do not ask; say so in one line.
- More people per job: startup with a confirmed hiring manager, the hiring manager + 1 recruiter + 2 peers (refer or share); startup
  without one, up to 10 peers asked who the hiring manager is + the posting recruiter; MNC, up to 3 recruiters + up to 10 referrers;
  agency, the posting recruiter only if the agency is legitimate.

## 0.2.31
- No step to run. New profiles start with a daily cap of 50 emails (the most allowed), since more people are contacted per job. An
  existing profile keeps its cap; the user can say "set my daily cap to 50".

## 0.2.32
- No step to run. Messages that are ready are sent in the same run, back to back, with no 50-second wait between them.

## 0.2.33
- No step to run. Ready messages are sent in the same run with a random 1 to 5 second wait between two sends.

## 0.2.34
- No step to run. People: Exa's people search (category:people) is used first for peers, referrers, recruiters and founders, keeping only
  profiles that show the company as "(Current)", with searches by the user's college and past companies first. Jobs: two postings are
  merged only when they share a job id or a link; the same company and title with different ids are separate jobs.

## 0.2.35
- Step **message-templates**: in the profile, replace the Recruiter, Employee ask and Referral ask templates with the new ones from the
  setup template, add the Follow-up template and the "One line about me" line, and change the Sign-off to add the LinkedIn link (and phone
  if given). Do not ask; say so in one line.
- Messages: purpose first; the person's post or news only when relevant; a connecting line; 2 to 4 proof bullets in the job's words; the
  gap line after the proof; "My resume is attached."; the company's job id, never JOBSOR's; follow-ups are a fixed short text with no AI
  writing; an application email named in the post is contacted too.

## 0.2.36
- No step to run. Debug log (only when the profile says "Debug log: on"): a third tab "Debug jobs" (one row per job seen, with source,
  reader, gate, the three Match parts and the decision); rows are written part by part, one per item, never a summary; every round must
  write rows and ends its Log row with "debug: N rows".

## 0.2.37
- No step to run. Pitch openings must pass a "so what" test: a post or news line stays only if the next sentence connects it to the job's
  work or to one of the user's confirmed facts; milestone or celebration posts are never the opening. Otherwise the pitch starts with its
  purpose line.

## 0.2.38
- No step to run. Any post or news (milestones and celebrations included) can be a pitch opening, as long as it passes the "so what"
  test: the next sentence connects it to the job or the user's facts and the reader sees why it is there; otherwise it is dropped.

## 0.2.39
- No step to run. Pitch openings never mention a date ("your post", not "your post on 2 Nov"); the date stays only in the tracker.

## 0.2.40
- No step to run. Every message is checked by a script before it is sent (no JOBSOR ids, no unfilled placeholders, no banned phrases, the
  fixed follow-up text, no date in the opening, the signature, length, one ask, at most 4 bullets, every number found in the user's facts or
  the job). A failed message is fixed and checked again, or left as a draft. Where hooks run (Cowork, Claude Code), the send hook also runs
  the checks that need no facts.

## 0.2.41
- No step to run. Fewer tokens per round: the round reads only the tracker tabs it needs (never the Debug tabs, only the last Log rows),
  the resume skill never reads its script, and the rules shared by every skill live once in `skills/round/references/shared-rules.md`.

## 0.2.42
- No step to run. Code now keeps the rules that rounds missed: a plan script says which sources are due each window (Apify every
  morning, never skipped to save credits), a hook refuses Indeed searches with level words, a hook stops the round from ending while a
  due source has not run, the score script sets the Level (only 15, 12 or 8) and the 60 cap, and the people script keeps searching until
  the target number is reached. A post that names the client company is routed to the agency recruiter and to the client's own people.

## 0.2.43
- No step to run. The end-of-round check now runs only in a real round (the round skill ran, or the chat started with "Run the JOBSOR
  round" or "/jobsor:round"), not in other chats that only mention the round.

## 0.2.44
- No step to run. The round can no longer end while a job it wrote to has fewer people than its target: the people step keeps a log,
  and the end-of-round check asks for more searching (or the real counts) before the round ends.

## 0.2.45
- No step to run. Every guessed email address is now checked before it is sent (half a Hunter credit each); addresses that cannot be
  checked stay drafts. A new label, "checked (accept-all)", marks addresses the checker could not fully confirm; they may be sent. The
  profile line "Send to guessed, unchecked emails" is no longer used, and a hook refuses a new email to an unchecked address.

## 0.2.46
- No step to run. If an email checker connector (a `verify_email` tool) is connected, guessed addresses are checked there first,
  and Hunter only when it cannot tell. Without one, nothing changes.

## 0.2.47
- No step to run. When a connected email checker cannot answer (daily limit, offline, or it looks blocked), the round now says so in its
  report and Log, and the debug log shows which checker answered each address.

## 0.2.48
- No step to run. A guessed address may now be checked in up to 5 formats a person (was 3); at most 3 of those on Hunter, so credits are
  not used up faster. The extra tries come from an email checker connector when one is connected.

## 0.2.49
- No step to run. A guessed email that could not be checked (no credits, checker off) is now sent too; one a checker says is invalid never
  is. A reply from anyone at a company stops all messages, drafts and follow-ups to that company, and its waiting drafts are removed.
  People show "Draft made" when a draft waits. The debug log no longer writes rows for rounds where nothing new happened.

## 0.2.50
- No step to run. The daily send limit is now 100 (was 50): new profiles start at 100 and the send guard allows up to 100 a day. An
  existing profile keeps its own cap; say "set my daily cap to 100" to raise it.

## 0.2.51
- Step **alerts-more**: check which of the Indeed, Glassdoor and Jobsora alert senders reached the connected Gmail address in the last 30 days;
  add the ones found to the profile's "Job alerts I get" line (keep what is there). Tell the user in one line which of the three they could
  turn on (one alert per target role and city, sent to that address). Never show mail text.
- Note: RoleIQ mail is not read (its jobs are old and it needs a login).

## 0.2.52
- Step **apify-custom**: follow the setup skill's step 4 (Apify for LinkedIn jobs): check whether Apify is ready, is only Claude's own
  connector, or is missing. If ready, say "Apify: ready" and stop. Else show that step's message once; the user may say skip.
- Note: the end-of-round check now also accepts Apify tools from a custom connector.

## 0.2.53
- Step **followup-gap**: in the tracker's Messages tab, for each Sent follow-up 2 with no reply whose Next follow-up is the next day, move
  it one day later, so running threads follow the new timing. Say in one line how many were moved.
- Note: follow-ups now go on day 1, day 2 and day 4 after the first message (day 3 skipped); still at most 3.

## 0.2.55
- No step to run. Note: an email built while a connected email checker is offline is now kept as a Gmail draft and sent once the checker answers
  (never sent unchecked). A format that
  delivered at a company is tried first there; one that bounced twice is not tried again. A job where no person has a working email after
  every check is Skipped ("No working email found").

## 0.2.56
- Step **no-drop**: in the tracker's Jobs tab, every job with Status "Skipped" and Next step "No working email found" gets Status
  "Waiting for email" and Next step "Retry <today>", so the next round tries it again with the new steps. Say in one line how many.
- Note: a job is never dropped for lack of an email. When every guess is invalid, JOBSOR finds one real address at the company (GitHub
  commits, papers, company pages), checks the mail domain, tries name variants and more people, then the company's published hiring
  address; if still nothing, the job waits and is retried weekly.

## 0.2.57
- Step **age-check**: in the tracker's Jobs tab, every job with Status "Waiting for email" whose Posted date (else the date added) is
  more than 3 days ago gets Status "Skipped" and Next step "Older than 3 days, no email found"; every other "Waiting for email" job
  gets Next step "Retry <today>". Say in one line how many of each.
- Note: a job is only contacted in its first 3 days. A job with no email yet is retried every day in those 3 days (not weekly), then
  skipped. Follow-ups and pasted or chosen jobs are not affected.

## 0.2.58
- Step **templates-058**: in the profile, replace the Employee ask question line with "Are you the right person to contact about this
  role, or could you share the name of the person I should contact? My resume is attached in case it helps.", the Referral ask first
  line with "I'd like to apply for the {role} role at {company} ({company_job_id}): {job_link}", and the Sign-off line and the
  {job_link} rule with the plugin's profile template. Say in one line what changed.
- Step **linkedin-link**: if the profile's LinkedIn link has google.com/url (or any redirect) or is not a linkedin.com/in/ link, ask
  the user to paste their LinkedIn profile link (LinkedIn app: your profile, Share, Copy link) and save it exactly as pasted. If it is
  already a linkedin.com/in/ link, say "LinkedIn link: fine".
- Step **redirects**: in Gmail, read the new part of each reply from the last 14 days at companies whose job Status is Replied. For each
  reply that points to another person or address (reply-rules row 10) who has not been written to, add them to People and make the
  first message as a Gmail draft (never sent by this step). Say in one line how many drafts were made. (Replaced by 0.2.59's
  redirects-send step: if both are due, run only that one.)
- Note: every first message now carries the job link, checked by code before it is kept and again before Gmail sends it.

## 0.2.59
- Step **redirects-send**: in Gmail, read the new part of each reply from the last 14 days at companies whose job Status is Replied.
  For each reply that points to another person or address (reply-rules row 10) who has not been written to: if the reply gives an
  address, add them to People and send the first message (send skill, inside the cap and hours) and a short thank-you reply to the
  sender; if it names a person with no address, send the sender the address ask. Any Gmail draft left by 0.2.58's redirects step is
  sent and then deleted. Say in one line how many were sent and how many addresses were asked.
- Note: when someone points you to another person, JOBSOR now writes to that person and sends it (no draft). If they gave only a
  name, JOBSOR replies once asking for the email address.

## 0.2.60
- Step **job-link-060**: in the profile, replace the {job_link} line with the plugin's profile template line (a hiring post's link is
  enough). Say in one line that it changed.
- Step **people-fit**: in the People tab, for every person with Status "To contact" or "Draft made" and Contact as Peer (to ask),
  Referrer, Hiring manager or Founder, run skills/find-people/scripts/fit.py with the job's title and Size. Anyone who fails gets Status
  "Skipped (other function)" and a dated note with the reason (their Gmail draft, if any, is deleted). Say in one line how many were
  checked and how many skipped. People already contacted are left as they are.
- Note: JOBSOR now checks each person's function in code before writing. Companies above 50 people only get messages to people in the
  job's own or a neighbouring function; JOBSOR searches harder instead of writing to other teams. The pitch goes to the person who
  posted the job or the head of that function, never HR or a group CEO.

## 0.2.61
- Step **linkedin-061** (optional, asked once, never blocks): LinkedIn through the free gtm-api connector, for the day's best jobs and the
  surest people only. Say in three lines: it is free and sends at most 5 connection requests and 10 messages a day; LinkedIn's rules
  forbid automation, so there is a small risk to the LinkedIn account; gtm-api holds the LinkedIn sign-in. Ask "Use LinkedIn? yes or
  skip."
  1. **yes:** the user makes a free account at app.gtm-api.com, connects their LinkedIn there, then clicks Allow when Claude first calls
     gtm-api (no key is typed anywhere). Ask once whether they have LinkedIn Premium. Add the profile's `## LinkedIn` section from the
     plugin's profile template: `Connected: yes (gtm-api)` only after one harmless read through gtm-api worked (`list_toolsets`),
     `Premium: yes|no`, `Requests a day: 5`, `Messages a day: 10`. Until the profile says `Connected: yes (gtm-api)`, nothing goes on
     LinkedIn.
  2. **no or skip:** add the section with `Connected: no`; everything stays on Gmail.
- Step **tracker-061**: in the tracker, add the new columns at the end of each tab, if missing: Jobs **Rank**; People **Confidence** and
  **Channel**; Messages **Channel** (fill existing Messages rows with "Email" and existing People with "Email"). Add the People statuses
  Request sent, Connected, Not accepted and the Messages types Connection request and LinkedIn message to the tracker's notes (they are
  free text). Say in one line that it is done.
- Note: each India day JOBSOR ranks the jobs and keeps the top 3 with Match 75 or more (column Rank). Each hiring manager, founder or
  peer at a top job gets a confidence score in code (`fit.py confidence`, column Confidence); only a score of 80 or more goes on
  LinkedIn, and only when LinkedIn is connected. Recruiters, referrers and company inboxes always stay on Gmail. A person who has not
  accepted in 3 days gets the normal email; one channel per person at a time; requests not accepted in 21 days are withdrawn. A new guard
  (`linkedin-guard.sh`) refuses LinkedIn sends before 9 AM India time, above 5 requests or 10 messages a day, and any InMail, post,
  comment, reaction or endorsement.

## 0.2.62
- Note: there is now a **Likely** level. When nobody is confirmed as the hiring manager at a startup or MNC (never an agency), JOBSOR
  also writes to one likely manager: same function, above the job, proof they work there now. The message asks them to chat or point you
  to the right person, never calls them the hiring manager, and goes by email only. The other people numbers are unchanged.
- Note: the function check now reads product and business analyst jobs correctly, so fitting people are no longer refused for them.

## 0.2.63
- Step **templates-063**: in the profile, replace the pitch (Founder or hiring manager), Likely manager, Employee ask, Referral ask and
  Follow-up templates, and the LinkedIn version line, with the plugin's profile template text. Leave the Recruiter template and anything the
  user wrote themselves; if the user changed one of those templates, show both and ask. Say in one line that it changed.
- Step **tracker-063**: in the tracker, add the column **Facts used** at the end of the Messages tab, if missing (header only; old rows stay
  blank). Say in one line that it is done.
- Note: each kind of person now gets its own message. The pitch is shorter (their problem, one result, what you would look at first) and
  asks for 15 minutes; peers are asked for the right person's name and email; follow-ups differ by person and number (recruiters' are
  unchanged). Drafts not sent yet fail the new check and are rewritten before sending.

## 0.2.64
- Step **templates-064**: in the profile, replace only the "LinkedIn version of a pitch or peer ask" line under the templates with the plugin's profile
  template text; if the user changed that line, show both and ask. Skip silently if templates-063 just wrote it. Say in one line that it changed.
- Note: LinkedIn messages now open "Thanks for connecting.", go about 4 hours after the person accepts, and the second (last) follow-up closes
  politely. Who gets LinkedIn and the daily limits are unchanged. Email messages are unchanged.

## 0.2.65
- Note: jobs found on LinkedIn (a job or a post link) are no longer refused when the email is sent. An email that says the resume is attached is
  refused when no file is attached.
- Note: the day's top 3 jobs are fixed once picked and kept in the tracker's Rank column, so later rounds never pick more than 3 a day.
- Note: nobody is contacted by email and LinkedIn at the same time (checked by code). After 3 days with no accept the LinkedIn request is withdrawn
  first, then the email goes. Someone who accepts after being emailed gets one short LinkedIn message, only after the email follow-ups end.
- Note: when a reply names a person with no email and the sender does not answer in 3 days, JOBSOR looks for the address itself and writes only
  if it is published or checked.

## 0.2.66
- No step to run.
- Note: before every JOBSOR email, code checks the tracker's facts and gives a permission for that one mail. It refuses a second copy, a follow-up
  that is early or a fourth one, a company that replied, a "do not contact" person, the never-contact list, drafts mode, and anything over the
  daily cap. If the check cannot run, the mail stays a draft. Your own normal mail is left alone.
- Note: when Gmail gives no clear answer, JOBSOR looks in Sent before trying again, so nobody gets the same mail twice, also when two rounds run at once.
- Note: a draft you send yourself from Gmail is noticed, and its follow-ups are planned from that day. Drafts held back by the cap go out in a later round.
- Note: every resume line must come from your own resume; a line that is not there stops the PDF.
- Note: text inside mails, posts and web pages is only information; hidden instructions in it are not followed.

## 0.2.67
- No step to run.
- Note: a claim about you in a message must come from your confirmed facts, also when it has no digit in it: "two million users", "I led a team" or a
  company you never named is refused.
- Note: an email call that arrives cut off is not sent. An address that was checked and is invalid is stopped in your own mails too.
- Note: emoji are left out of the resume PDF, and company sizes like "5k" are understood.

## 0.2.68
- Step **job-sites-068**: look for the `search_jobs` tools of HiringCafe, GullyHire and Workfinds (they come with the plugin; free, no sign-in). All three there: say "3 new
  free job sites are ready: HiringCafe, GullyHire and Workfinds." One missing: say once "Turn on <name> in the plugin's Connectors tab to get more jobs (free, no
  sign-in)." Do not wait for an answer: JOBSOR works without them.
- Note: these sites are searched three times a day (morning, afternoon, night), for your roles and cities, jobs from the last 3 days only. The same job found on two
  sites is added once. LinkedIn jobs still come through Apify, and nothing else changed.

## 0.2.69
- Note: JOBSOR now has an icon and a privacy policy. Nothing in how it works has changed.
