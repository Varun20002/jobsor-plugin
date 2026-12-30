# JOBSOR on Cursor

This version is new and we have not run it fully with a real account yet. Start with drafts, and read the first few mails before they go.

The plugin is in the [`jobsor`](jobsor) folder here. To install it, use the download in the steps below.

Cursor does not run JOBSOR on its own. You start each round yourself.

## Before you start

- A Mac. On Windows, expect drafts only.
- The Cursor app, signed in.
- Python 3. To check, open **Terminal**, type `python3 --version` and press Enter. If it shows a number like 3.12, you are fine. If not, install it from [python.org](https://www.python.org/downloads/).
- Run JOBSOR in only one app. If two apps run it, the same person may get your mail twice.

## Install

1. Download [jobsor-cursor.zip](https://github.com/Varun20002/jobsor-plugin/releases/latest/download/jobsor-cursor.zip) and double-click it. You will get a folder named `jobsor`.
2. In Finder, press **Cmd + Shift + G**, paste `~/.cursor` and press Enter.
3. Open the `plugins` folder, then the `local` folder inside it. Make them if they are not there. Put the `jobsor` folder inside `local`.
4. Close Cursor fully and open it again. Go to **Customize** and check that JOBSOR is there.

## Set up

1. Start a new chat and type "start JOBSOR".
2. Connect **Exa** and **Firecrawl** when JOBSOR asks. Both are free to start with.
3. Type "set up JOBSOR" and attach your resume. Check the facts it picked up, and reply "ok".
4. Type "run the JOBSOR round" whenever you want a round.

Your profile and tracker are kept in a folder named `JOBSOR` in your home folder.

## Gmail

Cursor has no Gmail of its own. If you have a Gmail connector in Cursor, JOBSOR uses it. If not, it saves each message as a text file in `JOBSOR/messages`, and you paste it in Gmail and send it.

## Update

Download the new zip, replace the old `jobsor` folder with the new one, and open Cursor again.
