# JOBSOR on GitHub Copilot

This version is new and we have not run it fully with a real account yet. Start with drafts, and read the first few mails before they go.

The plugin is in the [`jobsor`](jobsor) folder here. To install it, use the download in the steps below.

This is for Copilot in VS Code. It runs every hour, if your computer is on and VS Code is open.

## Before you start

- A Mac. On Windows, expect drafts only.
- VS Code, signed in to GitHub Copilot.
- Python 3. To check, open **Terminal**, type `python3 --version` and press Enter. If it shows a number like 3.12, you are fine. If not, install it from [python.org](https://www.python.org/downloads/).
- Run JOBSOR in only one app. If two apps run it, the same person may get your mail twice.

## Install

1. Download [jobsor-copilot.zip](https://github.com/Varun20002/jobsor-plugin/releases/latest/download/jobsor-copilot.zip) and double-click it. You will get a folder named `jobsor`. Move it to **Documents** and keep it there.
2. Click the folder once and press **Option + Cmd + C**. This copies its location.
3. In VS Code, press **Cmd + Shift + P**, type "Install Plugin from Source" and press Enter. Paste the location and press Enter.

## Set up

1. Start a new chat and type "start JOBSOR".
2. Connect **Exa** and **Firecrawl** when JOBSOR asks. Both are free to start with.
3. Type "set up JOBSOR" and attach your resume. Check the facts it picked up, and reply "ok".
4. To run it every hour, open **Automations**, choose **JOBSOR round** under **Templates from Plugins**, tick **Enabled** and save.

Your profile and tracker are kept in a folder named `JOBSOR` in your home folder.

## Gmail

Copilot has no Gmail of its own. If you do nothing, JOBSOR saves each message as a text file in `JOBSOR/messages`, and you paste it in Gmail and send it.

If you want drafts and sending, ask JOBSOR "help me add Gmail". It uses Google's own Gmail connector, and you have to do the setup only once. Google's steps are [here](https://developers.google.com/workspace/gmail/api/guides/configure-mcp-server).

## Update

Download the new zip, replace the old `jobsor` folder in **Documents** with the new one, and open VS Code again.
