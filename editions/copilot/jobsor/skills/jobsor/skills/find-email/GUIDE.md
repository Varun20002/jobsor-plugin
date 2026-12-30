---
name: find-email
description: Find the email address of a person in the JOBSOR tracker, label how sure it is (published, checked, checked (accept-all), guessed), and never claim a guess as found. Use when the user asks "find their email", when a JOBSOR person has no email, or when the JOBSOR round reaches people without an email.
---

**First read `skills/round/references/platform.md`** (once per run): how JOBSOR works in GitHub Copilot in VS Code (or the Copilot CLI).

# Find the email

Read the profile and the person's row. Work in this order and stop at the first address that is **published** or **checked**.
Write the address and its label in the People tab: `published`, `checked`, `checked (accept-all)`, or `guessed (not checked)`.

1. **An address the person published.** Their hiring post, the company's team page, a talk page, their own site. One Exa search:
   `"<full name>" "<company>" (email OR contact OR "@<domain>")`. An email is theirs only when the part before the @ carries their name
   (both names in full for a personal Gmail-type address). Shared mailboxes (careers@, hr@, jobs@, info@) are never a person's address;
   keep a careers@ address only as the company inbox for a small startup with nobody found. For an engineer, also their public GitHub
   profile or a commit page (one search `"<full name>" site:github.com`): a commit email on the company's domain with their name before
   the @ counts. Label: `published`.
2. **The company's domain.** Take it from the job's Notes "Website:" first, then the job link if it is the company's own site, then the
   LinkedIn company page's website, then one search. Not the domain of a job site or a hiring system. Never use a guessed domain (do not
   try name.ai or name.com without a page that shows it).
3. **The company's email format.** Learn it once per company and note it in the job's Notes ("Email format: {first}.{last}@acme.com, from
   2 published addresses"):
   - a page that states the format (search `"@<domain>" email format`), or
   - two published addresses of real people at the domain with the same shape, or
   - Hunter's domain search, if Hunter is connected (it gives the pattern).
   **What this company's mail taught us comes first.** A format that delivered here (a message to it was answered, or sent at least a day
   ago with no bounce) is noted "Email format: {first}.{last}@acme.com (delivered)" and tried first for everyone at the company. A format that
   bounced here twice is noted "Not {f}{last} (bounced twice)" and never tried again at this company.
   Formats: `{first}.{last}`, `{first}`, `{first}{last}`, `{f}{last}`, `{first}_{last}`, `{first}-{last}`, `{first}{l}`. First and last
   names without titles (Dr, Mr, Ms, Prof, Shri, Smt) and without accents; a double surname is joined ("Rao-Iyer" gives "raoiyer").
   **One real address teaches the format.** If no format is known yet, look for any real address at the domain, of anyone at the company
   (not only this person), free, in this order, and stop at the first:
   - The company's GitHub organisation (the GitHub link on its website, or one search `site:github.com "<company>"`): open the newest
     commit of one of its active repositories as a patch, `https://github.com/<org>/<repo>/commit/<branch>.patch` (for example the
     `main` or `master` branch), with any web fetch tool or `curl`; no key needed. Its `From:` line gives a real author's name and email.
     Keep only an address on the company's domain. Try at most 3 repositories.
   - Research papers and talk pages: one search `"@<domain>" (arxiv OR pdf OR paper OR speaker)`; author emails are listed there.
   - The company's own pages, press releases and job posts: one search `"@<domain>" -careers -jobs -info -support` .
   Compare the address with the name behind it to read the format, and note it in the job's Notes ("Email format: {first}.{l}@acme.com,
   from a GitHub commit"). Shared mailboxes do not teach a format.
4. **Build the address** from the format. With no known format, the common Indian formats in this order: `{first}.{last}`, `{first}`,
   `{first}{last}`, `{f}{last}`, `{first}_{last}`.
   If every one of these was checked invalid, the name or the domain is wrong, not the person: go to step 7.
5. **Check it first (always tried).** Every built or guessed address is checked before it is used. **First, a free mail-server checker** if
   one is connected (a connector with a `verify_email` tool; optional): its `status`
   valid, invalid or accept_all is used as below; `unknown` (checker offline, or the company's mail server would not answer) goes on to
   Hunter. Its answer may carry a `warning` (daily limit reached, checker offline, or may be blocked): keep it for the round's Log row and
   report, once per round. Then Hunter's email verifier; **only if Hunter is missing or out of credits**, Vibe Prospecting (optional;
   `enrich-prospects` with contact info for this person, which also returns its own found email: label that one `checked` only if Vibe
   marks it verified). Outcome:
   - Valid, not accept-all: `checked`. Accept-all or catch-all (also Hunter "valid" with accept_all true): `checked (accept-all)`.
   - Invalid: never use it; try the next format (at most 5 checks a person; at most 3 of them on Hunter, since each Hunter check costs a
     credit).
   - **No check was possible** (no checker connected, checker at its daily limit, Hunter out of credits, or every checker said
     unknown): `guessed (not checked)`. It may be sent like the others.
   - **A connected checker is offline** (its tool fails, or answers unknown with an "offline" warning): label the address
     `guessed (checker offline)`. It is **never sent**: send leaves it as a Gmail draft, and a later round checks it again once the checker
     answers, then sends it. Do not fall back to Hunter to send it. The round report says so on its first line (see the round's report).
   A check costs half a Hunter credit, far less than a bounce.
   **A person named in a reply with no address** (reply-rules row 10, the sender did not answer in 3 days) comes here too, though the company
   replied. They are written to only at a `published` or checked address, never at an unchecked guess.
   **An address given in a reply** (reply-rules row 10) is labelled `published` and still checked once with this step before the first
   message to it. Invalid: do not send, no thank-you saying you will write to them, People Status "Address invalid" with a dated note, and tell the user in the report. Any other
   answer: as the send skill's address rules say.

6. **Never stop at "no address found".** If no published or checked address was found, build the best guess from the company's format
   (Hunter's domain search pattern, or two published addresses, or the common formats in order); it is checked by step 5 and written
   with the label that check gives (`guessed (not checked)` only if no check was possible). If the person's last name is only an initial
   or missing, use `{first}@domain` first. The person is only left with no address when the company's domain itself is unknown, or when
   step 7 also found nothing.
7. **When every check says invalid** (the checker answered, and each format was invalid), do these in order, each still checked by
   step 5 (the 5-check limit is per round of tries; this step may add up to 5 more checks for the person):
   - **Check the mail domain.** Fetch `https://dns.google/resolve?name=<domain>&type=MX`. If the website domain has no MX record, or
     its mail goes to another company's domain name, find the domain that takes the company's mail (a published address, the MX host,
     or the parent company's or India arm's domain, for example acme.com or acme.co.in for acme.ai) and try again there.
   - **Try name variants.** First and last swapped; an initial as the last name (`venkata.k`, `vk`, `venkatak` for "Venkata
     Subramanian K"); the short or work name from their profile or posts. Only names the person really uses.
   - **Ask find-people for more people** at the same company (other engineers on the team, other recruiters, people in nearby roles),
     with the same proof rules, and run find-email on each. A format that works for one person is used for the rest.
   If one person ends with no usable address, that is fine: go on with the others.

## What a label allows
- `published`, `checked`, `checked (accept-all)` and `guessed (not checked)`: may be sent (if sending is on) or drafted.
- `guessed (checker offline)`: drafted only, never sent, until the checker answers.
- An address a checker said is invalid is never sent. A hook refuses a new email to an address that a checker said is invalid in this run.
- A bounce later removes the address (the round does this) and the person is tried with the next format or replaced.

## Never
- Never write an address as found when it was built from a format.
- Never use an address from another company's domain for this person.
- Never buy or scrape contact databases, and never copy how a finder's browser extension talks to its servers.

Report per person: the address and its label, or "no address found" (only when the domain is unknown) with what was tried.

## Rules
- **Shared rules:** follow `skills/round/references/shared-rules.md` (read it once per run; a round has already read it).
- **Debug rows:** each person checked writes one row: Step "Find email", Item the person, Tool, Input (address tried), Result (OK / Empty / Hidden /
  Failed), Why (for example "Hunter: no result", "built from {first}.{last}, not checked", "Checker: unknown (daily limit), used Hunter", "Checker: valid"). The Why always starts with which checker answered and its reason when it was unknown.
