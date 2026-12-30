---
name: find-people
description: Find the right people to contact for a job in the JOBSOR tracker (hiring manager, founder, recruiter, referrer), each with proof they work at the company now. Use when the user asks "who is the hiring manager", "find people for this job", "who should I write to at this company", pastes a hiring-team screenshot, or when the JOBSOR round reaches a job with no people yet.
---

**First read `skills/round/references/platform.md`** (once per run): how JOBSOR works in GitHub Copilot in VS Code (or the Copilot CLI).

# Find people, with proof

Read the JOBSOR profile and the job's row first. **Skip a company that has a Replied, Interview or Rejected job:** a reply from anyone there
stops all outreach to that company, so find no new people for it. The route skill has set Size (Startup, MNC, Agency) and who to look for; if it has not,
run route first. Then search in the order below and keep going until the numbers in "How many" are reached: they are targets, not limits to stop under. After each search run `python3 -I <round skill folder>/scripts/jobsor.py people --job <Job ID> --route <startup-hm|startup-no-hm|mnc|agency> --found N --searches S --empty-in-row E --size <the job's Size: number of people, mnc or unknown> --likely <found|none|not-looked>` and do its `next` until it says done. For a startup with no confirmed hiring manager and for an MNC it does not say done until one likely manager was looked for (step 4a). Above 50 people it keeps saying "search more" until 14 searches and 3 empty in a row; at 50 or fewer it later says to try other teams. A hook checks at the end of the round: a job that got a new message must have a people run that says done.

**Before anyone is written to the People tab, apply `references/proof-rules.md`.** A person goes in only with a proof they work at this
company now and no contradiction. Unsure means left out. Never relax the proof to fill the list. Write the proof in plain words in the
Proof column.

## Order of search

1. **The hiring post itself.** If the job came from a LinkedIn or X post, the round must check the poster before anyone else, every
   time, and write the result. Also check anyone the post names ("reach out to Priya", "DM me", "my team"). Their own hiring post for
   this job is a proof.
   - Poster works at the company now (proof: their headline names the company, or the company's team page lists them): add them first.
     Contact as Recruiter if their title or post says recruiter, HR, talent or people team; otherwise Hiring manager.
   - Poster is a job-sharing page, a recruitment agency or someone not at the company: do not add them. Write in the job's Notes
     "Poster <name> is not at <company> (<why>)" and go on to step 2.
   Never skip this check, even when a founder or leader is easy to find.
   **The poster always gets a message** if their address can be found: the pitch if they are not HR or recruiting, the recruiter note if
   they are.
   If the post or the job page says where to send applications (an email address, even a shared one like hiring@ or careers@), add that
   address as a contact with Contact as "Company inbox" and send it the recruiter note with "Hi {company} team,". It does not count toward the
   people numbers. When find-email asks for more people (its step 7), search again past the usual numbers: other people
   on the same team, other recruiters, people in nearby roles (the job's function and its neighbours), with the same proof; they pass fit.py too.
2. **Reverse search from the job link** (the job came from a job link or an apply link and nobody is named). Search Exa and Firecrawl for
   LinkedIn and X posts that share **this same link**, three ways, because posts often hold a short link (lnkd.in, bit.ly) instead of the
   long one:
   - the link itself and its short forms: the LinkedIn job id (`jobs/view/<id>`, search the id), the hiring-system path
     (`jobs.lever.co/<company>/<id>`, `job-boards.greenhouse.io/<company>/jobs/<id>`, `jobs.ashbyhq.com/<company>/<id>`), a Google Form id;
   - the exact job title with the company name and a hiring word: `"<title>" "<company>" (hiring OR "we're looking for" OR apply)`;
   - for a LinkedIn job link, Exa's copy of the job page, which sometimes names the poster or the hiring team.
   Also run LinkedIn's own post search through Firecrawl (`firecrawl_scrape` with `alexandria`
   `{"provider": "harvestapi", "capability": "linkedin/search-posts", "options": {"search": "<title> <company>", "postedLimit": "month",
   "sortBy": "date"}}`, about 2 credits), which finds posts Exa does not have.
   A post counts only if it names this company and this role (or links this job) and is from the last 30 days; then the poster has the
   "own hiring post" proof. Job-sharing accounts and recruitment agencies are not the hiring manager: keep one as a recruiter only if they
   work at the company.
3. **The usual sources.**
   - A "Meet the hiring team" screenshot the user pasted: trusted as is for this job (LinkedIn's own box), even an agency recruiter.
   - **Exa people search first** (free): `web_search_exa` with `category:people` and plain words, about 10 to 15 results a search, one
     search at a time (Exa's free plan refuses several at once). Each result is a profile with the current job marked "(Current)", the
     city, the school and past jobs. Searches, as the job needs them:
     - peers and referrers: `category:people <job title or function> at <company>, <city> India`;
     - recruiters: `category:people Talent Acquisition recruiter at <company>, <city> India, hiring <function> roles`;
     - the user's college and past companies first: `category:people <company> <city> <function>, studied at <user's college>` and
       `... previously at <user's past company>`;
     - startups: `category:people founder of <company>` and `category:people head of <function> at <company>`.
     Keep a person only when their profile shows this company as "(Current)" (proof: "Current job on profile: <title>, <company>") and
     passes `references/proof-rules.md` (in India for an India job; not a namesake company). An address they show on their own profile
     is a `published` email. Run more searches (other titles in the same function, a second city) until the numbers in "How many" are
     reached or nothing new comes back.
   - Headline searches with Exa (without `category:people`) only as a backup: `"<role or function> at <company>"`,
     `"talent acquisition" "<company>" India`. Read results as people only when the line is theirs.
   - The company's own team or about page (`/team`, `/about`, `/company`), read with Firecrawl.
   - Hunter's people at the company's domain, if Hunter is connected (a Hunter record alone is not proof; it needs a public line that
     agrees).
   - **Last, the wide backup: Vibe Prospecting**, only if it is connected (optional) and only when Exa, Firecrawl and Hunter found
     nobody fitting, or Hunter is out of credits: `match-business` for the company, then `fetch-entities` for prospects at it by title
     (hiring manager's function, founder, recruiter or talent acquisition, India). At most 1 search a job, to save its small free credits.
     A Vibe record alone is not proof: it needs a public line that agrees (post, headline, team page). If it says no credits, skip it
     for the rest of the day.
4. **Startup with no confirmed hiring manager: ask peers.** Never guess the hiring manager from a title. If steps 1 to 3 did not find a
   person confirmed as hiring for this role (see "Who counts as the hiring manager"), ask up to 10 peers who the
   hiring manager is, and look for one likely manager (step 4a). A founder, a "founding team" member or a head of the function is **not**
   assumed to be the hiring manager: a title alone never makes someone Confirmed; it can make them Likely when `fit.py` passes it. If no peer in the same team can be found (a very small company, 50 people or fewer), ask a founder the same question
   instead of pitching them. Peers include everyone in the same function at the company, junior or senior (a head or lead of the function too: they get the same peer ask, unless that person is the one likely manager; the likely manager is never also asked as a peer). Never leave out a person because enough peers were already found; only the target number stops the search.
   **Ask peers (startups only).** Find up to 10 people in the same team (same function, with proof they work there
   now) and add them with Contact as "Peer (to ask)". The write skill gives them the peer ask: "Could you please point me to the right person to
   contact for this role, or the HR handling it? Their name and email would really help." It is never a pitch and never asks for a referral. When a peer replies with a name, the round adds that person with the proof
   "Named by <peer> in a reply" and drafts the pitch to them. At an MNC the peer step is not used.
4a. **No confirmed hiring manager (startup, size unknown or MNC): find one likely manager.** Never at an agency. Run Exa people
   searches for senior titles in the job's function: `category:people <function> <lead|manager|head|director> at <company>, <city> India`.
   A person is Likely only with a proof they work there now (`references/proof-rules.md`, no exception), a pass from `fit.py --contact likely`,
   and, for an India job, being in India. Among those who pass, choose: the team the job names, then the job's city, then the lowest
   "level" `fit.py` prints (closest to the job). At most **one** a job. Contact as "Likely manager". Proof column: the work proof plus
   "likely manager: same function, <why>". Then run the people command with `--likely found`, or with `--likely none` when nobody passes.
5. **Check the function, then pitch.** Every person added as Peer (to ask), Referrer, Likely manager or the pitch person must pass `fit.py` first:
   `python3 -I <this skill's folder>/scripts/fit.py --job "<job title>" --size <the job's Size: number, mnc or unknown> --contact peer|referrer|pitch|likely --person "<their title>"`
   (add `--posted-job <0-based number of the person>` for whoever posted the job, and `--fallback` only when the people command has
   said to try other teams). Exit 0 means every person is ok; a person who fails is not added. Write in the job's Notes how many were
   left out and why. Only once the right person is found does the write skill write to them.

## Who counts as the hiring manager
Three levels. **Confirmed** (the four proofs below): the hiring manager. **Likely** (nobody is confirmed): the one likely manager of step 4a.
**Unknown** (everyone else): ask peers.

**Confirmed** is only a person shown to be hiring for this role, by one of these:
1. They posted this job themselves ("We're hiring a backend engineer... DM me"), unless their title or post shows they are a recruiter,
   HR or an agency (then Recruiter).
   If they are not HR and their function differs from the job's, they are still the one to pitch (they know the context).
2. The post or the job page names them as the hiring manager or the person the role reports to ("you will report to Priya").
3. LinkedIn's "Meet the hiring team" box for this job (from Exa's copy of the job page, or a screenshot the user pasted).
4. Someone at the company names them in a reply (a peer's answer): proof "Named by <who> in a reply".
The pitch goes to the confirmed hiring manager. A founder or CEO is never pitched at a company above 50 people unless they posted the
job. HR and recruiters never get a pitch. Every pitch person passes fit.py with --contact pitch.
A title alone never makes someone Confirmed: not "founder", "founding team", "head of", "lead" or "manager"; it can make them Likely when
`fit.py --contact likely` passes it. Without a confirmation, step 4 (ask peers, startups) and step 4a (one likely manager) apply.
**Likely** = proof they work there now (`references/proof-rules.md`, no exception) + passes `fit.py --contact likely` (same function, above
the job, never HR, a founder or a CEO, not too senior for the company's size) + in India for an India job. At most one a job, only when no
hiring manager is confirmed, never at an agency. Never say or write that they are the hiring manager. If a confirmed one appears later (a
reply names someone), that person is pitched as above and the likely manager gets no more follow-ups. The founder rule above is unchanged. A peer with the same title as the job is a colleague to ask or a referrer, not the hiring
manager. At an MNC, never a director for an analyst job.

## How many
Every person counted here passes fit.py (step 5 above) before being added; the function rules decide who is "right", the numbers decide how many.
- **Startup, confirmed hiring manager:** the hiring manager (pitch) + one recruiter (the poster if a recruiter posted it) + 2 peers in
  the same team (Contact as "Referrer"; they get the referral ask: refer me, or share this with the hiring team): up to 4 people.
- **Startup, no confirmed hiring manager:** up to 10 peers in the same team (the peer ask: point me to the right person or the HR, with their name and email) + the recruiter
  who posted, if any, + 1 likely manager: up to 12 people. When a peer names the hiring manager, that person is added and pitched, and the remaining peers
  are not followed up.
- **MNC:** up to 3 recruiters (the poster first if a recruiter posted it; then recruiters whose title or posts cover this kind of role,
  in India) + up to 10 referrers (same function, in India, user's college or past company first) + 1 likely manager when no hiring manager
  is confirmed: up to 14 people.
- **Agency:** the recruiter who posted, only if the agency is legitimate (it has its own website and LinkedIn company page, and the post
  asks for no fee or deposit): 1 person. Otherwise nobody, with the reason in Notes.
- **Size unknown:** as a Startup.
Take people in this order of preference until the number is reached: the person who posted the job; someone from the user's college
or a past company (say so in Notes, and the message may say so, because it is true); someone in India for an India job; then the rest.
The likely manager is extra: do not count them in the people command's `--found`.
The targets stay: a startup with no confirmed hiring manager keeps going to 10 peers, and never stops below the target to save effort.
Other teams count only at 50 people or fewer, after the same-function search (the people command says when). At 51 and up, search
harder in the job's function and its neighbours instead. If fewer people can be found with proof, contact the ones found; never relax
the proof or the function to reach the number.
Gather about 10% more people than you need across the round, so a bounced email can be replaced.

## Confidence (who may go on LinkedIn; code, not judgement)
Only for a **Hiring manager**, **Founder** or **Peer (to ask)** at a job that is one of today's top jobs. Recruiters, referrers, likely managers and company inboxes are not scored: they are always Email. After a person passes `fit.py` and the proof rules, score them:
`python3 -I <this skill's folder>/scripts/fit.py confidence --job "<job title>" --size <number|mnc|unknown> --contact pitch|peer --person "<their title>" --proof <posted|hiring-team|named|profile|team-page|search> [--proof-date YYYY-MM-DD] --india yes|no --shared yes|no --senior head|senior|manager|ic|other [--posted-job] [--fallback]`
- `--contact`: pitch for a Hiring manager or Founder, peer for a Peer (to ask).
- `--proof` is the best proof you wrote in the Proof column: `posted` (they posted this job), `hiring-team` (in the job's hiring-team box, or the job page names them as who the role reports to), `named` (named by someone at the company in a reply), `profile` (their profile's current title is at this company; add `--proof-date` with the date the title was seen or its start date: 6 months old or less scores 25, older or undated scores 10), `team-page` (the company's team page), `search` (a search result only).
- `--india yes` only when the person is in India and the job is in India. `--shared yes` when they share the user's college or a past company (a fact in the profile).
- `--senior`: head (head or lead of the function), senior (senior in the function), manager, ic (an individual contributor), other.
- `--posted-job` for the person who posted the job; `--fallback` only when the people command said to try other teams.
It runs the same function check first: a person who fails gets `eligible: false` and no score. The points are fixed in code (function up to 35, proof up to 35, right person up to 15, place 10, shared +5, at most 100); 80 or more means "may go on LinkedIn" (exit 0), lower means Email (exit 3). Write the answer's `label` ("85: same function, profile shows company, India") in the People tab's Confidence column. Never raise a score by hand, and never score a person you could not prove works there now.

## Write
One row per person in the People tab: Name, Title, Contact as, LinkedIn link (only a real `linkedin.com/in/` address), Proof, Status
"To contact" (and Confidence, when it applies). Then hand over to find-email and carry on (write, resume, send) without asking. Report in one line: who will be contacted (name, title)
and how many were left out.

## Rules
- **Shared rules:** follow `skills/round/references/shared-rules.md` (read it once per run; a round has already read it).
- **Debug rows:** each person checked writes one row: Step "Find people", Item the person or the job, Tool, Input (search words), Result (OK / Empty /
  Hidden / Failed), Why (for example "poster is a job-sharing page", "Hunter: no result").
- Never invent a person, a title, a connection or a reason. Never write "we met" or "X suggested" unless the user said so.
- Never open linkedin.com pages; read LinkedIn only through Exa's copy or Firecrawl's post reader. (gtm-api is used only by the send step, never to find people.)

**Debug log:** each `people` run writes a debug row (Step "Find people", Item the job ID, Tool "jobsor.py people", Result Done / Search more).
