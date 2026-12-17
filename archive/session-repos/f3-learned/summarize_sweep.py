"""Summarise results/sweep.jsonl: accuracy vs active rounds r per (u, inj, feature, model).

Floor = the largest r such that accuracy > 0.5 + 4*null_se on ALL seeds (null_se = 0.5/sqrt(n_test)).
Also reports the accuracy at the floor and at floor+1, the GF(2) baseline (logistic on F2) side by side.
"""
import json, math, sys
from collections import defaultdict
from pathlib import Path

src = Path(sys.argv[1] if len(sys.argv) > 1 else "results/sweep.jsonl")
rows = [json.loads(l) for l in src.read_text().splitlines() if l.strip()]
by = defaultdict(list)
for r in rows:
    by[(r["u"], r["inj"], r["feature"], r["model"], r["r"])].append(r)
acc = {}
for k, v in by.items():
    n = sum(x["n_test"] for x in v)
    c = sum(x["correct"] for x in v)
    acc[k] = dict(mean=sum(x["accuracy"] for x in v) / len(v), seeds=len(v),
                  all_above=all(x["accuracy"] > 0.5 + 4 * x["null_se"] for x in v),
                  min_acc=min(x["accuracy"] for x in v), max_acc=max(x["accuracy"] for x in v),
                  pooled=c / n, n=n)
groups = defaultdict(dict)
for (u, inj, feat, model, r), a in acc.items():
    groups[(u, inj, feat, model)][r] = a
out = {"source": str(src), "rows": len(rows), "floors": [], "table": {}}
for (u, inj, feat, model), per in sorted(groups.items()):
    rs = sorted(per)
    floor = max([r for r in rs if all(per[q]["all_above"] for q in rs if q <= r and (q - 1) in rs or q == rs[0])] or [0], default=0)
    # floor must be contiguous from the smallest r
    fl = 0
    for q in rs:
        if per[q]["all_above"]:
            fl = q
        else:
            break
    out["floors"].append(dict(u=u, inj=inj, feature=feat, model=model, floor=fl,
                              acc_at_floor=per[fl]["mean"] if fl else None,
                              acc_after=per.get(fl + 1, {}).get("mean") if fl in per else None,
                              acc_min_at_floor=per[fl]["min_acc"] if fl else None))
    out["table"][f"u{u}|{inj}|{feat}|{model}"] = {r: dict(mean=round(per[r]["mean"], 4), min=round(per[r]["min_acc"], 4),
                                                      all_above=per[r]["all_above"], n=per[r]["n"], seeds=per[r]["seeds"]) for r in rs}
Path("results/sweep_summary.json").write_text(json.dumps(out, indent=1))
print(f"{'u':>3} {'inj':<11} {'feat':<5} {'model':<9} {'floor':>5} {'acc@floor':>9} {'acc@floor+1':>11}")
for f in out["floors"]:
    a = f"{f['acc_at_floor']:.4f}" if f["acc_at_floor"] is not None else "-"
    b = f"{f['acc_after']:.4f}" if f["acc_after"] is not None else "-"
    print(f"{f['u']:>3} {f['inj']:<11} {f['feature']:<5} {f['model']:<9} {f['floor']:>5} {a:>9} {b:>11}")
