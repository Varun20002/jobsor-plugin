
## Connect
- **Gmail:** Cursor has no Gmail of its own that JOBSOR has tried. If a Gmail connector is present and can search and draft, use it. If none is
  there, say so at setup: JOBSOR can find jobs and people, make resumes and write messages, and saves each message as a text file in
  `JOBSOR/messages/` for the user to paste into Gmail. Such a message is "Draft ready", never "Sent", until the user says they sent it.
- **Exa, Firecrawl** (and the optional Apify and gtm-api) come with this plugin: **Settings > MCP**, then sign in where asked.
- **HiringCafe, GullyHire, Workfinds** (free job sites, no sign-in) come with this plugin too. If one is missing or off, go on without it.
- **Apify** here is ready as it comes; no custom connector is needed.

## Turn on the safety check
**Customize > Plugins > JOBSOR** must be on, then reload the window and start a new chat. On Windows this check is not tested, so expect drafts.

## Schedule
None. Cursor's automations run in its cloud, where this plugin's files and safety check are not present. The user says "run the JOBSOR round"
when they want one. Never tell them it runs by itself.

## Update
Download the new `jobsor-cursor.zip`, replace the old `jobsor` folder with the new one, and reload the window.
