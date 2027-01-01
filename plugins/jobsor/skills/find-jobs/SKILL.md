---
name: find-jobs
description: Find fresh jobs for a JOBSOR user in India and add the ones that fit to their tracker. Use when the user says "find jobs", "any new jobs", pastes a job link, a LinkedIn or X post link, or a hiring-team screenshot, or when the JOBSOR round reaches its job search.
---

# Find jobs

Read the JOBSOR profile and, from the tracker, the Jobs tab and the Seen tab's mail ids first (never the Debug tabs) (setup made them; if there is no profile, run setup first). Then collect jobs from the sources
below, in this order, filter and score them with `references/job-rules.md`, and add the ones that fit to the tracker's Jobs tab.

## Sources, in order

1. **What the user pasted** (a job link, an apply form, a LinkedIn or X post link, a screenshot).
   - Never filter these out: the user chose them; just show the Match and any warning.
   - A job page: read it with Firecrawl (scrape). A LinkedIn job link: never open linkedin.com yourself; reduce it to
     `linkedin.com/jobs/view/<id>` and read Exa's copy of it (Exa search or fetch for that address), else find the same job on the
     company's own careers page.
   - A LinkedIn post link: read the whole post with Firecrawl. The poster and anyone the post names are people for the find-people skill.
     Open each link inside the post once: a job page is read, a form is saved as the Apply link, anything else is left.
   - A screenshot: read it yourself. A screenshot or pasted text of a job's description fills the job with Status "Can't read" that it
     belongs to (by the caption, the title or the company; ask which job only if none fits), then the job is scored and carries on.
     A "Meet the hiring team" screenshot gives names and titles for the job named in its caption or the
     message; if no job is named, ask which job it is for. Never guess.
2. **Job-alert emails in Gmail** (only the senders the profile lists). Follow `references/alert-mail-rules.md` exactly. Read each alert
   mail once: skip any whose Gmail id is in the Seen tab. Keep only links, title, company, city and date; never copy the mail's text anywhere.
   **Every job in a mail is handled, not only the first or the best one.** A digest ("Acme Data Analyst and 5 other jobs", "Jobs
   similar to ...", a Naukri list of 8) is opened in full and each job link in it is listed, then filtered and scored one by one. Each
   job ends as added, merged into an existing row, or hidden with its reason; none is silently left out. Add the mail's id to Seen only
   when every job in it has been handled; if the round's limits stop part way, leave the mail unseen so the next round finishes it.
   Once a week (the first round on Monday), check each alert site in the profile: if one has sent nothing in 7 days, tell the user once
   ("No Naukri alerts reached <connected address> this week; check the alert is on and sent to this address").

**Search words for sources 3, 5, 6 and 7:** the user's roles (up to 3) plus their related titles from the profile ("What I want"). Use
every role each time; use 2 related titles per run, taking the next 2 in the list each run so all of them are covered within a day.
For an Intern or Entry user, add "entry level" (Intern: "internship") to the Apify keywords only. **Indeed is searched with plain role words only** (level words make it return unrelated jobs; a hook refuses them); jobs above the user's level are hidden later by `references/job-rules.md`. Source 7 has its own shorter words (below).

3. **Hiring posts from the last 24 to 48 hours.**
   - **LinkedIn's own post search first** (through Firecrawl; no LinkedIn login, LinkedIn is never opened by us). For each search word
     (above), one call: `firecrawl_scrape` with an `alexandria` body `{"provider": "harvestapi", "capability": "linkedin/search-posts",
     "options": {"search": "hiring <words> <city>", "postedLimit": "24h", "sortBy": "date"}}` (the first city in the profile; add the
     second city only if the first gave nothing useful). About 1 to 2 Firecrawl credits a call. Each post comes with its text, its time,
     and the author's name, headline and profile link.
   - **X posts:** one `firecrawl_search` per run with `includeDomains: ["x.com"]`, `tbs: "qdr:w"`, `sources: ["web"]`, `limit: 10` and the
     query `hiring ("<role 1>" OR "<role 2>" OR "<role 3>") <city>` (about 2 credits). Keep only posts from the last 3 days. Never use Exa
     for X: it cannot limit results to x.com or to recent dates.
   - **Exa** only as a backup when the LinkedIn post search fails (an error or out of credits; no results is not a failure): one search for recent LinkedIn hiring posts for the role and city;
     keep only posts from the last 3 days.
   - **Keep a post only if** it is really offering a job (it says "we're hiring", "we are looking for", "apply", "DM me", "share your
     resume", "referrals open"), names the company, fits the user's field (the gate in `references/job-rules.md`), and is no older than 48 hours. LinkedIn's search is
     fresh but noisy; **drop**: job digests and lists of many roles from job-sharing pages ("20 new roles this week", "daily job drop",
     "jobs bulletin"); people looking for a job ("open to work", "looking for my next role", "seeking opportunities"); posts that name no
     company; posts plainly in another field (the gate in `references/job-rules.md`).
   - The poster is the first person to contact. Their headline, when it names the company, is their proof of working there; a recruitment
     agency or a job-sharing account is a recruiter, not the hiring manager. Read the links in the post as in step 1.
4. **Companies the user named** (target companies in the profile). Look the company up in `references/boards.json` (company name to
   careers board address, India openings count). If it is there, read that board with Firecrawl; if not, search "<company> careers" once
   and read the careers page. Never read the whole boards list in a round: it is a lookup for named companies only.
5. **LinkedIn jobs through Apify**, only if Apify is **ready** (optional; it runs on the user's own Apify account and credits). Ready means a
   `call-actor` tool from an Apify server (with `get-dataset-items`) or a tool ending `curious_coder--linkedin-jobs-scraper` is present.
   Claude's own Apify connector alone is NOT ready: write in the debug log and the Log row "Apify: Claude's own connector, no LinkedIn jobs
   tool; add the custom connector" and go on.
   Once a day, when the round's plan lists "apify" (the morning window). **Never skip it to save credits**: its cost is capped by maxTotalChargeUsd. If it fails, write why in the debug log. For each search word (above, at most 4 a day), `call-actor` with actor
   `curious_coder/linkedin-jobs-scraper`, input `{"keywords": "<words>", "location": "<first city>, India", "datePosted": "past24Hours",
   "limitPerSource": 25, "scrapeCompany": true}` and, in `callOptions`, `maxTotalChargeUsd: 0.07`; then read the run's items
   (`get-dataset-items`). If only the dedicated tool `curious_coder--linkedin-jobs-scraper` exists, call it with the same input plus
   `"limitPerSource": 25` and `"waitSecs": 45` (it has no charge cap of its own; 25 jobs cost about $0.05); it returns the items or a
   run to read with `get-actor-run` / `get-dataset-items`. The actor has no experience filter, so the level words go in the keywords, and jobs above the user's level are
   still hidden by `references/job-rules.md`. About $0.002 a job, so at most about $0.20 a day. No LinkedIn login. Each job gives the title, company, place, posted time, description and, when LinkedIn shows one, the
   person who posted it: that person is the first one for find-people (proof: "Posted this job on LinkedIn"). Reduce the link to
   `linkedin.com/jobs/view/<id>` so it matches the same job from an alert email. Run this source **after** the alert emails (source 2),
   so jobs the alerts already brought are recognised by their LinkedIn job id.
6. **Indeed or Jobs and Careers**, only if the user connected them (the plugin's Indeed connector or Claude's own Indeed connector; either
   works). One search per search word (above, at most 4 a round, when the round's plan lists "indeed"): Indeed `search_jobs` with
   `country_code: "IN"` and `location: "<city>, <state>"` (for example "Bengaluru, Karnataka"; "remote" for remote). Indeed ranks by
   relevance, not date, and returns old jobs too: keep only jobs whose "Posted on" date is within the last 3 days. Its job details call
   gives the full description; its link is the apply link. **India check:** if two Indeed searches in a row return no job located in
   India, stop using Indeed for this user, note it in the Log tab, and tell the user once ("Indeed's connector returned no India jobs, so
   JOBSOR skips it").
7. **HiringCafe, GullyHire and Workfinds**: three free job sites that collect jobs from companies' own career pages. They come with JOBSOR,
   need no login and cost nothing. Search each one the round's plan lists. Each has a tool called `search_jobs`: use the one from that site's connector.
   - **What to search:** make one list of pairs: every role with the first city, then every role with the second city, and so on, then the related titles the
     same way. Each site gets at most 4 searches a round: pairs 1 to 4 in the morning, 5 to 8 in the afternoon, 9 to 12 at night (start again from
     the top when the list ends). Use the **short role name**, without level words ("product manager", not "associate product manager"):
     GullyHire and Workfinds want every word to be in the job. Delhi, Gurugram and Noida count as one city (for Workfinds use the name in the profile). Never ask for more
     than one page, and never try to copy a site's whole list: they allow personal job search only.
   - **HiringCafe:** `{"search": "<role>", "location": "<city>, <state>, India", "posted_within_days": 3, "limit": 15, "max_per_company": 2}`, for example
     "Bengaluru, Karnataka, India" or "New Delhi, Delhi, India". Always the full place: "India" alone or "Delhi, India" brings jobs from the USA. For a user
     with less than 3 years add `"max_years_experience": <their years + 2>`. Skip it for a "Remote" pair (it returns other countries). Its search is
     loose, so many titles will not fit: the title gate removes them. Description: `get_job_details` with the Job ID. Link: the
     hiringcafe.com job address without the part from "?" on.
   - **GullyHire:** `{"city": "<key>", "query": "<role>", "new_only": true, "limit": 25}`. The city is a key like `bengaluru`, `delhi-ncr`, `mumbai`,
     `hyderabad`, `pune`, `chennai`, or `remote`; an unknown city answers with the full list. Description: `get_job` with the job's id. Link: the
     "apply" address (the employer's or the job site's own page). Use only this job search; GullyHire's separate auto-apply service is never used.
   - **Workfinds:** `{"query": "<role>", "country": "IN", "place": "<city>", "posted_within": "3d"}`; for a "Remote" pair, `"work_arrangement": ["remote"]`
     in place of `place`. If it answers "Several places match", send it once more with the place it offers that ends in "(city)". Use only `jobs`, not
     `near_matches`. `get_job` gives **no description**, only `apply_url`, an address that forwards to the employer's page: read it in "Describe it"
     (Firecrawl, about 1 credit). Link: the employer address the reader landed on. Never save or send a `workfinds.app/apply` address; if the employer's
     address is not known, use the job's `url` without the part from "?" on.
   - **Dates:** keep a job only if its own posted date is within the last 3 days ("new" on GullyHire means new to GullyHire, so check the date).
   - **Before reading any description**, drop the jobs hidden by title, city, never-contact company or date, the ones already in the tracker, and the ones whose id is
     in the Seen tab. Then read the best-looking ones first, at most 10 a round from these three sites together (this count is separate from the 10 in
     "Describe it"). A job that was read and then hidden goes in the Seen tab as `hiringcafe:<id>`, `gullyhire:<id>` or `workfinds:<id>`, so it is not read again.
   - **One search at a time:** go through every job of one search before you start the next. Several long answers together may be cut off, and then jobs are
     missed. If an answer was cut off, run that search again with a smaller `limit`.
   - **If a site fails** (an error, or "too many requests"): do not try it again this round. Write it in the Log row and the debug log, and go on with the
     other two. One that is not connected is simply left out.

## Then, for every job collected

1. **Describe it: read the job itself, never guess.** An alert job has no description, and a job page may refuse to load. Try every
   reader below, in order, and stop at the first that gives the job's description:
   1. **Firecrawl** scrape of the job's own link (a LinkedIn link: never; go to step 2).
   2. **Exa**: fetch the same address, then one Exa search for the job (title, company, city), on the hiring systems first.
   3. **The company's own page:** one search "<title> <company> careers" (Firecrawl search), and read the company or hiring-system
      page it finds (Workday, Greenhouse, Lever, Ashby, SmartRecruiters, Workable, Keka, Darwinbox) with Firecrawl.
   4. **Apify**, if ready (as in source 5): for a LinkedIn job, the LinkedIn jobs tool with the job's address (`call-actor` with
      `maxTotalChargeUsd: 0.02`, or the dedicated tool); for another site, Apify's web fetch (`apify--web-fetch`, present in Claude's
      own connector and the custom one) of the job's link.
   5. **Indeed**, if connected: its job details for the same title and company.
   6. **Other job sites:** a search for the same title and company on Naukri, Instahyre, Cutshort, Wellfound or Foundit, read with
      Firecrawl.
   A HiringCafe or GullyHire job: its own connector's description comes first (source 7); use the readers above only when it is missing or too short
   to name the work. A Workfinds job starts at step 1 with its `apply_url`.
   A page with a "not a robot" or human check is skipped (never try to get past it); go to the next reader. At most 10 jobs a round go
   through this; the rest wait for the next round (their mail stays unseen).
   **If every reader fails: never score the job from its title, company or the alert's snippet.** Add it with Status "Can't read", no
   Match, and the readers tried in Notes. The report lists it on its own line: "Couldn't read <job as a link>: send a screenshot of the
   job or paste its text." When the user sends one, read it (as in source 1), fill the job's description, and carry on with the job.
2. **Date it.** Keep the date and how it is known (see `references/alert-mail-rules.md`). Jobs older than 3 days, or with no date, are
   hidden (reason "older than 3 days") and not added, unless the user pasted them (a pasted older job is added with Status "Listed
   earlier" and still goes ahead, as the user chose it).
3. **Filter it** with `references/job-rules.md`: the wide field gate (title or description), level and years, city or India remote, never-contact companies, IT
   services (hidden unless the user asked for them), scams. A job that fails a rule is not added; count it under "hidden" with the reason.
4. **Score it**: Match N / 100 as in `references/job-rules.md`, only from a description that was read. Write the must-haves met and missing. Run `python3 -I <round skill folder>/scripts/jobsor.py score --work W --must M --user-years U [--job-min-years Y] [--duties-above]` and write its `notes` and `match` exactly. If it says hide, hide the job with its `why`. Never write a Level other than the script's.
5. **Dedupe** against the tracker: the same job id (a LinkedIn `jobs/view/<id>`, a hiring-system id, a Naukri id) or the same link is one
   job. A different job id is a different job, even with the same company and title (big companies post the same title for several
   teams). Company and title together mean the same job only when neither copy has an id or link (for example two posts about one role), **or when the two copies come from
   different sites** (HiringCafe, GullyHire, Workfinds, Indeed, LinkedIn, an alert): each site has its own ids, so the same company, the same title and the same city,
   posted within a few days of each other, is one job. The exception: both copies link to the employer's own system and the ids there differ. A company-board copy
   wins over an alert copy (it has the real description and date). An Apify copy of a job that already came from a LinkedIn alert or a
   hiring post is **not a new job**: merge it into the existing row and use it only to fill what is missing there (the description, the
   real posted date, the job poster's name). Count it in the report as "enriched", not as new.
6. **Add** at most 10 new jobs a round, best Match first, with Status "Found". A low Match alone never hides a job. Fill the columns exactly as the setup skill's
   `references/tracker-columns.md` says, also when the user ran only this search: Job ID is the next J number (never the site's own id), Found has the date and
   the time, and Size and Next step are not left blank ("Unknown" until route has run). Then write the Seen rows for the jobs that were read and hidden.

## Report

When the user ran this by hand (not inside a round), do not stop at the list: carry straight on with the round's steps for the jobs
with Match 50 or more, and for any pasted job (route, find-people, find-email, write, resume, send), then report once.

A table of the jobs, best first: Match, Job (role at company, as a link), City, What happened (emailed <name>, draft, no person found). **Every job's role is a clickable
link to the job page**, written as a Markdown link, for example `[Backend Engineer at Acme](https://...)`, so the user can open the job
before going ahead. Use the job's own link from the tracker (the company or job-site page; for an alert-mail job, the job link from the
mail, never the mail itself). If a job has no link, write "(no link)" after it. Never show a link that was not read or found for that job. Then one line of counts (more found, hidden, emails sent or
drafted), one "Couldn't read" line per job no reader could open (as in "Describe it"), and, only if needed, one line the user must act on (for example "add Naukri alerts for <role> in <city>").

## Rules
- **Shared rules:** follow `skills/round/references/shared-rules.md` (read it once per run; a round has already read it).
- Never open linkedin.com pages.
