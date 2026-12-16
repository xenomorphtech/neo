"""Spot-check D4 report numbers against the JSON results."""
import json
import os

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
dl = json.load(open(os.path.join(R, "d4_difference_law.json")))
print("difference law keys:", list(dl.keys()))
ex = dl["exact_w256"]
print("exact_w256 type:", type(ex).__name__, "| sample:", json.dumps(ex if isinstance(ex, dict) else ex[:2])[:700])
neg = dl["negation_w256"]
print("negation:", json.dumps(neg)[:400])
print("exhaustive_validation:", json.dumps(dl["exhaustive_validation"])[:500])
print()
for name in ("d4_reduced_round_sign", "d4_reduced_round_n20", "d4_reduced_round_fixedm"):
    d = json.load(open(os.path.join(R, name + ".json")))
    print(f"== {name}: keys {list(d.keys())[:10]}")
    rows = d.get("rows") or d.get("results") or {}
    if isinstance(rows, dict):
        for k, v in list(rows.items())[:12]:
            flag = v.get("flag") if isinstance(v, dict) else v
            print("  ", k, "->", json.dumps(flag)[:160] if flag is not None else json.dumps(v)[:160])
    elif isinstance(rows, list):
        for v in rows[:12]:
            print("  ", json.dumps(v)[:200])
