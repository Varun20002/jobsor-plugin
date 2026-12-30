#!/usr/bin/env python3
"""JOBSOR message check. Plain Python 3, nothing to install, no network, no files written.

Usage: python3 -I check_message.py message.json   (skill mode: every check)
       python3 -I check_message.py --hook          (hook mode: reads a Gmail tool call's JSON on stdin; only the checks that need no facts)
Hook mode also refuses a new email (not a reply) to an address that a checker called invalid in this transcript (and not valid later).
An address that was never checked, or whose check said unknown, passes.
Prints {"pass": true|false, "problems": ["..."]}. Exit 0 = pass, 3 = fail, 2 = bad input.

message.json: type (pitch | recruiter | peer | referral | followup | thankyou | reply | linkedin-note | linkedin-late; anything else is
refused), subject, body, named_in_reply (optional: true only when a reply named this person; then "X suggested I contact you" passes),
facts (confirmed facts and resume source), job_text (job row, description, the person's post if used),
name (the user's name), linkedin (may be empty), first_name (the recipient's first name),
job_link (the job's link: required for pitch, recruiter, peer and referral, and it must be in the body),
phone (the user's phone, optional: if given and in the signature, the LinkedIn link must be on the next line).
For peer, referral and pitch (the right person): job_title, person_title, company_size (a number, "mnc" or "unknown"), posted_job (true if
this person posted the job), fallback (true if the same-function search is done and other teams are allowed). They run
skills/find-people/scripts/fit.py; a wrong function (or HR) fails the check.
likely (optional, type pitch): true for a person with Contact as "Likely manager". fit.py then checks them as likely; the body must use
the likely ask, and must never say "hiring manager", "you are hiring", "you wrote" or "your post". Likely managers go by email only.
pitch: at most 140 words, the exact ask ("Could we grab 15 minutes to discuss the role?", or the longer likely one; the 15 is allowed
only there), and "I'd start with" at most once, in a sentence with no number and no %.
peer (at most 70 words) and referral (at most 100) are a fixed text: only the name, company, role, link and the "I'm ..." sentence vary
(peer: optional a/an; referral: optional "({id})"; both: an optional "{Name} pointed me to you about this role." after the greeting).
The job link, the "({id})" and that optional line are not counted as words.
company: the company's name (required for peer and referral; peer follow-up 1).
role (optional): the role title as written in the message, when it differs from job_title.
persona (follow-ups): manager (hiring manager or founder) | likely | recruiter (and company inbox) | peer | referral. Without it, a
follow-up must be the old fixed text.
followup_no (with persona): 1, 2 or 3.
fact_used (manager and likely follow-ups 1 and 2, unless the old text): the confirmed fact line used, word for word from facts.
earlier_facts (same): list of the fact lines already used with this person.
Both modes refuse a redirect link (google.com/url?, safelinks.protection.outlook.com, urldefense): use the real link.
Hook mode also refuses a new email that mentions the resume and has no job link (an http(s) link; a LinkedIn link counts only when it is
a job or a post, never a profile), and an email that says the resume is attached when the call carries no attachment (0.2.65).
Type linkedin-late (0.2.65, channel linkedin): the one fixed LinkedIn message to someone who accepted after JOBSOR had emailed them.
LinkedIn (0.2.61): type linkedin-note is a connection note: at most 300 characters, no placeholders, no banned phrases, no attached-file wording.
"channel": "linkedin" on a pitch, peer, referral or followup message means it goes as a LinkedIn message: no subject needed, no signature
check, at most 600 characters, the job or post link still required for pitch and peer, and no attachment wording (it may say "happy to
share my resume", never "attached"); every other check, the function check included, still runs.
A first LinkedIn message (pitch or peer) starts "Hi {first_name}, Thanks for connecting." (0.2.64), because the person just accepted.
already_connected (optional): true when they were a connection before any request; then that line is refused. It is never in an email.
A manager's fresh LinkedIn follow-up 2 ends "No worries if the timing isn't right."; a peer's has its own fixed text (the last ones there).
In hook mode, the env var JOBSOR_LINKEDIN_KIND=connect|message (set by scripts/linkedin-guard.sh) applies the 300 or 600 character limit
and the attachment wording check to a LinkedIn tool call.
Hook mode reads every subject and body-like field (body, text, html, htmlBody, forwardText, message ...), HTML as the reader sees it.
Placeholders: any [bracketed] text, {..}, <first name>, ___, %NAME%, $first_name, (your name), INSERT .. HERE, TBD, TODO, FIXME, XX.
Only a reply draft may leave "[your ...]" blanks for the user. A greeting name must equal first_name.
The quoted earlier thread (from the line "On ... wrote:", and lines starting with ">") is dropped before checking.
"""
import html
import json
import os
import re
import sys
import unicodedata

# Praise, by word stem and common rewordings (regular expressions, matched as whole words).
PRAISE = [
    r"great", r"amazing(?:ly)?", r"inspiring", r"inspirational", r"inspired (?:me|by your|by what)", r"(?:am|was|i'm) inspired",
    r"impress(?:ed|ive|ively)?", r"loved", r"lov(?:e|ing) (?:what|your|how|the way)", r"enjoy(?:ed|ing) (?:your|reading|watching|listening)",
    r"fascinat(?:ing|ed|es?)", r"brilliant(?:ly)?", r"kudos", r"congrat(?:s|z|ulations?|ulate[sd]?|ulating)?", r"hits? home",
    r"resonat(?:e|es|ed|ing)", r"(?:huge|big) fan", r"remarkabl[ey]", r"awesome",
    r"outstanding(?! (?:invoices?|payments?|dues?|balances?|amounts?|receivables?|tickets?|loans?|shares?|orders?))",
    r"fantastic", r"excellent", r"admir(?:e|ed|es|ing|able|ation)",
]
STOCK = [
    "passionate", "just checking in", "just following up", "touching base", "circling back", "express my interest", "dear hiring",
    "excited about the opportunity", "thrilled at the prospect", "results-driven", "spearheaded", "leveraged", r"delv(?:e|es|ed|ing)",
    r"i hope (?:this|you)[^.?!\n]{0,40}?\bwell", r"hope this (?:e-?mail|message|note) finds you", "in today's fast-paced world",
    "we met", "we spoke", r"as (?:we )?(?:discussed|spoke|talked)", r"following our (?:chat|call|conversation)", "great to connect again",
]
# "X suggested I contact you": allowed only when the message data says this person was named in a reply.
INTRO = [
    r"(?:recommended|suggested|advised|referred)(?: that)? i (?:should )?(?:contact|reach|write|get in touch|connect|speak|talk|e-?mail|message)",
    r"(?:recommended|suggested|advised|asked|told) me to (?:contact|reach|write|get in touch|connect|speak|talk|e-?mail|message)",
    "suggested i reach out", "referred me",
]
ZERO_WIDTH = re.compile("[\u00ad\u180e\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff]")
# Cyrillic and Greek letters that look like Latin ones
LOOKALIKES = str.maketrans("\u0430\u0435\u043e\u0440\u0441\u0445\u0443\u0456\u0455\u0458\u0501\u04bb\u0410\u0412\u0415\u041a\u041c\u041d\u041e\u0420\u0421\u0422\u0425\u0406"
                           "\u03b1\u03bf\u03b5\u03b9\u03c1\u03bd\u0391\u0392\u0395\u0397\u0399\u039a\u039c\u039d\u039f\u03a1\u03a4\u03a7",
                           "aeopcxyisjdhABEKMHOPCTXIaoeipvABEHIKMNOPTX")
TYPES = ("pitch", "recruiter", "peer", "referral", "followup", "thankyou", "reply", "linkedin-note", "linkedin-late")
MAX_WORDS = {"pitch": 140, "recruiter": 200, "peer": 70, "referral": 100, "thankyou": 60}
FOLLOWUP = "Following up on my previous message. Please let me know if this aligns with you."
LATE = ("Hi {first}, Thanks for connecting. I emailed you about the {role} role at {company}: {link} "
        "Happy to share my resume here too. No worries if the timing isn't right.")
PITCH_ASK = "Could we grab 15 minutes to discuss the role?"
LIKELY_ASK = "Could we grab 15 minutes to discuss the role, or could you point me to the right person?"
PEER_ASK = ("Could you please point me to the right person to contact for this role, or the HR handling it? "
            "Their name and email would really help.")
PEER_RESUME = "My resume is attached in case it helps."
PEER_RESUME_LINKEDIN = "Happy to share my resume."
REFERRAL_ASK = ("Would you be open to referring me for this role, or sharing this with the hiring team? "
                "I know a referral is a real favour, so I'll keep it simple. "
                "If the job link and my attached resume give you enough to go on, that's all I need. "
                "And if you can't do it right now, that's completely fine.")
POINTED_RE = r"(?<=[,.] )[^.?!:,]{1,60}? pointed me to you about this role\."
REFERRAL_PASTE = "In case it makes a referral easier, here are two lines you can paste:"
FOLLOWUPS = {
    ("manager", 3): ("Last note from me on the {role} role. My resume is in my first email if it's useful later. "
                     "No worries if the timing isn't right."),
    ("likely", 3): ("Last note from me on the {role} role. If someone else is looking after it, their name and email would help. "
                    "No worries if the timing isn't right."),
    ("peer", 1): ("Following up on the {role} role at {company}. Could you share the name and email of the right person to contact, "
                  "or of the HR handling it?"),
    ("peer", 2): "If you're not sure who handles the {role} role, an HR email I can write to would help too.",
    ("peer", 3): "Last note from me on this. If you don't know, or would rather not share it, that's completely fine.",
    ("referral", 2): "If a referral isn't possible, passing my resume to the hiring team for the {role} role would help too.",
    ("referral", 3): "Last note from me on the {role} role. If it isn't something you can do, that's completely fine.",
}
THANKS = "Thanks for connecting."
TIMING = "No worries if the timing isn't right."
# LinkedIn has only two follow-ups, so number 2 closes politely
LINKEDIN_FOLLOWUPS = {
    ("peer", 2): ("If you're not sure who handles the {role} role, an HR email I can write to would help too. "
                  "If not, that's completely fine."),
}
PERSONAS = ("manager", "likely", "recruiter", "peer", "referral")
MONTHS = r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
DATE_RES = [
    r"\b\d{1,2}(?:st|nd|rd|th)?\s+" + MONTHS + r"\b(?:,?\s+\d{4})?",
    r"\b" + MONTHS + r"\s+\d{1,2}(?:st|nd|rd|th)?\b(?:,?\s+\d{4})?",
    r"\b\d{4}-\d{2}-\d{2}\b",
    r"\b\d{1,2}/\d{1,2}(?:/\d{2,4})?\b",
    r"\bon\s+(?:mon|tues?|wed(?:nes)?|thu(?:rs)?|fri|sat(?:ur)?|sun)(?:day)?\b",
]
REDIRECT_RE = r"google\.com/url\?|safelinks\.protection\.outlook\.com|urldefense"
JOB_LINK_TYPES = ("pitch", "recruiter", "peer", "referral")
FIT_CONTACT = {"peer": "peer", "referral": "referrer", "pitch": "pitch"}
NOTE_MAX, LINKEDIN_MAX = 300, 600
ATTACH_RE = (r"\battach(?:ed|es|ing|ment|ments)?\b|\benclos(?:ed|ing|ure)\b|\bpfa\b"
             r"|\bplease find\b[^.\n]{0,40}?\b(?:resume|r\u00e9sum\u00e9|cv)\b")
CLOSINGS = ("regards", "warm regards", "best regards", "thanks", "thank you", "best", "sincerely", "cheers", "with thanks")


def drop_quote(body):
    out = []
    for line in body.splitlines():
        s = line.strip()
        if re.match(r"^On .*wrote:\s*$", s) or (s.startswith("On ") and s.endswith("wrote:")):
            break
        if s.startswith(">"):
            continue
        out.append(line)
    return "\n".join(out)


def strip_quotes(text):
    return re.sub(r"\"[^\"\n]*\"|“[^”\n]*”", " ", text)


def norm(text):
    """Curly quotes made straight, whitespace squashed: how fixed texts and fact lines are compared."""
    return re.sub(r"\s+", " ", str(text).translate(str.maketrans("\u2018\u2019\u201c\u201d", "''\"\""))).strip()


def role_of(m):
    return norm(m.get("role") or m.get("job_title") or "")


def fold(text):
    """How the content checks read a text: NFKC, no zero-width characters, lookalike letters as Latin, straight apostrophes."""
    text = ZERO_WIDTH.sub("", unicodedata.normalize("NFKC", str(text)))
    return text.translate(LOOKALIKES).replace("\u2019", "'")


def in_name(text, mm, subject):
    """Hook mode: a capitalised word beside another capitalised word, inside a sentence or in the subject, is a name ("Great Learning")."""
    if not mm.group(0)[0].isupper():
        return False
    before, after = text[:mm.start()], text[mm.end():]
    nxt = re.match(r"[ \t]+([A-Z][\w'&.-]*)", after)
    prev = re.search(r"\b([A-Z][\w'&.-]*)[ \t]+$", before)
    start = not before.strip() or re.search(r"(?:[.!?:]|\n)[ \t\"(]*$", before)
    if not subject and start:
        return False
    return bool((nxt and nxt.group(1) != "I") or (prev and prev.group(1) not in ("I", "Hi", "Hello", "Dear", "Hey")
                                                  and not re.search(r"(?:^|[.!?\n])[ \t]*" + re.escape(prev.group(1)) + r"[ \t]+$", before)))


def users_own(text, mm, own):
    """The word with the word before or after it is in the user's own facts or the job title."""
    prev = re.search(r"[\w'-]+\W+$", text[:mm.start()])
    nxt = re.match(r"\W+[\w'-]+", text[mm.end():])
    for piece in ((prev.group(0) if prev else "") + mm.group(0), mm.group(0) + (nxt.group(0) if nxt else "")):
        piece = norm(piece).lower().strip(" .,;:!?")
        if " " in piece and re.search(r"(?<![\w'-])" + re.escape(piece) + r"(?![\w-])", own):
            return True
    return False


def banned_in(text, problems, m=None, subject=False):
    """m is the message data in full mode, None in hook mode."""
    text = fold(text)
    own, patterns = "", PRAISE + STOCK
    if not (m and is_true(m.get("named_in_reply"))):
        patterns = patterns + INTRO
    if m is not None:
        own = norm(fold(" \n ".join(str(m.get(k) or "") for k in ("facts", "job_title", "role")))).lower()
        for name in sorted((norm(fold(m.get(k) or "")) for k in ("company", "job_title", "role")), key=len, reverse=True):
            if name:
                text = re.sub(r"(?<!\w)" + r"\s+".join(map(re.escape, name.split())) + r"(?!\w)", " , ", text, flags=re.I)
    for pattern in patterns:
        for mm in re.finditer(r"(?<![\w'-])(?:" + pattern + r")(?![\w-])", text, re.I):
            # with no company given (a pitch may have none), full mode reads names the way hook mode does
            if (m is None or not m.get("company")) and pattern in PRAISE and in_name(text, mm, subject):
                continue
            if m is not None and users_own(text, mm, own):
                continue
            said = f"banned phrase: {norm(mm.group(0)).lower()}"
            if said not in problems:
                problems.append(said)


FIELD = (r"(?:name|company|role|link|title|date|city|email|phone|position|manager|job|team|product|result|number|first|last|insert|add"
         r"|your|their|recipient|sender|college|skill|project)")
PLACEHOLDERS = [
    r"\{\{[^{}\n]*\}\}",
    r"\{[ \t]*[A-Za-z][A-Za-z0-9 _.'/-]*\}",
    r"<<[^<>\n]*>>",
    r"(?<![A-Za-z0-9_<])<[ \t]*(?=[^<>\n]*(?<![A-Za-z])" + r"(?i:" + FIELD + r")(?![A-Za-z]))[A-Za-z][A-Za-z0-9 _'/.-]{0,60}>",
    r"(?<=\S[ \t])_{3,}|_{3,}(?=[ \t]*[^\s_])",  # a blank beside words, not a rule line on its own
    r"%[A-Za-z][A-Za-z_]+%",
    r"\$\{?(?:[A-Za-z]+_[A-Za-z_]+|(?i:name|company|role|firstname|lastname))\b\}?",
    r"(?i:\((?:your|their|insert|add)[ \t]+(?:first |last |full )?(?:name|company|phone|number|e-?mail|role|link|title|result|city|signature"
    r"|linkedin)[^()\n]{0,20}\)|\((?:name|first name|company name|job link)\))",
    r"\bINSERT\b[^\n]{0,40}?\bHERE\b",
    r"(?i:\binsert (?:your |the )?(?:name|company|role|link|result|number|detail)s?\b[^.\n]{0,20}?\bhere\b)",
    r"\bTODO\b|(?i:\btodo[ \t]*:)|(?i:\bfixme\b)|(?i:\btbd\b)|(?i:\blorem ipsum\b)",
    r"\bXX+\b",
]
# square brackets that are part of a job title, not a blank
BRACKET_OK = ("remote", "hybrid", "onsite", "on-site", "contract", "intern", "internship", "full-time", "full time", "part-time",
              "m/f/d", "f/m/x", "india")


def placeholder_in(text, known, blanks_ok):
    """The first unfilled placeholder, or None. known: the facts and job text (full mode); blanks_ok: a reply draft may
    leave "[your ...]" for the user to fill."""
    text = re.sub(r"https?://\S+|www\.\S+|[\w.+-]+@[\w-]+\.[\w.-]+", " ", text)
    found = [mm.group(0) for rx in PLACEHOLDERS for mm in re.finditer(rx, text)]
    for mm in re.finditer(r"(?<![\w\]])\[([^\[\]\n]{0,80})\]", text):
        inner = mm.group(1).strip().lower()
        if not re.search(r"[^\W\d]", inner) or inner in BRACKET_OK or inner.startswith(("cid:", "image:")):
            continue
        if blanks_ok and inner.startswith("your "):
            continue
        found.append(mm.group(0))
    return next((x for x in found if x.lower() not in known), None)


def jobsor_ids(text, known):
    """J, P or M and a number starting with 0 is a tracker id. In full mode any other such number not in the facts or job is too."""
    out = set(re.findall(r"(?<![\w-])[JPMjpm]-?0\d\d(?![\w])", text))
    if known:
        out |= {x for x in re.findall(r"(?<![\w-])[JPM]-?\d{3,4}(?![\w])", text) if x.lower() not in known}
    return sorted(out)


def lines_of(text):
    return [re.sub(r"\s+", " ", l).strip() for l in text.splitlines() if l.strip()]


def norm_link(s):
    return re.sub(r"^https?://", "", s.strip().lower()).replace("www.", "").rstrip("/")


def squash(text):
    return re.sub(r"https?://", "", text.lower()).replace("www.", "")


def digits_of(text):
    return re.sub(r"\D", "", text)


def numbers_in(text):
    text = re.sub(r"(?<=\d),(?=\d)", "", text)
    return set(re.findall(r"\d+(?:\.\d+)?", text))


def split_signature(lines, name):
    """Return (content lines, signature lines): the signature starts at the closing word or the name within the last 6 lines."""
    start = None
    for i in range(max(0, len(lines) - 6), len(lines)):
        low = lines[i].lower().rstrip(",!. ")
        if low in CLOSINGS:
            start = i
            break
    if start is None:
        for i in range(max(0, len(lines) - 6), len(lines)):
            # not a name inside a quoted text (referral follow-up 1)
            quoted = '"' in norm(lines[i]) or norm("\n".join(lines[:i])).count('"') % 2
            if name and name.lower() in lines[i].lower() and not quoted:
                start = i
                break
    if start is None:
        return lines, []
    return lines[:start], lines[start:]


def common_checks(subject, body, problems, m=None, blanks_ok=False):
    both = fold(subject + "\n" + body)
    known = "" if m is None else fold(" \n ".join(str(m.get(k) or "") for k in ("facts", "job_text", "job_title", "role", "company"))).lower()
    for x in jobsor_ids(both, known):
        problems.append(f"JOBSOR id {x} in the message")
    blank = placeholder_in(both, known, blanks_ok)
    if blank:
        problems.append(f"unfilled placeholder in the message: {blank[:40]}")
    banned_in(strip_quotes(fold(subject)), problems, m, subject=True)
    banned_in(strip_quotes(fold(body)), problems, m)
    if re.search(REDIRECT_RE, both, re.I):
        problems.append("redirect link in the message: use the real link")
    if "JOBSOR-HOOK-TEST" in subject:
        problems.append("hook test: send refused by the JOBSOR check")


def attach_problem(text, problems):
    mm = re.search(ATTACH_RE, text, re.I)
    if mm:
        problems.append("no file goes on LinkedIn: say 'happy to share my resume', not '%s'" % mm.group(0))


def li_length(body, limit, problems):
    n = len(body.strip())
    if n > limit:
        problems.append(f"too long for LinkedIn: {n} characters, at most {limit}")


def greeting_check(m, body, problems):
    """The greeting names the person: exactly first_name, when it is given."""
    first = norm(m.get("first_name") or "")
    lines = lines_of(body)
    line = norm(lines[0]) if lines else ""
    if first and re.match(r"(?i)(?:hi|hello|hey|dear)\b", line):
        if not re.match(r"(?i)(?:hi|hello|hey|dear)[ ,]+" + re.escape(first) + r"[ ]*(?:[,!:;.]|[-\u2013\u2014] |$)", line):
            problems.append(f'the greeting must be "Hi {first},": the name does not match first_name')


def questions(text):
    """Question marks the person reads; one inside a link ("viewjob?jk=1") is not a question."""
    return re.sub(r"https?://\S+|www\.\S+", " ", strip_quotes(text)).count("?")


# ---- claims about the user with no digits in them (full mode only: hook mode has no facts) ----
UNITS = "two three four five six seven eight nine".split()
SMALL = dict(zip(UNITS + "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split(), range(2, 21)))
TENS = dict(zip("twenty thirty forty fifty sixty seventy eighty ninety".split(), range(20, 100, 10)))
# word: (how the facts or job may write it, the smallest plain number that also backs it)
BIG = {"dozen": (r"dozens?", 12), "hundred": (r"hundreds?", 100), "thousand": (r"thousands?|\d ?k", 1000),
       "lakh": (r"lakhs?|lacs?|\d ?l", 10 ** 5), "million": (r"millions?|mn|\d ?m", 10 ** 6), "crore": (r"crores?|\d ?cr", 10 ** 7),
       "billion": (r"billions?|bn|\d ?b", 10 ** 9)}
TIMES = {"doubled": r"doubl\w*|twice|2 ?x|100 ?%|two times", "twice": r"twice|doubl\w*|2 ?x|two times",
         "tripled": r"tripl\w*|thrice|3 ?x|200 ?%|three times", "quadrupled": r"quadrupl\w*|4 ?x|300 ?%|four times",
         "halved": r"halv\w*|half|50 ?%"}
NUMBER_WORD_RE = re.compile(r"(?<![\w-])(?:(" + "|".join(TENS) + r")(?:[- ](" + "|".join(UNITS) + r"))?|("
                            + "|".join(sorted(SMALL, key=len, reverse=True)) + r")|(" + "|".join(BIG) + r")s?|(" + "|".join(TIMES)
                            + r"))(?![\w])", re.I)

# what in the facts backs each achievement verb (its own stem and close synonyms)
LEAD = r"lead\w*|led|head(?:ed|ing|s)?|manag\w*|ran|run(?:s|ning)?|supervis\w*|captain\w*|coordinat\w*|in charge"
MAKE = r"buil[dt]\w*|made|mak(?:e|es|ing)|creat\w*|develop\w*|wrote|writ\w*|implement\w*|set ?up|engineered|cod(?:ed|ing)|design\w*|prototyp\w*"
SHIP = r"launch\w*|ship\w*|releas\w*|deploy\w*|roll(?:ed|ing)? ?out|(?:went|gone) live|deliver\w*|publish\w*|introduc\w*"
FROM_TO = r"from\b[^.\n]{0,30}?\d[^.\n]{0,30}?\bto\b[^.\n]{0,20}?\d"
UP = r"grew|grow\w*|increas\w*|rais\w*|boost\w*|improv\w*|lift\w*|scal\w*|expand\w*|doubl\w*|tripl\w*|rose|fund\w*|" + FROM_TO
DOWN = r"cut\w*|reduc\w*|lower\w*|decreas\w*|sav(?:e|ed|es|ing|ings)|trim\w*|halv\w*|shorten\w*|brought\b[^.\n]{0,30}?\bdown|" + FROM_TO
TEACH = r"train\w*|mentor\w*|coach\w*|taught|teach\w*|guid\w*|tutor\w*"
VERB_GROUPS = (
    ("led lead leading headed managed manage managing", LEAD),
    ("owned", r"own\w*|responsible|handl\w*|" + LEAD),
    ("founded co-founded", r"(?:co-?)?found(?:ed|er|ing)\w*|started|set ?up"),
    ("hired", r"hir(?:e|ed|es|ing)|recruit\w*"),
    ("mentored trained", TEACH),
    ("launched shipped", SHIP),
    ("built", MAKE),
    ("designed", r"design\w*|redesign\w*|architect\w*|wirefram\w*|prototyp\w*|" + MAKE),
    ("grew grown increased raised scaled", UP),
    ("cut reduced saved", DOWN),
    ("won", r"won|win(?:s|ner|ning)?|award\w*|prize|rank(?:ed)?"),
    ("negotiated", r"negotiat\w*"),
    ("sold", r"sold|sell\w*|sales?"),
    ("automated", r"automat\w*|script\w*"),
    ("migrated", r"migrat\w*|moved|ported|switched"),
    ("published", r"publish\w*|wrote|written|author\w*|article|paper|blog\w*|posted"),
    ("spoke spoken", r"spoke\w*|speak\w*|talks?|present\w*|panel\w*"),
)
BACKING = {v: rx for verbs, rx in VERB_GROUPS for v in verbs.split()}
VERB = r"(" + "|".join(sorted(BACKING, key=len, reverse=True)) + r")(?![\w'-])(?!(?<=spoke) (?:to|with)\b)"  # "spoke to 12 users" is talking, not public speaking
ADVERBS = r"(?:(?:have|had|also|then|personally|successfully|single-handedly|first|recently|since|am|was|been|helped) ){0,4}"
I_VERB_RE = re.compile(r"(?<![\w'-])I(?:'ve|'m)? " + ADVERBS + VERB, re.I)
BULLET_VERB_RE = re.compile(r"^" + ADVERBS + VERB, re.I)
AND_VERB_RE = re.compile(r"(?:,| and| then) (?:(?:also|then) )?" + VERB, re.I)
BULLET_RE = r"^(?:[-*\u2022] ?|\d+[.)] )"
# offers, plans, and what the user saw about someone else: not claims about the user
NOT_CLAIM_RE = (r"(?<![\w'])I(?:'d|'ll| would| will| can| could| may| might| shall| should| hope| want| wish| plan| look forward"
                r"| saw| see| read| noticed| heard| hear| came across| understand|(?:'m| am) (?:writing|applying|reaching|looking|free|available))\b"
                r"|\b(?:happy|keen|glad|love) to\b")
# capitalised words that are not a name to check
COMMON_CAPS = frozenset("""a about after all also an and any applying apart as at based before but by currently during each earlier every
first for former formerly from having here his her how however i if in including into is it its last later my no not now of on once one
our over previously recently since so some that the their then there these they this those through to today too under until was we
what when where which while who why with within would you your yes hi hello hey dear thanks thank regards
jan january feb february mar march apr april may jun june jul july aug august sep sept september oct october nov november dec december
monday tuesday wednesday thursday friday saturday sunday spring summer winter
intern internship trainee fresher student graduate undergraduate postgraduate manager management product project program engineer
engineering developer development analyst analytics associate assistant executive senior junior lead leader head founder co cofounder
chief officer director president vice consultant specialist designer design marketing sales data software business growth operations
finance human resources customer success support research science computer information technology electronics mechanical civil electrical
economics commerce arts bachelor master masters bachelors degree diploma college university institute school class batch team
club society cell council full stack front back end web mobile app cloud machine learning artificial intelligence
mr mrs ms dr sir madam series remote hybrid onsite
resume résumé cv cover letter portfolio reference linkedin github naukri indeed wellfound instahyre cutshort unstop gmail email whatsapp
telegram careers career page website portal form job role position opening company hr pdf
india indian english hindi bengaluru bangalore mumbai delhi ncr gurgaon gurugram noida pune hyderabad chennai kolkata ahmedabad jaipur
indore kochi chandigarh coimbatore lucknow nagpur surat vadodara bhubaneswar mysuru mangaluru karnataka maharashtra kerala gujarat
tamil nadu telangana pradesh""".split())
CAP_WORD_RE = re.compile(r"[^\W\d_]\w*(?:'\w+)?")


def plain_letters(text):
    """fold() and no accents, so "Nestle" and "Nestlé" compare as the same word."""
    return "".join(c for c in unicodedata.normalize("NFKD", fold(text)) if unicodedata.category(c) != "Mn")


def number_backed(mm, known, biggest, numbers):
    """Is this number word, or the same number in digits, in the facts or the job?"""
    tens, unit, small, big, times = (g.lower() if g else g for g in mm.groups())
    if times:
        return re.search(r"(?<![\w.])(?:" + TIMES[times] + r")(?![a-z])", known) is not None
    if big:
        words, least = BIG[big]
        return biggest >= least or re.search(r"(?<![a-z])(?:" + words + r")(?![a-z])", known) is not None
    word = mm.group(0).lower()
    value = TENS[tens] + (SMALL[unit] if unit else 0) if tens else SMALL[small]
    return str(value) in numbers or re.search(r"(?<![\w-])" + re.escape(word) + r"(?![\w])", known) is not None


def claim_lines(m, body):
    """The message's content as whole lines: greeting and signature out, a wrapped line joined back."""
    lines = lines_of(plain_letters(body))
    if m.get("type") != "linkedin-note":
        lines = split_signature(lines, plain_letters(m.get("name", "")).strip())[0]
    parts = []
    for line in lines:
        line = re.sub(r"https?://\S+|www\.\S+|(?<!\S)[^\s@]*@\S+", " . ", line).strip()
        if (parts and not re.match(BULLET_RE, line) and not re.search(r"[.!?:]$", parts[-1][-1])
                and (line[:1].islower() or re.search(r"(?:,| (?:a|an|the|at|for|with|from|to|of|and))$", parts[-1][-1]))):
            parts[-1].append(line)
        else:
            parts.append([line])
    return [" ".join(p) for p in parts]


def claims_in(m, body):
    """(clause, is a bullet) for every clause that says something about the user."""
    for line in claim_lines(m, body):
        line = strip_quotes(line).strip()
        bullet = re.match(BULLET_RE, line) is not None
        line = re.sub(BULLET_RE, "", line)
        line = re.sub(r"^(?:hi|hello|hey|dear)\b[^,!:]{0,40}(?:[,!:]|$)", "", line, flags=re.I).strip()
        for sentence in re.split(r"(?<=[.!?]) ", line):
            if sentence.endswith("?"):
                continue
            for clause in re.split(r"; ?| (?:and|but|so) (?=(?:I|my)\b)", sentence):
                if (bullet or re.search(r"(?<![\w'])(?:I|I'm|I've|[Mm]y)(?![\w])", clause)) and not re.search(NOT_CLAIM_RE, clause, re.I):
                    yield clause.strip(), bullet


def claimed_verbs(clause, bullet):
    """Achievement verbs whose subject is the user."""
    found = [mm for mm in I_VERB_RE.finditer(clause)]
    first = BULLET_VERB_RE.match(clause) if bullet else None
    if first:
        found.append(first)
    verbs = [mm.group(1).lower() for mm in found]
    if found or bullet or re.search(r"(?<![\w'])I(?![\w'])", clause):
        start = min([mm.end() for mm in found] or [0])
        other = re.compile(r"\b(?:that|which|who|whose|you|your|they|their)\b", re.I).search(clause, start)
        end = other.start() if other else len(clause)
        verbs += [mm.group(1).lower() for mm in AND_VERB_RE.finditer(clause, start, end)]
    return verbs


def claim_checks(m, body, problems):
    """Made-up claims with no digits: number words, names and achievement verbs the confirmed facts do not have.
    Lenient on purpose: refusing an honest message is worse than missing a claim."""
    facts = plain_letters(m.get("facts") or "").lower()
    if not facts.strip():
        return
    keys = ("facts", "job_text", "company", "job_title", "role", "person_title", "first_name", "name", "person_name")
    everything = plain_letters(" \n ".join(str(m.get(k) or "") for k in keys)).lower()
    known = re.sub(r"(?<=\d),(?=\d)", "", plain_letters(m.get("facts", "") + " \n " + str(m.get("job_text") or "")).lower())
    numbers = numbers_in(known)
    biggest = max((float(n) for n in numbers), default=0)
    words = re.findall(r"[^\W_]+", everything)
    names = set(words) | {a + b for a, b in zip(words, words[1:])}
    names |= {w[:-1] for w in names if w.endswith("s")}
    bad, backed = [], {}
    for clause, bullet in claims_in(m, body):
        for mm in NUMBER_WORD_RE.finditer(clause):
            if re.match(r"[ -](?:(?:quick|short|small|more) )?(?:questions?|things?|reasons?|lines?|minutes?|mins?|ideas?|thoughts?|points?)\b",
                        clause[mm.end():], re.I):
                continue  # "I have two questions" counts nothing the user did
            if not number_backed(mm, known, biggest, numbers):
                bad.append(mm.group(0).lower())
        for verb in claimed_verbs(clause, bullet):
            if verb not in backed:
                backed[verb] = re.search(r"(?<![a-z])(?:" + BACKING[verb] + r")(?![a-z])", facts) is not None
            if not backed[verb]:
                bad.append(verb)
        for mm in CAP_WORD_RE.finditer(clause):
            word = mm.group(0).split("'")[0]
            before = clause[max(0, mm.start() - 8):mm.start()]
            acronym = word.isupper() or (word[-1:] == "s" and word[:-1].isupper())
            if not word[:1].isupper() or (acronym and (len(word) < 2 or not re.search(r"\bat $", before, re.I))):
                continue  # not a name, or an acronym that is not a workplace ("at TCS" is one)
            start = mm.start() == 0 or re.search(r"(?:^|[.!?:(\[\u201c\u2013\u2014-]) ?$", before)
            if start and not re.search(r"\b(?:at|for|with|from) $", before, re.I):
                continue
            low = word.lower()
            if low in COMMON_CAPS or low in names or (low.endswith("s") and (low[:-1] in names or low[:-1] in COMMON_CAPS)):
                continue
            if NUMBER_WORD_RE.fullmatch(word):
                continue
            bad.append(word)
    for word in list(dict.fromkeys(bad))[:8]:
        problems.append(f'"{word}" in a claim is not in the facts: use only a confirmed fact, or leave it out')


def note_checks(m, body, problems):
    """A LinkedIn connection note: at most 300 characters, one ask, numbers from the facts."""
    text = body.strip()
    if not text:
        problems.append("the note is empty")
    li_length(body, NOTE_MAX, problems)
    attach_problem(text, problems)
    if questions(text) > 1:
        problems.append("more than one question mark: one ask only")
    plain = re.sub(r"https?://\S+|www\.\S+|\b[JPM]\d{3}\b", " ", text)
    known = numbers_in(m.get("facts", "") + "\n" + m.get("job_text", ""))
    for n in sorted(numbers_in(plain), key=lambda x: float(x)):
        if n not in known:
            problems.append(f"number {n} not in the facts or the job")
    claim_checks(m, body, problems)


def pitch_checks(m, body, content, problems):
    """The exact ask, and one "I'd start with" sentence that promises no result."""
    ask = LIKELY_ASK if is_likely(m) else PITCH_ASK
    if ask not in norm(" ".join(content)):
        who = "a likely manager's message" if is_likely(m) else "a pitch"
        problems.append(f'{who} must ask exactly: "{ask}"')
    plain = re.sub(r"https?://\S+|www\.\S+", " ", body)
    starts = []
    for para in re.split(r"\n\s*\n", plain):
        for sentence in re.split(r"(?<=[.!?]) ", norm(para)):
            starts += [sentence] * sentence.lower().count("i'd start with")
    if len(starts) > 1:
        problems.append("say \"I'd start with\" only once")
    if any(re.search(r"[\d%]", x) for x in starts):
        problems.append("the \"I'd start with\" sentence has a number or %: say what you would look at first, never promise a result")


def thanks_checks(m, content, problems):
    """ "Thanks for connecting." opens a first LinkedIn message to someone who just accepted, and is never said otherwise."""
    li = str(m.get("channel", "")).strip().lower() == "linkedin"
    text = norm(" ".join(content))
    said = THANKS.lower().rstrip(".") in text.lower()
    if li and not is_true(m.get("already_connected")):
        if not text.lower().startswith(f"hi {norm(m.get('first_name', ''))}, {THANKS}".lower()):
            problems.append(f'a first LinkedIn message starts "Hi {norm(m.get("first_name", ""))}, {THANKS}"')
    elif said:
        problems.append(f'remove "{THANKS}": ' + ("they were already a connection" if li else "only for a LinkedIn message after they accept"))


def fixed_checks(m, content, problems):
    """A peer ask or referral ask is a fixed text: only the name, company, role, link and the "I'm ..." sentence vary."""
    typ = m.get("type")
    company = norm(m.get("company") or "")
    role = role_of(m)
    if not company:
        problems.append(f"company is required for {typ}")
    if not company or not role:
        return
    first = norm(m.get("first_name", ""))
    li = str(m.get("channel", "")).strip().lower() == "linkedin"
    c, r = re.escape(company), re.escape(role)
    thanks = f" {THANKS}" if li and not is_true(m.get("already_connected")) else ""
    head = r"(?i:hi " + re.escape(first) + r",)" + re.escape(thanks) + r"(?: [^.?!:,]{1,60}? pointed me to you about this role\.)?"
    me = r" I'm (?P<me>[^?]+?)\. "
    if typ == "peer":
        resume = PEER_RESUME_LINKEDIN if li else PEER_RESUME
        rx = head + f" I saw {c} is hiring for (?:an? )?{r}: (?P<link>\\S+)" + me + re.escape(f"{PEER_ASK} {resume}")
        shape = f"Hi {first},{thanks} I saw {company} is hiring for a {role}: <job link> I'm <one sentence about you>. {PEER_ASK} {resume}"
    else:
        rx = (head + f" I'd like to apply for the {r} role at {c}(?: \\([^()]{{1,60}}\\))?: (?P<link>\\S+)" + me
              + re.escape(REFERRAL_ASK))
        shape = (f"Hi {first}, I'd like to apply for the {role} role at {company} (<job id, if any>): <job link> "
                 f"I'm <one sentence about you>. {REFERRAL_ASK}")
    mm = re.fullmatch(rx, norm(" ".join(content)))
    job_link = str(m.get("job_link") or "").strip()
    if not mm or (job_link and norm_link(mm.group("link")) != norm_link(job_link)):
        problems.append(f'a {typ} ask must be the fixed text, nothing added or changed: "{shape}"')
    elif re.search(r"[.!?] [A-Z]", mm.group("me")):
        problems.append("the \"I'm ...\" line must be one sentence")
    if typ == "peer" and re.search(r"hiring manager", norm(" ".join(content)), re.I):
        problems.append("never say hiring manager in a peer ask")


def late_checks(m, content, problems):
    """The one LinkedIn message to someone who accepted after JOBSOR had emailed them: a fixed text, sent once, no follow-ups."""
    if str(m.get("channel", "")).strip().lower() != "linkedin":
        problems.append('linkedin-late needs "channel": "linkedin"')
    role, company, link = role_of(m), norm(m.get("company") or ""), str(m.get("job_link") or "").strip()
    if not role or not company or not link:
        problems.append("company, role and job_link are required for linkedin-late")
        return
    want = LATE.format(first=norm(m.get("first_name", "")), role=role, company=company, link=link)
    if norm(" ".join(content)) != norm(want):
        problems.append(f'a linkedin-late message must be exactly: "{want}"')


def followup_checks(m, content, sig, problems):
    """A follow-up with a persona: the text for that person and number, then only the signature."""
    persona = str(m.get("persona") or "").strip().lower()
    number = str(m.get("followup_no") or "").strip()
    if persona not in PERSONAS:
        problems.append("persona must be one of: " + ", ".join(PERSONAS))
        return
    if number not in ("1", "2", "3"):
        problems.append("followup_no must be 1, 2 or 3")
        return
    number = int(number)
    name = m.get("name", "").strip()
    linkedin = m.get("linkedin", "").strip()
    li = str(m.get("channel", "")).strip().lower() == "linkedin"
    if li and number == 3:
        problems.append("no follow-up 3 on LinkedIn: at most numbers 1 and 2")
    if li and persona not in ("manager", "peer"):
        problems.append("LinkedIn follow-ups are only for a hiring manager, founder or peer")
    for l in sig:
        l = norm(l)
        low = l.lower().rstrip(",")
        if not (low == "regards" or (name and low == name.lower()) or re.fullmatch(r"[+\d][\d\s()-]{6,}", l)
                or (linkedin and norm_link(l) == norm_link(linkedin))):
            problems.append(f"after the follow-up text only Regards, name, phone and LinkedIn link: remove \"{l}\"")
    if not li and name and name.lower() not in " ".join(sig).lower():
        problems.append("signature is missing the name")
    first = norm(m.get("first_name", ""))
    if not content or norm(content[0]).lower() != f"hi {first},".lower():
        problems.append(f'a follow-up starts with "Hi {first}," on its own line')
        return
    text = norm(" ".join(content[1:]))
    role, company = role_of(m), norm(m.get("company") or "")
    fixed = FOLLOWUP if persona == "recruiter" else FOLLOWUPS.get((persona, number))
    if li:
        fixed = LINKEDIN_FOLLOWUPS.get((persona, number), fixed)
    if fixed:
        if "{role}" in fixed and not role:
            problems.append("job_title or role is required for this follow-up")
        if "{company}" in fixed and not company:
            problems.append("company is required for peer")
        fixed = norm(fixed.replace("{role}", role).replace("{company}", company))
        if text != fixed:
            problems.append(f'follow-up {number} to a {persona} must be exactly: "{fixed}"')
    elif persona == "referral":
        mm = re.fullmatch(re.escape(REFERRAL_PASTE) + r' "([^"]+)"', text)
        quote = mm.group(1).strip() if mm else ""
        if not (mm and name and role and quote.startswith(norm(name)) and f"Applying for {role}" in quote and "?" not in quote):
            problems.append(f'referral follow-up 1 must be: "{REFERRAL_PASTE}" then one quoted text "{name}, <one confirmed fact '
                            f'or two>. Applying for {role} (<job id, if any>)."')
        banned_in(quote, problems, m)
        if len(norm(" ".join(content)).split()) >= 60:
            problems.append("referral follow-up 1 must be under 60 words")
    elif text != FOLLOWUP:
        words = len(text.split())
        if not words:
            problems.append("the follow-up has no text")
        if words > 50:
            problems.append(f"follow-up too long: {words} words, at most 50")
        if li and number == 2 and not text.endswith(TIMING):
            problems.append(f'the last LinkedIn follow-up ends: "{TIMING}"')
        if questions(text):
            problems.append("no question in this follow-up: remove the \"?\"")
        if persona == "likely" and re.search(r"hiring manager|you are hiring|you're hiring", text, re.I):
            problems.append("never call a likely manager the hiring manager")
        fact = norm(m.get("fact_used") or "")
        earlier = m.get("earlier_facts") or []
        earlier = [norm(x) for x in (earlier if isinstance(earlier, list) else [earlier])]
        if not fact:
            problems.append("fact_used is required: the confirmed fact line this follow-up uses (or use the old fixed text)")
        elif fact not in norm(m.get("facts", "")):
            problems.append("fact_used is not in the facts word for word")
        elif any(x and (fact in x or x in fact) for x in earlier):
            problems.append("fact_used was already used with this person: pick another fact, or use the old fixed text")


def full_checks(m, subject, body, problems):
    typ = m.get("type", "")
    li = str(m.get("channel", "")).strip().lower() == "linkedin"
    name = m.get("name", "").strip()
    linkedin = m.get("linkedin", "").strip()
    first = m.get("first_name", "").strip()
    job_link = str(m.get("job_link") or "").strip()
    phone = str(m.get("phone") or "").strip()
    lines = lines_of(body)
    content, sig = split_signature(lines, name)
    if typ == "followup" and str(m.get("persona") or "").strip():
        followup_checks(m, content, sig, problems)
    elif typ == "followup":
        if str(m.get("followup_no") or "").strip() not in ("", "1", "2", "3"):
            problems.append("followup_no must be 1, 2 or 3")
        flat = [re.sub(r"\s+", " ", l.strip()) for l in lines]
        ok = len(flat) >= 2 and flat[0].lower() == f"hi {first},".lower() and flat[1] == FOLLOWUP
        if ok:
            for l in flat[2:]:
                low = l.lower().rstrip(",")
                if not (low == "regards" or (name and low == name.lower()) or re.fullmatch(r"[+\d][\d\s()-]{6,}", l)
                        or (linkedin and norm_link(l) == norm_link(linkedin))):
                    ok = False
        if not ok:
            problems.append("follow-up must be the fixed text")
    # 6 date in the opening
    rest = content[1:] if content and re.match(r"(hi|hello|hey|dear)\b", content[0], re.I) else content
    for l in rest[:3]:
        for rx in DATE_RES:
            mm = re.search(rx, l, re.I)
            if mm:
                problems.append(f"date in the opening: {mm.group(0)}")
                break
    # 7 signature (a LinkedIn message has none: the profile is the sender)
    last = " ".join(lines[-6:])
    if li:
        li_length(body, LINKEDIN_MAX, problems)
        attach_problem(body, problems)
    elif name and name.lower() not in last.lower():
        problems.append("signature is missing the name")
    if linkedin and not li and norm_link(linkedin) not in norm_link(last):
        problems.append("signature is missing the LinkedIn link")
    if linkedin and not li and (re.search(REDIRECT_RE, linkedin, re.I) or "linkedin.com/in/" not in linkedin.lower()):
        problems.append("LinkedIn link in the profile is not a linkedin.com/in/ link: ask the user for their real profile link")
    if linkedin and phone and not li and len(digits_of(phone)) >= 6:
        pd = digits_of(phone)
        for i, l in enumerate(sig):
            if pd in digits_of(l):
                if i + 1 >= len(sig) or norm_link(linkedin) not in norm_link(sig[i + 1]):
                    problems.append("LinkedIn link must be on the line right after the phone number")
                break
    if typ in JOB_LINK_TYPES and not li and not subject.strip():
        problems.append("the subject is empty")
    # job link
    if typ in JOB_LINK_TYPES:
        if not job_link:
            problems.append("no job link given: every first message carries the job link")
        elif not re.search(r"(?<![\w.-])" + re.escape(squash(job_link).rstrip("/")) + r"/?(?=[.,;:!?)\]>\"'\u2019\u201d]*(?:\s|$))",
                           squash(body)):
            problems.append("job link missing from the message")
    # 8 length
    counted = " ".join(content)
    if typ in ("peer", "referral"):
        # the job link, the job id and the "pointed me to you" line are not the user's words
        counted = re.sub(POINTED_RE, " ", norm(counted))
        counted = re.sub(r"\s*\([^()]*\):", ":", re.sub(r"https?://\S+", " ", counted))
    words = len(counted.split())
    if typ in MAX_WORDS and words > MAX_WORDS[typ]:
        problems.append(f"too long: {words} words, at most {MAX_WORDS[typ]}")
    if typ in ("pitch", "peer"):
        thanks_checks(m, content, problems)
    if typ == "linkedin-late":
        late_checks(m, content, problems)
    if typ == "pitch":
        pitch_checks(m, body, content, problems)
    elif typ in ("peer", "referral"):
        fixed_checks(m, content, problems)
    # 9 one ask
    if questions("\n".join(content)) > 1:
        problems.append("more than one question mark: one ask only")
    # 10 bullets
    bullets = [l for l in content if re.match(r"^(?:[-*•]|\d+[.)])\s", l)]
    if len(bullets) > 4:
        problems.append(f"{len(bullets)} bullets, at most 4")
    # 11 numbers
    text = "\n".join(re.sub(r"^(?:[-*•]|\d+[.)])\s+", "", l) for l in content)
    text = re.sub(r"https?://\S+|www\.\S+|(?<!\S)[^\s@]*@\S+\.\S+|\b[JPM]\d{3}\b", " ", text)
    if typ == "pitch":
        # the 15 minutes of the exact ask, and only there
        text = norm(text).replace(LIKELY_ASK if is_likely(m) else PITCH_ASK, " ", 1)
    known = numbers_in(m.get("facts", "") + "\n" + m.get("job_text", ""))
    for n in sorted(numbers_in(text), key=lambda x: float(x)):
        if n not in known:
            problems.append(f"number {n} not in the facts or the job")
    claim_checks(m, body, problems)


def load_fit():
    """fit.py from the find-people skill, or None if it cannot be loaded."""
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        sys.path.insert(0, os.path.join(here, "..", "..", "find-people", "scripts"))
        import fit
        return fit
    except Exception:
        return None


def is_true(v):
    return str(v if v is not None else "").strip().lower() in ("true", "yes")


def is_likely(m):
    return is_true(m.get("likely"))


def likely_checks(m, body, problems):
    """A likely manager is not confirmed: never say they are hiring or posted it, and use email (the ask is checked in pitch_checks)."""
    if not is_likely(m):
        return
    if str(m.get("channel", "")).strip().lower() == "linkedin":
        problems.append("likely managers go by email only")
    if m.get("type") != "pitch":
        return
    text = norm(body).lower()
    if re.search(r"\byou wrote\b|\byour post\b", text):
        problems.append("a likely manager did not post this job: say \"The job post says ...\", not \"you wrote\" or \"your post\"")
    if re.search(r"hiring manager|you are hiring|you're hiring", text):
        problems.append("never call a likely manager the hiring manager")


def fit_checks(m, problems):
    typ = m.get("type", "")
    if typ not in FIT_CONTACT:
        return
    person = str(m.get("person_title") or "").strip()
    job = str(m.get("job_title") or "").strip()
    if job and is_true(m.get("named_in_reply")):
        return  # a reply named them for this role, so their title does not matter
    if not person or not job:
        problems.append(f"person_title and job_title are required for {typ}")
        return
    fit = load_fit()
    if fit is None:
        return
    try:
        size = m.get("company_size", "unknown")
        if not fit.valid_size(size):
            problems.append("company_" + fit.SIZE_ERROR)
        contact = "likely" if typ == "pitch" and is_likely(m) else FIT_CONTACT[typ]
        ok, _, why = fit.check(job, size if size is not None else "unknown", contact, person,
                               bool(m.get("posted_job")), bool(m.get("fallback")))
    except Exception:
        return
    if not ok:
        problems.append(f"wrong person for a {typ}: {why}")


# every field a mail or message text may travel in (compared without case and underscores)
BODY_KEYS = ("body", "message", "text", "content", "html", "htmlbody", "bodyhtml", "htmlcontent", "plaintext", "plaintextbody", "textbody",
             "bodytext", "textcontent", "forwardtext", "replytext", "messagetext", "messagebody", "msg", "comment", "note",
             "invitationnote", "invitationmessage")
HTML_TAGS = (r"(?:!doctype|html|head|body|meta|style|title|p|div|br|hr|span|a|b|i|u|s|em|strong|small|sup|sub|font|center|pre|code|img|ul|ol|li"
             r"|table|tbody|thead|tr|td|th|h[1-6]|blockquote|o:p)")


def plain(text, is_html):
    """HTML as the reader sees it: tags out (a link keeps its address), entities decoded."""
    if is_html or re.search(r"</?" + HTML_TAGS + r"(?:\s[^<>]*)?/?>", text, re.I):
        text = re.sub(r"(?is)<(style|script)\b.*?</\1\s*>|<!--.*?-->", " ", text)
        text = re.sub(r"(?i)<a\s[^<>]*?href\s*=\s*[\"']([^\"']*)[\"'][^<>]*>", r" \1 ", text)
        text = re.sub(r"(?i)<br\s*/?>|</(?:p|div|li|tr|h[1-6]|blockquote)\s*>", "\n", text)
        text = re.sub(r"(?i)</?" + HTML_TAGS + r"(?:\s[^<>]*)?/?>", "", text)
    return html.unescape(text)


def walk(obj, subjects, bodies, key=""):
    """Every subject and every body-like text in a tool call; attachments are left alone."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            k = str(k).lower().replace("_", "")
            if "attach" not in k:
                walk(v, subjects, bodies, k)
    elif isinstance(obj, list):
        for v in obj:
            walk(v, subjects, bodies, key)
    elif isinstance(obj, str) and obj.strip():
        if key == "subject":
            subjects.append(obj)
        elif key in BODY_KEYS and not (key == "content" and re.fullmatch(r"sha256:.*|[A-Za-z0-9+/_-]{60,}={0,2}", obj)):
            bodies.append(plain(obj, "html" in key))


def hook_parts(data):
    subjects, bodies = [], []
    walk(data.get("tool_input", data), subjects, bodies)
    return "\n".join(subjects), bodies


def recipients_of(ti, keys=("to", "recipient", "recipients", "cc", "bcc")):
    out = []
    for k, v in ti.items():
        if str(k).lower() not in keys:
            continue
        for x in v if isinstance(v, list) else [v]:
            if isinstance(x, dict):
                x = x.get("email") or x.get("address")
            if isinstance(x, str):
                for part in re.split(r"[,;]", x):
                    part = part.strip().lower()
                    mm = re.search(r"<([^<>]+)>", part)
                    part = mm.group(1).strip() if mm else part
                    if part:
                        out.append(part)
    return out


def tool_blocks(node, uses, results):
    if isinstance(node, dict):
        t = node.get("type")
        if t == "tool_use":
            uses.append(node)
        elif t == "tool_result":
            results.append(node)
        for v in node.values():
            tool_blocks(v, uses, results)
    elif isinstance(node, list):
        for v in node:
            tool_blocks(v, uses, results)


def all_strings(node, out):
    if isinstance(node, str):
        out.append(node)
    elif isinstance(node, dict):
        for v in node.values():
            all_strings(v, out)
    elif isinstance(node, list):
        for v in node:
            all_strings(v, out)


def invalid_addresses(data, subject):
    """Addresses a checker called invalid in this transcript (and not called valid later). Any failure to read it means no problem."""
    try:
        name = str(data.get("tool_name", "")).lower()
        if not (name.endswith("send_message") or name.endswith("send_email")):
            return []
        ti = data.get("tool_input") or {}
        # a reply's "to" is someone who wrote to the user; anyone added in cc or bcc is still checked
        if subject.strip().lower().startswith("re:"):
            addrs = recipients_of(ti, ("cc", "bcc"))
        else:
            addrs = recipients_of(ti)
        if not addrs:
            return []
        path = data.get("transcript_path")
        if not path:
            return []
        with open(path, encoding="utf-8") as f:
            raw = f.read()
        uses, results = [], []
        for line in raw.splitlines():
            line = line.strip()
            if line:
                try:
                    tool_blocks(json.loads(line), uses, results)
                except ValueError:
                    pass
        result_text = {}
        for r in results:
            strs = []
            all_strings(r.get("content"), strs)
            result_text.setdefault(r.get("tool_use_id"), []).append("\n".join(strs))
        bad = []
        for addr in addrs:
            state = None
            for u in uses:
                if "verif" not in str(u.get("name", "")).lower():
                    continue
                strs = []
                all_strings(u.get("input"), strs)
                if not any(s.strip().lower() == addr for s in strs):
                    continue
                for txt in result_text.get(u.get("id"), []):
                    # The status value, not field names: a Hunter result always has an "accept_all" key, even when invalid.
                    if re.search(r"status\W{0,6}invalid\b|result\W{0,6}undeliverable", txt, re.I):
                        state = "invalid"
                    elif re.search(r"status\W{0,6}(valid|accept[_ -]?all|catch[_ -]?all)\b|accept[_ -]?all\W{0,6}true", txt, re.I):
                        state = "ok"
            if state == "invalid":
                bad.append(addr)
        return bad
    except Exception:
        return []


LINKEDIN_JOB_RE = r"linkedin\.com/(?:comm/)?(?:jobs/view/|posts/|feed/update/)"


def is_job_link(url):
    """Any web page, but on LinkedIn only a job or a post (a profile link in the signature is not a job link)."""
    return "linkedin.com" not in url.lower() or re.search(LINKEDIN_JOB_RE, url, re.I) is not None


def has_attachment(node):
    """True when the tool call carries at least one real file (an attachment with content, not an inline picture)."""
    def real(v):
        if isinstance(v, str):
            return bool(v.strip())
        if isinstance(v, list):
            return any(real(x) for x in v)
        if isinstance(v, dict):
            if is_true(v.get("inline")):
                return False
            vals = [v[k] for k in v if str(k).lower() in ("content", "data", "path", "file", "url", "id", "fileid", "file_id")]
            return any(real(x) for x in vals)
        return False
    if isinstance(node, dict):
        return any(("attach" in str(k).lower() and real(v)) or has_attachment(v) for k, v in node.items())
    if isinstance(node, list):
        return any(has_attachment(v) for v in node)
    return False


def hook_attachment(data, body):
    """An email that says the resume is attached must carry a file. A forward keeps the first mail's files, so it is not checked."""
    name = str(data.get("tool_name", "")).lower()
    if not name.endswith(("send_message", "send_email", "reply")):
        return []
    says = False
    for s in re.split(r"(?<=[.!?])\s+|\n", body):
        if (re.search(r"\b(?:resume|résumé|cv)\b|\battached (?:is|are) my profile\b", s, re.I)) and re.search(ATTACH_RE, s, re.I) \
                and not re.search(r"\b(?:first|last|previous|earlier) (?:e-?mail|message|note)\b", s, re.I):
            says = True
    if says and not has_attachment(data.get("tool_input")):
        return ["the email says the resume is attached but no file is attached: attach the PDF, then send again"]
    return []


def hook_job_link(data, subject, body):
    """A new email that mentions the resume must carry a job link (see is_job_link). Any failure means no problem."""
    try:
        name = str(data.get("tool_name", "")).lower()
        if not (name.endswith("send_message") or name.endswith("send_email")):
            return []
        if subject.strip().lower().startswith("re:") or not body.strip():
            return []
        if not re.search(r"\bresume\b", body, re.I):
            return []
        links = [u for u in re.findall(r"https?://[^\s<>\"')]+", body) if is_job_link(u)]
        if not links:
            return ["no job link in a new email: every first message carries the job link"]
        return []
    except Exception:
        return []


def main():
    args = sys.argv[1:]
    try:
        if args == ["--hook"]:
            data = json.loads(sys.stdin.read() or "{}")
            if not isinstance(data, dict):
                raise ValueError("not an object")
            subject, bodies = hook_parts(data)
            m = None
        elif len(args) == 1:
            with open(args[0], encoding="utf-8") as f:
                m = json.load(f)
            if not isinstance(m, dict):
                raise ValueError("not an object")
            for k in ("type", "subject", "body", "facts", "job_text", "name", "linkedin", "first_name"):
                m[k] = str(m.get(k) or "")
            subject, bodies = m["subject"], [m["body"]]
        else:
            raise ValueError("usage")
    except (OSError, ValueError, RecursionError):
        print("usage: check_message.py message.json | --hook", file=sys.stderr)
        return 2
    bodies = [drop_quote(b) for b in bodies]
    body = "\n".join(bodies)
    problems = []
    if m is None:
        tool = str(data.get("tool_name", "")).lower()
        common_checks(subject, body, problems, blanks_ok="draft" in tool and "send" not in tool)
        kind = os.environ.get("JOBSOR_LINKEDIN_KIND", "")
        if kind in ("connect", "message"):
            longest = max(bodies, key=len, default="")
            li_length(longest, NOTE_MAX if kind == "connect" else LINKEDIN_MAX, problems)
            attach_problem(body, problems)
        for a in invalid_addresses(data, subject):
            problems.append(f"address {a} was checked and is invalid: do not send it; try the next email format")
        problems.extend(hook_job_link(data, subject, body))
        if kind not in ("connect", "message"):
            problems.extend(hook_attachment(data, body))
    else:
        common_checks(subject, body, problems, m, blanks_ok=m["type"] == "reply")
        greeting_check(m, body, problems)
        if m["type"] not in TYPES:
            problems.append("unknown or missing type: use one of " + ", ".join(TYPES))
        if m["type"] == "linkedin-note":
            note_checks(m, body, problems)
        else:
            full_checks(m, subject, body, problems)
            fit_checks(m, problems)
            likely_checks(m, body, problems)
    print(json.dumps({"pass": not problems, "problems": problems}, ensure_ascii=False))
    return 0 if not problems else 3


if __name__ == "__main__":
    sys.exit(main())
