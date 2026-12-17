#!/usr/bin/env python3
"""Summarise experiments/results/h1_inversion.jsonl: per (task, u, model) the accuracy of the best-read
label bit as a function of active rounds, the null reference, the inactive-word control and the
transfer control.  Writes results/h1_inversion_summary.json and prints a markdown table."""
import json, math, sys, collections
from pathlib import Path
import numpy as np

src = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "results" / "h1_inversion.jsonl"
rows = [json.loads(l) for l in src.read_text().splitlines() if l.strip()]
out = {}
for task in ("msg", "key"):
    for u in sorted({r["u"] for r in rows if r["task"] == task}):
        for model, ntr, vary in sorted({(r["model"], r.get("n_requested"), r.get("vary")) for r in rows if r["task"] == task and r["u"] == u}, key=str):
            sel = [r for r in rows if (r["task"], r["u"], r["model"], r.get("n_requested"), r.get("vary")) == (task, u, model, ntr, vary)]
            nulls = [r for r in sel if r["null"]]
            real = [r for r in sel if not r["null"]]
            sig = 0.5 / math.sqrt(real[0]["n_test"]) if real else None
            null_max = [r["summary"]["max_acc"] for r in nulls]
            # per active-round accuracy of the best bit, pooled over runs and words
            by_r = collections.defaultdict(list)
            inactive = []
            transfer = collections.defaultdict(list)
            for r in real:
                for w in r["summary"]["words"]:
                    if w["active_rounds"] < 0:
                        continue  # constant (non-varying) word: label constant, excluded
                    (by_r[w["active_rounds"]] if w["active_rounds"] > 0 else inactive).append(w["max_acc"])
                for w in r.get("summary_transfer", {}).get("words", []):
                    if w["active_rounds"] > 0:
                        transfer[w["active_rounds"]].append(w["max_acc"])
            thr = 0.5 + 5 * sig if sig else None
            curve = {int(k): dict(n=len(v), best=float(max(v)), mean=float(np.mean(v)),
                                  read=bool(max(v) > thr)) for k, v in sorted(by_r.items())}
            floor = max([k for k, v in curve.items() if v["read"]], default=0)
            first_null = min([k for k, v in curve.items() if not v["read"]], default=None)
            out[f"{task}/u{u}/{model}/vary{vary}/N{ntr}"] = dict(vary=vary,task=task, u=u, model=model, sigma=sig, threshold=thr,
                                              null_max_acc=null_max, null_runs=len(nulls),
                                              inactive_words=dict(n=len(inactive), max=float(max(inactive)) if inactive else None),
                                              curve=curve, floor_active_rounds=floor, first_unread_active_rounds=first_null,
                                              transfer={int(k): float(max(v)) for k, v in sorted(transfer.items())},
                                              runs=len(real), n_train=real[0].get("n_requested") if real else None,
                                              epochs=real[0].get("epochs") if real else None)
dst = src.with_name("h1_inversion_summary.json")
dst.write_text(json.dumps(out, indent=1))
print(f"wrote {dst}\n")
for k, v in out.items():
    print(f"### {k}  (N_train {v['n_train']}, epochs {v['epochs']}, sigma {v['sigma']:.4f}, threshold {v['threshold']:.4f}, "
          f"null max over {v['null_runs']} runs: {', '.join(f'{x:.4f}' for x in v['null_max_acc'])}; "
          f"inactive-word control max {v['inactive_words']['max']})")
    print("| active rounds | best-bit acc | mean over words | read | transfer (other key) |")
    print("|---|---|---|---|---|")
    for r, c in v["curve"].items():
        tr = v["transfer"].get(r)
        print(f"| {r} | {c['best']:.4f} | {c['mean']:.4f} | {'yes' if c['read'] else 'no'} | {'' if tr is None else f'{tr:.4f}'} |")
    print(f"floor (largest active-round count read): **{v['floor_active_rounds']}**; first unread: {v['first_unread_active_rounds']}\n")
