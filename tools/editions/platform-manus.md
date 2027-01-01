
## Files
A new Manus task may start with an empty computer, so nothing may live only there. Keep three files in the user's Google Drive, in a folder named
`JOBSOR`: the profile (a Google Doc or `profile.md`), the tracker (a Google Sheet with the tabs and the exact column names in
`skills/setup/references/tracker-columns.md`) and the resume PDFs. This needs the **Google Workspace** connector. At the start of a run read the profile
and the tracker from there; write every change back before the run ends, and read one changed row back to be sure. If Drive is not connected or a
write fails, stop, make no drafts and say so: without a tracker the same person could be written to twice.

## Connect
**Connectors** in the left menu: add **Gmail** and **Google Workspace** and sign in. **Exa** and **Firecrawl:** pick them if they are listed, or add a custom MCP
server with `https://mcp.exa.ai/mcp` and `https://mcp.firecrawl.dev/v2/mcp-search`. Optional free job sites, no sign-in, added the same way: `https://hiringcafe.com/api/mcp`, `https://gullyhire.in/jobs-mcp` and `https://workfinds.app/mcp`. If the Gmail connector cannot make a draft, save each message as a text
file in the Drive folder for the user to paste into Gmail.

## Schedule
**Automations > Create > Schedule**, time zone India, text `/jobsor Run the JOBSOR round. Profile: <link>. Tracker: <link>. Make drafts only, never send.` It runs in
the cloud with the laptop closed. Every run costs Manus credits, so do not suggest every hour: start with once a day at 9:30 AM, and tell the user to
look at what the first run cost before adding more.

## Update
**Skills > jobsor**: delete it, then **+ Add > Upload a skill** with the new `jobsor-manus.zip`. The files in Drive stay as they are.
