"""Append the assembled phase-5 section to REPORT.md (one separator; idempotent on the header)."""
from pathlib import Path

R = Path("/home/sdancer/neo/REPORT.md")
S = Path("/home/sdancer/.hermes/cache/scratch/g_section_final.md")
r = R.read_text().rstrip()
if "# Phase 5 — `direction3.md`" in r:
    # replace the existing phase-5 section (re-runnable)
    r = r[: r.index("# Phase 5 — `direction3.md`")].rstrip()
    if r.endswith("---"):
        r = r[:-3].rstrip()
s = S.read_text().lstrip()
assert s.startswith("---")
s = s[3:].lstrip()
R.write_text(r + "\n\n---\n\n" + s)
print("REPORT.md lines:", R.read_text().count("\n"), "bytes:", R.stat().st_size)
