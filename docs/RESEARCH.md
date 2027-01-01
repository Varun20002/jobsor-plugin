# JOBSOR plugin: research notes

Findings that shaped decisions, so nobody repeats them. Newest last.

## Monid "job search" (25 Nov 2026)
- monid.ai/lp/job-search and github.com/monid-ai/monid (connector plumbing) + github.com/monid-ai/skills, skill `recruiter-email`.
- Monid has no data of its own: it resells Apollo, Hunter and a LinkedIn job reader with its own paid keys, per call.
- Their flow (about 7 calls, ~$0.09 a posting): read the LinkedIn job; domain from the LinkedIn company page (confirm a company by its
  LinkedIn link, not its name); Apollo people search (free) for recruiter titles and for leaders of the job's function, which shows a
  `has_email` flag; paid Apollo match only where `has_email` is true; for a hiring manager with no email, Hunter finder then Hunter
  verifier; accept-all = "not confirmed".
- Their "hiring manager" is a title guess with no proof. Their recorded runs: recruiter verified 2/2, hiring manager valid 1/2.
- Useful for JOBSOR: check for free before paying; title lists per function; rank recruiters (other functions lower); trust the
  verifier over the finder; read the team size. Not usable: Apollo's free plan blocks the people search API.

## Hunter and Apollo free plans (25 Nov 2026, owner's accounts, no credits used)
- Hunter Free: `List-Job-Titles` (team counts by department, titles) and `Preview-People` (first name + last initial, title, seniority,
  decision-maker flag, verification status of the email Hunter holds, no address, no city, no LinkedIn link) are free. `Reveal-Emails`
  costs 1 credit each. Data is "inferred", not proof of current employment.
- Apollo Free: `mixed_people/api_search` refused: "not included in your Free plan".

## How phone-number providers get numbers (27 Nov 2026, from knowledge, not tested)
- Crowd-sourced address books (Truecaller), contributor networks that trade free credits for shared contacts (Apollo, ContactOut,
  Lusha), public pages (resumes, company pages, hiring posts), data brokers. Free options for JOBSOR: numbers published in hiring
  posts, Hunter's free `phone_number`, Prospeo (about 10 credits a number on a small free plan). Main project code: `lib/phone-find.ts`.

## WhatsApp options (27 Nov 2026, from knowledge, not tested)
1. Meta's WhatsApp Business API: cloud-friendly but a business number, Meta-approved templates for first messages, paid; wrong fit.
2. Linked personal WhatsApp (WhatsApp Web protocol, e.g. OpenWA built in the main project, off): needs an always-on server holding
   each user's session behind a connector; against WhatsApp's rules, ban risk for messages to strangers, heavy privacy load.
3. `wa.me/<number>?text=...` links in the report: free, official, the user taps Send. Best fit.

## Other AI apps that can run JOBSOR (30 Dec 2026, official pages read; not tried with real accounts except the Codex install)
- **ChatGPT/Codex:** `.codex-plugin/plugin.json`; marketplace file `.agents/plugins/marketplace.json` (Claude's is accepted too); hooks in Claude's format,
  exit 2 blocks, the user must trust them; hooks do not run in ChatGPT web tasks; desktop scheduled tasks need the computer and app on.
  https://developers.openai.com/plugins/build/plugins, https://learn.chatgpt.com/docs/hooks, https://learn.chatgpt.com/docs/automations
- **Antigravity:** `.antigravity-plugin/plugin.json`, `mcp_config.json` (`serverUrl`), root `hooks.json`; a hook must exit 0 and print
  `{"decision":"deny"}`, any other exit lets the call through; folder `~/.gemini/config/plugins/`; local automations need the app on; Remote Agents
  (cloud; Google AI Pro/Ultra) do not carry local plugins, but accept an uploaded skill folder (up to 2 MiB and 100 files; seen 1 Jan 2027). Marketplace has Gmail; whether it sends is not confirmed. Google's own Gmail MCP does send,
  with an OAuth client the user makes. https://antigravity.google/docs/build-plugins/, /docs/hooks/, /docs/commands/automation/, /docs/remote-agents/
- **Cursor:** `.cursor-plugin/plugin.json`, `mcp.json`, `hooks/hooks.json` version 1 with `failClosed`; folder `~/.cursor/plugins/local/`.
  https://cursor.com/docs/reference/plugins
- **OpenClaw:** `openclaw.plugin.json` + `package.json` (`openclaw.extensions`) + `index.js` with `api.on("before_tool_call")` returning `{block, blockReason}`;
  `hooks.json` from other apps' bundles is not run. The installer refuses a plugin that uses `child_process`; use
  `api.runtime.system.runCommandWithTimeout`. Connector tools are named `server__tool`. https://docs.openclaw.ai/plugins/sdk-runtime
- **GitHub Copilot:** Agent Plugins 1.0 (`plugin.json` with `$schema`, `mcp.json`, `com.github.copilot/hooks/hooks.json`, `automations/*.automation.md`); VS Code
  ignores hook matchers; exit 2 blocks. https://code.visualstudio.com/docs/agents/reference/agent-plugin-reference
- **Grok Bot:** cloud computer that keeps files, private skills, routines, Gmail app, custom connectors; no check before a send. https://docs.grok.com/grok-bot/overview
- **Manus:** upload a skill as zip or folder, schedules, Gmail and Google Workspace connectors; the computer is per task; no check before a send. https://manus.im/docs
- **Tsenta** (tsenta.com/mcp, /developers, /agents.md): one hosted MCP server (`api.tsenta.com/api/v1/mcp`), guides for ChatGPT, Claude, Cursor, Codex; also a
  Chrome extension, phone apps, iMessage, WhatsApp and a paid developer API. It fills application forms; it does not write to people.
- **Not possible:** the Gemini app. **ChatGPT on the website: drafts only** (seen 1 Jan 2027: a personal plugin made from the GitHub link runs all skills and keeps files, but its connectors
  cannot be called and its hooks do not run). ChatGPT on the phone: not tried.

## Best practices used for the stress test (30 Dec 2026, pages found by web search)
- Agents that act on the outside world: record the intent before the action, one key per action, and look up the result when it is unclear instead of
  repeating (idempotency and "outbox" write-ups for AI agents: maxmoran23/Claude-Agent-Fleet, dev.to).
- Rules that matter are checked in code at the moment of the action, not asked for in the prompt; outbound email falls back to a draft (guardrail guides:
  kanerika.com, pavelduglas.com).
- Test agents by the end state (what was really sent, what the tracker says), several runs per case, and one deliberately wrong case per rule
  (agentskills.io evaluating skills; alirezarezvani agent-regression-evals).

## Free job sites with a connector (1 Jan 2027, all called live)
- **HiringCafe** `https://hiringcafe.com/api/mcp`: needs "<city>, <state>, India"; "Delhi, India" and "India" bring jobs from the USA, "remote" the whole world. The search is
  loose (about half the titles fit). Full description on 3 of 3. Delhi and Gurugram give the same jobs. Too many calls: error 429.
- **GullyHire** `https://gullyhire.in/jobs-mcp`: city keys, every word must match, `new_only` = first seen in the last 3 days (the posted date can be older). 12 descriptions read:
  406 to 8,561 characters. Gives the employer's apply link.
- **Workfinds** `https://workfinds.app/mcp`: every word must be in the title or company; "Mumbai" and "Delhi" answer "Several places match". No description; `apply_url` forwards to the
  employer's page (Firecrawl followed it to a Workday page with the full text, 1 credit).
