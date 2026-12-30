# JOBSOR on ChatGPT

This version is new and we have not run it fully with a real account yet. Start with drafts, and read the first few mails before they go.

The plugin is in the [`jobsor`](jobsor) folder here. To install it, use the download in the steps below.

It runs every hour, if your computer is on and the ChatGPT app is open. It does not work on the phone app or the website. ChatGPT may ask you before it sends each mail.

## Before you start

- A Mac. On Windows, expect drafts only.
- The ChatGPT desktop app, signed in.
- Python 3. To check, open **Terminal**, type `python3 --version` and press Enter. If it shows a number like 3.12, you are fine. If not, install it from [python.org](https://www.python.org/downloads/).
- Run JOBSOR in only one app. If two apps run it, the same person may get your mail twice.

## Install

1. Open **Terminal**. Copy this line, paste it and press Enter:

   ```bash
   /Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex plugin marketplace add Varun20002/jobsor-plugin
   ```

2. Then this one:

   ```bash
   /Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex plugin add jobsor@jobsor
   ```

3. Close ChatGPT fully and open it again. Go to **Plugins** and check that JOBSOR is there.
4. In **Plugins**, also install **Gmail** and sign in.
5. Go to **Settings > Hooks** and trust the one from JOBSOR. This is the check which stops wrong mails, like a mail without your resume. If you skip this step, JOBSOR will only make drafts.

## Set up

1. Start a new chat and type "start JOBSOR".
2. Connect **Exa** and **Firecrawl** when JOBSOR asks. Both are free to start with.
3. Type "set up JOBSOR" and attach your resume. Check the facts it picked up, and reply "ok".

Your profile and tracker are kept in a folder named `JOBSOR` in your home folder.

## Update

Paste these two lines in Terminal, one after the other:

```bash
/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex plugin marketplace upgrade jobsor
```
```bash
/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex plugin add jobsor@jobsor
```

Then trust the hook again and start a new chat.
