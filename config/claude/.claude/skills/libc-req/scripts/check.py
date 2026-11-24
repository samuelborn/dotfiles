#!/usr/bin/env python3
"""Check a libc-req requirements file and render it as Markdown.

Usage:
  check.py WORKDIR                 check WORKDIR/reqs.json against the sources in WORKDIR/src/
  check.py WORKDIR --render        also write WORKDIR/<function>.md
  check.py WORKDIR --pack          also write WORKDIR/verify/<group>.md, the inputs for verifier subagents
  check.py WORKDIR --trace         print the :trace: line (the PREQs that list the page) for each function
  check.py WORKDIR --sentences ID...   print source sentences (for verification prompts)

If reqs.json has a "crs" directory or a "creq" entry, the CREQ files CRS/<header>/<function>.rst
are checked against the records. "creq" is a top-level map from record id to its entries (a string or a list);
a "creq" field in a record itself is also read.
Errors must be fixed. Warnings must be fixed or explained in the record's "review" field.
Exit code 1 if there are errors.
"""
import argparse
import glob
import json
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spec import norm  # noqa: E402

ACTORS = {"IMPL", "APP", "DOC"}
KINDS = ["DECL", "BEHAVIOR", "OUTPUT", "RETURN", "ERROR", "ERRNO", "FRAME", "STATE", "CONCURRENCY",
         "PRECONDITION", "DOC"]
MODALITIES = {"shall", "shall not", "should", "should not", "may", "need not", "declarative", "none"}
CLASSES = {"DEFINED", "UNSPECIFIED", "IMPL-DEFINED", "UNDEFINED"}
ERROR_MODES = {None, "shall-fail", "may-fail", "prohibited"}
PATTERNS = {"UBIQ", "WHEN", "WHILE", "IF", "WHERE", "COMPLEX"}
ORIGINS = {"explicit", "inherited", "delegated", "iso-c", "derived"}
METHODS = {"test", "inspection", "analysis", "doc-review", "none"}
KIND_TITLES = {"DECL": "Declarations", "BEHAVIOR": "Behavior", "OUTPUT": "Output", "RETURN": "Return value",
               "ERROR": "Errors", "ERRNO": "errno", "FRAME": "Unchanged state", "STATE": "State",
               "CONCURRENCY": "Threads, signals and cancellation"}
DECISION_KINDS = {"may-fail", "impl-defined", "unspecified", "option", "ub-hardening", "c23-variance", "other"}
CHECKLIST = {
    "xsh-1.2": "XSH 1.2 normative sections, meaning of successful completion / no errors defined",
    "xsh-2.1.1": "XSH 2.1.1 invalid arguments, null pointers, macros, data races",
    "xsh-2.2": "XSH 2.2 compilation environment, header, namespace",
    "xsh-2.3": "XSH 2.3 error numbers and errno",
    "xsh-2.4.3": "XSH 2.4.3 async-signal-safe list",
    "xsh-2.5": "XSH 2.5 standard I/O streams (stdio functions only)",
    "xsh-2.9.1": "XSH 2.9.1 thread-safety",
    "xsh-2.9.5": "XSH 2.9.5 cancellation points / async-cancel-safety",
    "header": "XBD header page from the SYNOPSIS",
    "options": "XBD 2.1.6 options and their <unistd.h> constants (margin codes other than CX, OB, MX)",
    "definitions": "XBD 3 definitions of terms used on the page",
    "delegation": "pages the text delegates to (as if by, equivalent to, refer to)",
    "iso-c": "ISO C17 text if the page defers to ISO C",
    "c23": "C23 differences (variance decisions only)",
    "locale": "XBD 7 locale, XBD 6 character set (locale-dependent functions)",
    "environment": "XBD 8 environment variables, TZ",
    "math": "XBD 4.23/4.24 math errors and NaN (math functions)",
    "general-concepts": "other XBD 4 concepts (memory sync, pathname resolution, file times, ...)",
}
VAGUE = ["appropriate", "adequate", "as needed", "as required", "as applicable", "if possible", "if necessary",
         "etc.", "and/or", "user-friendly", "efficient", "efficiently", "fast", "quickly", "normally", "usually", "typically",
         "generally", "reasonable", "sufficient", "significant", "minimal", "maximize", "minimize", "robust",
         "easy", "flexible", "some ", "several", "various", "suitable", "properly", "correctly", "as well as possible",
         "support for", "be able to", "be capable of"]
IFACE_NOISE = {"sizeof", "defined", "if", "while", "for", "switch", "return"}
CREQ_ID = re.compile(r"^CREQ-Libc-([A-Za-z_][A-Za-z0-9_]*)-[A-Z][A-Za-z0-9]*$")
NO_CREQ_MODALITIES = {"may", "should", "should not", "need not"}
REQUIRED_OPTIONS = {"base", "CX", "OB"}      # margin codes that every POSIX system has to support
REVIEW_METHODS = {"analysis", "inspection", "doc-review"}
VOLUMES = {"V1": "XBD", "V2": "XSH", "V3": "XCU", "V4": "XRAT"}


class Ctx:
    def __init__(self, work):
        self.work = work
        self.errors, self.warnings = [], []
        self.docs = {}

    def err(self, where, msg):
        self.errors.append(f"ERROR   {where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"WARNING {where}: {msg}")

    def doc(self, name):
        if name in self.docs:
            return self.docs[name]
        path = os.path.join(self.work, "src", "c17.json" if name == "c17" else name + ".json")
        if not os.path.exists(path):
            self.docs[name] = None
            return None
        d = json.load(open(path))
        if name == "c17":
            d = {"sentences": [dict(id=p["id"], text=p["text"], normative=p["kind"] == "para", options=[],
                                    options_full=[], context=None, section="C17") for p in d["paragraphs"]]}
        d["byid"] = {s["id"]: s for s in d["sentences"]}
        self.docs[name] = d
        return d


def load(work):
    path = os.path.join(work, "reqs.json")
    if not os.path.exists(path):
        sys.exit(f"error: {path} not found")
    try:
        R = json.load(open(path))
    except json.JSONDecodeError as e:
        sys.exit(f"error: reqs.json is not valid JSON: {e}")
    fold_creq(R)
    return R


def fold_creq(R):
    """Copy the top-level "creq" map (record id -> entries) into the records, so that the rest reads r["creq"]."""
    cmap = R.get("creq") if isinstance(R.get("creq"), dict) else {}
    reqs = [r for r in R.get("requirements", []) if isinstance(r, dict)]
    R["_creq_unknown"] = sorted(set(cmap) - {r.get("id") for r in reqs})
    R["_creq_twice"] = [r.get("id") for r in reqs if r.get("id") in cmap and "creq" in r]
    for r in reqs:
        places = r["creq"] if "creq" in r else cmap.get(r.get("id"))
        if places is not None:
            r["creq"] = [places] if isinstance(places, str) else list(places)


def check(work):
    c = Ctx(work)
    R = load(work)
    fn = R.get("function")
    page = R.get("page") or fn
    main = c.doc(page)
    if not fn or main is None:
        c.err("top", f"'function' and 'page' must be set and src/{page}.json must exist")
        return c, R
    funcs = R.get("functions") or [fn]
    reqs = R.get("requirements", [])
    ids = set()
    idre = re.compile(rf"^{re.escape(fn)}\.(app\.|doc\.|gen\.)?\d+$")
    covered = {}
    stmts = {}
    page_text = norm(" ".join(s["text"] for s in main["sentences"]))
    for r in reqs:
        rid = r.get("id", "?")
        w = f"{rid}"
        if rid in ids:
            c.err(w, "duplicate id")
        ids.add(rid)
        if not idre.match(rid):
            c.err(w, f"id must match {fn}.<n>, {fn}.app.<n>, {fn}.doc.<n> or {fn}.gen.<n>")
        for k, allowed in (("actor", ACTORS), ("kind", set(KINDS)), ("modality", MODALITIES), ("class", CLASSES),
                           ("pattern", PATTERNS), ("origin", ORIGINS)):
            if r.get(k) not in allowed:
                c.err(w, f"{k}={r.get(k)!r} not in {sorted(allowed)}")
        if r.get("error_mode") not in ERROR_MODES:
            c.err(w, f"error_mode={r.get('error_mode')!r} not in {sorted(m for m in ERROR_MODES if m)} or null")
        st = (r.get("statement") or "").strip()
        if not st:
            c.err(w, "empty statement")
        if not r.get("functions"):
            c.err(w, "functions list is empty")
        elif set(r["functions"]) - set(funcs):
            c.err(w, f"functions {sorted(set(r['functions']) - set(funcs))} are not on this page ({funcs})")
        # actor / kind / id consistency
        actor, kind, klass = r.get("actor"), r.get("kind"), r.get("class")
        if actor == "APP" and (kind != "PRECONDITION" or ".app." not in rid):
            c.err(w, "actor APP needs kind PRECONDITION and an id <fn>.app.<n>")
        if actor == "DOC" and (kind != "DOC" or ".doc." not in rid):
            c.err(w, "actor DOC needs kind DOC and an id <fn>.doc.<n>")
        if actor == "IMPL" and (".app." in rid or ".doc." in rid):
            c.err(w, "actor IMPL must not use the app./doc. id prefix")
        if klass == "UNDEFINED" and actor != "APP":
            c.err(w, "undefined behavior is an application precondition (actor APP), not an implementation requirement")
        if r.get("error_mode") and kind != "ERROR":
            c.err(w, "error_mode is set but kind is not ERROR")
        if kind == "ERROR" and not r.get("error_mode"):
            c.err(w, "kind ERROR needs error_mode shall-fail, may-fail or prohibited")
        if r.get("origin") == "inherited" and ".gen." not in rid and actor == "IMPL":
            c.warn(w, "inherited general requirement without the gen. id prefix")
        # sources and quotes
        srcs = r.get("sources") or []
        if not srcs:
            c.err(w, "no sources")
        if r.get("origin") == "derived":
            if not r.get("review"):
                c.err(w, "derived requirements need a review note saying what they are derived from")
        all_quote_text, opts_touch, opts_full = "", set(), set()
        for s in srcs:
            dn, sid, q = s.get("doc") or page, s.get("sid"), s.get("quote") or ""
            d = c.doc(dn)
            if d is None:
                c.err(w, f"source doc {dn!r} not found in src/ (fetch it with spec.py)")
                continue
            sent = d["byid"].get(sid)
            if sent is None:
                c.err(w, f"sentence {dn}:{sid} does not exist")
                continue
            if not sent.get("normative", True):
                c.err(w, f"{dn}:{sid} is informative text and cannot be a requirement source")
            ctx_text = ""
            if sent.get("context") and sent["context"] in d["byid"]:
                ctx_text = d["byid"][sent["context"]]["text"]
            nq = norm(q)
            if len(nq) < 3:
                c.err(w, f"{dn}:{sid} quote is empty or too short")
            elif nq not in norm(sent["text"]) and nq not in norm(ctx_text):
                c.err(w, f"{dn}:{sid} quote is not an exact substring of the sentence: {q[:80]!r}")
            all_quote_text += " " + sent["text"] + " " + ctx_text
            opts_touch.update(sent.get("options") or [])
            opts_full.update(sent.get("options_full") or [])
            if dn == page:
                covered.setdefault(sid, []).append(rid)
        # modality evidence
        mod = r.get("modality")
        low = all_quote_text.lower()
        need = {"shall": r"\bshall\b", "shall not": r"\bshall not\b|\bshall\b[^.]*\bnot\b|\bshall never\b",
                "should": r"\bshould\b", "should not": r"\bshould not\b", "may": r"\bmay\b",
                "need not": r"\bneed not\b"}.get(mod)
        if need and srcs and not re.search(need, low):
            c.err(w, f"modality {mod!r} does not occur in the cited sentences (use 'declarative' if the text states it without a modal verb)")
        if r.get("error_mode") == "may-fail" and srcs and "may" not in low:
            c.err(w, "error_mode may-fail but the cited text has no 'may'")
        if r.get("error_mode") == "shall-fail" and srcs and re.search(r"\bmay fail\b", low) and not re.search(r"\bshall fail\b", low):
            c.err(w, "error_mode shall-fail but the cited text says 'may fail'")
        # option codes
        opt = (r.get("option") or "").strip()
        if not opt:
            c.err(w, "option missing (use 'base' if unshaded)")
        elif r.get("origin") in ("explicit", "delegated") and srcs:
            if opt == "base" and opts_full:
                c.err(w, f"cited text is fully shaded {sorted(opts_full)} but option is 'base'")
            if opt != "base":
                parts = set(re.split(r"[ |]+", opt))
                touch = set()
                for o in opts_touch:
                    touch.update(re.split(r"[ |]+", o))
                if not parts <= touch | {"base"}:
                    c.warn(w, f"option {opt!r} not found in the shading of the cited sentences {sorted(opts_touch)}")
        # statement lint
        if st:
            key = norm(st).lower()
            if key in stmts:
                c.err(w, f"same statement as {stmts[key]}")
            stmts[key] = rid
            bare = re.sub(r"`[^`]*`|\"[^\"]*\"", "", st)
            for v in VAGUE:
                if re.search(rf"(?<![\w-]){re.escape(v.strip())}(?![\w-])", bare, re.I):
                    if v.strip().lower() not in norm(all_quote_text).lower():
                        c.warn(w, f"vague term {v.strip()!r} in statement (not in the source)")
            if re.search(r"\b(must|will)\b", bare) and "must" not in low and "will" not in low:
                c.warn(w, "statement uses 'must'/'will'; use the POSIX keyword")
            if actor == "IMPL" and not any(f"{f}()" in st for f in funcs) and "the implementation" not in st:
                c.warn(w, "statement does not name the function as subject, e.g. 'strcmp() shall ...'")
            for e in set(re.findall(r"\[(E[A-Z0-9]+)\]", st)):
                if e not in all_quote_text and e not in page_text:
                    c.err(w, f"errno [{e}] appears neither in the cited text nor on the page")
            for name in set(re.findall(r"\b([A-Za-z_][A-Za-z0-9_]*)\(\)", st)) - IFACE_NOISE:
                if name not in all_quote_text and name not in page_text and name not in funcs:
                    c.warn(w, f"{name}() is not mentioned on the page or in the sources")
        # verification
        v = r.get("verification") or {}
        if v.get("method") not in METHODS:
            c.err(w, f"verification.method={v.get('method')!r} not in {sorted(METHODS)}")
        if v.get("method") == "test" and not (v.get("fit") or "").strip():
            c.err(w, "verification.method test needs a fit criterion (concrete input -> expected result)")
        if klass == "UNDEFINED" and v.get("method") not in ("none", None):
            c.err(w, "undefined behavior cannot be tested; set verification.method none")
    # coverage
    disp = {d.get("sid"): d for d in R.get("dispositions", [])}
    for sid, d in disp.items():
        if sid not in main["byid"]:
            c.err(f"disposition {sid}", "sentence does not exist")
        elif not d.get("reason"):
            c.err(f"disposition {sid}", "needs a reason")
        if sid in covered and d.get("disposition") == "NON-REQ":
            c.warn(f"disposition {sid}", f"marked NON-REQ but cited by {covered[sid]}")
    normative = [s for s in main["sentences"] if s.get("normative")]
    missing = [s["id"] for s in normative if s["id"] not in covered and s["id"] not in disp]
    for sid in missing:
        c.err(f"coverage {sid}", f"normative sentence not mapped to a requirement or a NON-REQ disposition: "
                                 f"{main['byid'][sid]['text'][:100]!r}")
    # other sections
    for a in R.get("ambiguities", []):
        aw = a.get("id", "AMB-?")
        if a.get("sid") and a["sid"] not in main["byid"]:
            c.err(aw, f"sentence {a['sid']} does not exist")
        if len(a.get("readings") or []) < 2:
            c.err(aw, "an ambiguity needs at least two readings")
    for d in R.get("decisions", []):
        dw = d.get("id", "dec?")
        if d.get("kind") not in DECISION_KINDS:
            c.err(dw, f"kind={d.get('kind')!r} not in {sorted(DECISION_KINDS)}")
        for x in d.get("reqs", []):
            if x not in ids:
                c.err(dw, f"refers to unknown requirement {x}")
        if len(d.get("options") or []) < 2:
            c.err(dw, "a decision needs at least two options")
    cl = {i.get("item"): i for i in R.get("inherited_checklist", [])}
    for key, what in CHECKLIST.items():
        it = cl.get(key)
        if not it:
            c.err(f"checklist {key}", f"missing ({what})")
        elif it.get("status") not in ("applies", "n/a"):
            c.err(f"checklist {key}", "status must be 'applies' or 'n/a'")
        elif not it.get("reason"):
            c.err(f"checklist {key}", "needs a reason")
        else:
            for x in it.get("reqs", []):
                if x not in ids:
                    c.err(f"checklist {key}", f"refers to unknown requirement {x}")
    for u in R.get("unresolved", []):
        if not u.get("what") or not u.get("impact"):
            c.err("unresolved", "each entry needs 'what' (what is missing) and 'impact' (what it can change)")
    check_creqs(c, R, page, funcs, reqs)
    R["_coverage"] = covered
    R["_normative"] = [s["id"] for s in normative]
    return c, R


def crs_dir(work, R):
    """The CREQ directory: "crs" in reqs.json, relative to the work directory or absolute."""
    crs = R.get("crs")
    return os.path.normpath(os.path.join(os.path.abspath(work), crs)) if crs else None


def repo_root(path):
    """The nearest parent directory that has Product/spec, or None."""
    d = os.path.abspath(path)
    while d != os.path.dirname(d):
        if os.path.isdir(os.path.join(d, "Product", "spec")):
            return d
        d = os.path.dirname(d)
    return None


_PREQ_CACHE = {}


POSIX_LINK = re.compile(r"`([^`<]*?)\s*<https://pubs\.opengroup\.org/onlinepubs/9799919799/functions/([A-Za-z0-9_]+)\.html[^>]*>`")


def preq_links(root):
    """PREQ id -> (function names in the link texts, page names in the URLs) of the POSIX links in its text,
    for every .rst under Product/spec."""
    if root in _PREQ_CACHE:
        return _PREQ_CACHE[root]
    links = {}
    for path in sorted(glob.glob(os.path.join(root, "Product", "spec", "**", "*.rst"), recursive=True)):
        cur = None
        with open(path, errors="replace") as f:
            for ln in f:
                m = re.match(r"^\.\. preq::\s+(\S+)", ln)
                if m:
                    cur = m.group(1)
                    links.setdefault(cur, (set(), set()))
                elif ln.strip() and not ln[0].isspace():
                    cur = None
                elif cur:
                    for text, stem in POSIX_LINK.findall(ln):
                        links[cur][0].update(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text))
                        links[cur][1].add(stem)
    _PREQ_CACHE[root] = links
    return links


def preqs_for(crs, page, fn):
    """The PREQs that list fn (by link text, else by URL, else the page's URL),
    or None when there is no Product/spec above the CREQ directory."""
    root = repo_root(crs)
    if not root:
        return None
    links = preq_links(root)
    for hit in (lambda n, u: fn in n, lambda n, u: fn in u, lambda n, u: page in u):
        ids = sorted(i for i, (names, urls) in links.items() if hit(names, urls))
        if ids:
            return ids
    return []


def trace_line(crs, page, fn):
    ids = preqs_for(crs, page, fn)
    if ids is None:
        return f"(no Product/spec above {crs}: ask the user for the PREQ ids)"
    return f":trace: {', '.join(ids)}" if ids else f"(no PREQ links {fn}(): leave :trace: out and report it)"


def creq_records(reqs):
    """CREQ id -> the records that became it, in the order of reqs.json."""
    made = {}
    for r in reqs:
        for p in r.get("creq") or []:
            if CREQ_ID.match(p):
                made.setdefault(p, []).append(r)
    return made


def creq_blocks(path):
    """Every creq directive of an RST file as (id, options, body), body with single spaces."""
    blocks, cur = [], None
    with open(path) as f:
        for ln in f:
            m = re.match(r"^\.\. creq::\s+(\S+)", ln)
            if m:
                cur = {"id": m.group(1), "options": {}, "lines": []}
                blocks.append(cur)
            elif cur is not None:
                if ln.strip() and not ln[0].isspace():
                    cur = None                      # the directive ends at the first unindented line
                    continue
                o = re.match(r"^\s+:([A-Za-z_]+):\s*(.*)$", ln)
                if o and not cur["lines"]:
                    cur["options"][o.group(1)] = o.group(2).strip()
                else:
                    cur["lines"].append(ln.strip())
    return [(b["id"], b["options"], re.sub(r"\s+", " ", " ".join(b["lines"])).strip(),
             sum(1 for x in b["lines"] if x.startswith("Hint:"))) for b in blocks]


def check_creqs(c, R, page, funcs, reqs):
    """The CRS view: every record says where it went, and the CREQs match CRS/<header>/<function>.rst."""
    crs = crs_dir(c.work, R)
    for x in R.get("_creq_unknown", []):
        c.err("creq", f"the creq map names {x!r}, which is not a record id")
    for x in R.get("_creq_twice", []):
        c.err(x, "creq is given twice: in the top-level creq map and in the record")
    if not crs and not any(r.get("creq") for r in reqs):
        return
    hinted = {}
    for r in reqs:
        w, places = r.get("id", "?"), r.get("creq") or []
        if not places:
            c.err(w, "no entry in the creq map: a CREQ id, 'hint: <CREQ id>', 'open-question' or 'left-out: <reason>'")
            continue
        ids = []
        for p in places:
            hint = p.startswith("hint: ")
            m = CREQ_ID.match(p[6:] if hint else p)
            if not m:
                if p != "open-question" and not (p.startswith("left-out: ") and p[10:].strip()):
                    c.err(w, f"creq entry {p!r} is not CREQ-Libc-<function>-<Topic>, 'hint: <CREQ id>', "
                             "'open-question' or 'left-out: <reason>'")
                continue
            if m.group(1) not in (r.get("functions") or []):
                c.err(w, f"{m.group(0)} names a function that this record does not apply to ({r.get('functions')})")
            if hint:
                hinted.setdefault(m.group(0), []).append(r)
            else:
                ids.append(m)
        actor = r.get("actor")
        is_gen = actor == "IMPL" and ".gen." in w
        firm = (actor == "IMPL" and r.get("class") == "DEFINED" and r.get("modality") not in NO_CREQ_MODALITIES
                and r.get("error_mode") != "may-fail")
        if ids and actor != "IMPL":
            c.err(w, "only an IMPL record becomes a CREQ: APP is a Hint, DOC an open question")
        elif ids and is_gen:
            c.err(w, "a general rule (gen.) is library-wide and does not become a CREQ of one function: "
                     "use 'left-out: library-wide rule'")
        elif ids and not firm:
            c.err(w, "a may, should, need not, may-fail, unspecified or implementation-defined record "
                     "cannot become a CREQ: it is an open question")
        elif firm and not is_gen:
            missing = sorted(set(r.get("functions") or []) - {m.group(1) for m in ids})
            required = set(re.split(r"[ |]+", r.get("option") or "base")) <= REQUIRED_OPTIONS
            if ids and missing:
                c.err(w, f"no CREQ for {missing}: a record becomes one CREQ for each of its functions")
            elif not ids and required:
                c.err(w, "a shall record that every POSIX system has to meet must become a CREQ")
            elif not ids and "open-question" not in places:
                c.err(w, f"option {r.get('option')!r}: a CREQ if we support the option, else 'open-question'")
        if actor == "APP" and any(p == "open-question" for p in places):
            c.err(w, "an APP record is a Hint ('hint: <CREQ id>') or 'left-out: <reason>'")
        if actor == "APP" and r.get("origin") == "inherited" and any(p.startswith("hint: ") for p in places):
            c.err(w, "a caller duty from a general section (XSH 2.1.1) holds for every function: "
                     "use 'left-out: library-wide rule', not a Hint")
    made = creq_records(reqs)
    if not crs:
        c.err("creq", "records have creq entries but reqs.json has no \"crs\": the requirements directory, "
                      "relative to the work directory")
        return
    if not os.path.isdir(crs):
        c.err("creq", f"\"crs\" is {R.get('crs')!r}, but {crs} is not a directory")
        return
    main = c.doc(page) or {}
    dirs = {h[:-2].replace("/", "_") for h in main.get("headers") or [] if h.endswith(".h")}
    in_rst = {}
    for fn in funcs:
        files = sorted(glob.glob(os.path.join(crs, "*", f"{fn}.rst")))
        if not files:
            if any(CREQ_ID.match(x).group(1) == fn for x in set(made) | set(hinted)):
                want = "/".join(sorted(dirs)) if len(dirs) == 1 else "<header>"
                c.err("creq", f"no file {crs}/{want}/{fn}.rst")
            continue
        if len(files) > 1:
            c.err("creq", f"{fn}.rst exists more than once: {files}")
        if preqs_for(crs, page, fn) is None:
            c.warn("creq", f"no Product/spec above {crs}: :trace: of {fn}.rst is not checked")
        elif preqs_for(crs, page, fn) == []:
            c.warn("creq", f"no PREQ in Product/spec links {fn}(): its CREQs have no :trace:. Name this in the report")
        header = os.path.basename(os.path.dirname(files[0]))
        if dirs and header not in dirs:
            c.warn("creq", f"{files[0]}: directory {header!r} is not a header of the SYNOPSIS ({sorted(dirs)})")
        for cid, options, body, hints in creq_blocks(files[0]):
            w = f"{fn}.rst {cid}"
            if cid in in_rst:
                c.err(w, "defined more than once")
                continue
            in_rst[cid] = True
            m = CREQ_ID.match(cid)
            if not m or m.group(1) != fn:
                c.err(w, f"the ID must be CREQ-Libc-{fn}-<Topic>, with <Topic> in UpperCamelCase")
            if cid not in made:
                c.err(w, "no record became this CREQ")
                continue
            if not options.get("name"):
                c.err(w, "no :name:")
            if "type" in options and options["type"] not in ("functional", "non-functional"):
                c.err(w, ":type: must be functional or non-functional")
            for extra in ("Source:", "Test hint:"):
                if extra in body:
                    c.err(w, f"no '{extra}' in a CREQ: the sources and the fit criterion stay in reqs.json")
            want = preqs_for(crs, page, fn)
            have = {x.strip() for x in options.get("trace", "").split(",") if x.strip()}
            if want and not set(want) <= have:
                c.err(w, f":trace: misses {sorted(set(want) - have)} (copy it from 'check.py --trace')")
            if not re.search(r"\bthe aiumi-libc shall\b", body, re.I):
                c.err(w, "the requirement sentence must read '... the aiumi-libc shall ...'")
            if f"``{fn}()``" not in body:
                c.err(w, f"the text does not name ``{fn}()``")
            if hints < len(hinted.get(cid, [])):
                c.err(w, f"{len(hinted[cid])} records are hints of this CREQ "
                         f"({', '.join(x['id'] for x in hinted[cid])}) but it has {hints} 'Hint:' paragraphs")
            methods = {(x.get("verification") or {}).get("method") for x in made[cid]}
            if methods and methods <= REVIEW_METHODS and not re.search(r"\b(review|staticAnalysis)\b", options.get("tags", "")):
                c.err(w, f"verified by {sorted(methods)}, not by test: add ':tags: review'")
    for x in sorted((set(made) | set(hinted)) - set(in_rst)):
        fn = CREQ_ID.match(x).group(1)
        if glob.glob(os.path.join(crs, "*", f"{fn}.rst")):
            c.err("creq", f"{x} is named in reqs.json but is not in {fn}.rst")


def render(work, R, c):
    main = c.doc(R.get("page") or R["function"])
    funcs = R.get("functions") or [R["function"]]
    reqs = R.get("requirements", [])
    impl = [r for r in reqs if r.get("actor") == "IMPL"]
    app = [r for r in reqs if r.get("actor") == "APP"]
    doc = [r for r in reqs if r.get("actor") == "DOC"]
    flagged = [r for r in reqs if r.get("review")]
    unresolved = R.get("unresolved", [])
    norm_ids = R["_normative"]
    disp = {d["sid"]: d for d in R.get("dispositions", [])}
    L = [f"# {', '.join(f + '()' for f in funcs)}: requirements from POSIX.1-2024", "",
         "- Status: " + (f"partial, {len(unresolved)} unresolved (see Unresolved)" if unresolved else "draft for review"),
         f"- Source: {main.get('url')} (fetched {main.get('fetched')}, sha256 {main.get('sha256', '')[:16]}...)",
         f"- Baseline: POSIX.1-2024 (IEEE Std 1003.1-2024, Issue 8)"
         + (" and ISO C17 (the page defers to ISO C)" if main.get("defers_to_iso_c") else ""),
         f"- Contents: {len(impl)} requirements, {len(app)} application preconditions, {len(doc)} documentation duties, "
         f"{len(R.get('decisions', []))} decisions, {len(R.get('ambiguities', []))} ambiguities",
         f"- Coverage: {sum(1 for s in norm_ids if s in R['_coverage'])} of {len(norm_ids)} normative sentences "
         f"produce requirements; {sum(1 for s in norm_ids if s not in R['_coverage'] and s in disp)} are non-requirements with a reason",
         f"- Needs human review: {len(flagged)} records" + (f" ({', '.join(r['id'] for r in flagged)})" if flagged else ""),
         f"- CREQs: {len(creq_records(reqs))} in "
         + ", ".join(f"`{x}`" for x in sorted(glob.glob(os.path.join(crs_dir(work, R), "*", "*.rst")))
                     if os.path.basename(x)[:-4] in funcs) if R.get("crs")
         else "- CREQs: not written yet",
         "", "## Conventions", "",
         "- Keywords (shall, should, may, need not, implementation-defined, unspecified, undefined) "
         "have the meaning given in POSIX.1-2024 XBD 1.6.",
         "- A condition is sufficient, not necessary, unless the text says \"only if\".",
         "- A requirement holds when the call returns, unless it says otherwise.",
         "- Option codes (CX, XSI, MX, ...) are the POSIX margin codes. `base` means not shaded. "
         "CX is required on every POSIX system.",
         "- Source ids (e.g. `DESC-4`) refer to sentences in `src/<page>.md`. `C17-...` ids refer to the ISO C17 "
         "ballot draft N2176, not to the published standard.",
         "- Coverage counts the sentences of this page only. Inherited sources are covered by the checklist, "
         "not sentence by sentence.",
         "- This is a draft for human review of one page. It does not show that the libc conforms to POSIX.", ""]

    def block(r):
        src = "; ".join(f"`{(s.get('doc') or R.get('page'))}:{s.get('sid')}` \"{s.get('quote')}\"" for s in r.get("sources", []))
        meta = [r.get("kind"), r.get("modality"), r.get("class")]
        if r.get("error_mode"):
            meta.append(r["error_mode"])
        meta.append("option " + (r.get("option") or "?"))
        if r.get("origin") != "explicit":
            meta.append("origin " + r.get("origin", "?"))
        out = [f"#### {r['id']}: {r.get('title', '')}", "", f"> {r.get('statement', '')}", "",
               f"- {' · '.join(str(m) for m in meta if m)}",
               f"- Source: {src}"]
        v = r.get("verification") or {}
        if v.get("method") and v.get("method") != "none":
            out.append(f"- Verify ({v['method']}): {v.get('fit', '')}")
        if r.get("notes"):
            out.append(f"- Note: {r['notes']}")
        if r.get("ambiguity"):
            out.append(f"- Ambiguity: {r['ambiguity']}")
        if r.get("creq"):
            out.append(f"- CREQ: {', '.join(r['creq'])}")
        if r.get("review"):
            out.append(f"- **Review:** {r['review']}")
        return out + [""]

    L += ["## Requirements", ""]
    for k in KINDS:
        rs = [r for r in impl if r.get("kind") == k]
        if rs:
            L += [f"### {KIND_TITLES.get(k, k.title())}", ""]
            for r in rs:
                L += block(r)
    for title, rs in (("Application preconditions", app), ("Documentation duties", doc)):
        L += [f"## {title}", ""]
        if not rs:
            L += ["None.", ""]
        for r in rs:
            L += block(r)
    L += ["## Decisions for our libc", ""]
    if not R.get("decisions"):
        L += ["None.", ""]
    for d in R.get("decisions", []):
        L += [f"#### {d['id']}: {d.get('question', '')}", "", f"- Kind: {d.get('kind')}",
              f"- Options: " + " / ".join(d.get("options", [])),
              f"- Requirements: {', '.join(d.get('reqs', [])) or '-'}"]
        if d.get("notes"):
            L.append(f"- Note: {d['notes']}")
        L.append("")
    L += ["## Ambiguities", ""]
    if not R.get("ambiguities"):
        L += ["None found.", ""]
    for a in R.get("ambiguities", []):
        L += [f"#### {a['id']} (`{a.get('sid')}`)", "", f"> {a.get('text', '')}", ""]
        L += [f"- Reading {i + 1}: {x}" for i, x in enumerate(a.get("readings", []))]
        if a.get("impact"):
            L.append(f"- Impact: {a['impact']}")
        L.append("")
    if unresolved:
        L += ["## Unresolved", ""]
        L += [f"- {u.get('what', '?')} Impact: {u.get('impact', '?')}" for u in unresolved]
        L.append("")
    L += ["## Inherited sources checklist", "", "| Item | Status | Reason | Requirements |", "|---|---|---|---|"]
    cl = {i["item"]: i for i in R.get("inherited_checklist", [])}
    for key in CHECKLIST:
        it = cl.get(key, {})
        L.append(f"| {key} | {it.get('status', 'MISSING')} | {it.get('reason', '').replace('|', '/')} | "
                 f"{', '.join(it.get('reqs', []))} |")
    L += ["", "## Coverage", "", "| Sentence | Requirements or reason | Text |", "|---|---|---|"]
    for sid in norm_ids:
        t = main["byid"][sid]["text"].replace("|", "/")
        t = t if len(t) <= 90 else t[:87] + "..."
        what = ", ".join(R["_coverage"].get(sid, [])) or ("NON-REQ: " + disp[sid]["reason"] if sid in disp else "**MISSING**")
        L.append(f"| {sid} | {what.replace('|', '/')} | {t} |")
    L.append("")
    out = os.path.join(work, f"{R['function']}.md")
    with open(out, "w") as f:
        f.write("\n".join(L))
    return out


VERIFY_PROMPT = """You check requirements that were extracted from POSIX.1-2024 for a libc. Use only the sentences in this file.
Keywords mean what POSIX XBD 1.6 says: shall = mandatory; should = recommended; may = optional; need not = not required;
undefined = no requirement on the implementation (the caller must avoid it); unspecified = any behavior allowed;
implementation-defined = the implementation chooses and documents. "Option" is the POSIX margin code
of the quoted words: each sentence starts with it in braces, e.g. {CX}; {base} = unshaded; CX and OB are required on all
POSIX systems, other codes name optional features.

1. For each record, compare it with its cited sentences only and give one verdict:
   SUPPORTED, OVERSTATED (adds a guarantee, drops a condition or an exception, fixes an exact value where the text fixes only
   a sign, an order or a set, or makes a rule from something the text does not say), UNDERSTATED (misses part of the obligation),
   WRONG-MODALITY, WRONG-ACTOR, WRONG-OPTION, BAD-TEST (the fit criterion would pass a wrong implementation or fail a correct one,
   expects one outcome where the sentences allow several, uses input whose behavior is undefined, or presents a finite test
   as proof of a property of all executions, such as thread-safe, async-signal-safe or no cancellation point),
   or UNSUPPORTED. Quote the words that decide it.
   The question for OVERSTATED and BAD-TEST: would the record or its TEST reject an implementation that the sentences allow?
2. Then list every obligation, prohibition, permission, undefined, unspecified or implementation-defined case in the sentences
   that no record covers, as: sentence id, quote, what is missing.
   Sentences under "Handled elsewhere" have records in another file or a stated reason: list them only if the reason is wrong.
Do not suggest behavior that is not in the sentences. Answer as exactly these two tables, nothing else:
| record | verdict | deciding words | fix |
| sentence | quote | what is missing |
"""

INHERITED_NOTE = """Membership in the XSH 2 lists (async-signal-safe 2.4.3, not thread-safe 2.9.1, cancellation points 2.9.5)
was checked by a script against the full lists; judge only whether each record says what its sentences say.
"""


PACK_SENTENCES = 40      # normative sentences that one verifier gets at most


def pack(work, R, c):
    """Write OUT/verify/<group>.md files: the input for independent verifier subagents."""
    page = R.get("page") or R["function"]
    main = c.doc(page)
    reqs = R.get("requirements", [])
    groups = {}

    def section_of(r):
        s0 = (r.get("sources") or [{}])[0]
        if (s0.get("doc") or page) != page or r.get("origin") not in ("explicit",):
            return "inherited"
        sid = s0.get("sid", "")
        pre = sid.split("-")[0]
        if pre in ("SYN", "RET"):
            return "synret"
        if pre == "ERR":
            return "errors"
        return "desc"
    for r in reqs:
        groups.setdefault(section_of(r), []).append(r)
    if sum(1 for s in main["sentences"] if s.get("normative")) <= PACK_SENTENCES:
        # a small page fits one verifier, who then sees RETURN VALUE and ERRORS next to DESCRIPTION
        whole = [r for r in reqs if section_of(r) != "inherited"]
        for g in ("synret", "desc", "errors"):
            groups.pop(g, None)
        if whole:
            groups["page"] = whole
    # split DESCRIPTION into chunks of about 40 sentences, by the first cited sentence number
    if len(groups.get("desc", [])) > 0:
        desc_ids = [s["id"] for s in main["sentences"] if s["id"].startswith("DESC-") and s.get("normative")]
        nchunks = max(1, -(-len(desc_ids) // PACK_SENTENCES))
        if nchunks > 1:
            pos = {sid: i for i, sid in enumerate(desc_ids)}
            for r in groups.pop("desc"):
                i = pos.get(r["sources"][0]["sid"], 0) * nchunks // max(1, len(desc_ids))
                groups.setdefault(f"desc-{i + 1}", []).append(r)
    outdir = os.path.join(work, "verify")
    os.makedirs(outdir, exist_ok=True)
    for old in glob.glob(os.path.join(outdir, "*.md")):
        os.remove(old)                              # the groups of an earlier run may have other names
    section_ids = {"synret": ("SYN", "RET"), "errors": ("ERR",), "page": ("SYN", "DESC", "RET", "ERR")}
    written = []
    for g, rs in sorted(groups.items()):
        cited = []
        for r in rs:
            for s in r.get("sources", []):
                key = (s.get("doc") or page, s.get("sid"))
                if key not in cited:
                    cited.append(key)
        # also show the uncited normative sentences of the group's sections, so omissions can be found
        if g in section_ids or g.startswith("desc"):
            prefixes = section_ids.get(g, ("DESC",))
            ids_in = [s["id"] for s in main["sentences"] if s.get("normative") and s["id"].split("-")[0] in prefixes]
            if g.startswith("desc-"):
                lo = min(int(x["sources"][0]["sid"].split("-")[1]) for x in rs if x["sources"][0]["sid"].startswith("DESC-"))
                hi = max(int(x["sources"][0]["sid"].split("-")[1]) for x in rs if x["sources"][0]["sid"].startswith("DESC-"))
                ids_in = [i for i in ids_in if lo <= int(i.split("-")[1]) <= hi]
            for sid in ids_in:
                if (page, sid) not in cited:
                    cited.append((page, sid))
        L = [VERIFY_PROMPT] + ([INHERITED_NOTE] if g == "inherited" else []) + ["## Sentences", ""]
        for dn, sid in sorted(cited, key=lambda k: (k[0] != page, k[0], k[1].split("-")[0],
                                                     int(re.sub(r"\D", "", k[1].split("-")[-1]) or 0))):
            d = c.doc(dn)
            s = d and d["byid"].get(sid)
            if not s:
                continue
            opt = "|".join(s.get("options") or []) or "base"
            ctx = f"  (list lead-in {s['context']}: {d['byid'][s['context']]['text']})" if s.get("context") else ""
            L.append(f"[{dn}:{sid}] {{{opt}}} {s['text']}{ctx}")
        mine = {r["id"] for r in rs}
        disp = {x["sid"]: x for x in R.get("dispositions", [])}
        elsewhere = []
        for dn, sid in cited:
            if dn != page:
                continue
            if any((x.get("doc") or page) == page and x.get("sid") == sid for r in rs for x in r.get("sources", [])):
                continue
            other = sorted({r["id"] for r in reqs if r["id"] not in mine
                            for x in r.get("sources", []) if (x.get("doc") or page) == page and x.get("sid") == sid})
            if other:
                elsewhere.append(f"- {sid}: records {', '.join(other)} in another file")
            elif sid in disp:
                elsewhere.append(f"- {sid}: no requirement, because {disp[sid].get('reason', '?')}")
        if elsewhere:
            L += ["", "## Handled elsewhere", ""] + elsewhere
        L += ["", "## Records", "", "| id | statement | modality | class | actor | option | error_mode | cites |", "|---|---|---|---|---|---|---|---|"]
        for r in rs:
            cites = ", ".join(dict.fromkeys(f"{s.get('doc') or page}:{s.get('sid')}" for s in r.get("sources", [])))
            fit = (r.get("verification") or {}).get("fit", "")
            st = r.get("statement", "") + (f" TEST: {fit}" if fit else "")
            L.append(f"| {r['id']} | {st.replace('|', '/')} | {r.get('modality')} | {r.get('class')} | {r.get('actor')} | "
                     f"{r.get('option')} | {r.get('error_mode') or ''} | {cites} |")
        path = os.path.join(outdir, f"{g}.md")
        with open(path, "w") as f:
            f.write("\n".join(L) + "\n")
        written.append((path, len(rs)))
    return written


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("work")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--pack", action="store_true", help="write OUT/verify/<group>.md inputs for verifier subagents")
    ap.add_argument("--trace", action="store_true", help="print the :trace: line for the CREQs of each function")
    ap.add_argument("--sentences", nargs="+", metavar="ID", help="print sentences, e.g. DESC-4 c17:C17-7.24.1p3")
    a = ap.parse_args()
    if a.trace:
        R = load(a.work)
        crs = crs_dir(a.work, R)
        if not crs:
            sys.exit("error: set \"crs\" in reqs.json first")
        for fn in R.get("functions") or [R["function"]]:
            print(f"{fn}: {trace_line(crs, R.get('page') or R['function'], fn)}")
        return
    if a.sentences:
        c = Ctx(a.work)
        R = load(a.work)
        for x in a.sentences:
            dn, sid = (x.split(":", 1) if ":" in x else (R.get("page") or R["function"], x))
            d = c.doc(dn)
            s = d and d["byid"].get(sid)
            print(f"[{dn}:{sid}] " + (s["text"] if s else "NOT FOUND")
                  + (f"  (lead-in {s['context']}: {d['byid'][s['context']]['text']})" if s and s.get("context") else ""))
        return
    c, R = check(a.work)
    for m in c.errors + c.warnings:
        print(m)
    print(f"\n{len(c.errors)} errors, {len(c.warnings)} warnings, {len(R.get('requirements', []))} records")
    if a.render and "_coverage" in R:
        print(f"wrote {render(a.work, R, c)}")
    if a.pack and "_coverage" in R:
        for path, n in pack(a.work, R, c):
            print(f"wrote {path} ({n} records)")
    sys.exit(1 if c.errors else 0)


if __name__ == "__main__":
    main()
