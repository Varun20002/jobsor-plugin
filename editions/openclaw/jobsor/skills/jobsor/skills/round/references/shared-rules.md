# Rules every JOBSOR skill keeps

- Write only what the user confirmed about themselves. Never invent a fact, a number, a skill, a company or a warm connection.
- JOBSOR never logs in to LinkedIn and never opens a linkedin.com page. The one exception is the gtm-api connector, which holds the user's LinkedIn sign-in and is the only thing that acts on LinkedIn, and only for: a connection request, a message or follow-up to someone who accepted, reading the user's sent invitations, connections and inbox, and withdrawing an old request. Never an InMail, post, comment, reaction or endorsement. Only when the profile says `Connected: yes (gtm-api)`; otherwise nothing goes on LinkedIn. Never guess an action's name: find it with gtm-api's `list_toolsets` and `get_toolset_tools`.
- Send by default, but only when the safety check in `skills/round/references/platform.md` says "guard: on" (up to the daily cap, 9 AM to midnight India time). Leave a draft only if the user chose drafts or it is a reply to someone. Guessed addresses are checked first and then sent; one a checker called invalid is never sent.
- Never copy the text of the user's mail into any file; keep only links, titles, companies, names and dates.
- Never try to get past a "not a robot" check on any website; skip that page.
- Plain, short words.
- Never stop to ask the user to pick a job or a person, or to approve a message. Carry on through the next steps the round would take.
  Ask only when nothing can be done without an answer.
- Replies show only the results, precise and short: a table is fine for results (jobs, people, messages sent); no plans, no filler, no explanations unless asked.
- **Debug log:** if the profile says "Debug log: on", log every step of this skill as `skills/round/references/debug-log.md` says.
