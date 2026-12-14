#!/usr/bin/env python3
"""Print numbers about rendered diagrams, so "too small" and "too much" are facts, not taste.

Usage: measure.py [--page-width 800] [--font-px 13] IMAGE_DIR [SOURCE_DIR]

IMAGE_DIR holds PNG files. SOURCE_DIR holds the PlantUML sources with the same base names.
The source numbers come from simple pattern matching. Treat them as rough.
"""
import argparse
import pathlib
import re
import struct

ARROW = re.compile(r"[-.]+(\[[^\]]*\])?[a-z]*[-.]*\|?>|<\|?[-.]+|[*o][-.]{2,}|[-.]{2,}[*o]")
NODE = re.compile(
    r"^\s*(participant|actor|boundary|control|entity|database|collections|queue|class|interface"
    r"|abstract|enum|state|component|rectangle|object|map)\b"
)
ACTION = re.compile(r"^\s*(#\w+)?:.*[;|<>/\]}]\s*$")
OPEN = re.compile(r"^\s*((alt|opt|loop|par|group|critical|break)\b|if\s*\(|while\s*\(|repeat\s*$|switch\s*\()")
CLOSE = re.compile(r"^\s*(end|endif|endwhile|endswitch|repeat\s*while.*)\s*$")
COLOR = re.compile(r"(?<![\w&])#(?:[0-9A-Fa-f]{6}|[0-9A-Fa-f]{3}|[A-Za-z]{3,})\b|\$[A-Z][A-Z0-9_]+")
LABEL = re.compile(r":\s*(.+?);?\s*$")


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def source_numbers(path):
    nodes = arrows = notes = hidden = depth = max_depth = longest = 0
    colors = set()
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        text = line.strip()
        if not text or text.startswith("'") or text.startswith("@"):
            continue
        colors.update(COLOR.findall(text))
        if "[hidden]" in text:
            hidden += 1
            continue
        if re.match(r"^(note|rnote|hnote)\b", text):
            notes += 1
        if OPEN.match(text):
            depth += 1
            max_depth = max(max_depth, depth)
        elif CLOSE.match(text):
            depth = max(0, depth - 1)
        if NODE.match(text) or ACTION.match(text):
            nodes += 1
        elif ARROW.search(text):
            arrows += 1
        label = LABEL.search(text)
        if label:
            for part in re.split(r"\\n", label.group(1)):
                longest = max(longest, len(part.strip()))
    return {
        "nodes": nodes,
        "arrows": arrows,
        "notes": notes,
        "depth": max_depth,
        "label": longest,
        "colors": len(colors),
        "hidden": hidden,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("image_dir", type=pathlib.Path)
    parser.add_argument("source_dir", type=pathlib.Path, nargs="?")
    parser.add_argument("--page-width", type=int, default=800, help="width in pixels the page gives a figure")
    parser.add_argument("--font-px", type=float, default=13, help="font size the diagrams are rendered with")
    args = parser.parse_args()

    sources = {}
    if args.source_dir:
        for path in args.source_dir.rglob("*"):
            if path.suffix in (".puml", ".plantuml", ".iuml", ".pu"):
                sources[path.stem] = path

    print("| diagram | size | shown at | text px | nodes | arrows | notes | depth | longest label | colors | hidden | flags |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for image in sorted(args.image_dir.rglob("*.png")):
        size = png_size(image)
        if size is None:
            continue
        width, height = size
        scale = min(1.0, args.page_width / width)
        text_px = args.font_px * scale
        flags = []
        if text_px < 9:
            flags.append("text too small on the page")
        if height * scale > 1100:
            flags.append("taller than a screen")
        if width < args.page_width * 0.35 and height > 500:
            flags.append("narrow and tall")
        numbers = source_numbers(sources[image.stem]) if image.stem in sources else None
        if numbers:
            if numbers["nodes"] > 12:
                flags.append("many elements")
            if numbers["arrows"] > 25:
                flags.append("many arrows")
            if numbers["depth"] > 2:
                flags.append("deep nesting")
            if numbers["label"] > 45:
                flags.append("long label")
            if numbers["colors"] > 4:
                flags.append("many colors")
            if numbers["hidden"] > 3:
                flags.append("layout forced with hidden links")
            if numbers["notes"] > 3:
                flags.append("many notes")
        cells = [image.stem, f"{width}x{height}", f"{scale:.0%}", f"{text_px:.0f}"]
        keys = ["nodes", "arrows", "notes", "depth", "label", "colors", "hidden"]
        cells += [str(numbers[k]) for k in keys] if numbers else ["-"] * len(keys)
        cells.append(", ".join(flags))
        print("| " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
