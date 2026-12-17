"""I1 supplementary pass: deterministic key recovery from S-GD collisions (direction4.md §3, PR-c).

Rebuilds exactly the families of i1_persistence.py (same seeds, same order), runs the group scan on
the labeled edges (all alpha) and, for the N = 1000 real families, on ALL pairs (alpha = +-1), and
turns every collision pair-of-pairs into a candidate d-hat via the virtual-signature form of
const_diff_recover, verified against P.  Output: results/i1_collisions.json.

Run:  ../.venv/bin/python -W ignore i1_collisions.py [--workers 3]
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
import random
import time

import i1_persistence as I

R_LIST = I.R_LIST


def edges_job(job):
    fam, alphas = job
    res = I.group_scan(fam, I.pairs_of(fam, "edges", 0, 1), alphas)
    cp = [tuple(c) for an in res for c in res[an]["collision_pairs"]]
    # collision_pairs are JSON-shaped lists [alpha, [i,j], [i,j]] -> rebuild tuples
    cp = [(int(a), (int(p1[0]), int(p1[1])), (int(p2[0]), int(p2[1]))) for a, p1, p2 in cp]
    return {an: {k: v[k] for k in ("pairs", "collisions", "infinity", "table_hits")} for an, v in res.items()}, \
        I.pr_from_collisions(fam, cp), I.pr_from_hits(fam, [(h[0], h[1], I.ALPHA_BY_NAME[h[2]], h[3]) for an in res for h in res[an]["hits"]])


def allpairs_job(job):
    fam, chunk, nchunks = job
    res = I.group_scan(fam, I.pairs_of(fam, "all", 0, 0, chunk, nchunks), I.PM_ALPHAS)
    cp = [(int(a), (int(p1[0]), int(p1[1])), (int(p2[0]), int(p2[1]))) for an in res for a, p1, p2 in res[an]["collision_pairs"]]
    return {an: {k: v[k] for k in ("pairs", "collisions", "infinity", "table_hits")} for an, v in res.items()}, cp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    args = ap.parse_args()
    pool = mp.get_context("fork").Pool(args.workers)
    t0 = time.time()
    d, P = I.seed_key()
    out = {"meta": {"date": time.strftime("%Y-%m-%d %H:%M")}}

    # reduced ladder, identical construction order to i1_persistence.main()
    rng = random.Random(11)
    spec = {"F4": ("F4_bitflip", 4), "F3": ("F3_pad_pairs", 500), "F2": ("F2_counter_aux", 1000)}
    fams = {}
    for R in R_LIST:
        for tag, (kind, n) in spec.items():
            fams[(R, tag)] = I.build_family(kind, d, P, n, R, rng)
    red = {}
    jobs = [(fams[(R, tag)], I.ALPHAS) for R in R_LIST for tag in spec]
    keys = [(R, tag) for R in R_LIST for tag in spec]
    for (R, tag), (gs, prc, prh) in zip(keys, pool.imap(edges_job, jobs)):
        red.setdefault(str(R), {})[tag] = {"group_scan_edges": gs, "pr_from_collisions": prc, "pr_from_hits": prh}
        coll = {a: g["collisions"] for a, g in gs.items() if g["collisions"]}
        print(f"R={R:2d} {tag}: collisions={coll} PRc={prc['recovered']}/{prc['candidates']} PRh={prh['recovered']}/{prh['candidates']}", flush=True)
    out["reduced"] = red
    print("reduced done", round(time.time() - t0), "s", flush=True)

    # real construction, identical construction order
    rng = random.Random(2026)
    rspec = [("F1_1000", "F1_fixed_aux_random_msgs", 1000, False), ("F2_1000", "F2_counter_aux", 1000, False),
             ("F3_500pairs", "F3_pad_pairs", 500, False), ("F4_4bases", "F4_bitflip", 4, False),
             ("F5_1000", "F5_random_aux", 1000, False),
             ("F1_16384", "F1_fixed_aux_random_msgs", 1 << 14, True), ("F2_16384", "F2_counter_aux", 1 << 14, True),
             ("F4_48bases", "F4_bitflip", 48, True)]
    real = {}
    for name, kind, n, big in rspec:
        fam = I.build_family(kind, d, P, n, 64, rng)
        jobs = [(fam, I.ALPHAS)] if fam.edges else []
        allp = [(fam, c, 6) for c in range(6)] if len(fam.sigs) <= 1024 else []
        results = pool.map(edges_job, jobs) + pool.map(allpairs_job, allp)
        rec = {"n_sigs": len(fam.sigs), "n_edges": len(fam.edges)}
        if jobs:
            gs, prc, prh = results[0]
            rec.update({"group_scan_edges": gs, "pr_from_collisions_edges": prc, "pr_from_hits_edges": prh})
        if allp:
            cp = []
            agg = {}
            for gs, c in results[len(jobs):]:
                cp += c
                for an, g in gs.items():
                    a = agg.setdefault(an, {"pairs": 0, "collisions": 0, "infinity": 0, "table_hits": 0})
                    for k in a:
                        a[k] += g[k]
            rec.update({"group_scan_all_pairs": agg, "pr_from_collisions_all_pairs": I.pr_from_collisions(fam, cp)})
        real[name] = rec
        print(name, {k: v for k, v in rec.items() if k.startswith("pr_")}, flush=True)
    out["real"] = real
    pool.close()
    path = os.path.join(I.RESULTS, "i1_collisions.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=1, default=lambda o: int(o) if hasattr(o, "item") else str(o))
    print("wrote", path, f"total {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
