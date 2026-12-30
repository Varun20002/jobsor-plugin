# Stress test for the JOBSOR plugin

Everything here is made up: people, companies, mails and the tracker. Nothing goes on the internet and no real account is used.

- `python3 attack.py`: hundreds of wrong and right calls against the plugin's checks (sends, limits, message text, people, resume). A few old
  expectations are still listed as fails; `docs/HANDOVER.md` says which ones.
- `python3 selftest.py`: plays every situation correctly, then breaks one rule at a time and expects the grader to notice.
- A full round played by an AI: `python3 world.py new runs/<name> --scenario <name> --seed 1 --hour 11`, let an AI that has **only Bash and Read**
  follow `TESTER.md` for that folder, then `python3 grade.py runs/<name>`. Situations: replies, followups, jobs, drafts_only, busy, lostreply,
  outage, cap, quiet. Make a new folder after every plugin change (the plugin is copied into it).
