
## Files
Grok Bot's cloud computer keeps its files. Keep everything in one folder there, `JOBSOR/` in the shared workspace: `profile.md` (the layout in
`skills/setup/references/profile-template.md`), `tracker/` with one CSV file per tab (`Jobs.csv`, `People.csv`, `Messages.csv`, `Seen.csv`, `Log.csv`; first row
= the exact column names in `skills/setup/references/tracker-columns.md`; read and write with Python's `csv` module, UTF-8, copying the old file to
`tracker/backup/` first), and `resumes/`. All the user's Bots can see this folder; say that once at setup.

## Connect
- **Gmail:** **Connect apps** in the sidebar, find **Gmail**, add it and sign in. Any Bot can then use it.
- **Exa, Firecrawl:** **Connect apps > Add a custom connector > Remote HTTPS**, with `https://mcp.exa.ai/mcp` and
  `https://mcp.firecrawl.dev/v2/mcp-search`. **Apify** (optional, for LinkedIn jobs): the same way, with
  `https://mcp.apify.com?tools=actors,storage,apify/web-fetch,curious_coder/linkedin-jobs-scraper`, then sign in.
- **HiringCafe, GullyHire, Workfinds** (free job sites, no sign-in) optional: the same way, with
  `https://hiringcafe.com/api/mcp`, `https://gullyhire.in/jobs-mcp` and `https://workfinds.app/mcp`.
- Never open linkedin.com in the Bot's browser, even if the user is signed in there.

## Schedule
A routine on this Bot: name "JOBSOR round", every hour from 9 AM to 11 PM, time zone India, text `Run the JOBSOR round with the jobsor skill. My files
are in the JOBSOR folder in the shared workspace. Make drafts only, never send.` It runs in the cloud with the laptop closed. Every run uses the plan's
allowance, so ask the user first if they want it every hour or three times a day (9 AM, 2 PM, 7 PM).

## Update
Get the new `jobsor-grokbot.zip`, unzip it over the old skill and save the skill again. The JOBSOR folder stays as it is.
