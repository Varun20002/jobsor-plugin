
## Connect
- **Gmail:** in the ChatGPT desktop app open **Plugins**, install **Gmail**, and sign in.
- **Exa, Firecrawl** (and the optional Apify and gtm-api) come with this plugin; sign in when ChatGPT asks, or in **Settings > MCP servers**.
- **HiringCafe, GullyHire, Workfinds** (free job sites, no sign-in) come with this plugin too. If one is missing or off, go on without it.
- **Apify** here is ready as it comes; no custom connector is needed.

## Turn on the safety check
ChatGPT runs a plugin's check only after the user has trusted it: **Settings > Hooks** (or **Review hooks** near the message box), then trust
JOBSOR's check and start a new chat. In the Codex terminal, type `/hooks`. After every JOBSOR update it must be trusted again.
On Windows this check is not tested, so expect drafts there.

## Schedule
Ask ChatGPT to make a scheduled task in this app: name "JOBSOR round", every hour, in the JOBSOR folder, text `Run the JOBSOR round. Files: <full path of
the JOBSOR folder>.` Tell the user: keep the computer on and the ChatGPT app open, and look at the first few runs under **Scheduled**. If Gmail
refuses to send in a scheduled run because it needs the user's OK, leave a draft and carry on; never look for a way around the OK.

**ChatGPT on the website:** JOBSOR works there, with limits. The safety check does not run, so never send from it: drafts only. The connectors inside
this plugin cannot be called in a chat there. The user adds the same ones from ChatGPT's own list instead: **Plugins**, search the name, press **+**:
**Gmail**, **Exa** and **Firecrawl** (each asks for a sign-in), **HiringCafe Job Search** and **workfinds.app** (one click, no sign-in). GullyHire is not in that list:
go on without it. HiringCafe's tools have longer names there: `search_hiringcafe_jobs` is `search_jobs` and `get_hiringcafe_job_details` is `get_job_details`.
Use the built-in web search only in place of one that is not connected, and say so in the report. The user's JOBSOR folder on their computer is not there: keep the files in the chat's own storage and give the user a zip of them at
the end. The phone app is not tested.

## Update
In the desktop app, in the Codex terminal: `codex plugin marketplace upgrade jobsor`, then `codex plugin add jobsor@jobsor`. Trust the check again, and
start a new chat.
On the website these commands do not work. There: open **Plugins**, open JOBSOR, press **⋯**, choose **Edit with ChatGPT**, and send: "Replace every file with the
newest ones from the folder editions/chatgpt/jobsor in https://github.com/Varun20002/jobsor-plugin, exactly as they are." Then start a new chat.
