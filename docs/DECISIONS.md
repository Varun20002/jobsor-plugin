# JOBSOR plugin: decisions and why

Newest last. Each line: the decision, the date, the reason. Add to it when the owner decides something; never rewrite old entries
(add a new one that replaces it).

## Scope and way of working
- **Plugin only; the main project is frozen** (21 Nov 2026). Push only `jobsor-plugin`. Reason: the website project must not change.
- **No unasked edits** (17 Nov 2026). Questions get answers; change only what was asked. Reason: extra "helpful" changes were undone.
- **Opus advises, Sonnet executes** (owner, repeated each task in Nov 2026). Opus writes the spec and reviews; Sonnet edits and tests.
- **Product, not personal tool**: built for many users on free plans with their own keys; examples general, never about the owner.

## Rules moved into code (0.2.42 to 0.2.44)
- Counts, windows and scores are kept by scripts and hooks, judgement (reading a job, fit, proof, writing) stays with the AI.
  Reason: in real rounds the AI skipped Apify "to save credits", used level words on Indeed, stopped people search early, and used
  Level scores outside 15/12/8.

## Emails
- **Every guessed address is checked before sending; unchecked guesses stay drafts** (owner, 25 Nov 2026). Reason: 2 of 10 unchecked
  guesses bounced (20%), 0 of 10 checked ones; bounces hurt the user's Gmail. Accept-all results may be sent (one such reply came).
- **Keep the web-search route for people (Exa, Firecrawl) and pattern guessing; do not make Hunter's paid reveal the first step**
  (25 Nov 2026, after a devil's-advocate review). Reason: a reveal costs 1 credit vs 0.5 for checking a guess; Hunter's free preview
  found 1 recruiter at a 532-person company; its data is inferred and still needs proof. Hunter's free preview stays an optional extra.
- **Apollo is out for free users**: its free plan refuses API people search and email lookups (tested 12 Nov and 25 Nov 2026).
- **Up to 5 format checks a person, at most 3 on Hunter** (27 Nov 2026). Reason: extra tries are cheap when a free verification connector is connected.

## Phones and WhatsApp (discussed 27 Nov 2026, nothing built)
- Never automate Truecaller, GPay or similar lookups (their rules, India's DPDP Act, account bans). The user verifies a number by hand.
- If phone numbers are added: only published ones (hiring posts) and Hunter's free field; paid lookups only on request.
- If WhatsApp is added: `wa.me` ready-to-send links the user taps; not a linked-WhatsApp connector, not Meta's business API.

## 27 Nov 2026 (owner)
- **An unchecked guess may be sent when no check was possible** (no credits, checker off): 0.2.49, replaces the "drafts only" part of
  0.2.45. A check is still always tried first; an address a checker calls invalid is never sent. Reason: 92 messages sat as drafts on
  26 Nov when Hunter ran out of credits.
- **A reply from anyone at a company stops all outreach to that company** (every job there): waiting drafts become "Stopped (company
  replied)" and their Gmail drafts are deleted. Reason: Justdial replied while 12 other Justdial drafts were waiting.
- **Debug rows only for what happened**: no rows for already-seen mail, follow-ups not due, or quiet rounds. Reason: the log grew past
  2,100 rows in a week.
- **Daily send limit 100** (owner, 27 Nov 2026), was 50. Gmail's own limit is about 500 a day for a normal account.
- **Follow-ups on day 1, day 2 and day 4** (owner, 6 Dec 2026), was one a day for 3 days. Still at most 3, fixed text, same thread.
- **claude.ai keeps a stale copy** (6 Dec 2026): JOBSOR on claude.ai came from the GitHub marketplace and stayed at 0.2.50; a zip upload with the same name did not replace it. Fix: remove JOBSOR in Customize > Plugins and add it again. marketplace.json now carries the version.

## 9 Dec 2026 (owner): LinkedIn through gtm-api, 0.2.61
- **Balance Gmail and LinkedIn. LinkedIn is scarce, so it is used only where it counts most.** Reason: the free gtm-api plan allows only 5
  connection requests and 10 messages a day per account, and LinkedIn's rules forbid automation (a small risk to the user's account).
- **Today's top jobs: the top 3 by Match, Match 75 or more, 3 days old or less**, fixed for the India day (a better job found later takes a slot
  only while that slot's job has no request sent). A pasted or chosen job counts whatever its Match. No job at 75 means no LinkedIn that day.
- **Recruiters, referrers and company inboxes stay on Gmail** (it works today). Only hiring managers, founders and peers at a top job may go on
  LinkedIn.
- **Confidence score, in code (`fit.py confidence`), threshold 80.** Function 35 / 20 / 5, proof (posted 35, hiring-team or named 30, profile
  title 6 months old or less 25, team page 20, search or older 10), right person (pitch: poster or head 15, senior 10; peer: individual
  contributor 15, manager 10, others 5), India for an India job 10, shared college or past company +5, at most 100. A person who fails the
  function check is never scored. Choice made while building (the plan did not settle it): a poster of another function at a company above 50
  people gets 5 for function (the plan gave 5 only at 50 people or fewer), because the poster knows the context.
- **One channel per person at a time.** The email goes only if the LinkedIn request is not accepted in 3 days (and the person has a sendable
  email); the request stays open and is withdrawn after 21 days. A person who passes but misses today's 5 is "LinkedIn tomorrow" while the job
  is still 3 days old or less tomorrow, else Email.
- **A LinkedIn message is the same pitch or peer ask as the email**, no subject, at most 600 characters, the job or post link kept, never "attached"
  (it says "Happy to share my resume."). The connection request has no note on a free account; Premium may add a note of at most 300 characters.
- **Guard (`scripts/linkedin-guard.sh`)**: reads pass; sends are refused before 9 AM India time, above 5 requests or 10 messages a day, when the
  message check fails, and for any InMail, post, comment, reaction, endorsement or other action JOBSOR does not use. gtm-api sends in two calls
  (preview, confirm with `commit_token`): a send is counted on the confirm only; a confirm that does not name its action is refused.
  Action names are never guessed: the skill finds them with `list_toolsets` and `get_toolset_tools` once per run.
- **No key anywhere:** the user signs in to gtm-api by OAuth. Claude itself still never opens linkedin.com; only gtm-api acts on LinkedIn.
- **Until a profile says `Connected: yes (gtm-api)`, nothing goes on LinkedIn.** The first live test is 1 request to 1 person the owner picks,
  on Rahul's account, and needs the owner's yes.

## 12 Dec 2026 (owner): public repo
- **The plugin repo is public, with a complete README.** Reason: the owner wants JOBSOR findable and installable by anyone
  (`/plugin marketplace add Varun20002/jobsor-plugin`, or the zip from Releases). The README is for users first, developers second.
- **Private tools stay off GitHub and out of public text.** Local-only folders are listed in `.git/info/exclude`. Public files name
  no private tool, machine, connector address or account. Notes about them are kept in local files that are not committed.
- **Git history is not rewritten.** Earlier commits were scanned for keys and secret addresses and hold none; rewriting needs a
  force-push, which the rules forbid.
- **Each release also gets a GitHub release** (tag `v0.2.NN`, `jobsor.zip` attached) so the README's download link stays current.

## 30 Dec 2026 (owner)
- **A "Likely" level was added** between Confirmed and Unknown. A likely manager has proof they work there now, is in the same function
  and above the job, and passes `fit.py --contact likely`. They are never called the hiring manager.
- **The people numbers are unchanged, by the owner's choice.** One likely manager is added to each route except agency, only when no
  hiring manager is confirmed.
- **Email only for now** (a building choice, to keep the scarce LinkedIn requests for the surest people).
- **Product analyst is a product function** (owner, Oct 2026).
- **Function check bug and cause:** "Product Analyst", "Business Analyst" and "Product Management" classified as unknown (the table only
  had a few product phrases and no business analyst row), so at 51 people and up everyone was refused. "Director of Product" and "Chief
  Product Officer" were unknown, "Product Manager, Growth" was read as sales (first row that hit), "Vice President" as leadership (the
  word "president"), and a same-level "Associate Product Manager" passed as head of the function (the word "manager").
- **A message for each kind of person (0.2.63).** The owner chose, per person:
  - Hiring manager or founder: a short pitch (their problem, one confirmed result, what the user would look at first, a 15-minute ask),
    because it shows the homework and gives a clear next step.
  - Likely manager: the same pitch from the job post, also asking to be pointed to the right person, because they are not confirmed.
  - Peer: ask for the right person or HR, and **always for their name and email**, so JOBSOR can write to that person.
  - Referrer: ask plainly for a referral, say it is a favour and that not now is fine.
  - Recruiter: **unchanged**, message and follow-ups.
  - A company inbox gets the recruiter note.
  - Follow-ups differ by person and number; days 1, 2 and 4 are kept.
- **What code cannot check:** whether a sentence means what the confirmed fact says (in a pitch, a fresh follow-up or a referral's quoted
  lines) is only judged by Claude. Code checks the fixed texts, lengths, numbers, the asks and which fact was used.

## 30 Dec 2026 (owner): messages written for LinkedIn, 0.2.64
- **LinkedIn messages have their own wording**, not only a shortened email: "Thanks for connecting." first, a short gap line, and a polite close on the
  second follow-up, because LinkedIn gets only two.
- **The first message waits 4 hours after the accept** (`jobsor.py accept-wait`), so it does not look automatic. The wait counts from the time gtm-api
  gives, else from when JOBSOR first saw the accept. It is a judgement: there are no reply numbers for it.
- **"Thanks for connecting." only when true:** code requires it after an accepted request and refuses it for someone who was already a
  connection, and in any email.
- **Unchanged:** who goes on LinkedIn (confirmed managers, founders and peers at the day's top 3 jobs, confidence 80+), 5 requests and 10 messages a day.

## 30 Dec 2026 (owner): fixes from the audit, 0.2.65
- **Never the same person on both channels at once.** This replaces "the request stays open" (0.2.61): after 3 days with no accept the request is
  withdrawn first, then the email goes. Checked by code (`jobsor.py one-channel`) over all of the person's rows, on any job.
- **A late accept gets one short LinkedIn message** (fixed text), 3 days after the last email and only when the email follow-ups are over. The 3 days are
  a judgement, not measured.
- **The day's 3 top jobs are fixed.** This replaces "a better job takes a slot with no request sent" (0.2.61). The tracker's Rank column is the memory,
  because a cloud round starts with an empty disk; before this, three rounds could pick 9 jobs.
- **A person named in a reply with no address** is looked up by JOBSOR when the sender does not answer in 3 days; sent only to a published or checked address.
- **A LinkedIn job or post link counts as the job link; a profile link does not.** An email that says "attached" with no file is refused.

## 30 Dec 2026 (owner): JOBSOR for ChatGPT, Antigravity and Cursor
- The owner asked for JOBSOR in the paid tools people already have. **One source, generated versions:** `plugins/jobsor` stays the only copy edited by
  hand; `tools/build_editions.py` swaps the Claude-only sentences and stops if one is missed.
- **No safety check, no sending.** Before a send, `host_hook.py <app> ready` must say "guard: on", which it says only when the app itself ran the check on a
  Gmail call in the last 30 minutes. Else drafts. Reason: ChatGPT runs a plugin's check only after the user trusts it, and the cloud versions of these
  apps do not run it. A mark made at session start was dropped: it did not prove that the check before a send runs.
- **The adapter fails closed for sends and open for everything else**, and leaves other apps' messages (Slack) alone.
- **Files on the user's computer** (CSV tracker) in these apps: no online sheet is sure to be there. One app runs the round, or people get two mails.
- **Cursor has no schedule** and no known Gmail, so there JOBSOR prepares and the user sends. **Indeed left out:** its connector address is for Claude.

## 30 Dec 2026 (owner): more apps, after looking at Tsenta
- The owner asked to look at Tsenta's integrations and add the apps that fit. Tsenta runs one hosted server that every app connects to; it has written
  guides for ChatGPT, Claude, Cursor and Codex only. JOBSOR has no server and needs none: it ships a version per app. A hosted server would cost money
  every month and would hold users' data, so it is not built.
- **Added: OpenClaw, GitHub Copilot, Grok Bot, Manus.** They can run a skill with scripts, reach Gmail or save a draft, and keep a tracker.
- **Grok Bot and Manus never send**, because they have no place to run our check before a send. Drafts only, whatever the user's profile says.
- **One skill instead of eleven** in these four: "send", "update" or "start" would clash with the user's other skills, and Manus and Grok take one skill at a time.
- **OpenClaw mail never goes through the `gog` command:** our check cannot see it, and Google stops AI agents using Gmail that way from 1 Feb 2027.
- **Left out:** Gemini CLI (closed to personal plans, replaced by Antigravity), Meta Muse and Instinct (a user cannot add their own skill or connector),
  Factory Droid (a coding tool with no Gmail). **Possible next:** Hermes Agent (it can block a send; same kind of user as OpenClaw).
- **Short README, one folder per app** (owner): the main README has one table of apps; each app's steps are in `editions/<app>/README.md`, next to its plugin.

## 30 Dec 2026 (owner: "stress test it and fix where it breaks"): 0.2.66
- **The AI proposes, code decides.** One permission per email (`jobsor.py can-send`), asked right before the send and used once; the send hook refuses a
  JOBSOR email without it. Reason: in the attack test the old hook let through the same mail twice, mail after a reply, mail to the never-contact list,
  mail in drafts mode and a fourth follow-up. In full rounds the AI itself followed these rules, but nothing would have stopped it if it slipped.
- **When the check cannot run, the mail stays a draft** (before: it went out).
- **Counts are taken under a lock.** Reason: 40 sends at the same moment passed the daily limit (115 of 100).
- **No clear answer from Gmail: look in Sent, retry once at most, then leave a draft.** Never send again blindly.
- **The user's own mail is not judged** when the session never used JOBSOR and the mail is not a job mail.
- **When the daily cap is close:** thank-yous and address asks, then follow-ups, then waiting drafts (oldest first), then new messages.
- **A follow-up is sent even when the email checker is offline**: that address already received mail. First messages still wait as drafts.
- **Resume lines must be in the user's resume** (`source`); the PDF script refuses others.
- **Permissions and counts keep hashes only**, never an address or text.

## 30 Dec 2026: 0.2.67, the gaps left by the stress test
- **Claims without digits are checked by code too:** number words, company and product names, and achievement verbs in a sentence about the user must be
  in the confirmed facts (or the job text). It is a word check, not understanding: a false claim made only of words that are in the facts still passes.
- **A cut-off mail call is refused** in every session. Other apps' calls are left alone.
- **An address a checker called invalid is stopped in the user's own mail too.** It is the only JOBSOR rule that touches own mail.
- **Emoji are left out of the resume, not refused:** they say nothing about the person. Letters the font cannot print are still refused.
- **Old test expectations were changed only where the rule moved** (follow-up count and date, drafts mode, never-contact list and daily cap are in
  `can-send`): each has a new case there, with a good control next to it, so the test cannot pass by refusing everything.

## 1 Jan 2027: 0.2.68, three free job sites
- **Added: HiringCafe, GullyHire, Workfinds** (owner). Their own public connectors, free, no sign-in. In one test (3 roles, 5 cities, last 3 days) each found jobs the others
  missed: 167 fitting titles together, 96 from HiringCafe alone.
- **LinkedIn jobs stay on Apify** (owner). Firecrawl's LinkedIn job search is not used. The hiring-post search through Firecrawl is unchanged.
- **Three times a day, at most 4 searches a site each time:** the jobs cover 3 days anyway, HiringCafe refuses heavy use, and the sites allow personal search only.
- **The Indeed rule looks at which site is called:** all four sites name their tool `search_jobs`. The end-of-round check also tells them apart.
- **Same company, title and city from two sites is one job:** ids of different sites cannot be compared, and a company must not get two sets of mails.
- **A job read and hidden is remembered in the Seen tab**, or the same unfit jobs would use up the 10 reads each time.
- **In the other apps, a send by draft id is always refused,** also for the user's own mail: those apps show no transcript and the check cannot see inside a draft. The
  user sends such a draft from Gmail. Claude's own version keeps its rule.
- **Left out:** sites that need a key or payment (freehire, OpeningsFirst), remote-only sites (Himalayas, Remotejobify), sites with few jobs in India. GullyHire's
  auto-apply service is never used.
- **No separate website versions** (owner): ChatGPT and Antigravity each have one version, for the app. The websites are only used to test it.
- **`SETUP-FOR-AI.md`** (owner): users give the GitHub link to their AI app and it sets JOBSOR up. That page is written for the AI, with the steps for each app; the README points to it.
