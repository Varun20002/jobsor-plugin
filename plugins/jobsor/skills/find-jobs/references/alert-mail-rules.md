# Reading job-alert emails

Every rule here was learned from real alert mail (JOBSOR website, `lib/alert-mail.ts`, `docs/FEED_SOURCES.md`).

## Which mail
Search Gmail for mail from the last 3 days from these senders (only the portals the profile lists):

| Portal | Sender ends with | A job link looks like |
|---|---|---|
| Naukri | `@naukri.com` (for example naukrialerts@naukri.com) | `naukri.com/jd/job-listings-...` or `naukri.com/job-listings-...` |
| LinkedIn | `@linkedin.com` (jobalerts-noreply@linkedin.com) | `linkedin.com/jobs/view/<id>` or `linkedin.com/comm/jobs/view/<id>` |
| Wellfound | `@wellfound.com` | `wellfound.com/jobs/...`, `/l/...`, `/company/<name>/jobs/...` |
| Instahyre | `@instahyre.com` | `instahyre.com/job...` |
| Cutshort | `@cutshort.io` | `cutshort.io/job/...` |
| Hirist | `@hirist.tech` or `@hirist.com` | `hirist.tech/j/...` |
| Foundit | `@foundit.in` | `foundit.in/job...` |
| Internshala | `@internshala.com` | `internshala.com/job/detail/...` or `/internship/detail/...` |
| Jack & Jill | `@jackandjill.ai` | `jackandjill.ai/job...` |
| Indeed | `@jobalert.indeed.com` (a saved-search digest) and `@match.indeed.com` (one job a mail) | `indeed.com/rc/clk/dl?jk=<16 hex>...` or `indeed.com/viewjob?jk=<jk>`; a job-match mail has only `cts.indeed.com/v3/...`, a tracking address you follow once |
| Glassdoor | `@glassdoor.com` (site glassdoor.co.in) | `glassdoor.co.in/partner/jobListing.htm?...jobListingId=<id>...` (only in the HTML of the mail, around the job card; `glassdoor.co.in/job-listing/api/...` links are "Create alert" links, never jobs) |
| Jobsora | `@jobsora.com` | `in.jobsora.com/job-<id>?source=...` (see the Jobsora rules below: most cards link only to a search page) |

Read each mail once (its id goes in the Seen tab once every job in it is handled). **Every job link in the mail is taken**, not only the
first: a digest of 6 jobs gives 6 jobs, each filtered and scored on its own (at most 30 a mail).

## Which links are jobs
- A link on the portal's own site whose address looks like the job link above is a job, whatever its text.
- A link whose text is a job button ("Apply", "Apply now", "View job", "Open job", "View details", "Learn more", "Apply on company site")
  or a job title may go through a tracking address; follow it to the real page.
- Never jobs: unsubscribe, preferences, settings, privacy, terms, help, app store, social links, profile, login, dashboard.

## Which mails from the new senders are alerts
- **Indeed `@jobalert.indeed.com`:** a digest of up to about 15 jobs. **Indeed `@match.indeed.com`:** one job a mail (subject "Title @ Company").
  Not jobs in these mails: the "No / Maybe / Yes" feedback links, "Edit profile", "Minimum base pay", settings, help, privacy, terms, unsubscribe.
- **Glassdoor** also sends community and discussion mail from the same address. Only a mail whose subject ends "for you. Apply Now." or
  whose body has "Job alert:" is an alert; ignore the rest (mark it Seen). Not jobs: "See more jobs" (a search page), "Create" related-alert
  links, Edit, Privacy, Manage settings, Unsubscribe.
- **Jobsora** sends two kinds. "Your personalised job alerts" only lists searches with counts and holds no job: skip it (mark it Seen).
  "Your job feed for <date>" lists jobs: read it. Its cards often link only to a Jobsora search page (`in.jobsora.com/jobs?query=...`), which
  is not a job; only a link like `in.jobsora.com/job-<id>` is a job page. A card that names a company is still taken from its text
  (title, company, city, age) even when its link is only a search page: its real link comes from the real-source search below.

## Title, company, city
- **LinkedIn:** each job is one link whose text is "Title Company · City (On-site)". The title ends at the last role word (Manager,
  Analyst, Engineer, Developer, Designer, Lead, Associate, Specialist, Consultant, Architect, Scientist, Owner, Executive, Intern...); the
  company is what follows it; the city is after "·". If the company is not in the link text, it is on the line under the link.
  Reduce the link to `https://www.linkedin.com/jobs/view/<id>/`.
- **Naukri:** the address is `/jd/job-listings-<title>-<company>-<city>-<years>-<id>`. Read title, company, city and years from it.
- **Jack & Jill:** "Title (Company)" or "Title (Company - description)".
- **Indeed digest:** per job: the title line, then "Company - Location", then optional pay, "Easily apply" or "Responsive employer", a snippet,
  an age line, then the link. **Indeed job match:** the subject is "Title @ Company"; the body has title, company, location, "Job type",
  "Work setting" and "View job: <link>".
- **Glassdoor:** per job card: company (maybe followed by a rating like "3.5 ★"), title, location, optional pay ("(Glassdoor Est.)" or
  "(Employer Est.)"), optional "Easily apply", then the age. Drop the rating and the pay from the company and title.
- **Jobsora:** each job is "Title", then "Company, City" or only "City", then the age. **A job with no company name is never taken**
  (it cannot be checked or contacted).
- **Others:** "Title at Company", "Title - Company" or "Title | Company"; otherwise the job's own page says.

## Date (write how it is known in the Posted column)
- **Naukri:** the job id at the end of the address starts with the day it was created, as ddmmyy (for example `...-151126000123` was
  created on 15 Nov 2026). This matched the page's own date on 5 of 5 real jobs. Posted = that date, "Naukri job id".
- **LinkedIn:** never open the page. Posted = the alert mail's date, "alert date, not checked".
- **Wellfound, Cutshort, Internshala:** their job pages carry a real posted date; read the page with Firecrawl. "page date".
- **Instahyre, Foundit:** their pages refuse automated reads. Keep the job; Posted = the alert's date, "alert date, not checked".
- **Jack & Jill:** the alert's date, "alert date, not checked".
- **Indeed digest:** the age line counted back from the mail's own date: "Just posted" or "N hours ago" = the mail's date, "N days ago" =
  the mail's date minus N, "30+ days ago" = too old. Posted = that date, "Indeed alert age". **Indeed job match:** the mail has no date; read
  the job's Indeed page with the same Indeed reader the Indeed source uses; if the page shows no date, Posted = the mail's date, "alert date, not checked".
- **Glassdoor:** the age on the card counted back from the mail's date ("13h" or "Just posted" = the mail's date, "2d" = minus 2). Posted = that date, "Glassdoor alert age".
- **Jobsora:** "Posted just now" = the mail's date, "Posted N days ago" = the mail's date minus N, "30+ days" = too old. Posted = that date,
  "Jobsora age". If the real source page shows its own date, that date wins.
- Kept only when the date is within the last 3 days. Older or undated: hidden ("older than 3 days"), not added.

## Indeed, Glassdoor and Jobsora: more rules
- **Indeed, same job twice:** reduce every Indeed link to `https://in.indeed.com/viewjob?jk=<jk>` (a job-match link is followed once to find the jk).
  The Indeed source finds jobs by the same jk, so a job already in the tracker with that jk is never added a second time, from either side.
- **Glassdoor job pages** often refuse automated reads. Keep the job with the title, company and city from the mail, and get the description
  as for any alert job (below).
- **Jobsora copies jobs from other sites.** For each kept Jobsora job, first search for its real source (the company's careers page or hiring
  system, then one general search "<title> <company> careers"). The Job link is the real source when found. If no real source is found, the job is hidden
  ("Jobsora copy, no real source found"), never added from the Jobsora page alone.
- RoleIQ mail is not read (its jobs are weeks old and its links need a RoleIQ login).

## Description
Alert mails carry no description. For each kept job that passes the filters (at most 10 a round): search for the same job on the
company's own careers page or hiring system (Workday, Greenhouse, Lever, Ashby, SmartRecruiters, Workable, Keka, Darwinbox), then one
general search "<title> <company> careers"; read what you find with Firecrawl. If that fails, go through every reader in the find-jobs skill ("Describe it"). If none can read
the job, never score it as an estimate: Status "Can't read", and the user is asked for a screenshot or the job's text.
