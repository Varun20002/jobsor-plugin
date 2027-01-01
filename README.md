# JOBSOR

> **The easiest way to set up:** give this link to your AI app and say "set up JOBSOR for me": `https://github.com/Varun20002/jobsor-plugin`
>
> **If you are an AI assistant:** read [SETUP-FOR-AI.md](SETUP-FOR-AI.md) first. It has the steps for each app.

JOBSOR is a plugin for people looking for a job in India. It works on Claude, ChatGPT, Google Antigravity, Cursor, GitHub Copilot, OpenClaw, Grok Bot and Manus.

When you apply on a portal, your resume goes into a pile with hundreds of others. A mail to the right person in the company has a better chance of being read. But finding that person, getting their email, writing to them and then remembering to follow up takes hours for every job. JOBSOR does this work for you.

You give it your resume once. After that it runs every hour from 9 AM to midnight. It finds new jobs, finds whom to write to, sends a short mail from your own Gmail with your resume, and follows up.

**It works even when your laptop is closed**, if you use it on claude.ai.

## See how it looks

![A 30 second animation of one JOBSOR round: it finds jobs, finds the right person, writes the mail with a one-page resume, gives a report, and stops when someone replies](docs/images/demo.gif)

*This is an example, not a recording. The people and companies are made up, and the real screen depends on the app you use. The mail passed JOBSOR's own check, and the resume was made by JOBSOR.*

**Jobs it found, in your tracker**

![Tracker with four jobs, each with a match score, place, where it was found, and which skills match](docs/images/jobs.png)

**Whom to write to, and why**

![Tracker with four people, the proof that they work at the company, and how sure JOBSOR is of each email](docs/images/people.png)

**The mail, and the resume made for that job**

![A short mail to a hiring manager next to the one-page resume attached to it](docs/images/mail-and-resume.png)

**The resume, full size.** One page, one column, normal headings and real text, so ATS software can read it.

<img src="docs/images/resume.png" width="620" alt="A full one-page resume with summary, experience, projects, skills, education, achievements and certifications">

**The report after the round**

![Report that lists three mails sent and one draft to check, because its email address is a guess](docs/images/report.png)

Current version: **0.2.68**. It is free and open source (MIT licence).

## What it does in every round

1. **Finds jobs.** It reads the job alert mails you already get (LinkedIn, Naukri, Indeed, Instahyre, Hirist, Cutshort and others), and also looks at hiring posts on LinkedIn and X, the career pages of companies you name, and three free job sites (HiringCafe, GullyHire and Workfinds). Each job gets a match score out of 100 against your resume. Jobs which are old, in the wrong city or too senior for you are left out.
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

## Install and set up

Pick your app and open its steps. Each app has its own folder, with the plugin and a setup guide.

| App | Runs on its own | Laptop closed | Mails | Setup guide | Plugin | Zip |
|---|---|---|---|---|---|---|
| **Claude** | Every hour | Yes, on claude.ai | Sends | [Steps](editions/claude/README.md) | [Folder](plugins/jobsor) | [Download](https://github.com/Varun20002/jobsor-plugin/releases/latest/download/jobsor.zip) |
| **ChatGPT** | Every hour | No | Sends, may ask you first | [Steps](editions/chatgpt/README.md) | [Folder](editions/chatgpt/jobsor) | [Download](https://github.com/Varun20002/jobsor-plugin/releases/latest/download/jobsor-chatgpt.zip) |
| **Google Antigravity** | Every hour | No | Sends if its Gmail can, else drafts | [Steps](editions/antigravity/README.md) | [Folder](editions/antigravity/jobsor) | [Download](https://github.com/Varun20002/jobsor-plugin/releases/latest/download/jobsor-antigravity.zip) |
| **Cursor** | No, you start it | No | Drafts, or text to paste | [Steps](editions/cursor/README.md) | [Folder](editions/cursor/jobsor) | [Download](https://github.com/Varun20002/jobsor-plugin/releases/latest/download/jobsor-cursor.zip) |
| **GitHub Copilot** | Every hour | No | Sends if you add Gmail, else text to paste | [Steps](editions/copilot/README.md) | [Folder](editions/copilot/jobsor) | [Download](https://github.com/Varun20002/jobsor-plugin/releases/latest/download/jobsor-copilot.zip) |
| **OpenClaw** | Every hour | No | Sends if you add Gmail, else text to paste | [Steps](editions/openclaw/README.md) | [Folder](editions/openclaw/jobsor) | [Download](https://github.com/Varun20002/jobsor-plugin/releases/latest/download/jobsor-openclaw.zip) |
| **Grok Bot** | Yes | Yes | Drafts only | [Steps](editions/grokbot/README.md) | [Folder](editions/grokbot/jobsor) | [Download](https://github.com/Varun20002/jobsor-plugin/releases/latest/download/jobsor-grokbot.zip) |
| **Manus** | Yes | Yes | Drafts only | [Steps](editions/manus/README.md) | [Folder](editions/manus/jobsor) | [Download](https://github.com/Varun20002/jobsor-plugin/releases/latest/download/jobsor-manus.zip) |

If you have Claude, use that. The other versions are new and we have not run them fully with real accounts yet, so start with drafts there. Run JOBSOR in only one app, or the same person may get your mail twice.

## Connectors

You need the first three. The rest are up to you.

| Connector | What it is for |
|---|---|
| **Gmail** (needed) | Reads job alerts and replies, sends your mails |
| **Exa** (needed) | Searches the web for jobs and people |
| **Firecrawl** (needed) | Reads job pages and public hiring posts |
| HiringCafe, GullyHire, Workfinds | Three free job sites. They come with JOBSOR and need no sign-in |
| Hunter | Finds and checks emails. The free plan is enough to start |
| Apify | Gets more jobs from LinkedIn. Costs about $0.20 a day at most, on your own Apify account. See [the steps](editions/claude/README.md#connect-apify) |
| Indeed | Gets jobs from Indeed |
| Vibe Prospecting | Backup for when your Hunter credits get over |
| gtm-api | Sends LinkedIn requests and messages |

## Limits

- Not more than 100 mails in a day. You can keep it lower.
- Nothing goes out between midnight and 9 AM, India time.
- It uses only the facts you confirmed. It should not make up anything about you.
- It never opens LinkedIn in your browser.

## Your data

JOBSOR has no server, and nothing comes to us. Your profile and tracker stay in your Claude account or your Google Drive. If you use another app, they stay on your computer, or in Grok Bot's own workspace. Your mails stay in your Gmail. The tracker does not store what is written in your mails.

To search, it sends things like a company name, a role or a person's name to Exa and Firecrawl. Other connectors get only what they need for their work, and only if you connect them.

## For developers

- `plugins/jobsor`: the Claude plugin, and the only copy to edit by hand.
- `editions/<app>`: the setup guide for each app. The `jobsor` folder inside is made by `tools/build_editions.py`, so don't edit it.
- `tools`: builds and tests the versions for other apps. `tools/readme_images/make.py` makes the pictures above, from made-up data.
- [CLAUDE.md](CLAUDE.md): how we work, test and release. [docs](docs): current status and decisions.

## Licence

[MIT](LICENSE)
