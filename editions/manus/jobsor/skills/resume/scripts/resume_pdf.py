#!/usr/bin/env python3
"""JOBSOR one-page resume PDF. Plain Python 3, nothing to install.

Usage: python3 resume_pdf.py resume.json out.pdf
Exit 0: written on one page (prints "ok pages=1 size=<font size>").
Exit 3: does not fit on one page even at the smallest size (prints "too long by <N> lines"); drop the least relevant line and retry.
Exit 4: a line is not in the source (prints each one); nothing is written.
Exit 2: bad input (no "source", a wrong shape, or characters the PDF font cannot print).

resume.json:
{
  "source": "<the profile's whole Resume source section, as it is>",
  "profile": "<optional: the profile's About me and Links>",
  "name": "Asha Rao",
  "contact": [{"text": "+91 98xxxxxx"}, {"text": "asha@x.com", "url": "mailto:asha@x.com"}, {"text": "GitHub", "url": "https://github.com/x"}],
  "sections": [
    {"heading": "Experience", "entries": [
      {"title": "Product Intern", "right": "Jan 2026 - Jun 2026", "sub": "Acme", "sub_right": "Bengaluru",
       "link": {"text": "Demo", "url": "https://..."}, "text": "optional plain paragraph",
       "bullets": ["Built the onboarding checklist; activation went from **31% to 44%**"]}
    ]}
  ]
}
**text** is bold. The rupee sign becomes "Rs."; emoji are left out.
Nothing may be added or reworded: every "text", bullet and title is the user's own line of the source (a wrapped line may be joined;
"**", bullet marks, dashes, quotes, spaces and capitals are not compared). A title, sub, right, sub_right, name, contact or link text may
also be one whole part of a source or profile line (between | , ; : ( ) " - " or " at "). Skills are compared comma part by comma part, in any order.
Only the headings Summary, Education, Experience, Projects, Skills, Achievements, Other and Certifications need no source.
"""
import json
import re
import sys
import unicodedata

W_REG = "278,278,355,556,556,889,667,191,333,333,389,584,278,333,278,278,556,556,556,556,556,556,556,556,556,556,278,278,584,584,584,556,1015,667,667,722,722,667,611,778,722,278,500,667,556,833,722,778,667,778,722,667,611,722,667,944,667,667,611,278,278,278,469,556,333,556,556,500,556,556,278,556,556,222,222,500,222,833,556,556,556,556,333,500,278,556,500,722,500,500,500,334,260,334,584,350,556,350,222,556,333,1000,556,556,333,1000,667,333,1000,350,611,350,350,222,222,333,333,350,556,1000,333,1000,500,333,944,350,500,667,278,333,556,556,556,556,260,556,333,737,370,556,584,333,737,333,400,584,333,333,333,556,537,278,333,333,365,556,834,834,834,611,667,667,667,667,667,667,1000,722,667,667,667,667,278,278,278,278,722,722,778,778,778,778,778,584,778,722,722,722,722,667,667,611,556,556,556,556,556,556,889,500,556,556,556,556,278,278,278,278,556,556,556,556,556,556,556,584,611,556,556,556,556,500,556,500"
W_BOLD = "278,333,474,556,556,889,722,238,333,333,389,584,278,333,278,278,556,556,556,556,556,556,556,556,556,556,333,333,584,584,584,611,975,722,722,722,722,667,611,778,722,278,556,722,611,833,722,778,667,778,722,667,611,722,667,944,667,667,611,333,278,333,584,556,333,556,611,556,611,556,333,611,611,278,278,556,278,889,611,611,611,611,389,556,333,611,556,778,556,556,500,389,280,389,584,350,556,350,278,556,500,1000,556,556,333,1000,667,333,1000,350,611,350,350,278,278,500,500,350,556,1000,333,1000,556,333,944,350,500,667,278,333,556,556,556,556,280,556,333,737,370,556,584,333,737,333,400,584,333,333,333,611,556,278,333,333,365,556,834,834,834,611,722,722,722,722,722,722,1000,722,667,667,667,667,278,278,278,278,722,722,778,778,778,778,778,584,778,722,722,722,722,667,667,611,556,556,556,556,556,556,889,556,556,556,556,556,278,278,278,278,611,611,611,611,611,611,611,584,611,611,611,611,611,556,611,556"
W_ITAL = "278,278,355,556,556,889,667,191,333,333,389,584,278,333,278,278,556,556,556,556,556,556,556,556,556,556,278,278,584,584,584,556,1015,667,667,722,722,667,611,778,722,278,500,667,556,833,722,778,667,778,722,667,611,722,667,944,667,667,611,278,278,278,469,556,333,556,556,500,556,556,278,556,556,222,222,500,222,833,556,556,556,556,333,500,278,556,500,722,500,500,500,334,260,334,584,350,556,350,222,556,333,1000,556,556,333,1000,667,333,1000,350,611,350,350,222,222,333,333,350,556,1000,333,1000,500,333,944,350,500,667,278,333,556,556,556,556,260,556,333,737,370,556,584,333,737,333,400,584,333,333,333,556,537,278,333,333,365,556,834,834,834,611,667,667,667,667,667,667,1000,722,667,667,667,667,278,278,278,278,722,722,778,778,778,778,778,584,778,722,722,722,722,667,667,611,556,556,556,556,556,556,889,500,556,556,556,556,278,278,278,278,556,556,556,556,556,556,556,584,611,556,556,556,556,500,556,500"
WIDTHS = {f: [int(x) for x in s.split(",")] for f, s in (("R", W_REG), ("B", W_BOLD), ("I", W_ITAL))}
FONT_NAME = {"R": "Helvetica", "B": "Helvetica-Bold", "I": "Helvetica-Oblique"}
PAGE_W, PAGE_H = 595.28, 841.89  # A4
MARGIN_X, MARGIN_TOP, MARGIN_BOTTOM = 40.0, 36.0, 36.0
SIZES = [10.5, 10.0, 9.5, 9.0]
SWAP = {"₹": "Rs. ", "−": "-", "‐": "-", "‑": "-", "\u00a0": " ", "→": "->", "≤": "<=", "≥": ">=",
        "●": "•", "▪": "•", "◦": "•", "‣": "•", "\u200b": "", "\u200c": "", "\u200d": "", "\ufeff": "", "\u00ad": ""}
HEADINGS = ("summary", "education", "experience", "projects", "skills", "achievements", "other", "certifications")
LABELS = ("demo", "link", "live", "code", "github", "linkedin", "portfolio", "website", "email")
BULLET = r"\s*(?:[-*•·●▪◦‣–—]\s+|\d{1,2}[.)]\s+|#+\s*)"


class BadInput(Exception):
    pass


def no_emoji(text):
    """Emoji and picture signs say nothing about the person and the PDF font has none of them: they are left out."""
    def picture(c):
        return c in "\ufe0e\ufe0f\u20e3" or 0x1F000 <= ord(c) <= 0x1FAFF or 0xE0020 <= ord(c) <= 0xE007F or (
            unicodedata.category(c) == "So" and 0x2300 <= ord(c) <= 0x2BFF)
    return re.sub(r" {2,}", " ", "".join(c for c in text if not picture(c))) if any(map(picture, text)) else text


def clean(text):
    """The text as the PDF can print it. A character that would be lost is an error, never a "?"."""
    text = unicodedata.normalize("NFC", str(text or ""))
    text = no_emoji("".join(SWAP.get(c, c) for c in text))
    text = "".join(" " if c in "\t\r\n" else c for c in text if c in "\t\r\n" or unicodedata.category(c) != "Cc")
    out = []
    for c in text:
        try:
            c.encode("cp1252")
        except UnicodeEncodeError:
            c = unicodedata.normalize("NFKC", c)
            try:
                c.encode("cp1252")
            except UnicodeEncodeError:
                raise BadInput("characters the PDF font cannot print in: %s" % text[:80])
        out.append(c)
    return "".join(out)


def same(text):
    """How a line is compared with the source: only marks, dashes, quotes, spaces and capitals are evened out."""
    text = unicodedata.normalize("NFKC", no_emoji("".join(SWAP.get(c, c) for c in str(text or "")))).replace("**", "")
    text = "".join(c for c in text if c.isspace() or unicodedata.category(c) != "Cc")
    text = text.translate(str.maketrans("\u2018\u2019\u201c\u201d\u2013\u2014\u2012", "''\"\"---"))
    text = re.sub(r"^" + BULLET, "", text)
    return re.sub(r"\s+", " ", text).strip().casefold()


def parts(line):
    return [p for p in (same(x) for x in re.split(r"[,;|:•·]", line)) if p]


def source_lines(text):
    """(every line, every line joined with the lines that wrap from it, the skill comma parts)."""
    raw = str(text or "").splitlines()
    lines, joined, skills, in_skills, any_skills = [], set(), set(), False, False
    for i, line in enumerate(raw):
        if not line.strip():
            continue
        heading = re.match(r"\s*#+\s*(.*)", line) or (same(line).rstrip(":") in HEADINGS and re.match(r"\s*(.*)", line))
        if heading:
            in_skills = "skill" in heading.group(1).lower()
            any_skills = any_skills or in_skills
        elif in_skills:
            skills.update(parts(same(line)))
        lines.append(same(line))
        run = line.strip()
        joined.add(same(run))
        for nxt in raw[i + 1:i + 6]:
            if not nxt.strip() or re.match(BULLET, nxt):
                break
            run = run + " " + nxt.strip()
            joined.add(same(run))
    if not any_skills:
        skills = {p for x in lines for p in parts(x)}
    return lines, joined, skills


def within(piece, lines):
    """The piece is a whole part of a line: from its start or a separator to its end or a separator."""
    piece = re.escape(same(piece))
    rx = re.compile(r"(?:^|[|,;:()•·] ?| - | at |https?://(?:www\.)?)" + piece + r"/?(?=$| ?[|,;:()•·]| - | at |\.$)")
    return any(rx.search(x) for x in lines)


def shape(data):
    """Raise BadInput unless data has the shape in the docstring. null means empty."""
    def obj(v, what):
        if not isinstance(v, dict):
            raise BadInput("%s must be an object" % what)

    def lst(v, what):
        if v is not None and not isinstance(v, list):
            raise BadInput("%s must be a list" % what)
        return v or []

    def texts(d, what, *keys):
        for k in keys:
            if d.get(k) is not None and not isinstance(d[k], str):
                raise BadInput("%s %s must be text" % (what, k))

    obj(data, "the file")
    texts(data, "the", "source", "profile", "name")
    for c in lst(data.get("contact"), "contact"):
        obj(c, "each contact")
        texts(c, "contact", "text", "url")
    for sec in lst(data.get("sections"), "sections"):
        obj(sec, "each section")
        texts(sec, "section", "heading")
        for e in lst(sec.get("entries"), "entries"):
            obj(e, "each entry")
            texts(e, "entry", "title", "right", "sub", "sub_right", "text")
            if e.get("link") is not None:
                obj(e["link"], "link")
                texts(e["link"], "link", "text", "url")
            for b in lst(e.get("bullets"), "bullets"):
                if b is not None and not isinstance(b, str):
                    raise BadInput("each bullet must be text")


def not_in_source(data):
    lines, joined, skills = source_lines(data["source"])
    both = lines + source_lines(data.get("profile"))[0]
    missing = []

    def need(value, ok):
        if value and same(value) and not ok:
            missing.append(value)

    need(data.get("name"), within(data.get("name") or "", both))
    for c in data.get("contact") or []:
        t = c.get("text") or ""
        need(t, within(t, both) or (c.get("url") and same(t) in LABELS))
    for sec in data.get("sections") or []:
        heading = sec.get("heading") or ""
        skill = "skill" in heading.lower()
        need(heading, same(heading).rstrip(":") in HEADINGS or same(heading) in lines)
        for e in sec.get("entries") or []:
            link = (e.get("link") or {}).get("text") or ""
            need(link, same(link) in LABELS or within(link, both))
            values = [(k, e.get(k) or "") for k in ("title", "right", "sub", "sub_right", "text")]
            values += [("bullet", b or "") for b in e.get("bullets") or []]
            for key, v in values:
                if not same(v):
                    continue
                if same(v) in joined or (skill and all(p in skills for p in parts(same(v)))):
                    continue
                need(v, not skill and key not in ("text", "bullet") and within(v, both))
    return missing


def width(text, font, size):
    w = WIDTHS[font]
    total = 0
    for b in text.encode("cp1252"):
        total += w[b - 32] if b >= 32 else 0
    return total * size / 1000.0


def pdf_str(text):
    raw = text.encode("cp1252")
    return "(" + raw.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)").decode("latin-1") + ")"


def runs(text, base="R"):
    """Split "a **b** c" into [(word, font)] tokens, keeping the spaces as separate tokens."""
    parts = clean(text).split("**")
    tokens = []
    for i, part in enumerate(parts):
        font = "B" if i % 2 else base
        word = ""
        for c in part:
            if c == " ":
                if word:
                    tokens.append((word, font))
                    word = ""
                tokens.append((" ", font))
            else:
                word += c
        if word:
            tokens.append((word, font))
    return tokens


def pieces(text, size, max_w, base):
    """The tokens, with a word wider than the line (a long address) cut to fit."""
    for tok, font in runs(text, base):
        while width(tok, font, size) > max_w and len(tok) > 1:
            n = len(tok) - 1
            while n > 1 and width(tok[:n], font, size) > max_w:
                n -= 1
            yield tok[:n], font
            tok = tok[n:]
        yield tok, font


def wrap(text, size, max_w, base="R"):
    lines, line, line_w = [], [], 0.0
    for tok, font in pieces(text, size, max_w, base):
        tw = width(tok, font, size)
        if tok == " ":
            if line:
                line.append((tok, font))
                line_w += tw
            continue
        if line and line_w + tw > max_w:
            while line and line[-1][0] == " ":
                line_w -= width(" ", line[-1][1], size)
                line.pop()
            lines.append(line)
            line, line_w = [], 0.0
        line.append((tok, font))
        line_w += tw
    while line and line[-1][0] == " ":
        line.pop()
    if line:
        lines.append(line)
    return lines


class Page:
    def __init__(self):
        self.ops = []
        self.links = []

    def text(self, x, y, s, font, size):
        if s:
            self.ops.append("BT /F%s %.2f Tf %.2f %.2f Td %s Tj ET" % (font, size, x, y, pdf_str(s)))

    def line_runs(self, x, y, line, size):
        for tok, font in line:
            self.text(x, y, tok, font, size)
            x += width(tok, font, size)

    def rule(self, y):
        self.ops.append("0.6 w %.2f %.2f m %.2f %.2f l S" % (MARGIN_X, y, PAGE_W - MARGIN_X, y))

    def link(self, x, y, w, h, url):
        self.links.append((x, y - 2, x + w, y + h, url))


def line_width(line, size):
    return sum(width(t, f, size) for t, f in line)


def row(page, y, left, right, font, size, lead, link=None):
    """A title or sub line with its date or city on the right; whatever does not fit goes on further lines."""
    max_w = PAGE_W - 2 * MARGIN_X
    right_lines = wrap(right, size, max_w * 0.45, font)
    taken = max([line_width(x, size) for x in right_lines] or [-10.0]) + 10
    left_lines = wrap(left, size, max_w - taken, font)
    for i in range(max(len(left_lines), len(right_lines))):
        if i < len(left_lines):
            page.line_runs(MARGIN_X, y - i * lead, left_lines[i], size)
        if i < len(right_lines):
            page.line_runs(PAGE_W - MARGIN_X - line_width(right_lines[i], size), y - i * lead, right_lines[i], size)
    y_last = y - (max(len(left_lines), len(right_lines), 1) - 1) * lead
    if link and link.get("url"):
        lt = clean(link.get("text")).replace("**", "") or "Link"
        small = size - 0.5
        lx = MARGIN_X + (line_width(left_lines[-1], size) + width("  ", "R", size) if left_lines else 0)
        room = max_w - (taken if len(left_lines) <= len(right_lines) else 0)
        ly = y - (max(len(left_lines), 1) - 1) * lead
        if lx + width(lt, "R", small) > MARGIN_X + room:
            lx, ly = MARGIN_X, y_last - lead
            y_last = ly
        lines = wrap(lt, small, max_w)
        for i, ln in enumerate(lines):
            page.line_runs(lx, ly - i * lead, ln, small)
        page.link(lx, ly, line_width(lines[0], small), size, link["url"])
        y_last = min(y_last, ly - (len(lines) - 1) * lead)
    return y_last - lead


def layout(data, size, page):
    """Draw at this size; return the y reached (negative overflow means it did not fit)."""
    lead = size * 1.28
    max_w = PAGE_W - 2 * MARGIN_X
    y = PAGE_H - MARGIN_TOP - size * 1.8
    name = clean(data.get("name")).replace("**", "")
    nsize = size + 7
    if width(name, "B", nsize) > max_w:
        nsize *= max_w / width(name, "B", nsize)
    page.text((PAGE_W - width(name, "B", nsize)) / 2, y, name, "B", nsize)
    y -= lead * 1.35

    csize = size - 0.5
    sep = "  |  "
    rows = [[]]
    for c in data.get("contact") or []:
        t = clean(c.get("text")).replace("**", "")
        if not t:
            continue
        # one item wider than the page is cut across lines
        for ln in wrap(t, csize, max_w):
            piece = "".join(x for x, _ in ln)
            used = sum(width(x, "R", csize) + width(sep, "R", csize) for x, _ in rows[-1])
            if rows[-1] and used + width(piece, "R", csize) > max_w:
                rows.append([])
            rows[-1].append((piece, c.get("url")))
    if rows[0]:
        for items in rows:
            total = sum(width(t, "R", csize) for t, _ in items) + width(sep, "R", csize) * (len(items) - 1)
            x = (PAGE_W - total) / 2
            for i, (t, url) in enumerate(items):
                if i:
                    page.text(x, y, sep, "R", csize)
                    x += width(sep, "R", csize)
                page.text(x, y, t, "R", csize)
                tw = width(t, "R", csize)
                if url:
                    page.link(x, y, tw, csize, url)
                x += tw
            y -= lead
        y += lead * 0.4

    for section in data.get("sections") or []:
        entries = section.get("entries") or []
        if not entries:
            continue
        y -= lead * 0.75
        for i, ln in enumerate(wrap(section.get("heading") or "", size + 1, max_w, "B")):
            if i:
                y -= lead
            page.line_runs(MARGIN_X, y, ln, size + 1)
        y -= 3.5
        page.rule(y)
        y -= lead * 0.95
        for e in entries:
            title, right = e.get("title") or "", e.get("right") or ""
            if title or right:
                y = row(page, y, title, right, "B", size, lead, e.get("link"))
            sub, sub_right = e.get("sub") or "", e.get("sub_right") or ""
            if sub or sub_right:
                y = row(page, y, sub, sub_right, "I", size, lead)
            if e.get("text"):
                for ln in wrap(e["text"], size, max_w):
                    page.line_runs(MARGIN_X, y, ln, size)
                    y -= lead
            indent = 11.0
            for b in e.get("bullets") or []:
                for i, ln in enumerate(wrap(b or "", size, max_w - indent)):
                    if i == 0:
                        page.text(MARGIN_X + 2, y, "\u2022", "R", size)
                    page.line_runs(MARGIN_X + indent, y, ln, size)
                    y -= lead
            y -= lead * 0.3
    return y


def build(page):
    objs = []
    font_ids = {}
    for key in ("R", "B", "I"):
        objs.append("<< /Type /Font /Subtype /Type1 /BaseFont /%s /Encoding /WinAnsiEncoding >>" % FONT_NAME[key])
        font_ids[key] = len(objs)
    stream = "\n".join(page.ops).encode("latin-1")
    objs.append(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream")
    content_id = len(objs)
    annot_ids = []
    for (x1, y1, x2, y2, url) in page.links:
        u = "".join(c if " " <= c <= "~" else "".join("%%%02X" % x for x in c.encode("utf-8")) for c in str(url))
        u = u.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        objs.append("<< /Type /Annot /Subtype /Link /Rect [%.2f %.2f %.2f %.2f] /Border [0 0 0] /A << /S /URI /URI (%s) >> >>" % (x1, y1, x2, y2, u))
        annot_ids.append(len(objs))
    pages_id = len(objs) + 2
    fonts = " ".join("/F%s %d 0 R" % (k, v) for k, v in font_ids.items())
    annots = (" /Annots [%s]" % " ".join("%d 0 R" % a for a in annot_ids)) if annot_ids else ""
    objs.append("<< /Type /Page /Parent %d 0 R /MediaBox [0 0 %.2f %.2f] /Resources << /Font << %s >> >> /Contents %d 0 R%s >>"
                % (pages_id, PAGE_W, PAGE_H, fonts, content_id, annots))
    page_id = len(objs)
    objs.append("<< /Type /Pages /Kids [%d 0 R] /Count 1 >>" % page_id)
    objs.append("<< /Type /Catalog /Pages %d 0 R >>" % pages_id)
    catalog_id = len(objs)
    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for i, o in enumerate(objs, 1):
        offsets.append(len(out))
        body = o if isinstance(o, bytes) else o.encode("latin-1")
        out += b"%d 0 obj\n" % i + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1)
    for off in offsets:
        out += b"%010d 00000 n \n" % off
    out += b"trailer\n<< /Size %d /Root %d 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, catalog_id, xref)
    return bytes(out)


def main():
    if len(sys.argv) != 3:
        print("usage: resume_pdf.py resume.json out.pdf")
        return 2
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            data = json.load(f)
        shape(data)
        if not (data.get("source") or "").strip():
            raise BadInput('"source" is required: copy the profile\'s whole Resume source section into it')
        missing = not_in_source(data)
        if missing:
            print("not in the source (%d):" % len(missing))
            for line in missing:
                print("- " + line)
            return 4
        for size in SIZES:
            page = Page()
            y = layout(data, size, page)
            if y >= MARGIN_BOTTOM:
                pdf = build(page)
                with open(sys.argv[2], "wb") as f:
                    f.write(pdf)
                print("ok pages=1 size=%s" % size)
                return 0
    except BadInput as err:
        print("bad input: %s" % err)
        return 2
    except Exception as err:  # never a traceback
        print("bad input: %s: %s" % (type(err).__name__, err))
        return 2
    lines = int((MARGIN_BOTTOM - y) / (SIZES[-1] * 1.28)) + 1
    print("too long by %d lines" % lines)
    return 3


if __name__ == "__main__":
    sys.exit(main())
