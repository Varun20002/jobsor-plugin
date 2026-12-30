
## Connect
- **Gmail:** in Antigravity open **Plugins > Marketplace**, find **Gmail**, click **+** and sign in. If its tools can search, draft and send, that is
  all. If it cannot send, JOBSOR still works with drafts. For sending, the user can add Google's own Gmail connector: follow
  https://developers.google.com/workspace/guides/configure-mcp-servers ("Quick setup for personal use", callback address
  `https://antigravity.google/oauth-callback`, server address `https://gmailmcp.googleapis.com/mcp/v1`). The user types the client id and secret
  into Antigravity's own form; never ask for them in the chat.
- **Exa, Firecrawl** (and the optional Apify and gtm-api) come with this plugin: **Settings > MCP servers**, then sign in where asked.
- **Apify** here is ready as it comes; no custom connector is needed.

## Turn on the safety check
**Plugins > Installed > JOBSOR** must be on, then start a new conversation. If it still says off, Python 3 may be missing on the computer
(`python3 --version`). On Windows this check is not tested, so expect drafts there.

## Schedule
Make an hourly local automation with `/automation`: name "JOBSOR round", every hour, time zone Asia/Kolkata, text `Run the JOBSOR round. Files: <full path of
the JOBSOR folder>.` Then tell the user three things: say yes to the **test run** (an unattended run refuses anything not allowed in the
test), switch the automation **on** in the **Automations** tab (new ones start paused), and keep the computer on with Antigravity open.
In that test run, ask only for what JOBSOR uses: its folder, python3 on this plugin's scripts, and the Gmail, Exa and Firecrawl tools.

**Antigravity on the web or phone (Remote Agents)** runs in Google's cloud. This plugin, its connectors and its safety check are not there:
never send from it.

## Update
Download the new `jobsor-antigravity.zip`, replace the old `jobsor` folder with the new one, and start a new conversation.
