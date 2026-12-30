#!/usr/bin/env python3
"""JOBSOR function check. Plain Python 3, nothing to install, no network.

Says whether a person's title is right for a peer ask, a referral ask or a pitch for a job.

Usage: python3 -I fit.py --job "<job title>" --size <employees|mnc|unknown> --contact peer|referrer|pitch|likely --person "<title>"
                         [--person "<title>" ...] [--posted-job <index, 0-based, may repeat>] [--fallback]
Prints one JSON object: {"job_function", "people": [{"title", "function", "fit", "ok", "why", "level"}], "fallback_order"}.
Exit 0 = every person ok, 3 = at least one is not ok, 2 = bad input.
--posted-job N means person number N (0-based) posted the job. --fallback means the same-function search is exhausted.
--size is a plain number, a band like 11-50 (or 10,001+), mnc or unknown; anything else is an error (exit 2), never a guess.
A company of 51 people and up (and every MNC, and unknown) never leaves the job's function and its neighbours.
A job title whose function is unknown still matches a person whose title says the same work ("Supply Chain Planner").
--contact likely: a likely manager, used only when no hiring manager is confirmed. Never confirmed: same function, a level above the
job, never HR, a founder or a CEO, and not too senior for the size of the company. "level" is 0 intern, 1 junior or associate, 2 plain,
3 senior, 4 lead or people manager, 5 group or senior manager or AVP, 6 head or director, 7 VP or chief.

Confidence (0.2.61): decides who goes on LinkedIn. It runs the check above first; a person who fails it gets no score.
Usage: python3 -I fit.py confidence --job "<job title>" --size <employees|mnc|unknown> --contact pitch|peer --person "<title>"
                         --proof posted|hiring-team|named|profile|team-page|search [--proof-date YYYY-MM-DD]
                         [--india yes|no] [--shared yes|no] [--senior head|senior|manager|ic|other] [--posted-job] [--fallback] [--today YYYY-MM-DD]
Prints {"eligible", "score", "linkedin", "parts", "label", "why"}. Exit 0 = score 80 or more (LinkedIn), 3 = lower or not eligible, 2 = bad input.
--india yes means the person is in India and the job is in India. --proof-date matters only for "profile" (6 months old or less).
"""
import argparse
import json
import re
import sys
from datetime import date, datetime

# ---- The one table to edit. Checked in this order, the first hit wins. ----
FUNCTIONS = [
    # "Hiring Manager" is a relation, not a function, and "Talent" alone may be a company's name: only these phrases.
    ("hr", ["recruiter", "recruiting", "recruitment", "talent acquisition", "talent advisor", "talent partner", "talent lead",
            "talent manager", "talent specialist", "talent operations", "head of talent", "vp talent", "director of talent",
            "chief talent", "ta specialist", "ta lead", "ta manager", "ta partner", "ta executive", "sourcer", "campus hiring",
            "hiring specialist", "hiring lead", "hiring partner", "hiring coordinator", "hiring executive", "staffing specialist",
            "staffing manager", "staffing lead", "staffing consultant", "staffing coordinator", "staffing executive",
            "human capital", "hr", "human resources", "people operations", "people ops", "people partner", "hrbp",
            "head of people", "vp people", "director of people", "people officer", "people & culture", "people and culture",
            "people & talent", "people and talent", "people lead", "people manager", "मानव संसाधन"]),
    ("content", ["research analyst", "technical research analyst", "content", "trainer", "instructor", "teaching", "curriculum",
                 "academic", "faculty", "mentor"]),
    ("solutions", ["forward deployed", "forward-deployed", "deployed engineer", "solutions engineer", "solution engineer",
                   "solutions architect", "solution architect", "solution consultant", "solutions consultant",
                   "customer engineer", "field engineer", "implementation", "presales", "pre-sales", "sales engineer",
                   "technical consultant", "professional services"]),
    ("founders_office", ["founder's office", "founders office", "founder office", "chief of staff", "generalist"]),
    # "founding engineer" and the like belong to engineering or ai_data: they are cut out before this row is read.
    ("leadership", ["group ceo", "chairman", "board", "founder", "co-founder", "cofounder", "ceo", "managing director",
                    "president"]),
    ("product", ["product manager", "product management", "product owner", "product analyst", "product lead", "head of product",
                 "vp product", "cpo"]),
    ("business_analysis", ["business analyst", "business analysis", "business systems analyst"]),
    ("sales_gtm", ["partner", "partners", "partnership", "partnerships", "alliance", "alliances", "channel", "gtm",
                   "go-to-market", "sales", "account executive", "account manager", "business development", "bdr", "sdr",
                   "growth", "revenue", "customer success"]),
    ("marketing", ["marketing", "brand", "community", "social media", "seo", "demand generation"]),
    ("product", ["product manager", "product owner", "product lead", "head of product", "vp product", "cpo", "pm"]),
    ("design", ["designer", "design", "ux", "ui"]),
    ("ai_data", ["machine learning", "ml", "ai", "artificial intelligence", "llm", "genai", "gen ai", "nlp", "data scientist",
                 "data science", "data engineer", "data analyst", "analytics", "applied scientist", "research scientist",
                 "computer vision", "mlops"]),
    ("engineering", ["engineer", "engineering", "developer", "sde", "swe", "software", "programmer",
                     "member of technical staff", "mts", "smts", "pmts", "devops", "sre", "platform", "backend", "back-end",
                     "frontend", "front-end", "full stack", "fullstack", "architect", "tech lead", "technical lead", "cto",
                     "qa", "test"]),
    ("operations", ["operations", "ops", "finance", "financial", "accountant", "accounting", "data entry", "legal", "admin", "procurement"]),
    ("product", ["product"]),  # last resort: "Director of Product", "Chief Product Officer"
    ("ai_data", ["data"]),  # last resort: "Head of Data", "Chief Data Officer"
]
FOUNDING = ["founding engineer", "founding ai engineer", "founding member of technical staff", "founding"]
NEIGHBOURS = [("engineering", "ai_data"), ("engineering", "solutions"), ("ai_data", "solutions"), ("product", "design"),
              ("sales_gtm", "marketing"), ("business_analysis", "product"), ("business_analysis", "ai_data")]
FALLBACK_AFTER_NEIGHBOURS = ["product", "ai_data", "solutions", "founders_office", "sales_gtm", "marketing"]
HEAD_WORDS = ["head", "vp", "vice president", "director", "chief", "cto", "cdo", "cpo", "engineering manager", "manager", "lead"]
NO_PITCH_LEADERS = ["group ceo", "chairman", "board", "president"]
SMALL = 50  # a company of this many people or fewer may be asked across teams, after the same-function search


def has(title, words):
    for w in words:
        if re.search(r"(?<![\w'-])" + re.escape(w) + r"(?![\w'-])", title):
            return True
    return False


KEEP_HYPHEN = ("co-founder", "forward-deployed", "full-stack", "front-end", "back-end", "go-to-market", "pre-sales")


def norm(title):
    """Lower case, one space, hyphens as spaces except in the words above ("SDE-2" reads as "SDE 2"), "H.R." as "hr", and
    "vice president" written as "vp" (so that "president" never matches it)."""
    t = str(title or "").lower().replace("’", "'")
    t = re.sub(r"\bh\.\s?r\b\.?", "hr", t)
    for w in KEEP_HYPHEN:
        t = t.replace(w, w.replace("-", "\0"))
    t = re.sub(r"[-‐‑]", " ", t).replace("\0", "-")
    t = re.sub(r"\s+", " ", t).strip()
    return re.sub(r"\bvice[ -]president\b", "vp", t)


def classify(title):
    t = norm(title)
    if has(t, FOUNDING):
        t = re.sub(r"founding(?! office)", " ", t)  # the word "founding" is not a founder; read the rest
    for name, words in FUNCTIONS:
        if has(t, words):
            return name
    return "unknown"


def neighbours_of(fn):
    return [b if a == fn else a for a, b in NEIGHBOURS if fn in (a, b)]


def fallback_order(job_fn):
    order = neighbours_of(job_fn)
    for f in FALLBACK_AFTER_NEIGHBOURS:
        if f != job_fn and f not in order:
            order.append(f)
    return [f for f in order if f != "hr"]


NUMBER = r"(?:\d{1,3}(?:,\d{2,3})+|\d+)"
SIZE_RE = NUMBER + r"(?:\+|\s*[-–]\s*" + NUMBER + r")?"  # "40", "11-50", "10,001+"
SIZE_WORDS = r"\s*(?:employees|people)"
SIZE_ERROR = "size must be a number, a band like 11-50, mnc or unknown"


def size_text(size):
    """Small letters, "5k" and "1.5K+" as full numbers, no word "employees" or "people" after the number."""
    s = re.sub(r"(?<=[\dk+])" + SIZE_WORDS + "$", "", str("" if size is None else size).strip().lower())
    return re.sub(r"(?<![\d.,])(\d{1,4})(?:\.(\d))?k(?![a-z\d])", lambda m: str(int(m.group(1)) * 1000 + int(m.group(2) or 0) * 100), s)


def valid_size(size):
    s = size_text(size)
    return s in ("", "unknown", "mnc") or re.fullmatch(SIZE_RE, s) is not None


def parse_size(size):
    """A number of people (top of a band), or None for mnc, unknown and anything valid_size refuses (never a guess)."""
    s = size_text(size)
    if s in ("", "unknown", "mnc") or not valid_size(s):
        return None
    return max(int(x) for x in re.findall(r"\d+", s.replace(",", "")))


SENIORITY_WORDS = {"intern", "trainee", "junior", "jr", "associate", "assistant", "senior", "sr", "lead", "principal", "staff",
                   "head", "manager", "director", "vp", "chief", "i", "ii", "iii", "of", "the", "and", "for", "a"}
GENERIC_WORDS = {"analyst", "specialist", "coordinator", "consultant", "officer", "advisor", "expert", "executive", "professional",
                 "engineer"}
# In these job names "manager" is the name of the job, not a people manager.
JOB_NAME_MANAGER = r"\b(product|project|program|programme|account|community|customer success) manager\b"


def same_title(job_title, person_title):
    """True when two titles name the same work, for a job whose function is not in the table."""
    a, b = (set(re.findall(r"[a-z0-9]+", norm(t))) - SENIORITY_WORDS for t in (job_title, person_title))
    shared = a & b - GENERIC_WORDS
    return bool(shared) and (a <= b or b <= a or len(shared) >= 2)


def level(title):
    """0 intern, 1 junior or associate, 2 plain, 3 senior, 4 lead or people manager, 5 group, 6 head or director, 7 VP or chief."""
    t = re.sub(r"\blead generation\b", " ", norm(title))
    found = []
    if has(t, ["principal group product manager"]):
        found.append(5)
    elif has(t, ["principal product manager"]):
        found.append(4)
    avp = r"\b(avp|(assistant|associate) vp)\b"
    if re.search(avp, t):
        found.append(5)
        t = re.sub(avp, " ", t)
    people = re.sub(JOB_NAME_MANAGER, r"\1", t)
    senior = has(people, ["senior", "sr"])
    if has(people, ["manager"]):
        found.append(5 if senior else 4)
    for points, words in ((7, ["vp", "chief", "cto", "cdo", "cpo"]), (6, ["head", "director"]), (5, ["group"]), (4, ["lead"]),
                          (3, ["senior", "sr", "staff", "architect", "principal"])):
        if has(people, words):
            found.append(points)
    if has(people, ["intern", "trainee"]):
        found.append(0)
    if found:
        return max(found)
    return 1 if has(people, ["associate", "junior", "jr", "assistant"]) else 2


def job_level(job_title):
    """The job's level, where an analyst title with no seniority word counts as 1."""
    lv = level(job_title)
    if lv == 2 and has(norm(job_title), ["analyst"]) and not has(norm(job_title), ["ii", "iii"]):
        return 1
    return lv


def likely_check(job_title, n, person_title, same, posted_job):
    """(ok, fit, why) for a likely manager: nobody is confirmed, and this person's title is the closest above the job."""
    pf = classify(person_title)
    fit = "same" if same else "neighbour" if pf in neighbours_of(classify(job_title)) else "other"
    if posted_job:
        return False, fit, "posted the job: confirmed, use pitch"
    if pf == "leadership":
        return False, "never", "a founder or CEO is never a likely manager: the founder rule applies"
    if not same:
        return False, fit, "a likely manager must be in the same function as the job"
    lv, jl = level(person_title), job_level(job_title)
    senior_pm = lv == 3 and jl <= 1 and has(norm(person_title), ["product manager"])
    if lv <= jl or (lv < 4 and not senior_pm):
        return False, fit, "same level as the job: a colleague, not the manager"
    if n is not None and n <= SMALL:
        top = 7
    elif n is not None and n <= 1000:
        top = 7 if jl >= 4 else 6
    else:
        top = 5 if jl <= 2 else 6 if jl == 3 else 7
    if lv > top:
        return False, fit, "too senior for this job at a company this size"
    return True, fit, "works above this job in the same function"


def check(job_title, size, contact, person_title, posted_job=False, fallback=False):
    """Returns (ok, fit, why). contact is peer, referrer, pitch or likely. size is a number, 'mnc' or 'unknown'."""
    jf = classify(job_title)
    pf = classify(person_title)
    n = parse_size(size)
    small = n is not None and n <= SMALL
    t = norm(person_title)
    if pf == "hr":
        return False, "never", "HR gets the recruiter note, never a peer ask, referral ask or pitch"
    same = (pf == jf and pf != "unknown") or (jf == "unknown" and pf != "leadership" and same_title(job_title, person_title))
    if contact == "likely":
        return likely_check(job_title, n, person_title, same, posted_job)
    if contact == "pitch":
        if posted_job:
            return True, "same" if pf == jf else "other", "posted the job: they know the context"
        if pf == "leadership":
            if has(t, NO_PITCH_LEADERS):
                return False, "never", "never pitch a group CEO, chairman, board member or president for one role"
            if small:
                return True, "other", "founder or CEO at a company of 50 people or fewer"
            return False, "other", "a founder or CEO is pitched only at 50 people or fewer, or if they posted the job"
        mine = same or pf in neighbours_of(jf)
        if mine and has(t, HEAD_WORDS):
            # "manager" in "product manager" and the like heads nothing: it counts only above the job's level.
            if not has(re.sub(JOB_NAME_MANAGER, r"\1", t), HEAD_WORDS) and level(person_title) <= job_level(job_title):
                return False, "same" if same else "neighbour", "a colleague at the same level, not a head of the function"
            return True, "same" if same else "neighbour", "head of the job's function"
        if mine:
            return False, "same" if same else "neighbour", "not a head of the function: pitch the poster or the head"
        return False, "other", "pitch goes to the poster or the head of the job's function"
    if same:
        return True, "same", "same function"
    if pf in neighbours_of(jf):
        return True, "neighbour", "neighbouring function"
    if pf == "leadership" and small:
        return True, "other", "founder at a company of 50 people or fewer"
    if fallback and small:
        return True, "other", "other team, allowed because the company has 50 people or fewer and the same-function search is done"
    return False, "other", "other team allowed only at 50 people or fewer, after the same-function search"


# ---- Confidence score (the table is in the find-people skill) ----
CONF_THRESHOLD = 80
PROOF_POINTS = {"posted": 35, "hiring-team": 30, "named": 30, "profile": 25, "team-page": 20, "search": 10}
PROOF_OLD = 10  # a profile title older than 6 months (or with no date)
PROOF_LABEL = {"posted": "posted this job", "hiring-team": "in the hiring-team box", "named": "named by someone at the company",
               "profile": "profile shows company", "team-page": "on the team page", "search": "search result only"}
SENIORS = ["head", "senior", "manager", "ic", "other"]


def parse_date(s):
    try:
        return datetime.strptime(str(s), "%Y-%m-%d").date()
    except ValueError:
        return None


def confidence(job_title, size, contact, person_title, proof, proof_date=None, india=False, shared=False, senior="other",
               posted_job=False, fallback=False, today=None):
    """Score 0 to 100 for one person. contact is pitch or peer. Returns a dict; "eligible" is False (and "score" None) if the
    function check fails."""
    ok, fit, why = check(job_title, size, contact, person_title, posted_job, fallback)
    if not ok:
        return {"eligible": False, "score": None, "linkedin": False, "parts": {}, "label": "not eligible: " + why, "why": why}
    n = parse_size(size)
    small = n is not None and n <= SMALL
    if fit == "same":
        fn_pts, fn_label = 35, "same function"
    elif fit == "neighbour":
        fn_pts, fn_label = 20, "neighbouring function"
    elif small or posted_job:
        fn_pts, fn_label = 5, "other team"
    else:
        fn_pts, fn_label = 0, "other team"
    pr_pts, pr_label = PROOF_POINTS[proof], PROOF_LABEL[proof]
    if proof == "profile":
        d, t = parse_date(proof_date), today or date.today()
        if d is None or not 0 <= (t - d).days <= 183:
            pr_pts, pr_label = PROOF_OLD, "profile shows company, older than 6 months"
    if contact == "pitch":
        who = 15 if (posted_job or senior == "head") else 10 if senior in ("senior", "manager") else 0
    else:
        who = 15 if senior in ("ic", "senior") else 10 if senior in ("manager", "head") else 5
    place = 10 if india else 0
    shared_pts = 5 if shared else 0
    score = min(100, fn_pts + pr_pts + who + place + shared_pts)
    label = "%d: %s, %s" % (score, fn_label, pr_label) + (", India" if india else "") + (", shared college or company" if shared else "")
    return {"eligible": True, "score": score, "linkedin": score >= CONF_THRESHOLD,
            "parts": {"function": fn_pts, "proof": pr_pts, "person": who, "place": place, "shared": shared_pts}, "label": label, "why": why}


def main_confidence(argv):
    p = argparse.ArgumentParser(prog="fit.py confidence")
    p.add_argument("--job", required=True)
    p.add_argument("--size", default="unknown")
    p.add_argument("--contact", choices=["pitch", "peer"], required=True)
    p.add_argument("--person", required=True)
    p.add_argument("--proof", choices=sorted(PROOF_POINTS), required=True)
    p.add_argument("--proof-date")
    p.add_argument("--india", choices=["yes", "no"], default="no")
    p.add_argument("--shared", choices=["yes", "no"], default="no")
    p.add_argument("--senior", choices=SENIORS, default="other")
    p.add_argument("--posted-job", action="store_true")
    p.add_argument("--fallback", action="store_true")
    p.add_argument("--today")
    try:
        a = p.parse_args(argv)
    except SystemExit:
        return 2
    if not valid_size(a.size):
        print(json.dumps({"error": "--" + SIZE_ERROR}))
        return 2
    for name in ("proof_date", "today"):
        v = getattr(a, name)
        if v is not None and parse_date(v) is None:
            print(json.dumps({"error": "--%s must look like 2026-12-09" % name.replace("_", "-")}))
            return 2
    r = confidence(a.job, a.size, a.contact, a.person, a.proof, a.proof_date, a.india == "yes", a.shared == "yes", a.senior,
                   a.posted_job, a.fallback, parse_date(a.today) if a.today else None)
    print(json.dumps(r, ensure_ascii=False))
    return 0 if r["linkedin"] else 3


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "confidence":
        return main_confidence(sys.argv[2:])
    p = argparse.ArgumentParser()
    p.add_argument("--job", required=True)
    p.add_argument("--size", default="unknown")
    p.add_argument("--contact", choices=["peer", "referrer", "pitch", "likely"], required=True)
    p.add_argument("--person", action="append", required=True)
    p.add_argument("--posted-job", type=int, action="append", default=[])
    p.add_argument("--fallback", action="store_true")
    try:
        a = p.parse_args()
    except SystemExit:
        return 2
    if not valid_size(a.size):
        print(json.dumps({"error": "--" + SIZE_ERROR}))
        return 2
    if any(i < 0 or i >= len(a.person) for i in a.posted_job):
        print(json.dumps({"error": "--posted-job must be the 0-based number of a --person"}))
        return 2
    jf = classify(a.job)
    people, all_ok = [], True
    for i, title in enumerate(a.person):
        ok, fit, why = check(a.job, a.size, a.contact, title, i in a.posted_job, a.fallback)
        all_ok = all_ok and ok
        people.append({"title": title, "function": classify(title), "fit": fit, "ok": ok, "why": why, "level": level(title)})
    print(json.dumps({"job_function": jf, "people": people, "fallback_order": fallback_order(jf)}, ensure_ascii=False))
    return 0 if all_ok else 3


if __name__ == "__main__":
    sys.exit(main())
