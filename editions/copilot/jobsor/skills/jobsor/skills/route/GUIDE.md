---
name: route
description: Decide, for a job in the JOBSOR tracker, whether the company is a startup, an MNC or a recruitment agency, and who to contact (hiring manager, founder, recruiter, referrer). Use when a JOBSOR job needs people, when the user asks "who should I contact for this job", or when the JOBSOR round reaches a new job.
---

**First read `skills/round/references/platform.md`** (once per run): how JOBSOR works in GitHub Copilot in VS Code (or the Copilot CLI).

# Startup or MNC, and who to contact

Ported from the JOBSOR website: MASTER decisions 9 and 38, Journeys 5 and 6, and the owner's rules on who to contact.

## 1. Size
**Find the size (one search almost always does it).**
1. **Confirm the company first:** take its website address from the job, the post or the careers link, so a company with the same name
   elsewhere is never used.
2. **One Google-style search of LinkedIn:** `firecrawl_search` with query `<company> LinkedIn company employees`,
   `includeDomains: ["linkedin.com"]`, `limit: 3`, `sources: ["web"]` (about 2 credits). The result for the company's own page
   (`linkedin.com/company/...`, matching the website or the name) shows "Company size: 501-1,000 employees" and often "View all N
   employees". Use the **Company size band**; if only "View all N employees" is shown, use N. If the search also returns a company
   record (employees, founded, headquarters), it confirms the same thing.
3. Only if that finds nothing: Exa `category:company <company>`, then one search for a funding article or its listing on a stock
   exchange. Run these one at a time (Exa's free plan refuses several at once).
4. If the search shows the company's website, write it in the job's Notes as "Website: <domain>".
5. Write the size, where it came from and the founded year in the Size column ("501-1,000 employees, LinkedIn company page, founded
   2014").

**Decide.**
- **1,000 people or fewer: Startup. Above 1,000: MNC.** A band that ends at 1,000 ("501-1,000") is a Startup; "1,001-5,000" and above is
  an MNC.
- **Listed on a stock exchange: MNC**, whatever the size.
- **Size still unknown** after the steps above (rare): never assume. Write "Size unknown" and contact both ways: the poster or hiring
  manager (as for a Startup) **and** a recruiter (as for an MNC).
- **Agency:** the post is by a staffing, recruitment, consulting-placement or overseas-placement firm and the client company is hidden or
  named only as "our client". Contact only the recruiter who posted it; no founders, no employees. **If the client is named**
  (in the title, the company field or the text), the job is routed twice: the posting recruiter gets the recruiter note (if the agency is
  legitimate), **and** the client company is sized and routed as a Startup or MNC with its own people, as if it posted the job itself.
  When unsure whether the poster is an agency or the company, check the poster's company page; a staffing or recruiting firm with a named
  client is this case.
- **Debug log:** write one row for this step: the size, the source, the founded year and the call.

## 2. Who to contact

**Startup** (reach the person who decides):
- Hiring manager confirmed (own post, named in the post or job page, LinkedIn's hiring team box, or named by someone at the company; a
  title alone never makes someone confirmed): the hiring manager (pitch) + one recruiter + 2 peers asked to refer or share with the hiring team.
- The full pitch goes to a confirmed hiring manager (the person who posted the job comes first, if they are not HR or recruiting; HR
  gets the recruiter note). With none confirmed, one likely manager gets the likely pitch (find-people step 4a). A founder or CEO who did
  not post the job is pitched only at 50 people or fewer, and only when confirmed. Never HR, a recruiter or a group CEO.
- No confirmed hiring manager: up to 10 peers in the same team, asked only who to contact for the role (a founder gets that question only
  when no peer can be found, and only at 50 people or fewer) + the recruiter who posted, if any + one likely manager.

**MNC** (referral and recruiter first; do not spend extra searches hunting the hiring manager; add one likely manager): up to 3 recruiters for this kind of role (the poster first) +
up to 10 referrers in the same function in India + one likely manager when none is confirmed. No founders and no general HR at an MNC.

**Agency:** only the posting recruiter, and only if the agency is legitimate (own website and LinkedIn company page, no fee asked); with a named client, also the client's people as above.

The exact numbers and order are in the find-people skill ("How many").

## 3. Match the function (owner's rules)
- The person who posted the job always comes first.
- Each job goes to leaders of its own function: engineering to engineering leaders (head of engineering, engineering manager), product
  to product leaders, design to design leaders, data and analytics to their heads, sales, marketing, finance or operations to theirs.
  When a job spans two functions, pick by what the description says the person does most.
- At an MNC, an analyst or junior job never goes to a director: use the recruiter or a manager in the same team.
- Contact a named team only if the job or its poster names it.
- University recruiters are not for this (unless the user is a student looking for campus roles).
- **Other teams only at 50 people or fewer**, and only after the same-function search is exhausted, in this order: neighbouring
  functions, then product, data, solutions or presales, founder's office, then sales or partnerships, then marketing. Never HR for a
  peer or referral ask (HR gets only the recruiter note). This relaxes the team, never the proof that they work there.
- **At 51 people and up (startups of 51 to 1,000 and every MNC) never leave the job's function and its neighbours.** If too few are
  found, search harder with more methods, and contact only the right people found.
- `skills/find-people/scripts/fit.py` decides the function of a title and the neighbours (engineering, data and solutions; product and
  design; sales and marketing). Run it before anyone is added.
- A managing director is not always a founder: write their real title.

## 3b. Channel (0.2.61)
Recruiters, referrers, likely managers and company inboxes are always email. A hiring manager, founder or peer at one of the day's top jobs may go on LinkedIn instead, only when their confidence (find-people) is 80 or more and LinkedIn is connected; the round's `jobsor.py channel` step decides, within 5 connection requests a day. Everyone else is email, as before.

## 4. Write it
Write Size in the Jobs tab, and in Next step: "Startup: find the hiring manager (data team)" or "MNC: recruiter, then 2 referrers".
Then hand over to find-people.

## Rules
- **Shared rules:** follow `skills/round/references/shared-rules.md` (read it once per run; a round has already read it).
