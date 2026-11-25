#!/usr/bin/env -S uv run --script
# /// script
# dependencies = ["beautifulsoup4==4.15.0", "html5lib==1.1", "soupsieve==4.1.3"]
# ///
"""Download the SUSv5 (POSIX.1-2024) HTML and strip it down to plain content.

Usage: get_posix_spec.py <dst-dir>

Every block of text gets an id like "SPEC-strcmp-4". The ids count the blocks of a page,
so they depend on the archive and on the parser: both are pinned here.
Requirements trace these ids. Build the spec once, keep it, and never build it again over an old one.
It needs `biome` on the PATH.
"""

import hashlib
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from bs4 import BeautifulSoup, Comment, Tag

URL = "https://pubs.opengroup.org/onlinepubs/9799919799/download/susv5.tgz"
SHA256 = "11c7ee3e98febe3d58d03a02885d0fab9a3564d06a9b02742d9d138ae341a957"

KEEP_ATTRS = {"href", "src", "alt", "colspan", "rowspan"}
DROP_TAGS = ["script", "noscript", "link", "meta", "basefont", "hr", "style"]
UNWRAP_TAGS = ["font", "center", "small", "span"]
ID_TAGS = ["p", "dd", "li", "pre", "blockquote", "div", "tr"]
BLOCK_TAGS = {*ID_TAGS, "dl", "dt", "ul", "ol", "table", "td", "th",
              "h1", "h2", "h3", "h4", "h5", "h6"}
# Folders with spec text and the volume used in their ids.
# Other folders (idx, help, the top level) are navigation and get no ids.
VOLUMES = {"functions": "XSH", "basedefs": "XBD", "utilities": "XCU",
           "xrat": "XRAT", "frontmatter": "FRONT"}
HEADINGS = ["h1", "h2", "h3", "h4", "h5", "h6"]
# Section number at the start of a heading: "3.254 ...", "2. ...", "E.1 ...".
SECTION_NUM = re.compile(r"(\d+(?:\.\d+)*|[A-Z](?:\.\d+)+|[A-Z](?=\.\s))\.?\s")
BIOME_CONFIG = """{
  "html": { "formatter": { "enabled": true, "lineWidth": 120 } },
  "files": { "includes": ["**/*.html"], "maxSize": 10485760 }
}"""


def has_own_text(el) -> bool:
    """True if text sits directly in `el`, not only in nested blocks.

    A table row counts if it has data cells.
    """
    if el.name == "tr":
        return el.find("td", recursive=False) is not None
    for child in el.children:
        if isinstance(child, Tag) and child.name in BLOCK_TAGS:
            continue
        text = child.get_text() if isinstance(child, Tag) else str(child)
        if text.strip():
            return True
    return False


def clean(html: str, ids: tuple[str, str] | None) -> str:
    # html5lib closes tags like <li> and <p> the way browsers do.
    soup = BeautifulSoup(html, "html5lib")

    # Comments, doctype is re-added below.
    for c in soup.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()

    # Navigation bars and the copyright header/footer.
    for el in soup.select("div.NAVHEADER"):
        el.decompose()
    for el in soup.find_all("center"):
        if "Copyright" in el.get_text():
            el.decompose()
    for a in soup.select('a[href="#top"]'):
        a.decompose()

    for el in soup.find_all(DROP_TAGS):
        el.decompose()
    for el in soup.find_all(UNWRAP_TAGS):
        el.unwrap()

    # <tt> is obsolete: make it <code>, and flatten <code><code>.
    for el in soup.find_all("tt"):
        el.name = "code"
    for el in soup.find_all("code"):
        if el.find_parent("code"):
            el.unwrap()

    # "[Option Start]" style marker images -> their alt text.
    for img in soup.find_all("img"):
        if "/images/" in img.get("src", "") or img.get("src", "").startswith("images/"):
            img.replace_with(img.get("alt", ""))

    # javascript: popups -> plain text.
    for a in soup.find_all("a", href=True):
        if a["href"].startswith("javascript:"):
            a.unwrap()

    # Drop the old <a id="tag_..."></a> anchors; only SPEC-* ids remain.
    # Cut links to them down to the page, and unwrap same-page ones.
    for a in soup.find_all("a"):
        href = a.get("href", "")
        if not href:
            if a.get_text(strip=True):
                a.unwrap()
            else:
                a.decompose()
        elif "#" in href and "#SPEC-" not in href:
            page = href.split("#")[0]
            if page:
                a["href"] = page
            else:
                a.unwrap()

    # Drop presentational attributes.
    for el in soup.find_all(True):
        el.attrs = {k: v for k, v in el.attrs.items() if k in KEEP_ATTRS}

    # Empty paragraphs / <p>&nbsp;</p>.
    for p in soup.find_all("p"):
        if not p.get_text(strip=True) and not p.find(True):
            p.decompose()

    # Leftover line breaks directly in <body>.
    for br in soup.body.find_all("br", recursive=False):
        br.decompose()

    # Table cells: drop a lone <p> wrapper, the row gets the id instead.
    for cell in soup.find_all(["td", "th"]):
        blocks = cell.find_all(True, recursive=False)
        if len(blocks) == 1 and blocks[0].name == "p" and not cell.find(string=str.strip, recursive=False):
            blocks[0].unwrap()

    # Give every block that holds text an id:
    # - in a numbered section: "SPEC-XBD-3.254-1", the 1st block of XBD 3.254.
    # - otherwise: "SPEC-fscanf-12", the 12th block on the fscanf page.
    if ids:
        page, volume = ids
        key, counts = page, {}
        for el in soup.find_all([*HEADINGS, *ID_TAGS]):
            if el.name in HEADINGS:
                m = SECTION_NUM.match(el.get_text(" ", strip=True))
                if m:
                    key = f"SPEC-{volume}-{m.group(1)}"
            elif has_own_text(el):
                counts[key] = counts.get(key, 0) + 1
                el["id"] = f"{key}-{counts[key]}"

    head = soup.head
    if head:
        head.insert(0, soup.new_tag("meta", charset="utf-8"))

    return "<!DOCTYPE html>\n" + str(soup.html or soup)


def id_prefix(f: Path) -> tuple[str, str] | None:
    """Page prefix and volume for ids, e.g. ("SPEC-XCU-kill", "XCU").

    Function pages go without volume ("SPEC-fscanf"),
    other volumes need it: "kill" is both a function and a utility.
    Navigation pages (tables of contents, indexes) get None: no ids.
    """
    volume = VOLUMES.get(f.parent.name)
    if volume is None or f.stem in ("toc", "contents"):
        return None
    page = f"SPEC-{f.stem}" if volume == "XSH" else f"SPEC-{volume}-{f.stem}"
    return page, volume


def clean_file(f: Path) -> Path | None:
    """Clean one page. Returns the page, or None for a frame page."""
    text = f.read_text(encoding="utf-8", errors="replace")
    # Frame pages only hold <frameset>, leave them alone.
    if "<frameset" in text.lower():
        return None
    f.write_text(clean(text, id_prefix(f)), encoding="utf-8")
    return f


def fmt(pages: list[Path]) -> None:
    """Format the pages with Biome. It formats HTML only when asked.

    It needs a few passes, and a few pages never settle: stop after 10.
    """
    with tempfile.TemporaryDirectory() as cfg:
        Path(cfg, "biome.json").write_text(BIOME_CONFIG)
        for _ in range(10):
            out = subprocess.run(
                ["biome", "format", "--write", "--config-path", cfg, *map(str, pages)],
                capture_output=True,
                text=True,
            )
            if out.returncode != 0:
                sys.exit(f"error: biome failed:\n{(out.stdout + out.stderr)[-2000:]}")
            if "No fixes applied" in out.stdout + out.stderr:
                break


def main() -> None:
    dst = Path(sys.argv[1]).absolute()
    if dst.exists():
        sys.exit(f"error: {dst} exists. A new build could change the ids that requirements trace.")
    # Build next to `dst` and rename at the end: a run that is cut off leaves no half-built spec.
    build = dst.with_name(dst.name + ".build")
    shutil.rmtree(build, ignore_errors=True)
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp, "susv5.tgz")
        urllib.request.urlretrieve(URL, archive)
        if hashlib.sha256(archive.read_bytes()).hexdigest() != SHA256:
            sys.exit(f"error: {URL} is not the archive that the ids were made from")
        with tarfile.open(archive) as tar:
            tar.extractall(tmp, filter="data")
        # The archive holds a single top-level folder with the HTML tree.
        src = next(p for p in Path(tmp).iterdir() if p.is_dir())
        shutil.copytree(src, build)
    with ProcessPoolExecutor() as pool:
        pages = [p for p in pool.map(clean_file, sorted(build.rglob("*.html")), chunksize=16) if p]
    fmt(pages)
    build.rename(dst)


if __name__ == "__main__":
    main()
