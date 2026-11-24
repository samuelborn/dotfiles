#!/usr/bin/env python3
"""Fetch POSIX.1-2024 (Issue 8) pages and ISO C17 clauses as numbered sentences.

Subcommands:
  page <name|url>... --out DIR   Fetch Issue 8 pages. Writes DIR/<name>.json and DIR/<name>.md for each.
                                 <name>: strcmp | string.h | V2_chap02 | V1_chap03 | full URL.
                                 The .md leaves out EXAMPLES and the CHANGE HISTORY before Issue 8 (they stay in the .json).
  xsh2 <func>... --out DIR       Report membership of each <func> in the XSH 2 lists
                                 (async-signal-safe, not thread-safe, cancellation points, async-cancel-safe),
                                 every XSH 2 sentence that names <func>(), and the general rules of XSH 2.1.1.
  c17 <clause>... --out DIR      Extract ISO C17 clauses (N2176 ballot draft) as numbered paragraphs.
                                 Writes DIR/c17-<clause>.md and merges into DIR/c17.json.
  c17-find <func>...             Print the C17 clause headings that name <func>.

Sentence ids are stable for a given page version. Text shaded with a margin code is wrapped as
⟦CODE⟧ ... ⟦/CODE⟧ in "marked"; "text" has the markers removed.
Only the Python standard library and pdftotext (for c17) are needed.
"""
import argparse
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import unicodedata
import urllib.request
from datetime import date
from html.parser import HTMLParser

BASE = "https://pubs.opengroup.org/onlinepubs/9799919799/"
N2176_URL = "https://teaching.csse.uwa.edu.au/units/CITS2002/resources/n2176.pdf"
N2176_SHA256 = "092e6b30d661892b6d7a9f264f74b839e75e028976c81b28202fbbe62708da56"
CACHE = os.path.expanduser("~/.cache/libc-req")

SECTION_PREFIX = {
    "NAME": "NAME", "SYNOPSIS": "SYN", "DESCRIPTION": "DESC", "RETURN VALUE": "RET",
    "ERRORS": "ERR", "EXAMPLES": "EXM", "APPLICATION USAGE": "USE", "RATIONALE": "RAT",
    "FUTURE DIRECTIONS": "FUT", "SEE ALSO": "SEE", "CHANGE HISTORY": "HIST",
}
NORMATIVE_MANSECT = {"SYNOPSIS", "DESCRIPTION", "RETURN VALUE", "ERRORS"}
BLOCK_TAGS = {"p", "li", "dt", "dd", "pre", "table", "h1", "h2", "h3", "h4", "h5", "h6",
              "div", "blockquote", "center", "ol", "ul", "dl"}
ABBREV = ("e.g.", "i.e.", "etc.", "Std.", "vs.", "No.", "Vol.", "cf.", "approx.")


def norm(s):
    """Normalisation shared with check.py for quote matching."""
    s = unicodedata.normalize("NFC", s)
    s = re.sub(r"⟦/?[^⟧]*⟧", " ", s)
    s = s.replace(" ", " ").replace("‘", "'").replace("’", "'")
    s = s.replace("“", '"').replace("”", '"').replace("—", "-").replace("–", "-")
    return re.sub(r"\s+", " ", s).strip()


def resolve(name):
    if name.startswith("http"):
        url = name
    elif name.startswith("V1_") or name.endswith(".h"):
        url = BASE + "basedefs/" + name + ".html"
    elif name.startswith("V2_"):
        url = BASE + "functions/" + name + ".html"
    else:
        url = BASE + "functions/" + name + ".html"
    if "/onlinepubs/9799919799/" not in url:
        sys.exit(f"error: {url} is not a POSIX.1-2024 (Issue 8) page; expected a URL under {BASE}")
    stem = url.rstrip("/").split("/")[-1].split("#")[0]
    stem = stem[:-5] if stem.endswith(".html") else stem
    return url.split("#")[0], stem


def fetch(url, dest):
    if not os.path.exists(dest):
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "libc-req/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
        except OSError as e:
            sys.exit(f"error: cannot fetch {url}: {e}\nDo not write this text from memory. Report the source as unresolved.")
        with open(dest, "wb") as f:
            f.write(data)
    with open(dest, "rb") as f:
        return f.read().decode("utf-8", errors="replace")


class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.started = False
        self.stopped = False
        self.skip = 0              # inside nav table / script
        self.section = None        # top heading title (mansect) or numbered chapter heading
        self.number = None         # chapter section number, e.g. "2.3"
        self.subsection = None
        self.anchor = None
        self.pending_anchor = None
        self.normative = True
        self.informative_box = False
        self.blocks = []           # dicts: section, number, subsection, anchor, normative, kind, marked, ctx, term
        self.buf = []
        self.kind = "p"
        self.in_sup = False
        self.sup_text = []
        self.pending_code = None
        self.opt_stack = []
        self.in_pre = 0
        self.in_synopsis = False
        self.table_depth = 0
        self.row = None
        self.row_is_header = False
        self.header_cells = None
        self.cell = None
        self.list_ctx = []         # stack of lead-in block indexes
        self.last_para = None
        self.dt_text = None
        self.note_next = False
        self.heading = None
        self.links = []

    # --- helpers -----------------------------------------------------------
    def emit(self, s):
        if self.cell is not None:
            self.cell.append(s)
        else:
            self.buf.append(s)

    def flush(self, kind=None):
        text = "".join(self.buf)
        self.buf = []
        links, self.links = self.links, []
        if self.in_pre:
            text = text.strip("\n")
        elif kind == "syn" or self.in_synopsis:
            text = "\n".join(re.sub(r"\s+", " ", l.replace(" ", " ")).strip() for l in text.split("\n")).strip()
        else:
            text = re.sub(r"\s+", " ", text.replace(" ", " ")).strip()
        if not text or self.section is None:
            return
        k = kind or self.kind
        if k == "dt":
            self.dt_text = text
            return
        term = None
        normative = self.normative and not self.informative_box
        if k == "dd":
            if self.dt_text and self.dt_text.rstrip(":").lower() == "note":
                normative, k = False, "note"
            elif self.dt_text:
                term = self.dt_text
            self.dt_text = None
        if self.section in SECTION_PREFIX and self.section not in NORMATIVE_MANSECT:
            normative = False
        ctx = self.list_ctx[-1] if (self.list_ctx and k in ("li", "dd", "row", "note")) else None
        self.blocks.append(dict(section=self.section, number=self.number, subsection=self.subsection,
                                anchor=self.anchor, normative=normative, kind=k, marked=text,
                                ctx=ctx, term=term, links=links))
        if k in ("p", "li", "dd", "div", "blockquote"):
            self.last_para = len(self.blocks) - 1

    # --- parser callbacks --------------------------------------------------
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if self.stopped:
            return
        if tag == "a" and (a.get("name") == "top" or a.get("id") == "top"):
            self.started = True
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6") and not self.started:
            self.started = True
        if not self.started:
            return
        if tag == "a" and a.get("href") == "#top":
            self.flush()
            self.stopped = True
            return
        if self.skip:
            if tag in ("table", "script", "div"):
                self.skip += 1
            return
        if (tag == "table" and "nav" in (a.get("class") or "")) or tag == "script" or \
                (tag == "div" and a.get("class") in ("NAVHEADER", "NAVFOOTER")):
            self.skip = 1
            return
        if tag == "a" and (a.get("name") or a.get("id")) and (a.get("name") or a.get("id")).startswith("tag_"):
            self.pending_anchor = a.get("name") or a.get("id")
        if tag == "a" and a.get("href") and not a["href"].startswith("javascript"):
            self.links.append(a["href"])
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.flush()
            self.heading = []
            return
        if tag == "sup":
            self.in_sup = True
            self.sup_text = []
            return
        if tag == "img":
            alt = a.get("alt", "")
            if "Option Start" in alt:
                code = self.pending_code or "?"
                self.pending_code = None
                self.opt_stack.append(code)
                self.emit(f" ⟦{code}⟧ ")
            elif "Option End" in alt:
                code = self.opt_stack.pop() if self.opt_stack else "?"
                self.emit(f" ⟦/{code}⟧ ")
            return
        if tag == "br":
            self.emit("\n" if (self.in_pre or self.in_synopsis) else " ")
            return
        if tag == "blockquote" and "synopsis" in (a.get("class") or ""):
            self.flush()
            self.in_synopsis = True
            return
        if tag == "table":
            self.flush()
            self.table_depth += 1
            self.header_cells = None
            self.list_ctx.append(self.last_para)
            return
        if self.table_depth:
            if tag == "tr":
                self.row = []
                self.row_is_header = True
            elif tag in ("td", "th"):
                self.cell = []
                if tag == "td":
                    self.row_is_header = False
            return
        if tag in ("ol", "ul", "dl"):
            self.flush()
            self.list_ctx.append(self.last_para)
            return
        if tag == "pre":
            self.flush()
            self.in_pre += 1
            self.kind = "pre"
            return
        if tag in BLOCK_TAGS:
            self.flush()
            if tag == "div" and "box" in (a.get("class") or ""):
                self.kind = "div"
            elif tag in ("li", "dt", "dd"):
                self.kind = tag
            elif tag == "p" and self.kind not in ("li", "dd"):
                self.kind = "p"

    def handle_endtag(self, tag):
        if self.stopped or not self.started:
            return
        if self.skip:
            if tag in ("table", "script", "div"):
                self.skip -= 1
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6") and self.heading is not None:
            title = re.sub(r"\s+", " ", "".join(self.heading)).strip()
            self.heading = None
            m = re.match(r"^(\d+(?:\.\d+)*)\s+(.*)$", title)
            if title in SECTION_PREFIX or title.upper() in SECTION_PREFIX:
                self.section, self.number, self.subsection = title.upper(), None, None
            elif re.match(r"^Issue \d", title) and self.section == "CHANGE HISTORY":
                self.subsection = title
            elif m:
                self.section, self.number, self.subsection = m.group(2), m.group(1), None
            elif self.section is None:
                self.section = title
            else:
                self.subsection = title
            self.anchor = self.pending_anchor
            self.kind = "p"
            return
        if tag == "sup":
            self.in_sup = False
            t = "".join(self.sup_text).strip()
            m = re.match(r"^\[(.+)\]$", t)
            if m:
                self.pending_code = m.group(1)
            else:
                self.emit(t)
            return
        if self.table_depth:
            if tag in ("td", "th") and self.cell is not None:
                self.row.append(re.sub(r"\s+", " ", "".join(self.cell)).strip())
                self.cell = None
            elif tag == "tr" and self.row is not None:
                cells, self.row = self.row, None
                if self.header_cells is None and cells and self.row_is_header:
                    self.header_cells = cells
                    self.buf = ["Table columns: " + " | ".join(cells)]
                    self.flush("row")
                else:
                    if self.header_cells and len(self.header_cells) == len(cells):
                        self.buf = [" | ".join(f"{h}: {c}" for h, c in zip(self.header_cells, cells))]
                    else:
                        self.buf = [" | ".join(cells)]
                    self.flush("row")
            elif tag == "table":
                self.table_depth -= 1
                if self.list_ctx:
                    self.list_ctx.pop()
            return
        if tag == "blockquote" and self.in_synopsis:
            self.flush("syn")
            self.in_synopsis = False
            return
        if tag in ("ol", "ul", "dl"):
            self.flush()
            if self.list_ctx:
                self.list_ctx.pop()
            self.kind = "p"
            return
        if tag == "pre":
            self.flush("pre")
            self.in_pre -= 1
            self.kind = "p"
            return
        if tag in BLOCK_TAGS:
            self.flush("syn" if self.in_synopsis else None)
            if tag in ("li", "dd"):
                self.kind = "p"
            if tag == "div":
                self.kind = "p"

    def handle_data(self, data):
        if self.stopped or not self.started or self.skip:
            return
        if self.heading is not None:
            self.heading.append(data)
            return
        if self.in_sup:
            self.sup_text.append(data)
            return
        t = data.strip()
        if t == "The following sections are informative.":
            self.normative = False
            self.buf = []
            return
        if t == "End of informative text.":
            self.buf = []
            return
        if self.pending_code and t:
            # a margin code that does not open a shaded span (e.g. whole-entry codes)
            self.emit(f"[{self.pending_code}] ")
            self.pending_code = None
        self.emit(data)


def split_sentences(marked):
    """Split marked text into sentences. Returns list of marked sentence strings."""
    out, start = [], 0
    for m in re.finditer(r"[.?!][\"')\]]*((?:\s*⟦/[^⟧]+⟧)*)\s+", marked):
        end = m.end()
        nxt = marked[end:end + 12]
        if not re.match(r"(?:⟦[^⟧/]+⟧\s*)?[A-Z\[(\"'{<0-9_*]", nxt):
            continue
        before = marked[start:m.start() + 1]
        last = before.split()[-1] if before.split() else ""
        if last.endswith(ABBREV) or re.fullmatch(r"[A-Z]\.", last):
            continue
        out.append(marked[start:end].strip())
        start = end
    if marked[start:].strip():
        out.append(marked[start:].strip())
    return out


def option_sets(sentences, initial):
    """For each marked sentence return (codes_touching, codes_covering_all_text, stack_after)."""
    res, stack = [], list(initial)
    for s in sentences:
        touched, covered = set(stack), None
        for tok in re.split(r"(⟦/?[^⟧]+⟧)", s):
            m = re.fullmatch(r"⟦(/?)([^⟧]+)⟧", tok)
            if m:
                if m.group(1):
                    if m.group(2) in stack:
                        stack.remove(m.group(2))
                else:
                    stack.append(m.group(2))
                    touched.add(m.group(2))
            elif tok.strip(" .,;:"):
                covered = set(stack) if covered is None else covered & set(stack)
        res.append((sorted(touched), sorted(covered or []), list(stack)))
    return res


def build_page(url, stem, html_text):
    p = Parser()
    p.feed(html_text)
    p.flush()
    sentences, counters, block_first = [], {}, {}
    stack = []
    for bi, b in enumerate(p.blocks):
        if b["number"]:
            prefix = b["number"]
        else:
            prefix = SECTION_PREFIX.get(b["section"], re.sub(r"[^A-Z]", "", b["section"].upper())[:6] or "SEC")
        if b["kind"] in ("pre", "row", "syn"):
            parts = [b["marked"]] if b["kind"] != "syn" else merge_synopsis(b["marked"])
        else:
            parts = split_sentences(b["marked"])
        opts = option_sets(parts, stack)
        for j, (part, (touch, cover, after)) in enumerate(zip(parts, opts)):
            if not norm(part):
                stack = after
                continue
            counters[prefix] = counters.get(prefix, 0) + 1
            sid = f"{prefix}-{counters[prefix]}"
            if j == 0:
                block_first[bi] = sid
            text = norm(part) if b["kind"] != "pre" else "\n".join(norm(l) for l in part.splitlines())
            term = b["term"]
            if term and j == 0 and not text.startswith(term):
                text = f"{norm(term)} {text}"
                part = f"{term} {part}"
            sentences.append(dict(
                id=sid, section=b["section"], number=b["number"], subsection=b["subsection"],
                anchor=b["anchor"], normative=b["normative"], kind=b["kind"], block=bi,
                text=text, marked=part if b["kind"] == "pre" else re.sub(r"\s+", " ", part).strip(),
                options=touch, options_full=cover, term=norm(term) if term else None,
                context=None, links=sorted(set(b["links"])) if j == 0 else []))
            stack = after
    # resolve contexts (lead-in sentence id = last sentence of the lead-in block)
    last_of_block = {}
    for s in sentences:
        last_of_block[s["block"]] = s["id"]
    for s in sentences:
        ctx = p.blocks[s["block"]]["ctx"]
        if ctx is not None and ctx in last_of_block:
            s["context"] = last_of_block[ctx]
    title = re.search(r"<title>(.*?)</title>", html_text, re.S)
    name_s = [s for s in sentences if s["section"] == "NAME"]
    functions = []
    if name_s:
        head = name_s[0]["text"].split(" - ")[0]
        functions = [f.strip() for f in head.split(",") if f.strip()]
    full = " ".join(s["text"] for s in sentences)
    defers = "defers to the ISO C standard" in full
    deviation = re.findall(r"[^.]*\bexcept\b[^.]*ISO C[^.]*\.", " ".join(
        s["text"] for s in sentences if s["section"] == "DESCRIPTION")[:3000])
    headers = sorted(set(re.findall(r"#include <([\w/.]+)>", " ".join(
        s["text"] for s in sentences if s["section"] == "SYNOPSIS"))))
    codes = sorted({c for s in sentences for c in s["options"]})
    return dict(url=url, name=stem, title=html.unescape(title.group(1)) if title else stem,
                edition="POSIX.1-2024 (IEEE Std 1003.1-2024, Issue 8)", fetched=date.today().isoformat(),
                sha256=hashlib.sha256(html_text.encode()).hexdigest(), functions=functions,
                headers=headers, defers_to_iso_c=defers, iso_c_deviation=deviation,
                option_codes=codes, sentences=sentences)


def merge_synopsis(marked):
    lines, out = marked.split("\n"), []
    for ln in lines:
        if not ln.strip():
            continue
        if out and (ln[:1].isspace() or ln.lstrip().startswith((" ",)) or
                    not out[-1].rstrip().endswith((";", ">", "⟧"))):
            out[-1] += " " + ln.strip()
        else:
            out.append(ln.strip())
    return out


def md_left_out(s):
    """Informative text that render_md leaves out: sample programs and the history of earlier issues."""
    if s["section"] == "EXAMPLES":
        return "EXAMPLES"
    if s["section"] == "CHANGE HISTORY" and s["subsection"] != "Issue 8":
        return "CHANGE HISTORY before Issue 8"
    return None


def render_md(page):
    L = [f"# {page['title']} - {page['edition']}", "",
         f"- Source: {page['url']}",
         f"- Fetched: {page['fetched']} (sha256 {page['sha256'][:16]}...)",
         f"- Functions: {', '.join(page['functions']) or 'n/a'}",
         f"- Headers: {', '.join(page['headers']) or 'n/a'}",
         f"- Defers to ISO C: {'yes' if page['defers_to_iso_c'] else 'no'}"
         + (f"; declared deviation: {' '.join(page['iso_c_deviation'])}" if page['iso_c_deviation'] else ""),
         f"- Margin codes used: {', '.join(page['option_codes']) or 'none'}",
         "",
         "Legend: `[ID]` sentence id. ⟦CODE⟧...⟦/CODE⟧ text shaded with that margin code. "
         "`↳ID` the list lead-in this item belongs to. `(informative)` sections create no requirements."]
    cur, curblock, left_out = None, None, {}
    for s in page["sentences"]:
        skip = md_left_out(s)
        if skip:
            left_out[skip] = left_out.get(skip, 0) + 1
            continue
        head = s["section"] if not s["number"] else f"{s['number']} {s['section']}"
        if s["subsection"]:
            head += f" / {s['subsection']}"
        if head != cur:
            L += ["", f"## {head}" + ("" if s["normative"] else "  (informative)"), ""]
            cur, curblock = head, s["block"]
        if s["block"] != curblock:
            L.append("")
            curblock = s["block"]
        tag = f"[{s['id']}]"
        extra = []
        if s["context"]:
            extra.append(f"↳{s['context']}")
        if s["kind"] == "note":
            extra.append("Note, informative")
        if s["kind"] in ("p", "div", "blockquote") or not extra:
            pre = ""
        else:
            pre = "  - "
        suffix = f"  ({', '.join(extra)})" if extra else ""
        if s["kind"] == "pre":
            L += [f"{tag} code block{suffix}:", "```", s["marked"], "```"]
        else:
            L.append(f"{pre}{tag} {s['marked']}{suffix}")
    if left_out:
        L += ["", "Not shown (informative, in the .json): "
              + ", ".join(f"{k} ({n} sentences)" for k, n in left_out.items()) + "."]
    return "\n".join(L) + "\n"


def cmd_page(args):
    failed = False
    for name in args.name:
        try:
            page_one(name, args.out)
        except SystemExit as e:      # one page that cannot be fetched does not stop the others
            print(e.code)
            failed = True
    sys.exit(1 if failed else 0)


def page_one(name, out):
    url, stem = resolve(name)
    os.makedirs(out, exist_ok=True)
    html_text = fetch(url, os.path.join(out, "raw", stem + ".html"))
    page = build_page(url, stem, html_text)
    with open(os.path.join(out, stem + ".json"), "w") as f:
        json.dump(page, f, indent=1, ensure_ascii=False)
    with open(os.path.join(out, stem + ".md"), "w") as f:
        f.write(render_md(page))
    n = [s for s in page["sentences"] if s["normative"]]
    by = {}
    for s in n:
        by[s["section"]] = by.get(s["section"], 0) + 1
    bad = [s["id"] for s in page["sentences"] if "?" in s["options"]]
    if re.match(r"V\d_", stem):
        # a chapter: its sections and links are too many to print, search the .md instead
        print(f"wrote {out}/{stem}.md and {stem}.json: {len(n)} normative sentences in {len(by)} sections")
    else:
        ext = sorted({l for s in n for l in s["links"] if not l.startswith("#")})
        print(f"wrote {out}/{stem}.md and {stem}.json")
        print(f"functions: {', '.join(page['functions'])}")
        print(f"headers: {', '.join(page['headers'])}")
        print(f"defers to ISO C: {page['defers_to_iso_c']}  deviation: {page['iso_c_deviation'] or 'none'}")
        print(f"margin codes: {', '.join(page['option_codes']) or 'none'}")
        print(f"normative sentences: {len(n)}  " + ", ".join(f"{k}={v}" for k, v in by.items()))
        print("links from normative text:")
        for l in ext:
            print(f"  {l}")
    if bad:
        print(f"warning: unbalanced option markers near {bad[:5]}")


LISTS = [
    ("async-signal-safe", "2.4.3", "shall be async-signal-safe"),
    ("need-not-be-thread-safe", "2.9.1", "need not be thread-safe"),
    ("cancellation-point-shall", "2.9.5.2", "shall occur when a thread is executing"),
    ("cancellation-point-may", "2.9.5.2", "may also occur when a thread is executing"),
    ("async-cancel-safe", "2.9.5.4", "async-cancel-safe"),
]


def cmd_xsh2(args):
    url, stem = resolve("V2_chap02")
    out = args.out
    os.makedirs(out, exist_ok=True)
    page = build_page(url, stem, fetch(url, os.path.join(out, "raw", stem + ".html")))
    with open(os.path.join(out, stem + ".json"), "w") as f:
        json.dump(page, f, indent=1, ensure_ascii=False)
    with open(os.path.join(out, stem + ".md"), "w") as f:
        f.write(render_md(page))
    byid = {s["id"]: s for s in page["sentences"]}
    block_text = {}
    for s in page["sentences"]:
        block_text[s["block"]] = block_text.get(s["block"], "") + " " + s["text"]
    lists = []
    print(f"XSH 2 lists ({url}; sentence ids are those of {stem}.md):")
    for name, num, phrase in LISTS:
        rows = [s for s in page["sentences"]
                if s["number"] and s["number"].startswith(num) and s["kind"] in ("row", "li")
                and s["context"] and phrase in block_text[byid[s["context"]]["block"]]]
        if not rows:
            rows = [s for s in page["sentences"] if s["number"] and s["number"].startswith(num)
                    and phrase.replace("-safe", "") in s["text"].replace(" safe", "-safe").replace("-safe", "")]
        names = set()
        for r in rows:
            names.update(re.findall(r"([A-Za-z_][A-Za-z0-9_]*)\(\)", r["text"]))
        lead = None
        if rows and rows[0]["context"]:
            lb = byid[rows[0]["context"]]["block"]
            lead = next(x for x in page["sentences"] if x["block"] == lb and phrase in x["text"]) \
                if phrase in block_text[lb] else byid[rows[0]["context"]]
        elif rows:
            lead = rows[0]
        lists.append((name, rows, names))
        if not names:
            # an empty list means the page layout changed: absence would prove nothing
            print(f"- {name}: LIST NOT FOUND in XSH {num}. Membership is unknown: read that section in "
                  f"{stem}.md yourself, or report it as unresolved.")
        else:
            print(f"- {name} ({len(names)} entries), lead-in [{lead['id']}]: {lead['text']}")
    for fn in args.func:
        named = re.compile(rf"\b{re.escape(fn)}\(\)")
        print(f"\n{fn}():")
        for name, rows, names in lists:
            if not names:
                print(f"- {name}: unknown (LIST NOT FOUND)")
                continue
            where = [r["id"] for r in rows if named.search(r["text"])]
            print(f"- {name}: {'IN LIST' if fn in names else 'not in list'}"
                  + (f" at {', '.join(where)}" if where else ""))
        naming = [s for s in page["sentences"] if s["kind"] != "row" and named.search(s["text"])]
        print(f"- XSH 2 sentences naming {fn}():" + ("" if naming else " none"))
        for s in naming:
            print(f"    [{s['id']}] ({s['number']} {s['section']}) {s['text'][:400]}")
    print("\nGeneral rules for every function (XSH 2.1.1; 2.9.5.2 for a function in neither cancellation point list):")
    for s in page["sentences"]:
        if s["number"] == "2.1.1" or (s["number"] == "2.9.5.2"
                                      and "shall not introduce cancellation points" in s["text"]):
            print(f"[{s['id']}] {s['text']}" + (f"  (↳{s['context']})" if s["context"] else ""))


def c17_text():
    os.makedirs(CACHE, exist_ok=True)
    pdf, txt = os.path.join(CACHE, "n2176.pdf"), os.path.join(CACHE, "n2176.txt")
    if not os.path.exists(txt):
        unresolved = "Do not write C17 text from memory. Report the C17 clauses as unresolved."
        if not os.path.exists(pdf):
            req = urllib.request.Request(N2176_URL, headers={"User-Agent": "libc-req/1.0"})
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    data = r.read()
            except OSError as e:
                sys.exit(f"error: cannot fetch {N2176_URL}: {e}\n{unresolved}")
            with open(pdf, "wb") as f:
                f.write(data)
        with open(pdf, "rb") as f:
            got = hashlib.sha256(f.read()).hexdigest()
        if got != N2176_SHA256:
            sys.exit(f"error: n2176.pdf checksum mismatch ({got}); delete {pdf} and retry")
        try:
            subprocess.run(["pdftotext", "-layout", pdf, txt], check=True)
        except (OSError, subprocess.CalledProcessError) as e:
            sys.exit(f"error: pdftotext failed ({e}); it is part of poppler\n{unresolved}")
    with open(txt) as f:
        return f.read()


def c17_lines():
    lines = []
    for ln in c17_text().split("\n"):
        ln = ln.replace("\f", "")
        if re.match(r"^\s*(ISO/IEC 9899:2017\s+C17 ballot\s+N2176|N2176\s+C17 ballot\s+ISO/IEC 9899:2017)\s*$", ln):
            lines.append(PAGE_BREAK)  # running page header: main text resumes after it
            continue
        if re.match(r"^\s*(\d+\s+\w+(\s\w)?\s+§\s*\S+|§\s*\S+\s+\w+(\s\w)?\s+\d+)\s*$", ln):
            continue  # running page footer
        lines.append(ln)
    return lines


PAGE_BREAK = "\x00PAGE"
C17_HEAD = re.compile(r"^ {2,8}((?:\d+|[A-L])(?:\.\d+)+)\s+(\S.*)$")
C17_PARA = re.compile(r"^(\d{1,2})\s{2,}(\S.*)$")
C17_FOOT = re.compile(r"^\s{0,8}(\d{1,4})\)\s+(\S.*)$")
C17_SUB = {"Synopsis", "Description", "Returns", "Environmental limits", "Recommended practice", "Constraints",
           "Semantics"}


def cmd_c17(args):
    lines = c17_lines()
    out = args.out
    os.makedirs(out, exist_ok=True)
    store_path = os.path.join(out, "c17.json")
    store = json.load(open(store_path)) if os.path.exists(store_path) else {
        "source": "ISO/IEC 9899:2017 (C17) ballot draft N2176", "url": N2176_URL, "paragraphs": []}
    for clause in args.clause:
        starts = [i for i, ln in enumerate(lines)
                  if C17_HEAD.match(ln) and C17_HEAD.match(ln).group(1) == clause and ". . ." not in ln]
        if not starts:
            print(f"error: clause {clause} not found")
            continue
        i0 = starts[0]
        j = i0 + 1
        while j < len(lines):
            m = C17_HEAD.match(lines[j])
            if m and not (args.children and m.group(1).startswith(clause + ".")):
                break
            j += 1
        paras, cur, sub, label, last_para = [], None, clause, None, None
        for ln in lines[i0 + 1:j]:
            if ln == PAGE_BREAK:
                cur = last_para
                continue
            h, m, f = C17_HEAD.match(ln), C17_PARA.match(ln), C17_FOOT.match(ln)
            if h:
                sub = h.group(1)
                paras.append({"id": f"C17-{sub}", "text": f"{sub} {h.group(2).strip()}", "kind": "heading"})
                cur = None
            elif ln.strip() in C17_SUB:
                label = ln.strip()
            elif m:
                cur = {"id": f"C17-{sub}p{m.group(1)}", "text": m.group(2).strip(), "kind": "para",
                       "label": label}
                paras.append(cur)
                last_para = cur
            elif f and (cur is None or ln.startswith("    ")) and int(f.group(1)) > 20:
                cur = {"id": f"C17-fn{f.group(1)}", "text": f.group(2).strip(), "kind": "footnote"}
                paras.append(cur)
            elif ln.strip() and cur is not None:
                if cur["text"].endswith("-") and not ln.startswith(" " * 12):
                    cur["text"] += ln.strip()  # word broken across lines
                else:
                    cur["text"] += ("\n" if ln.startswith(" " * 12) else " ") + ln.strip()
        for p_ in paras:
            p_["text"] = re.sub(r"[ \t]+", " ", p_["text"]).strip()
            p_["text_norm"] = norm(p_["text"])
        md = [f"# ISO C17 {clause} {lines[i0].strip()[len(clause):].strip()}", "",
              f"Source: N2176 (C17 ballot draft), {N2176_URL}. Paragraph ids are C17-<clause>p<n>.", ""]
        for p_ in paras:
            if p_["kind"] == "heading":
                md += ["", f"## {p_['text']}", ""]
            else:
                tag = f" ({p_['label']})" if p_.get("label") else ""
                md.append(f"[{p_['id']}]{tag} {p_['text']}" + ("  (footnote, informative)" if p_["kind"] == "footnote" else ""))
        fn_ = os.path.join(out, f"c17-{clause}.md")
        with open(fn_, "w") as f:
            f.write("\n".join(md) + "\n")
        known = {p["id"] for p in store["paragraphs"]}
        store["paragraphs"] += [p for p in paras if p["kind"] != "heading" and p["id"] not in known]
        print(f"wrote {fn_} ({sum(1 for p in paras if p['kind'] != 'heading')} paragraphs)")
    with open(store_path, "w") as f:
        json.dump(store, f, indent=1, ensure_ascii=False)


def cmd_c17_find(args):
    heads = [m for m in map(C17_HEAD.match, c17_lines()) if m and ". . ." not in m.group(0)]
    for name in args.func:
        hits = [f"{m.group(1)} {m.group(2).strip()}" for m in heads
                if re.search(rf"\b{re.escape(name)}\b", m.group(2))]
        print(f"{name}: " + ("; ".join(hits) if hits else
                             "no clause heading names it: fetch the chapter with `c17 <chapter> --children` and search it"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("page")
    a.add_argument("name", nargs="+")
    a.add_argument("--out", required=True)
    b = sub.add_parser("xsh2")
    b.add_argument("func", nargs="+")
    b.add_argument("--out", required=True)
    c = sub.add_parser("c17")
    c.add_argument("clause", nargs="+")
    c.add_argument("--out", required=True)
    c.add_argument("--children", action="store_true", help="include sub-clauses")
    d = sub.add_parser("c17-find")
    d.add_argument("func", nargs="+")
    args = ap.parse_args()
    {"page": cmd_page, "xsh2": cmd_xsh2, "c17": cmd_c17, "c17-find": cmd_c17_find}[args.cmd](args)


if __name__ == "__main__":
    main()
