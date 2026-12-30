# JOBSOR on Grok Bot

This version is new and we have not run it fully with a real account yet. Start with drafts, and read the first few mails before they go.

The plugin is in the [`jobsor`](jobsor) folder here. To install it, use the download in the steps below.

It runs in the cloud, so your laptop can be closed. It makes drafts only. You read them in Gmail and send them yourself.

## Before you start

- Grok Bot. It comes with some paid Grok plans.
- Run JOBSOR in only one app. If two apps run it, the same person may get your mail twice.

## Install

1. In Grok Bot, click **Connect apps**, find **Gmail** and sign in.
2. In **Connect apps**, choose **Add a custom connector**, then **Remote HTTPS**. Add this link for Exa:

   ```
   https://mcp.exa.ai/mcp
   ```

3. Do it once more with this link for Firecrawl:

   ```
   https://mcp.firecrawl.dev/v2/mcp-search
   ```

4. Send this message to your Bot:

   ```
   Download https://github.com/Varun20002/jobsor-plugin/releases/latest/download/jobsor-grokbot.zip, unzip it in the shared workspace, and save it as a private skill called jobsor. Keep all the files.
   ```

## Set up

1. Type "start JOBSOR".
2. Type "set up JOBSOR" and attach your resume. Check the facts it picked up, and reply "ok".
3. When it asks how often to run, start with three times a day. Every run uses some of your plan.

Your profile and tracker are kept in a folder named `JOBSOR` in the Bot's shared workspace. All your Bots can see this folder.

## Update

Send the message from step 4 again, and add "Replace the old skill". Your profile and tracker stay as they are.
