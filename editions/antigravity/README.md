# JOBSOR on Google Antigravity

This version is new and we have not run it fully with a real account yet. Start with drafts, and read the first few mails before they go.

The plugin is in the [`jobsor`](jobsor) folder here. To install it, use the download in the steps below.

It runs every hour, if your computer is on and Antigravity is open. Use the app on your computer. It does not work on the Antigravity website, because the website does not load plugins like this one.

## Before you start

- A Mac. On Windows, expect drafts only.
- The Antigravity app, signed in.
- Python 3. To check, open **Terminal**, type `python3 --version` and press Enter. If it shows a number like 3.12, you are fine. If not, install it from [python.org](https://www.python.org/downloads/).
- Run JOBSOR in only one app. If two apps run it, the same person may get your mail twice.

## Install

**The easy way:** in Antigravity, start a chat and paste this. It will do the steps for you and tell you what to click:

```text
Set up JOBSOR for me. Read SETUP-FOR-AI.md in https://github.com/Varun20002/jobsor-plugin and follow the steps for the Antigravity app.
```

**Or do it yourself:**

1. Download [jobsor-antigravity.zip](https://github.com/Varun20002/jobsor-plugin/releases/latest/download/jobsor-antigravity.zip) and double-click it. You will get a folder named `jobsor`.
2. In Finder, press **Cmd + Shift + G**, paste `~/.gemini/config` and press Enter.
3. Open the `plugins` folder there. If there is no such folder, make one. Put the `jobsor` folder inside it.
4. Close Antigravity fully and open it again. Go to **Plugins > Installed** and check that JOBSOR is on.
5. Go to **Plugins > Marketplace**, add **Gmail** and sign in. Allow full access, so it can make drafts. In the hourly run Antigravity's Gmail may only make drafts; it can send when you start the round yourself.

## Set up

1. Make a folder named `JOBSOR` in your home folder. Start a new conversation, choose **This Computer** and pick that folder. Then type "start JOBSOR". Always use this folder for JOBSOR, because Antigravity lets JOBSOR save only in the folder you pick.
2. Connect **Exa** and **Firecrawl** when JOBSOR asks. Both are free to start with.
3. Type "set up JOBSOR" and attach your resume. Check the facts it picked up, and reply "ok".
4. When it makes the hourly automation, say yes to the test run and allow what JOBSOR asks for. Then open the **Automations** tab and switch it on. New ones are off at first.

Your profile and tracker are kept in a folder named `JOBSOR` in your home folder.

## Update

Start a chat and say "update JOBSOR from https://github.com/Varun20002/jobsor-plugin". Or download the new zip, replace the old `jobsor` folder with the new one, and open Antigravity again.
