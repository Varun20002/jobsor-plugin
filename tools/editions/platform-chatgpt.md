
## Connect
- **Gmail:** in the ChatGPT desktop app open **Plugins**, install **Gmail**, and sign in.
- **Exa, Firecrawl** (and the optional Apify and gtm-api) come with this plugin; sign in when ChatGPT asks, or in **Settings > MCP servers**.
- **Apify** here is ready as it comes; no custom connector is needed.

## Turn on the safety check
ChatGPT runs a plugin's check only after the user has trusted it: **Settings > Hooks** (or **Review hooks** near the message box), then trust
JOBSOR's check and start a new chat. In the Codex terminal, type `/hooks`. After every JOBSOR update it must be trusted again.
On Windows this check is not tested, so expect drafts there.

## Schedule
Ask ChatGPT to make a scheduled task in this app: name "JOBSOR round", every hour, in the JOBSOR folder, text `Run the JOBSOR round. Files: <full path of
the JOBSOR folder>.` Tell the user: keep the computer on and the ChatGPT app open, and look at the first few runs under **Scheduled**. If Gmail
refuses to send in a scheduled run because it needs the user's OK, leave a draft and carry on; never look for a way around the OK.

**ChatGPT on the web or phone:** the safety check does not run there and this computer's files are not there: never send from it.

## Update
In the Codex terminal: `codex plugin marketplace upgrade jobsor`, then `codex plugin add jobsor@jobsor`. Trust the check again, and start a new chat.
