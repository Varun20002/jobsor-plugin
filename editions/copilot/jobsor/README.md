# JOBSOR

**Built to get you interviews.** JOBSOR is a free plugin for people looking for a job in India.

You give it your resume once. It then:

1. Finds new jobs that fit you.
2. Finds the person to write to, such as the hiring manager or recruiter, and their work email.
3. Makes a resume for that job from your own resume.
4. Writes the mail for you.
5. Keeps the follow-ups ready, and stops when someone from the company replies.

This version is for GitHub Copilot in VS Code (or the Copilot CLI). It is new, so start with drafts and read the first few mails before they go.

## Before you start

- A Mac with Python 3. On Windows, expect drafts only.
- **Exa** and **Firecrawl**. They come with the plugin, and both are free to start with.
- **Gmail** is optional and you add it yourself. Without it, JOBSOR saves each message as a text file for you to paste.

The full steps are in the [setup guide](https://github.com/Varun20002/jobsor-plugin/blob/main/editions/copilot/README.md).

## Try it

- "Start JOBSOR"
- "Set up JOBSOR with my resume" (attach your resume)
- "Run the JOBSOR round"

## What it runs and connects to

- **Before a mail or LinkedIn action,** a small Python script on your computer checks it. Without that check, JOBSOR only makes drafts.
- **Searching:** Exa, Firecrawl, HiringCafe, GullyHire and Workfinds get search words such as a role, a city, a company or a person's name.
- **Optional:** Apify for LinkedIn jobs, and gtm-api for LinkedIn requests and messages. LinkedIn does not allow automation, so gtm-api has a small risk to your account. Leave it off if you are not okay with that.
- **Limits:** at most 100 mails a day, and nothing between midnight and 9 AM, India time.

## Your data

JOBSOR has no server. Your profile and tracker stay in a folder named `JOBSOR` on your computer, and your mails stay in your Gmail. Read the [privacy policy](https://github.com/Varun20002/jobsor-plugin/blob/main/PRIVACY.md).

## Help

Open an issue at https://github.com/Varun20002/jobsor-plugin/issues. Please don't put personal details in it.
