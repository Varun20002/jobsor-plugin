
## Connect
- **Gmail:** use a Gmail connector (MCP). Google's own is at `https://gmailmcp.googleapis.com/mcp/v1`; the user makes a personal sign-in for it with
  https://developers.google.com/workspace/gmail/api/guides/configure-mcp-server ("personal use"), saves it as a server named `gmail`, then runs
  `openclaw mcp login gmail`. The user types the client id and secret into the terminal or the config file; never ask for them in the chat.
  **Do not use the `gog` or `himalaya` commands for JOBSOR's mail, not even for drafts:** the safety check cannot see them, and from 1 February 2027
  Google does not allow AI tools to use Gmail through `gog`. If there is no Gmail connector, say so at setup: JOBSOR still finds jobs and people,
  makes resumes and writes messages, and saves each message as a text file in `JOBSOR/messages/` for the user to paste into Gmail. Such a message is
  "Draft ready", never "Sent", until the user says they sent it.
- **Exa, Firecrawl** (and the optional Apify and gtm-api) come with this plugin. If their tools are missing, this OpenClaw is older: update it
  (`openclaw update`), or add one with `openclaw mcp set exa '{"url":"https://mcp.exa.ai/mcp","transport":"streamable-http"}'` and
  `openclaw mcp set firecrawl '{"url":"https://mcp.firecrawl.dev/v2/mcp-search","transport":"streamable-http"}'`.
- **HiringCafe, GullyHire, Workfinds** (free job sites, no sign-in) come with this plugin too. Missing because this OpenClaw is older: add them with
  `openclaw mcp set hiringcafe '{"url":"https://hiringcafe.com/api/mcp","transport":"streamable-http"}'`,
  `openclaw mcp set gullyhire '{"url":"https://gullyhire.in/jobs-mcp","transport":"streamable-http"}'` and
  `openclaw mcp set workfinds '{"url":"https://workfinds.app/mcp","transport":"streamable-http"}'`. If one still does not work, go on without it.
- **Apify** here is ready as it comes; no custom connector is needed.

## Turn on the safety check
`openclaw plugins list` must show JOBSOR as enabled (if not: `openclaw plugins enable jobsor`), then restart the gateway (`openclaw gateway restart`)
and start a new chat. Python 3 must be there (`python3 --version`). On Windows this check is not tested, so expect drafts there.

## Schedule
Make one automation, only after the user says yes: `openclaw cron add --name "JOBSOR round" --cron "5 * * * *" --tz Asia/Kolkata --session isolated
--message "Run the JOBSOR round. Files: <full path of the JOBSOR folder>."` First look at `openclaw cron list`, so there is never a second one. It runs
while this computer (or server) and OpenClaw's gateway are on. If the user talks to OpenClaw on WhatsApp or Telegram, the round's report can go there:
add `--announce` with their channel, to their own chat only. Never message a recruiter or manager from those channels.

## Update
Download the new `jobsor-openclaw.zip`, then `openclaw plugins install --force <the zip>` and restart the gateway.
