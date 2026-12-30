# JOBSOR on Claude

This is the main version. The plugin is in [`plugins/jobsor`](../../plugins/jobsor).

## Install

**On claude.ai (better option, as it runs even when your laptop is off)**

1. Download [jobsor.zip](https://github.com/Varun20002/jobsor-plugin/releases/latest/download/jobsor.zip).
2. In claude.ai, go to **Customize > Plugins > Upload** and select the zip.

**On Claude Code**

```
/plugin marketplace add Varun20002/jobsor-plugin
```
```
/plugin install jobsor@jobsor
```

## Set up

1. Connect Gmail in claude.ai from **Settings > Connectors > Gmail**.
2. Open JOBSOR in your plugins, go to its **Connectors** tab, and connect **Exa** and **Firecrawl**. Both are free to start with.
3. Type `/jobsor:start`. It will tell you if something is not connected.
4. Type `/jobsor:setup` and attach your resume. It will show you the facts, roles and cities it picked up. Check them properly, because your mails will use only these facts. Reply "ok", or tell it what to change.

That's it. It starts the first round by itself.

By default JOBSOR **sends** the mails. If you want to read them first, say "drafts" during setup. We suggest you read the first few mails in any case.

## Update

**On claude.ai:** remove JOBSOR from your plugins, upload the new zip, and start a new chat. Otherwise it may keep using the old copy.

**On Claude Code:**

```
/plugin marketplace update jobsor
```

After that, type `/jobsor:update` once. Your profile and tracker stay as they are.

## Connect Apify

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
