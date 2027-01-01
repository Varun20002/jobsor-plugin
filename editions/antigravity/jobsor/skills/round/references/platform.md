# JOBSOR in Antigravity

Read this once per run, before anything else. JOBSOR was first made for Claude; this page says how the same work is done in Antigravity. **Where it
differs from another JOBSOR page, this page is right.**

## Starting a skill
The user can say it in words: "start JOBSOR", "set up JOBSOR", "run the JOBSOR round", "find jobs", "check my replies". A `/jobsor:name` written
anywhere in these pages means the skill called `name`: open its SKILL.md and follow it. Helper agents (people-finder, researcher) are not
included: do that work yourself, one job after another.

## Safety check before any send
First make one read call with the Gmail connector (a round starts with one anyway: the search for replies). Then run `python3 -I <this plugin's folder>/scripts/host_hook.py antigravity ready`.
- "guard: on": sending works as the send skill says.
- "guard: off": **do not send anything in this run, on Gmail or LinkedIn.** Leave every message as a Gmail draft with the resume attached, and
  say once in the report: "JOBSOR's safety check is not on in Antigravity, so I kept drafts." Then give the fix in "Turn on the safety check" below.
Never write or change the file this command reads. Send only with a Gmail connector's send tool, never through a terminal command (unless this page has a part "Gmail here is a command"), a
browser page or a script. If the Gmail connector has no send tool, or no way to attach a file, keep drafts and say so once.
The check at the end of a round (that all due sources ran) does not exist here: before the report, go through the plan's `due` list yourself.
An address a checker called invalid is not caught by code here: look at the check's result again before each send.

## Files
Keep the profile and the tracker in the user's home folder, in `JOBSOR/`:
- `profile.md`: the layout in the setup skill's `references/profile-template.md`.
- `tracker/`: one CSV file per tab (`Jobs.csv`, `People.csv`, `Messages.csv`, `Seen.csv`, `Log.csv`), first row = the exact column names in the setup
  skill's `references/tracker-columns.md`. Read and write them with Python's `csv` module, UTF-8. Before each write, copy the file to
  `tracker/backup/`. Write a changed file to a new name first, then rename it over the old one, so a stopped run never leaves half a file.
- `resumes/`: the PDFs.
If the user already has a JOBSOR profile and tracker from another app, ask for them once instead of making new ones. **Only one app may run the
hourly round**, or people get the same mail twice: ask "Is JOBSOR already running in another app?" during setup, and if yes, do not make a schedule here.

## If Exa or Firecrawl is not connected
Use Antigravity's own web search and page reading for the same step, with the same rules (never open linkedin.com, never get past a robot check).
Say once in the report which one is missing.

## Indeed
Its connector is made for Claude, so it does not come with this version. Skip it, and leave "indeed" out of the plan's sources, unless the user has
connected an Indeed connector here themselves. Indeed's alert mails are still read.

## Attach the resume
Give the PDF in the send or draft tool's attachment field, in the form that tool asks for (a file path, or the file's base64 content with the
file name and type `application/pdf`). Check the answer shows the file. No attachment field: make the draft without it, tell the user the
PDF's path, and never write that a file is attached to a mail you send.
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
