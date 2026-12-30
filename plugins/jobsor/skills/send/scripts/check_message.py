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
likely (optional, type pitch): true for a person with Contact as "Likely manager". fit.py then checks them as likely; the body must ask
for the "right person" and must never say "hiring manager" or "you are hiring". Likely managers go by email only.
Both modes refuse a redirect link (google.com/url?, safelinks.protection.outlook.com, urldefense): use the real link.
Hook mode also refuses a new email that mentions the resume and has no job link (an http(s) link that is not a LinkedIn link).
LinkedIn (0.2.61): type linkedin-note is a connection note: at most 300 characters, no placeholders, no banned phrases, no attached-file wording.
"channel": "linkedin" on a pitch, peer, referral or followup message means it goes as a LinkedIn message: no subject needed, no signature
check, at most 600 characters, the job or post link still required for pitch and peer, and no attachment wording (it may say "happy to
share my resume", never "attached"); every other check, the function check included, still runs.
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
MAX_WORDS = {"pitch": 200, "recruiter": 200, "peer": 90, "referral": 90, "thankyou": 60}
FOLLOWUP = "Following up on my previous message. Please let me know if this aligns with you."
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
            if name and name.lower() in lines[i].lower():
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
    plain = strip_quotes(both).lower()
    for phrase in BANNED:
        if re.search(r"(?<![\w'-])" + re.escape(phrase) + r"(?![\w-])", plain):
            problems.append(f"banned phrase: {phrase}")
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
    if typ == "followup":
        norm = [re.sub(r"\s+", " ", l.strip()) for l in lines]
        ok = len(norm) >= 2 and norm[0].lower() == f"hi {first},".lower() and norm[1] == FOLLOWUP
        if ok:
            for l in norm[2:]:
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
    words = len(" ".join(content).split())
    if typ in MAX_WORDS and words > MAX_WORDS[typ]:
        problems.append(f"too long: {words} words, at most {MAX_WORDS[typ]}")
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


def is_likely(m):
    return str(m.get("likely", "")).strip().lower() in ("true", "yes")


def likely_checks(m, body, problems):
    """A likely manager is not confirmed: ask who the right person is, never say they are hiring, and use email."""
    if not is_likely(m):
        return
    if str(m.get("channel", "")).strip().lower() == "linkedin":
        problems.append("likely managers go by email only")
    if m.get("type") != "pitch":
        return
    text = re.sub(r"\s+", " ", body.lower().replace("’", "'"))
    if "right person" not in text:
        problems.append("a likely manager's message must ask who the right person is")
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


def hook_job_link(data, subject, body):
    """A new email that mentions the resume must carry a job link (an http(s) link that is not LinkedIn). Any failure means no problem."""
    try:
        name = str(data.get("tool_name", "")).lower()
        if not (name.endswith("send_message") or name.endswith("send_email")):
            return []
        if subject.strip().lower().startswith("re:") or not body.strip():
            return []
        if not re.search(r"\bresume\b", body, re.I):
            return []
        links = [u for u in re.findall(r"https?://[^\s<>\"')]+", body) if "linkedin.com" not in u.lower()]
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
