#!/usr/bin/env python3
"""Check a CREQ file of the aiumi-libc.

Usage: check.py <repo>/BSW/aiumi-libc/requirements/<header>/<function>.rst [spec-dir]

Errors:
- the file: a wrong folder or title, a long line, a CREQ id that is used twice, here or in another file
- a CREQ: a malformed id, no `:name:`, a `:type:` other than non-functional, no SPEC id in `:trace:`,
  not exactly one `shall`, a `shall` in a `Hint:`, a `Source:`
- a trace: an id that is not in the spec, or that is NAME, a note, the ISO C notice or informative text, a PREQ
- a normative paragraph of the page that no CREQ traces and that `Not covered` does not name
- an index.rst that is missing or lacks the mandatory chapters
"""

import html
import re
import sys
from pathlib import Path

INFORMATIVE = "The following sections are informative."
END_INFORMATIVE = "End of informative text."
# Folders that hold spec text, the most likely first.
FOLDERS = ["functions", "basedefs", "utilities", "xrat", "frontmatter"]
# These hold no normative text at all.
INFORMATIVE_FOLDERS = {"xrat", "frontmatter"}
# Paragraphs of the normative sections that never hold a requirement.
EMPTY = {"No errors are defined.", "None."}
CHAPTERS = ["Requirement Specification", "Services", "States", "Usage Scenarios", "Miscellaneous"]
KINDS = ["no requirement", "open", "decided"]
MAX_LINE = 120
NEXT_BLOCK = re.compile(r'<h\d|<[^<>]*\bid="SPEC-')


def indented(lines: list[str], start: int) -> list[str]:
    """The lines from `start` up to the first one that is not indented."""
    body = []
    for line in lines[start:]:
        if line.strip() and not line[0].isspace():
            break
        body.append(line)
    return body


def directives(rst: str, name: str) -> list[tuple[str, list[str]]]:
    """Each `.. <name>::` of the text with its argument and its body lines."""
    found = []
    for block in re.split(rf"^\.\. {name}::", rst, flags=re.M)[1:]:
        lines = block.split("\n")
        found.append((lines[0].strip(), indented(lines, 1)))
    return found


def creqs(rst: str) -> list[tuple[str, dict[str, str], list[str]]]:
    """Each CREQ with its id, its options and the paragraphs of its content."""
    found = []
    for creq, body in directives(rst, "creq"):
        # The options end at the first blank line.
        split = next((i for i, line in enumerate(body) if not line.strip()), len(body))
        head = "\n".join(body[:split])
        options = {
            m.group(1): " ".join(m.group(2).split())
            for m in re.finditer(r"^\s*:(\w+):(.*?)(?=^\s*:\w+:|\Z)", head, flags=re.M | re.S)
        }
        paragraphs = [" ".join(p.split()) for p in re.split(r"\n\s*\n", "\n".join(body[split:])) if p.strip()]
        found.append((creq, options, paragraphs))
    return found


def not_covered(rst: str) -> tuple[list[tuple[str, str]], list[str]]:
    """The lines of the `Not covered` comment as (SPEC id, kind), and the errors in it."""
    entries, errors = [], []
    lines = rst.split("\n")
    for i, line in enumerate(lines):
        if line.strip() != "..":
            continue
        body = [b for b in indented(lines, i + 1) if b.strip()]
        if not body or body[0].strip() != "Not covered":
            continue
        for b in body[1:]:
            m = re.match(r"\s+(SPEC-[^\s:]+):\s*(.*)", b)
            if not m:
                # A wrapped line.
                continue
            kind = next((k for k in KINDS if m.group(2).startswith(k + ":")), None)
            if kind:
                entries.append((m.group(1), kind))
            else:
                errors.append(f"Not covered: {m.group(1)} needs 'no requirement:', 'open:' or 'decided:'")
    return entries, errors


def block(text: str, pos: int) -> str:
    """The words of the block whose id is at `pos`."""
    begin = text.index(">", pos) + 1
    m = NEXT_BLOCK.search(text, begin)
    words = re.sub(r"<[^>]*>", " ", text[begin : m.start() if m else len(text)])
    return " ".join(html.unescape(words).split())


def flaw(text: str, pos: int, folder: str) -> str | None:
    """Why the block at `pos` cannot be the source of a requirement."""
    words = block(text, pos)
    start = text.rfind(INFORMATIVE, 0, pos)
    if (
        folder in INFORMATIVE_FOLDERS
        or INFORMATIVE in words
        or (start != -1 and text.find(END_INFORMATIVE, start, pos) == -1)
    ):
        return "is informative text"
    heading = text.rfind("<h4>", 0, pos)
    if heading != -1 and text.startswith("<h4>NAME</h4>", heading):
        return "is the NAME section"
    if re.search(r"<b>Note:</b>\s*</dt>\s*$", text[: text.rfind("<", 0, pos)]):
        return "is a note"
    if words.startswith("Note:"):
        return "is a note"
    if "defers to the ISO C standard" in words:
        return "is the ISO C notice"
    return None


def normative(text: str) -> list[tuple[str, int]]:
    """The ids of a reference page from SYNOPSIS up to the informative sections."""
    start = max(text.find("<h4>SYNOPSIS</h4>"), 0)
    end = text.find(INFORMATIVE)
    end = text.rfind('id="SPEC-', 0, end) if end != -1 else len(text)
    return [(m.group(1), start + m.start()) for m in re.finditer(r'id="(SPEC-[^"]+)"', text[start:end])]


def check_file(file: Path, rst: str, function: str, page_text: str) -> list[str]:
    """Errors in the place and the frame of the file."""
    errors = []
    synopsis = page_text[page_text.find("<h4>SYNOPSIS</h4>") : page_text.find("<h4>DESCRIPTION</h4>")]
    headers = set(re.findall(r"basedefs/(\w+)\.h\.html", synopsis))
    if headers and file.parent.name not in headers:
        errors.append(f"the folder is '{file.parent.name}', the SYNOPSIS names {', '.join(sorted(headers))}")

    lines = rst.split("\n")
    title = next((i for i, line in enumerate(lines) if line.strip()), 0)
    want = f"``{function}``"
    if lines[title : title + 2] != [want, "=" * len(want)]:
        errors.append(f"the file must start with the title {want}, underlined with '='")
    errors += [f"line {i}: longer than {MAX_LINE} characters" for i, line in enumerate(lines, 1) if len(line) > MAX_LINE]

    index = file.parent.parent / "index.rst"
    if not index.is_file():
        errors.append(f"{index} is missing")
    else:
        found = [line.strip() for line in index.read_text(encoding="utf-8").split("\n")]
        places = [found.index(c) if c in found else -1 for c in CHAPTERS]
        if -1 in places or places != sorted(places):
            errors.append(f"{index} lacks the mandatory chapters: {', '.join(CHAPTERS)}")
    return errors


def check_creq(creq: str, options: dict[str, str], paragraphs: list[str], function: str) -> list[str]:
    """Errors in the form of one CREQ."""
    errors = []
    if not re.fullmatch(rf"CREQ-Libc-{re.escape(function)}-[A-Z][A-Za-z0-9]*", creq):
        errors.append(f"{creq}: the id must look like CREQ-Libc-{function}-<Topic>")
    if not options.get("name"):
        errors.append(f"{creq}: :name: is missing")
    if options.get("type", "non-functional") != "non-functional":
        errors.append(f"{creq}: leave out :type:, it is only written for non-functional")
    hints = [p for p in paragraphs if p.startswith("Hint:")]
    rest = [p for p in paragraphs if not p.startswith("Hint:")]
    if any(re.search(r"\bshall\b", p) for p in hints):
        errors.append(f"{creq}: a Hint: states a fact about the caller, without 'shall'")
    if any(p.startswith("Source:") for p in rest):
        errors.append(f"{creq}: no Source:, the trace leads to the text")
    shalls = sum(len(re.findall(r"\bshall\b", p)) for p in rest)
    if shalls != 1:
        errors.append(f"{creq}: {shalls} times 'shall', a CREQ holds one requirement")
    elif not any("the aiumi-libc shall" in p.lower() for p in rest):
        errors.append(f"{creq}: the subject must be 'the aiumi-libc shall'")
    return errors


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    file = Path(args[0]).absolute()
    function = file.stem
    repo = next((p for p in file.parents if (p / "BSW/aiumi-libc").is_dir()), None)
    if len(args) > 1:
        spec = Path(args[1])
    elif repo:
        spec = repo / "BSW/aiumi-libc/specification"
    else:
        print(f"error: {file} is not in a repository with BSW/aiumi-libc/")
        return 1
    page = spec / "functions" / f"{function}.html"
    if not page.is_file():
        print(f"error: {page} does not exist")
        return 1
    page_text = page.read_text(encoding="utf-8")
    rst = file.read_text(encoding="utf-8")

    errors = check_file(file, rst, function, page_text)
    found = creqs(rst)
    covered, cover_errors = not_covered(rst)
    errors += cover_errors
    if not found:
        errors.append("no '.. creq::' in the file")

    # CREQ ids of the other files of the CRS.
    others = {}
    for other in sorted(file.parent.parent.rglob("*.rst")):
        if other != file:
            for creq, _ in directives(other.read_text(encoding="utf-8"), "creq"):
                others[creq] = other

    seen = set()
    traces = {}
    for creq, options, paragraphs in found:
        errors += check_creq(creq, options, paragraphs, function)
        if creq in seen:
            errors.append(f"{creq}: used twice")
        if creq in others:
            errors.append(f"{creq}: also in {others[creq]}")
        seen.add(creq)
        ids = [i for i in re.split(r"[,\s]+", options.get("trace", "")) if i]
        traces[creq] = {i for i in ids if i.startswith("SPEC-")}
        if not traces[creq]:
            errors.append(f"{creq}: :trace: has no SPEC id")
        errors += [f"{creq}: {i} is a PREQ, a CREQ does not trace PREQs" for i in ids if i.startswith("PREQ-")]

    # Look up every id that the file names. The function's own page comes first.
    missing = {i for ids in traces.values() for i in ids} | {i for i, _ in covered}
    flaws = {}
    files = [page, *(f for d in FOLDERS for f in sorted((spec / d).glob("*.html")) if f != page)]
    for f in files:
        if not missing:
            break
        text = page_text if f == page else f.read_text(encoding="utf-8")
        for i in sorted(missing):
            pos = text.find(f'id="{i}"')
            if pos != -1:
                missing.discard(i)
                flaws[i] = flaw(text, pos, f.parent.name)
    for creq, ids in traces.items():
        errors += [f"{creq}: {i} is not in the spec" for i in sorted(ids & missing)]
        errors += [f"{creq}: {i} {flaws[i]}" for i in sorted(ids) if flaws.get(i)]
    errors += [f"Not covered: {i} is not in the spec" for i in sorted({i for i, _ in covered} & missing)]

    # Every normative paragraph of the page is traced or has its reason in the file.
    accounted = {i for ids in traces.values() for i in ids} | {i for i, _ in covered}
    for i, pos in normative(page_text):
        words = block(page_text, pos)
        if i not in accounted and words not in EMPTY and not flaw(page_text, pos, "functions"):
            errors.append(f"{i} is neither traced nor in Not covered: {words[:90]}")

    for e in errors:
        print(f"error: {e}")
    opened = sum(kind == "open" for _, kind in covered)
    print(f"{len(found)} CREQs, {len(errors)} errors, {opened} open questions")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
