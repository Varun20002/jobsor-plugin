# JOBSOR

JOBSOR is a plugin for people looking for a job in India. It is made for Claude. There are also versions for ChatGPT, Google Antigravity, Cursor, GitHub Copilot, OpenClaw, Grok Bot and Manus.

When you apply on a portal, your resume goes into a pile with hundreds of others. A mail to the right person in the company has a better chance of being read. But finding that person, getting their email, writing to them and then remembering to follow up takes hours for every job. JOBSOR does this work for you.

You give it your resume once. After that it runs every hour from 9 AM to midnight. It finds new jobs, finds whom to write to, sends a short mail from your own Gmail with your resume, and follows up.

**It works even when your laptop is closed.**

Current version: **0.2.65**. It is free and open source (MIT licence).

## What it does in every round

1. **Finds jobs.** It reads the job alert mails you already get (LinkedIn, Naukri, Indeed, Instahyre, Hirist, Cutshort and others), and also looks at hiring posts on LinkedIn and X and the career pages of companies you name. Each job gets a match score out of 100 against your resume. Jobs which are old, in the wrong city or too senior for you are left out.
2. **Finds the right person.** This can be the hiring manager, founder, recruiter or someone in the team.
3. **Finds their email.** It checks the address before using it, wherever a check is possible. If an address is only a guess, the tracker clearly says so.
4. **Makes your resume for that job.** One page, in PDF. It only picks and arranges lines from your own resume. It does not write new ones.
5. **Writes and sends the mail.** It goes from your Gmail. If you don't want it to send by itself, choose drafts and send them yourself.
6. **Follows up.** On day 1, day 2 and day 4 after the first mail. If anyone from the company replies, it stops the other mails to that company.
7. **Tells you what happened.** You get a short report after each round.

If someone replies to you, JOBSOR keeps a draft reply ready and you send it. There is one exception. If they point you to another person, JOBSOR thanks them or asks for that person's email on its own.

## Whom it writes to, and what it says

| Person | When | What the mail says |
|---|---|---|
| Hiring manager or founder | We know they are hiring for this job | Picks one problem from the job post, shares one result of yours that fits, says where you would start, and asks for 15 minutes |
| Likely manager | We could not confirm who is hiring, but this person is senior in the same team | Same mail, but also asks who the right person is |
| Recruiter | They hire for this type of role | The job, 2 to 4 points on why you fit, and your resume |
| Someone in the team | Startup, and we don't know the hiring manager | Asks for the name and email of the right person or HR |
| Referrer | Big company, or a startup where we already know the hiring manager | Asks for a referral, and says it is fine if they can't |

If someone replies with a name but no email, JOBSOR asks them for it once. If there is no answer in 3 days, it tries to find the address itself.

## LinkedIn (optional)

JOBSOR works fine with only email. If you want LinkedIn also, connect **gtm-api**. Then it will send connection requests, but only a few:

- Only for the top 3 jobs of the day.
- Only to hiring managers, founders and team members it is quite sure about.
- Not more than 5 requests and 10 messages in a day.

Once they accept, it waits for about 4 hours and sends a short message. If they don't accept in 3 days, it takes back the request and sends an email instead. It does not write to the same person on LinkedIn and email at the same time.

**Please note:** LinkedIn does not allow automation, so there is a small risk to your account. If you are not okay with that, don't connect it.

## How to install

**On claude.ai (better option, as it runs even when your laptop is off)**

1. Download `jobsor.zip` from the [latest release](https://github.com/Varun20002/jobsor-plugin/releases/latest).
2. In claude.ai, go to **Customize > Plugins > Upload** and select the zip.

**On Claude Code**

```
/plugin marketplace add Varun20002/jobsor-plugin
```
```
/plugin install jobsor@jobsor
```

**On ChatGPT, Antigravity, Cursor, GitHub Copilot, OpenClaw, Grok Bot or Manus:** see [the steps below](#other-apps).

## How to set it up

These steps are for Claude.


1. Connect Gmail in claude.ai from **Settings > Connectors > Gmail**.
2. Open JOBSOR in your plugins, go to its **Connectors** tab, and connect **Exa** and **Firecrawl**. Both are free to start with.
3. Type `/jobsor:start`. It will tell you if something is not connected.
4. Type `/jobsor:setup` and attach your resume. It will show you the facts, roles and cities it picked up. Check them properly, because your mails will use only these facts. Reply "ok", or tell it what to change.

That's it. It starts the first round by itself.

By default JOBSOR **sends** the mails. If you want to read them first, say "drafts" during setup. We suggest you read the first few mails in any case.

## How to update

**On claude.ai:** remove JOBSOR from your plugins, upload the new zip, and start a new chat. Otherwise it may keep using the old copy.

**On Claude Code:**

```
/plugin marketplace update jobsor
```

After that, type `/jobsor:update` once. Your profile and tracker stay as they are.

## Connectors

You need the first three. The rest are up to you.

| Connector | What it is for |
|---|---|
| **Gmail** (needed) | Reads job alerts and replies, sends your mails |
| **Exa** (needed) | Searches the web for jobs and people |
| **Firecrawl** (needed) | Reads job pages and public hiring posts |
| Hunter | Finds and checks emails. The free plan is enough to start |
| Apify | Gets more jobs from LinkedIn. Costs about $0.20 a day at most, on your own Apify account. See the steps below |
| Indeed | Gets jobs from Indeed |
| Vibe Prospecting | Backup for when your Hunter credits get over |
| gtm-api | Sends LinkedIn requests and messages |

### How to connect Apify

This is optional. It brings you more jobs from LinkedIn. It takes about 5 minutes, and you have to do it only once.

Claude already has an Apify connector in its list, but please don't use that one, as it cannot search LinkedIn jobs. Add your own like this:

1. Go to [apify.com](https://apify.com) and make a free account.
2. Open [claude.ai](https://claude.ai) and go to **Settings > Connectors**.
3. Click **Add custom connector**.
4. In **Name**, type `Apify JOBSOR`.
5. In **URL**, copy and paste this full address:

   ```
   https://mcp.apify.com?tools=actors,storage,apify/web-fetch,curious_coder/linkedin-jobs-scraper
   ```

6. If you see boxes for OAuth, leave them empty. Click **Add**.
7. Now click **Connect** next to it, sign in with your Apify account, and allow access.
8. Go to your JOBSOR chat, click the **+** button, open **Connectors**, and switch on **Apify JOBSOR**.

To check if it is working, type "is Apify ready for JOBSOR?" in the chat. If it is, JOBSOR will search LinkedIn jobs through it once every morning.

## Other apps

If you already use one of these, you can use JOBSOR there. These versions are new and we have not run them fully with real accounts yet. So please start with drafts, and read the first few mails before they go. If you have Claude, use that.

| App | Runs on its own | Laptop closed | Mails |
|---|---|---|---|
| [ChatGPT desktop app](#chatgpt) | Yes, every hour | No | Sends, but may ask you before each one |
| [Google Antigravity](#google-antigravity) | Yes, every hour | No | Sends if its Gmail can send, else drafts |
| [Cursor](#cursor) | No, you start it | No | Drafts, and only if you have a Gmail connector |
| [GitHub Copilot in VS Code](#github-copilot-in-vs-code) | Yes, every hour | No | Sends if you add a Gmail connector, else text you can paste |
| [OpenClaw](#openclaw) | Yes, every hour | No, the computer where OpenClaw runs must be on | Sends if you add a Gmail connector, else text you can paste |
| [Grok Bot](#grok-bot) | Yes | Yes | Drafts only. You send them from Gmail |
| [Manus](#manus) | Yes | Yes | Drafts only. You send them from Gmail |

Before you start:

- Run JOBSOR in only one app. If two apps run it, the same person may get your mail twice.
- Grok Bot and Manus work in the browser, so nothing is needed on your computer. For all the others you need a Mac. On Windows, expect drafts only.
- For the others you also need Python 3. To check, open **Terminal**, type `python3 --version` and press Enter. If it shows a number like 3.12, you are fine. If not, install it from [python.org](https://www.python.org/downloads/).

### ChatGPT

1. Install the ChatGPT desktop app and sign in.
2. Open **Terminal** on your Mac. Copy this line, paste it and press Enter:

   ```bash
   /Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex plugin marketplace add Varun20002/jobsor-plugin
   ```

3. Then this one:

   ```bash
   /Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex plugin add jobsor@jobsor
   ```

4. Close ChatGPT fully and open it again. Go to **Plugins** and check that JOBSOR is there.
5. In **Plugins**, also install **Gmail** and sign in.
6. Go to **Settings > Hooks** and trust the one from JOBSOR. This is the check which stops wrong mails, like a mail without your resume. If you skip this step, JOBSOR will only make drafts.
7. Start a new chat and type "start JOBSOR". Then type "set up JOBSOR" and attach your resume.

### Google Antigravity

1. Install the Antigravity app and sign in.
2. Download `jobsor-antigravity.zip` from the [latest release](https://github.com/Varun20002/jobsor-plugin/releases/latest) and double-click it. You will get a folder named `jobsor`.
3. In Finder, press **Cmd + Shift + G**, paste `~/.gemini/config` and press Enter.
4. Open the `plugins` folder there. If there is no such folder, make one. Put the `jobsor` folder inside it.
5. Close Antigravity fully and open it again. Go to **Plugins > Installed** and check that JOBSOR is on.
6. Go to **Plugins > Marketplace**, add **Gmail** and sign in.
7. Start a new chat and type "start JOBSOR". Then type "set up JOBSOR" and attach your resume.
8. When it makes the hourly automation, say yes to the test run and allow what JOBSOR asks for. Then open the **Automations** tab and switch it on. New ones are off at first.

### Cursor

1. Download `jobsor-cursor.zip` from the [latest release](https://github.com/Varun20002/jobsor-plugin/releases/latest) and double-click it. You will get a folder named `jobsor`.
2. In Finder, press **Cmd + Shift + G**, paste `~/.cursor` and press Enter.
3. Open the `plugins` folder, then the `local` folder inside it. Make them if they are not there. Put the `jobsor` folder inside `local`.
4. Close Cursor fully and open it again. Go to **Customize** and check that JOBSOR is there.
5. Start a new chat and type "start JOBSOR". Then type "set up JOBSOR" and attach your resume.
6. Type "run the JOBSOR round" whenever you want a round.

### GitHub Copilot in VS Code

1. Install VS Code and sign in to GitHub Copilot.
2. Download `jobsor-copilot.zip` from the [latest release](https://github.com/Varun20002/jobsor-plugin/releases/latest) and double-click it. You will get a folder named `jobsor`. Move it to **Documents** and keep it there.
3. Click the folder once and press **Option + Cmd + C**. This copies its location.
4. In VS Code, press **Cmd + Shift + P**, type "Install Plugin from Source" and press Enter. Paste the location and press Enter.
5. Start a new chat and type "start JOBSOR". Then type "set up JOBSOR" and attach your resume.
6. To run it every hour, open **Automations**, choose **JOBSOR round** under **Templates from Plugins**, tick **Enabled** and save. Keep VS Code open.

Copilot has no Gmail of its own. If you do nothing, JOBSOR saves each message as a text file and you paste it in Gmail. If you want proper drafts and sending, ask JOBSOR "help me add Gmail". It takes around 15 minutes, one time.

### OpenClaw

1. You need OpenClaw already running on your computer. If you have an old version, type `openclaw update` in Terminal first.
2. Download `jobsor-openclaw.zip` from the [latest release](https://github.com/Varun20002/jobsor-plugin/releases/latest). Keep it in **Downloads**.
3. Open **Terminal**, paste this line and press Enter:

   ```bash
   openclaw plugins install ~/Downloads/jobsor-openclaw.zip
   ```

   If it says there is no such file, your browser has already opened the zip. Then use `~/Downloads/jobsor` in place of `~/Downloads/jobsor-openclaw.zip`.
4. Then this one:

   ```bash
   openclaw gateway restart
   ```

5. Start a new chat with OpenClaw and type "start JOBSOR". Then type "set up JOBSOR" and send your resume.

If you talk to OpenClaw on WhatsApp or Telegram, you can ask it to send you the JOBSOR report there. Gmail is the same as in Copilot: ask JOBSOR "help me add Gmail".

### Grok Bot

1. Open Grok Bot. It comes with some paid Grok plans.
2. Click **Connect apps**, find **Gmail** and sign in.
3. In **Connect apps**, choose **Add a custom connector**, then **Remote HTTPS**. Add this link: `https://mcp.exa.ai/mcp`. Do it once more with this link: `https://mcp.firecrawl.dev/v2/mcp-search`.
4. Send this message to your Bot:

   ```
   Download https://github.com/Varun20002/jobsor-plugin/releases/latest/download/jobsor-grokbot.zip, unzip it in the shared workspace, and save it as a private skill called jobsor. Keep all the files.
   ```

5. Type "start JOBSOR". Then type "set up JOBSOR" and attach your resume.
6. When it asks how often to run, start with three times a day. Every run uses some of your plan.

### Manus

1. Download `jobsor-manus.zip` from the [latest release](https://github.com/Varun20002/jobsor-plugin/releases/latest). Don't open it. If your browser opened it already, you will see a folder named `jobsor`. You can upload that folder.
2. In Manus, open **Skills**, click **+ Add**, choose **Upload a skill** and select the file.
3. Open **Connectors**, add **Gmail** and **Google Workspace**, and sign in. Your profile and tracker will be kept in your Google Drive.
4. Start a new task and type "/jobsor set up JOBSOR". Attach your resume.
5. To run it daily, open **Automations**, click **Create** and choose **Schedule**. JOBSOR will give you the text to paste.

Every run uses Manus credits. See what the first run costs before you make it daily.

### Good to know for all these apps

Connect **Exa** and **Firecrawl** when JOBSOR asks. In the apps which run on your computer, your profile and tracker are kept in a folder named `JOBSOR` in your home folder.

**To update on ChatGPT,** paste these two lines in Terminal, one after the other. Then trust the hook again and start a new chat:

```bash
/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex plugin marketplace upgrade jobsor
```
```bash
/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex plugin add jobsor@jobsor
```

**To update on Antigravity, Cursor or Copilot,** download the new zip, replace the old `jobsor` folder with the new one, and open the app again.

**To update on OpenClaw, Grok Bot or Manus,** type "update JOBSOR" and it will tell you the steps.

## Commands

You can talk to it normally, like "find jobs", "who is the hiring manager for this job" or "check my replies". Or use these:

| Command | What it does |
|---|---|
| `/jobsor:start` | Checks your connectors |
| `/jobsor:setup` | Makes or changes your profile |
| `/jobsor:round` | Runs one full round now |
| `/jobsor:find-jobs` | Finds new jobs. You can also paste a job link, a post or a screenshot |
| `/jobsor:route` | Tells you if it is a startup, MNC or agency, and whom to contact |
| `/jobsor:find-people` | Finds people for a job |
| `/jobsor:find-email` | Finds one person's email |
| `/jobsor:resume` | Makes your resume for one job |
| `/jobsor:write` | Writes a message |
| `/jobsor:send` | Sends your messages or makes drafts |
| `/jobsor:update` | Finishes an update |

## Limits

- Not more than 100 mails in a day. You can keep it lower.
- Nothing goes out between midnight and 9 AM, India time.
- It uses only the facts you confirmed. It should not make up anything about you.
- It never opens LinkedIn in your browser.

## Your data

JOBSOR has no server, and nothing comes to us. Your profile and tracker stay in your Claude account or your Google Drive. If you use another app, they stay on your computer, or in Grok Bot's own workspace. Your mails stay in your Gmail. The tracker does not store what is written in your mails.

To search, it sends things like a company name, a role or a person's name to Exa and Firecrawl. Other connectors get only what they need for their work, and only if you connect them.

## For developers

The plugin is in `plugins/jobsor`. Each command has its own folder inside `skills/`. The folders in `editions/` are the versions for other apps. Don't edit them by hand: change `plugins/jobsor` or `tools/editions`, then run `python3 -B tools/build_editions.py` and `python3 -B tools/test_editions.py`. Rules which should not be left to the AI, like sending hours, daily limits and message checks, are Python and shell scripts.

To run the tests, go to `plugins/jobsor` and run each of these:

```bash
python3 -I skills/round/scripts/test_jobsor.py
```
```bash
python3 -I skills/send/scripts/test_check_message.py
```
```bash
python3 -I skills/find-people/scripts/test_fit.py
```
```bash
python3 -I scripts/test_linkedin_guard.py
```

More details are in [CLAUDE.md](CLAUDE.md) (how we work and release), [docs/HANDOVER.md](docs/HANDOVER.md) (current status and known problems) and [docs/DECISIONS.md](docs/DECISIONS.md) (what we decided and why).

## Licence

[MIT](LICENSE)
