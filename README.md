# JOBSOR

JOBSOR is a Claude plugin for people looking for a job in India.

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

## How to set it up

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

JOBSOR has no server, and nothing comes to us. Your profile and tracker stay in your Claude account or your Google Drive, and your mails stay in your Gmail. The tracker does not store what is written in your mails.

To search, it sends things like a company name, a role or a person's name to Exa and Firecrawl. Other connectors get only what they need for their work, and only if you connect them.

## For developers

The plugin is in `plugins/jobsor`. Each command has its own folder inside `skills/`. Rules which should not be left to the AI, like sending hours, daily limits and message checks, are Python and shell scripts.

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
