# JOBSOR on OpenClaw

This version is new and we have not run it fully with a real account yet. Start with drafts, and read the first few mails before they go.

The plugin is in the [`jobsor`](jobsor) folder here. To install it, use the download in the steps below.

It runs every hour, as long as the computer where OpenClaw runs is on. If you talk to OpenClaw on WhatsApp or Telegram, you can ask it to send you the JOBSOR report there.

## Before you start

- A Mac. On Windows, expect drafts only.
- OpenClaw, already running. If your version is old, type `openclaw update` in Terminal first.
- Python 3. To check, open **Terminal**, type `python3 --version` and press Enter. If it shows a number like 3.12, you are fine. If not, install it from [python.org](https://www.python.org/downloads/).
- Run JOBSOR in only one app. If two apps run it, the same person may get your mail twice.

## Install

1. Download [jobsor-openclaw.zip](https://github.com/Varun20002/jobsor-plugin/releases/latest/download/jobsor-openclaw.zip). Keep it in **Downloads**.
2. Open **Terminal**, paste this line and press Enter:

   ```bash
   openclaw plugins install ~/Downloads/jobsor-openclaw.zip
   ```

   If it says there is no such file, your browser has already opened the zip. Then use `~/Downloads/jobsor` in place of `~/Downloads/jobsor-openclaw.zip`.

3. Then this one:

   ```bash
   openclaw gateway restart
   ```

## Set up

1. Start a new chat with OpenClaw and type "start JOBSOR".
2. Connect **Exa** and **Firecrawl** when JOBSOR asks. Both are free to start with.
3. Type "set up JOBSOR" and send your resume. Check the facts it picked up, and reply "ok".
4. It will ask before it makes the hourly schedule. Say yes.

Your profile and tracker are kept in a folder named `JOBSOR` in your home folder.

## Gmail

OpenClaw has no Gmail of its own. If you do nothing, JOBSOR saves each message as a text file in `JOBSOR/messages`, and you paste it in Gmail and send it.

If you want drafts and sending, ask JOBSOR "help me add Gmail". It uses Google's own Gmail connector, and you have to do the setup only once. Google's steps are [here](https://developers.google.com/workspace/gmail/api/guides/configure-mcp-server).

## Update

Download the new zip to **Downloads**, then paste these two lines, one after the other:

```bash
openclaw plugins install --force ~/Downloads/jobsor-openclaw.zip
```
```bash
openclaw gateway restart
```
