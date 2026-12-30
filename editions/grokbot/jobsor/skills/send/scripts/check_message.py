#!/usr/bin/env python3
"""JOBSOR message check. Plain Python 3, nothing to install, no network, no files written.

Usage: python3 -I check_message.py message.json   (skill mode: every check)
       python3 -I check_message.py --hook          (hook mode: reads a Gmail tool call's JSON on stdin; only the checks that need no facts)
Hook mode also refuses a new email (not a reply) to an address that a checker called invalid in this transcript (and not valid later).
An address that was never checked, or whose check said unknown, passes.
Prints {"pass": true|false, "problems": ["..."]}. Exit 0 = pass, 3 = fail, 2 = bad input.

message.json: type (pitch | recruiter | peer | referral | followup | thankyou | reply | linkedin-note), subject, body,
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
peer (at most 70 words) and referral (at most 90) are a fixed text: only the name, company, role, link and the "I'm ..." sentence vary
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
The quoted earlier thread (from the line "On ... wrote:", and lines starting with ">") is dropped before checking.
"""
import json
import os
import re
import sys

BANNED = [
    "great", "amazing", "inspiring", "impressive", "loved", "fascinating", "brilliant", "kudos", "congrats", "congratulations",
    "hit home", "resonated",
    "passionate", "just checking in", "just following up", "touching base", "circling back", "express my interest", "dear hiring",
    "excited about the opportunity", "thrilled at the prospect", "results-driven", "spearheaded", "leveraged", "delve",
    "hope this email finds you well", "hope this message finds you well", "in today's fast-paced world",
    "we met", "we spoke", "as discussed", "following our chat", "suggested i reach out", "referred me", "great to connect again",
]
MAX_WORDS = {"pitch": 140, "recruiter": 200, "peer": 70, "referral": 90, "thankyou": 60}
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
ATTACH_RE = r"\battach(?:ed|es|ing|ment|ments)?\b|\benclos(?:ed|ing|ure)\b|\bplease find (?:my|the) (?:resume|cv)\b"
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


def banned_in(text, problems):
    for phrase in BANNED:
        if re.search(r"(?<![\w'-])" + re.escape(phrase) + r"(?![\w-])", text.lower()):
            problems.append(f"banned phrase: {phrase}")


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


def common_checks(subject, body, problems):
    both = subject + "\n" + body
    for m in sorted(set(re.findall(r"\b[JPM]\d{3}\b", both))):
        problems.append(f"JOBSOR id {m} in the message")
    if re.search(r"\{[^{}]*\}|\bTODO\b|\bXX+\b", both) or re.search(r"\[\s*your [^\]]*\]", both, re.I):
        problems.append("unfilled placeholder in the message")
    elif any("@" not in t and "://" not in t for t in re.findall(r"<[^<>\n]+>", both)):
        problems.append("unfilled placeholder in the message")
    banned_in(strip_quotes(both), problems)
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


def note_checks(m, body, problems):
    """A LinkedIn connection note: at most 300 characters, one ask, numbers from the facts."""
    text = body.strip()
    if not text:
        problems.append("the note is empty")
    li_length(body, NOTE_MAX, problems)
    attach_problem(text, problems)
    if strip_quotes(text).count("?") > 1:
        problems.append("more than one question mark: one ask only")
    plain = re.sub(r"https?://\S+|www\.\S+|\b[JPM]\d{3}\b", " ", text)
    known = numbers_in(m.get("facts", "") + "\n" + m.get("job_text", ""))
    for n in sorted(numbers_in(plain), key=lambda x: float(x)):
        if n not in known:
            problems.append(f"number {n} not in the facts or the job")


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
        banned_in(quote, problems)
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
        if "?" in text:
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
    # job link
    if typ in JOB_LINK_TYPES:
        if not job_link:
            problems.append("no job link given: every first message carries the job link")
        elif squash(job_link).rstrip("/") not in squash(body):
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
    if strip_quotes("\n".join(content)).count("?") > 1:
        problems.append("more than one question mark: one ask only")
    # 10 bullets
    bullets = [l for l in content if re.match(r"^(?:[-*•]|\d+[.)])\s", l)]
    if len(bullets) > 4:
        problems.append(f"{len(bullets)} bullets, at most 4")
    # 11 numbers
    text = "\n".join(re.sub(r"^(?:[-*•]|\d+[.)])\s+", "", l) for l in content)
    text = re.sub(r"https?://\S+|www\.\S+|\S+@\S+\.\S+|\b[JPM]\d{3}\b", " ", text)
    if typ == "pitch":
        # the 15 minutes of the exact ask, and only there
        text = norm(text).replace(LIKELY_ASK if is_likely(m) else PITCH_ASK, " ", 1)
    known = numbers_in(m.get("facts", "") + "\n" + m.get("job_text", ""))
    for n in sorted(numbers_in(text), key=lambda x: float(x)):
        if n not in known:
            problems.append(f"number {n} not in the facts or the job")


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
    if not person or not job:
        problems.append(f"person_title and job_title are required for {typ}")
        return
    fit = load_fit()
    if fit is None:
        return
    try:
        size = m.get("company_size", "unknown")
        contact = "likely" if typ == "pitch" and is_likely(m) else FIT_CONTACT[typ]
        ok, _, why = fit.check(job, size if size is not None else "unknown", contact, person,
                               bool(m.get("posted_job")), bool(m.get("fallback")))
    except Exception:
        return
    if not ok:
        problems.append(f"wrong person for a {typ}: {why}")


def walk(obj, found):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, str):
                found.setdefault(k.lower(), []).append(v)
            else:
                walk(v, found)
    elif isinstance(obj, list):
        for v in obj:
            walk(v, found)


def hook_parts(data):
    found = {}
    walk(data, found)
    subject = (found.get("subject") or [""])[0]
    body = ""
    for k in ("body", "message", "text", "content", "htmlbody", "html_body", "plaintextbody", "plain_text_body", "note",
              "invitation_note", "invitation_message"):
        if found.get(k):
            body = found[k][0]
            break
    if "<" in body and re.search(r"</?(p|div|br|html|body)\b", body, re.I):
        body = re.sub(r"<br\s*/?>|</p>|</div>", "\n", body, flags=re.I)
        body = re.sub(r"<[^>]+>", "", body)
    return subject, body


def recipients_of(ti):
    out = []
    for k in ("to", "recipient", "recipients"):
        v = ti.get(k)
        vals = v if isinstance(v, list) else [v]
        for x in vals:
            if isinstance(x, str):
                for part in x.split(","):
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


def invalid_addresses(data, subject, addrs):
    """Addresses a checker called invalid in this transcript (and not called valid later). Any failure to read it means no problem."""
    try:
        name = str(data.get("tool_name", "")).lower()
        if not (name.endswith("send_message") or name.endswith("send_email")):
            return []
        if subject.strip().lower().startswith("re:") or not addrs:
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
        if re.search(r"\b(?:resume|résumé|cv)\b", s, re.I) and re.search(ATTACH_RE, s, re.I) \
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
            subject, body = hook_parts(data)
            m = None
            try:
                addrs = recipients_of(data.get("tool_input") or {})
            except Exception:
                addrs = []
        elif len(args) == 1:
            with open(args[0], encoding="utf-8") as f:
                m = json.load(f)
            subject, body = str(m.get("subject", "")), str(m.get("body", ""))
        else:
            raise ValueError("usage")
    except (OSError, ValueError):
        print("usage: check_message.py message.json | --hook", file=sys.stderr)
        return 2
    body = drop_quote(body)
    problems = []
    common_checks(subject, body, problems)
    if m is None:
        kind = os.environ.get("JOBSOR_LINKEDIN_KIND", "")
        if kind in ("connect", "message"):
            li_length(body, NOTE_MAX if kind == "connect" else LINKEDIN_MAX, problems)
            attach_problem(body, problems)
        for a in invalid_addresses(data, subject, addrs):
            problems.append(f"address {a} was checked and is invalid: do not send it; try the next email format")
        problems.extend(hook_job_link(data, subject, body))
        if kind not in ("connect", "message"):
            problems.extend(hook_attachment(data, body))
    if m is not None and m.get("type") == "linkedin-note":
        note_checks(m, body, problems)
    elif m is not None:
        full_checks(m, subject, body, problems)
        fit_checks(m, problems)
        likely_checks(m, body, problems)
    print(json.dumps({"pass": not problems, "problems": problems}, ensure_ascii=False))
    return 0 if not problems else 3


if __name__ == "__main__":
    sys.exit(main())
