"""Summarise the D8 run events (JSON lines) into the cost table and write RESULTS.md/REPORT.md."""
import json
import os
import sys
from math import log2

HERE = "/home/sdancer/.hermes/cache/scratch/bip340-research/d8-collision"
LOG = "/home/sdancer/.hermes/cache/scratch/codex-logs/d8-run.out"

events = [json.loads(l) for l in open(LOG) if l.startswith("{")]
searches = [e for e in events if e.get("event") == "search"]
unread = [e for e in events if e.get("event") == "unread"]
tables = [e for e in events if e.get("event") in ("table", "table_trial")]
finished = [e for e in events if e.get("event") == "finished"]

rows = {}
for e in searches:
    key = (e["width"], e["rounds"])
    rows.setdefault(key, []).append(e)

lines = ["# Reduced-width equal-output cost (fixed layout)", "",
         "Evaluations per equal-output pair found by distinguished-point walks; random-function expectation 2^(4u).", "",
         "| u (bits/word) | state bits | R | trials | evaluations per pair | ratio to 2^(4u) |", "|---|---|---|---|---|---|"]
for (u, R), es in sorted(rows.items()):
    found = [e for e in es if e.get("collision")]
    if found:
        evs = [e["evaluations"] for e in found]
        exp = 2 ** (4 * u)
        ratios = [v / exp for v in evs]
        lines.append(f"| {u} | {8*u} | {R} | {len(found)}/{len(es)} | {', '.join(f'{v:.3g}' for v in evs)} | "
                     f"{', '.join(f'{r:.2f}' for r in ratios)} |")
    else:
        lines.append(f"| {u} | {8*u} | {R} | 0/{len(es)} | – (limit reached) | – |")
lines += ["", "## Unread-words control (R < 8): inputs agreeing on the read words give equal output trivially", "",
          "| u | R | evaluations |", "|---|---|---|"]
for e in unread:
    lines.append(f"| {e['width']} | {e['rounds']} | {e['evaluations']} |")
lines += ["", "## Random-table control", ""]
for e in tables:
    lines.append(f"- {json.dumps({k: v for k, v in e.items() if k != 'event'})}")
if finished:
    lines += ["", f"Wall time {finished[0]['wall_seconds']:.0f} s."]
open(os.path.join(HERE, "RESULTS.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
