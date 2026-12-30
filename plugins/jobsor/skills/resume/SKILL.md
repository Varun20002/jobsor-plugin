---
name: resume
description: Make a one-page resume tailored to one JOBSOR job, from the user's own resume lines only, as a PDF that is attached to that job's emails. Use when the user says "tailor my resume for J004", "make the resume for this job", or when the JOBSOR round or send reaches a job that has no tailored resume yet.
---

# Tailor the resume for one job

The user's own resume, split into lines in the profile's **Resume source** section, is the only material. Tailoring picks, orders and
bolds those lines for this job. It never writes a new line, never rewords one, and never adds a skill, tool, number or title.

## When
- The round makes it for every job that goes on to messages (Match 50 or more, a pasted link, or a job the user chose), right after the
  first message is written and before send. It runs on the hourly schedule with no one watching; it never waits for the user.
- The user can ask for it on any job ("tailor my resume for J004").
- **Locked once used:** when a message with this job's resume was sent, never make it again for that job (the company already has it):
  attach that same file. If only the original resume went there (the job has no tailored one yet), make one for the next person.
  Follow-ups are replies in the same thread and do not attach it again.

## Steps
1. **Read** the profile (Resume source, Links, About me) and the job's row (Role, Company, Must-haves, Notes) and its description (read
   the Job link once if needed).
2. **Pick and order** from the Resume source, section by section, in this order: Summary, Education, Experience, Projects, Skills,
   Achievements, Other (leave out an empty section).
   - Summary: if the resume has one, it goes first, under the name, word for word as a plain paragraph (`"text"` in the entry). If it has
     more than one, use the one that names the most must-haves or words from the job title. Bold at most 3 phrases in it, by the same
     rule as bullets. If the resume has no summary, leave the section out; never write one.
   - Every entry under Education and Experience stays. Inside each Experience entry, bullets that name a must-have or a word from the job
     title move first; the others keep their order.
   - Projects: keep the 1 or 2 that fit the job best (they name its must-haves or its kind of work). Project bullets keep their order.
     If a message for this job tells a project's story, that project stays.
   - Skills: matched skills first, then the rest, as written.
   - Bold at most 2 short phrases per bullet: a must-have the line already names, or a number already in the line. Mark bold with
     `**...**` in the JSON.
3. **Build** `resume.json` in this shape and run:
   `python3 -I <this skill's folder>/scripts/resume_pdf.py resume.json "<out folder>/<Name>_Resume_<Company>.pdf"`
   Shape: `{"source": "<the profile's whole Resume source section, copied as it is>", "profile": "<the profile's About me and Links>", "name": "Asha Rao", "contact": [{"text": "+91 98xxxxxx"}, {"text": "asha@x.com", "url": "mailto:asha@x.com"}, {"text": "GitHub", "url": "https://github.com/x"}], "sections": [{"heading": "Experience", "entries": [{"title": "Product Intern", "right": "Jan 2026 - Jun 2026", "sub": "Acme", "sub_right": "Bengaluru", "link": {"text": "Demo", "url": "https://..."}, "text": "optional plain paragraph", "bullets": ["Built the onboarding checklist; activation went from **31% to 44%**"]}]}]}`
   `contact` is a list of `{text, url?}`; every section has `heading` and `entries`; an entry has `title`, `right`, `sub`, `sub_right`, `link`, `text`,
   `bullets` (all but `title` optional). `**text**` is bold. The rupee sign becomes "Rs.". Exit codes: 0 ok, 3 too long by N lines, 4 lines that are not in the source (it prints them), 2 bad input (also an emoji or a letter the PDF cannot print: leave that character out only in the name's own English spelling from the profile, else attach the original resume).
   **Never open or read the script; only run it.**
   The script is plain Python with nothing to install, so it runs on Claude's cloud computer as well as on a laptop. The out folder is
   `JOBSOR/resumes/` when the files are on the laptop, else any working folder of this run (the PDF is attached in the same run).
   - "ok": done. "too long by N lines": drop the least relevant line (the last bullet of the weakest project first, then the last
     Experience bullet that names nothing from the job) and run again. Never shrink Education or the Summary.
   - "not in the source": put back the user's own line, word for word, and run again. Never change `source` to make a line pass.
4. **Check before saving (the script checks it too):** every line in the JSON, with `**` removed, is a line of the Resume source, word for word. Nothing else. If a
   check fails, fix it; if it cannot pass, build the **untailored** resume instead (every Resume source line in its own order, no bold).
5. **Save** in the job's **Resume** column: the PDF's full path when on the laptop, else "Tailored <date>: <projects kept>, <what moved
   first>". Hand the file to send in the same run. Delete `resume.json`.

## Where it runs
Anywhere Claude can run Python: Cowork, Claude Code, and claude.ai (web, mobile and cloud schedules) through Claude's own computer. Files
there may be gone after the run, which is fine: the PDF is attached in the same run, and the first email already carries it, so a
follow-up (a reply in the same thread) never needs it again. Only if Python cannot run at all, attach the original resume file named in
the profile's Links and note "original resume attached".

## Rules
- **Shared rules:** follow `skills/round/references/shared-rules.md` (read it once per run; a round has already read it).
