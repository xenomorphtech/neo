"""Summarise results/d5_floor.json into a floor table: descriptor x variant -> max R separated."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
f = json.load(open(os.path.join(HERE, "results", "d5_floor.json")))
rows = {}
for name, v in f["variants"].items():
    base, _, R = name.rpartition("_R")
    fam = base if base else name
    rows.setdefault(fam, {}).setdefault(int(R) if R else 0, {})
    r = rows[fam][int(R) if R else 0]
    b = v.get("battery", {})
    r["battery(any)"] = b.get("any")
    r["modular"] = v.get("modular", {}).get("detected")
    r["cube"] = v.get("cube", {}).get("detected")
    r["neutral"] = v.get("neutral", {}).get("detected")
    r["diffsearch"] = v.get("diffsearch", {}).get("detected") if isinstance(v.get("diffsearch"), dict) else None

descs = ["battery(any)", "modular", "cube", "neutral", "diffsearch"]
print("| variant | " + " | ".join(descs) + " |")
print("|---|" + "---|" * len(descs))
for fam in sorted(rows):
    cells = []
    for d in descs:
        rs = [R for R, r in rows[fam].items() if r.get(d)]
        cells.append(str(max(rs)) if rs else "–")
    print(f"| {fam} | " + " | ".join(cells) + " |")
print()
print("Detail per variant and R:")
for fam in sorted(rows):
    for R in sorted(rows[fam]):
        print(f"  {fam} R={R}: {rows[fam][R]}")
