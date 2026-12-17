"""Renumber the phase-5 sections after the concurrent H1 section took §33: 33->34, 34->35, 35->36, 36->37
in the scratch section and in direction3.md (own-section references only)."""
import re
from pathlib import Path

S = Path("/home/sdancer/.hermes/cache/scratch/g_section.md")
t = S.read_text()
# headings first (exact strings)
t = t.replace("## 33. G1 —", "## 34. G1 —").replace("## 34. G2 —", "## 35. G2 —")
t = t.replace("## 35. G3 —", "## 36. G3 —").replace("## 36. Phase-5 verdict", "## 37. Phase-5 verdict")
# own-section references in the verdict table and prose: "| §33 |" etc., "(§33)", "§33–36"
t = t.replace("| §35 |", "| §36 |").replace("| §34 |", "| §35 |").replace("| §33 |", "| §34 |")
S.write_text(t)
D = Path("/home/sdancer/neo/direction3.md")
d = D.read_text().replace("REPORT.md §33–36", "REPORT.md §34–37")
D.write_text(d)
print([l for l in t.splitlines() if l.startswith("## 3")])
