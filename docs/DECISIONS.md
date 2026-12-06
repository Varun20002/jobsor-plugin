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
- **Owner's own email checker (Reacher on his Mac) is used first, Hunter second** (25-27 Nov 2026). Reason: free and unlimited for
  the owner, 13/13 correct in the test. Not for other users from a home connection (blacklisting risk, privacy, laptop uptime); for
  users later: a rented port-25 server with per-user keys, only after revenue.
- **Up to 5 format checks a person, at most 3 on Hunter** (27 Nov 2026). Reason: the free checker makes extra tries cheap.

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
