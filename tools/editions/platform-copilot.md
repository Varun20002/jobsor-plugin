
## Connect
- **Gmail:** Copilot has no Gmail of its own. If a Gmail connector (MCP server) is present and can search and draft, use it. Google's own is at
  `https://gmailmcp.googleapis.com/mcp/v1` (steps: https://developers.google.com/workspace/gmail/api/guides/configure-mcp-server, "personal use"); add
  it with **MCP: Add Server** and call it `gmail`. The user types the client id and secret into VS Code's own box; never ask for them in the chat.
  If there is none, say so at setup: JOBSOR still finds jobs and people, makes resumes and writes messages, and saves each message as a text file in
  `JOBSOR/messages/` for the user to paste into Gmail. Such a message is "Draft ready", never "Sent", until the user says they sent it.
- **Exa, Firecrawl** (and the optional Apify and gtm-api) come with this plugin; sign in where asked.
- **HiringCafe, GullyHire, Workfinds** (free job sites, no sign-in) come with this plugin too. If one is missing or off, go on without it.
- **Apify** here is ready as it comes; no custom connector is needed.

## Turn on the safety check
In VS Code open **Agent Customizations > Plugins**; JOBSOR must be on. Then start a new chat. In the Copilot CLI: `copilot plugin list`. Python 3 must
be there (`python3 --version`). A company or college account may have hooks switched off; then it stays off and JOBSOR keeps drafts. On Windows this
check is not tested, so expect drafts there.

## Schedule
VS Code can run it every hour: open **Automations**, pick **JOBSOR round** under **Templates from Plugins**, look at it, tick **Enabled** and save. Tell
the user: keep the computer on and VS Code open, and look at the first runs. Only a local automation, never a GitHub cloud one: the user's files and
the safety check are not there. In the Copilot CLI there is no schedule: the user says "run the JOBSOR round".

## Update
VS Code: download the new `jobsor-copilot.zip`, replace the old `jobsor` folder with the new one, and open VS Code again. Copilot CLI: `copilot plugin update jobsor`. Then start a new chat.
