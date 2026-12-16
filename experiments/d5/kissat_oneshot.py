"""One-shot (non-incremental) two-copy min-weight queries with Kissat 4 / CaDiCaL 3 via pysat.

Usage: kissat_oneshot.py R bit k [solver] [timeout_s]
Decides "exists t: wt(F(t ⊕ e_i) ⊕ F(t)) ≤ k" with a k-modulo totaliser cardinality encoding.
Run under a hard timeout; appends the outcome to results/d5_diffsearch.json["oneshot"].
"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
from diffsearch import build_differential, TRUE  # noqa: E402
from pysat.solvers import Solver  # noqa: E402
from pysat.card import CardEnc, EncType  # noqa: E402

OUT = os.path.join(C.RESULTS, "d5_oneshot_tmp.json")  # merged into d5_diffsearch.json by assemble.py


def record(entry):
    d = {}
    if os.path.exists(OUT):
        with open(OUT) as f:
            d = json.load(f)
    d.setdefault("oneshot", []).append(entry)
    with open(OUT, "w") as f:
        json.dump(d, f, indent=1)


def main():
    R, i, k = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    solver = sys.argv[4] if len(sys.argv) > 4 else "kissat404"
    timeout_s = float(sys.argv[5]) if len(sys.argv) > 5 else 600.0
    t0 = time.time()
    cnf, tw, dl, _ = build_differential(R, i, C.STD)
    lits = [l for l in dl if abs(l) != TRUE]
    n1 = sum(1 for l in dl if l == TRUE)
    card = CardEnc.atmost(lits=lits, bound=max(k - n1, 0), top_id=cnf.nv, encoding=EncType.kmtotalizer)
    clauses = cnf.clauses + card.clauses
    entry = {"R": R, "bit": i, "k": k, "solver": solver, "vars": card.nv, "clauses": len(clauses), "timeout_s": timeout_s}
    record({**entry, "result": "running"})
    with Solver(name=solver, bootstrap_with=clauses) as s:
        r = s.solve()
    entry.update({"result": "sat" if r else "unsat", "seconds": round(time.time() - t0, 1)})
    # replace the 'running' entry
    with open(OUT) as f:
        d = json.load(f)
    d["oneshot"] = [e for e in d.get("oneshot", []) if not (e.get("result") == "running" and e["R"] == R and e["bit"] == i and e["k"] == k and e["solver"] == solver)]
    d["oneshot"].append(entry)
    with open(OUT, "w") as f:
        json.dump(d, f, indent=1)
    print(entry, flush=True)


if __name__ == "__main__":
    main()
