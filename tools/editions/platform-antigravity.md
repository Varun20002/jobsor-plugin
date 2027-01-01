## Gmail here is a command
Antigravity's own Gmail plugin is the terminal command `gmail`, not a connector tool. Read its skill page (`gmail`) once per run. The word `readonly` or `mutate` always comes first;
without it Antigravity refuses the command ("not covered by the plugin's permission policy"):
- Search: `gmail readonly search "newer_than:3d from:naukri.com" --max 20`. Read: `gmail readonly get <message id>`. Threads: `gmail readonly get-thread <id>`.
- Draft: write the text to a file first, then `gmail mutate create-draft --to <address> --subject "<subject>" --body-file <full path> --file <full path of the PDF>`. Delete an old draft: `gmail mutate delete-draft <draft id>`.
- Send (only when "guard: on", right after `can-send` says ok): `gmail mutate send-with-attachment --to <address> --subject "<subject>" --body-file <full path> --file <full path of the PDF>`.
  Follow-up in the thread: `gmail mutate reply --message <message id> --to <address> --body-file <full path>`. Never `send-draft`.
- Run each as one plain command of its own: no `cd`, `&&`, `|`, variables or scripts around it. JOBSOR's safety check reads it and refuses one it cannot read.
- "violates the current security policy ... gmail.draft(...)" or "gmail.send(...)": ask the user for that permission as the `gmail` page says (`ask_custom_permission`), then try once more. A no: save the
  message as a text file in `JOBSOR/drafts/` and say so.
- In a scheduled (unattended) run Antigravity's Gmail can refuse every send and allow only drafts. Then leave Gmail drafts; the user sends them, or says "run the JOBSOR round" and you send them in that chat.


## Connect
- **Gmail:** in Antigravity open **Plugins > Marketplace**, find **Gmail**, click **+**, sign in and allow full access (read-only cannot make drafts).
- **Exa, Firecrawl** (and the optional Apify and gtm-api) come with this plugin: **Settings > MCP servers**, then sign in where asked.
- **HiringCafe, GullyHire, Workfinds** (free job sites, no sign-in) come with this plugin too. If one is missing or off, go on without it.
- **Apify** here is ready as it comes; no custom connector is needed.

## Start in the JOBSOR folder
Antigravity lets its commands write only in the project folder. So the user's JOBSOR folder must be the **project folder** of the conversation (and of the automation): if it is not, ask the user to start a
new conversation, choose "This Computer" and pick the JOBSOR folder (make it first if it is new). Run every command from that folder. JOBSOR keeps its own small notes in `.jobsor` inside it; never edit them.
The safety check's `ready` command is answered by the check itself: a "refused" answer that starts with "guard: on" means it is on.

## Turn on the safety check
**Plugins > Installed > JOBSOR** must be on, then start a new conversation. If it still says off, Python 3 may be missing on the computer
(`python3 --version`). On Windows this check is not tested, so expect drafts there.

## Schedule
Make an hourly local automation with `/automation` in the JOBSOR project folder: name "JOBSOR round", every hour, time zone Asia/Kolkata, text `Run the JOBSOR round. Files: <full path of
the JOBSOR folder>.` Then tell the user three things: say yes to the **test run** (an unattended run refuses anything not allowed in the
test), switch the automation **on** in the **Automations** tab (new ones start paused), and keep the computer on with Antigravity open.
In that test run, ask only for what JOBSOR uses: its folder, python3 on this plugin's scripts, and the Gmail, Exa, Firecrawl, HiringCafe,
GullyHire and Workfinds tools (and Apify or gtm-api if the user has them on).

**Antigravity on the website (Remote Agents)** runs on Google's cloud computers and does not load this plugin: no skills, no connections and no safety check. Never
send from it; tell the user to use the app.

## Update
The user can ask you to do it: "update JOBSOR from https://github.com/Varun20002/jobsor-plugin". Download
`https://github.com/Varun20002/jobsor-plugin/releases/latest/download/jobsor-antigravity.zip` into a new temporary folder, unzip it, and replace only
`~/.gemini/config/plugins/jobsor` with the `jobsor` folder from it. The user's own JOBSOR folder is never touched. Then they start a new conversation.
