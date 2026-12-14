#!/usr/bin/env python3
"""Print the Claude Code sessions since the last daily.

The window runs from 9:30 on the last workday to 9:30 on the next workday.
Usage: sessions.py [YYYY-MM-DD]   (start day, default: last workday)
"""
import datetime as dt
import glob
import json
import os
import re
import sys

GAP = 10 * 60  # a longer pause does not count as work
DAILY = dt.time(9, 30)


def next_workday(d):
    d += dt.timedelta(days=1)
    while d.weekday() > 4:
        d += dt.timedelta(days=1)
    return d


if len(sys.argv) > 1:
    day = dt.date.fromisoformat(sys.argv[1])
else:
    day = dt.date.today() - dt.timedelta(days=1)
    while day.weekday() > 4:  # skip the weekend
        day -= dt.timedelta(days=1)
start = dt.datetime.combine(day, DAILY).astimezone()
end = dt.datetime.combine(next_workday(day), DAILY).astimezone()
print(f"# {start:%a %Y-%m-%d %H:%M} - {end:%a %Y-%m-%d %H:%M}")

for path in sorted(glob.glob(os.path.expanduser("~/.claude/projects/*/*.jsonl"))):
    if dt.date.fromtimestamp(os.path.getmtime(path)) < day:
        continue
    times, prompts, branches, cwds = [], [], set(), set()
    for line in open(path, errors="ignore"):
        try:
            d = json.loads(line)
            t = dt.datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).astimezone()
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
        if not start <= t < end or d.get("type") not in ("user", "assistant"):
            continue
        times.append(t)
        branches.add(d.get("gitBranch"))
        cwds.add(d.get("cwd"))
        content = (d.get("message") or {}).get("content")
        if d["type"] == "user" and isinstance(content, str) and not content.startswith("<"):
            prompts.append(f"{t:%H:%M} {' '.join(content.split())[:200]}")
    if not times:
        continue
    times.sort()
    blocks = [[times[0], times[0]]]
    for t in times[1:]:
        if (t - blocks[-1][1]).total_seconds() < GAP:
            blocks[-1][1] = t
        else:
            blocks.append([t, t])
    # 2 extra minutes per block for reading and typing
    for b in blocks:
        b[1] += dt.timedelta(minutes=2)
    minutes = sum((b - a).total_seconds() / 60 for a, b in blocks)

    cwds = sorted(filter(None, cwds), key=len)
    ticket = re.search(r"[A-Z]+-\d+", " ".join(filter(None, branches)))
    if ticket:
        label = ticket.group(0)
    elif cwds and cwds[0] != os.path.expanduser("~"):
        label = os.path.basename(cwds[0])
    else:
        label = "~"

    print(f"\n## {label}: {' '.join(cwds)}")
    print(f"branch: {' '.join(sorted(filter(None, branches)))}")
    print(f"active: {minutes:.0f} min ({', '.join(f'{a:%a %H:%M}-{b:%H:%M}' for a, b in blocks)})")
    for p in prompts[:20]:
        print(f"- {p}")
