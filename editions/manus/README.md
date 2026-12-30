# JOBSOR on Manus

This version is new and we have not run it fully with a real account yet. Start with drafts, and read the first few mails before they go.

The plugin is in the [`jobsor`](jobsor) folder here. To install it, use the download in the steps below.

It runs in the cloud, so your laptop can be closed. It makes drafts only. You read them in Gmail and send them yourself.

## Before you start

- A Manus account. Every run uses Manus credits.
- Run JOBSOR in only one app. If two apps run it, the same person may get your mail twice.

## Install

1. Download [jobsor-manus.zip](https://github.com/Varun20002/jobsor-plugin/releases/latest/download/jobsor-manus.zip). Don't open it. If your browser opened it already, you will see a folder named `jobsor`. You can upload that folder.
2. In Manus, open **Skills**, click **+ Add**, choose **Upload a skill** and select the file.
3. Open **Connectors**, add **Gmail** and **Google Workspace**, and sign in.
4. In **Connectors**, also add **Exa** and **Firecrawl**. If they are not in the list, add a custom MCP server with these links:

   ```
   https://mcp.exa.ai/mcp
   ```
   ```
   https://mcp.firecrawl.dev/v2/mcp-search
   ```

## Set up

1. Start a new task and type "/jobsor set up JOBSOR". Attach your resume. Check the facts it picked up, and reply "ok".
2. See how many credits the first run used.
3. To run it daily, open **Automations**, click **Create** and choose **Schedule**. JOBSOR will give you the text to paste.

Your profile and tracker are kept in a folder named `JOBSOR` in your Google Drive.

## Update

In **Skills**, delete the old jobsor and upload the new zip. Your files in Drive stay as they are.
