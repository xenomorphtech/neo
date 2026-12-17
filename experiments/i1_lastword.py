"""I1 structural floor: the last-round a-e law as an attacker-triggerable relation (direction4.md §3).

Exact statement tested.  Let C_R(s, B) be the R-round Davies-Meyer compression (feedforward included).
If B and B' agree except in the word read at the LAST round (block word R-1 for R <= 16), the state
before round R-1 is identical and the output difference is confined to words a and e, both equal to
delta = B'_{R-1} - B_{R-1} (mod 2^32).  This survives to the nonce only if that block is the LAST
block of the hash, i.e. the padding shares the block with the message: last-block message length
L_last <= 55.  Layout of the last block for L_last = 55:

    words 0..12   message bytes 0..51                       (attacker, all 32 bits)
    word  13      m52, m53, m54, 0x80                       (24 attacker bits; 0x80 = terminator)
    word  14      0^4 ;  word 15  length low word = 8*(128+55)   (not attacker-differentiable with
                                                                   words 0..13 held equal: the 0x80
                                                                   position encodes the length)

Round t reads block word t for t <= 15.  Consequences (single-bit flips, bit b, in block word w):
    A: w = min(R-1, 13):  last-read word  -> deterministic a-e offset, k_j - k_i = +-(2^(224+b)+2^(96+b))
                           (no carry / no mod-n fold), same sign on ~1/2 of edges, opposite sign on ~1/2
                           (then k_j + k_i is constant):  group-visible  <=>  R <= 14
    B: w = 13:            R <= 13: word unread -> identical nonces (reuse, trivial recovery);
                           R = 14: the law;  R >= 15: two or more active rounds -> support >= 256, nothing.
Predicted floor of the whole lens on the nonce hash: R = 14, structural (not statistical).

Run:  ../.venv/bin/python -W ignore i1_lastword.py [--bases 4]
Output: results/i1_lastword.json
"""
from __future__ import annotations

import argparse
import json
import os
import random
import time

import i1_persistence as I

N = I.N
R_LIST = [1, 2, 3, 4, 6, 8, 10, 12, 13, 14, 15, 16, 17, 18, 20, 24, 32, 64]


def build_flips(d, P, R, n_bases, rng, w):
    """Fixed aux, 55-byte base messages (padding in the same block), edges = (base, flip of bit b in
    block word w), b = 0..31 or 0..23 when w = 13."""
    a = bytes(32)
    sigs, edges = [], []
    bits = range(8, 32) if w == 13 else range(32)        # word 13: bits 0..7 are the 0x80 terminator
    for _ in range(n_bases):
        base = rng.randbytes(55)
        bi = len(sigs)
        sigs.append(I.sign_R(d, P, base, a, R))
        for b in bits:
            mm = bytearray(base)
            mm[4 * w + 3 - b // 8] ^= 1 << (b % 8)      # bit b (from LSB) of word w
            sigs.append(I.sign_R(d, P, bytes(mm), a, R))
            edges.append((bi, len(sigs) - 1, f"w{w}b{b}"))
    return I.Family(f"flips_w{w}_R{R}", sigs, edges, R, d, P)


def extended_table():
    C = set(I.beta_table().values())
    for b in range(32):
        C.add(((1 << (224 + b)) + (1 << (96 + b))) % N)
        C.add((-(1 << (224 + b)) - (1 << (96 + b))) % N)
    return {(None if c == 0 else I.point_mult(c)): c for c in C}


def analyse(fam):
    bt = extended_table()
    out = {"R": fam.R, "n_sigs": len(fam.sigs), "reuse": I.stat_reuse(fam)["duplicate_R"]}
    edges = [(i, j) for i, j, _ in fam.edges]
    labs = [l for _, _, l in fam.edges]
    dk = [(fam.sigs[j].k - fam.sigs[i].k) % N for i, j in edges]
    match = 0
    for lab, v in zip(labs, dk):
        b = int(lab.split("b")[1])
        const = ((1 << (224 + b)) + (1 << (96 + b))) % N
        if v in (const, (-const) % N):
            match += 1
    gs = I.group_scan(fam, edges, I.PM_ALPHAS, bt)
    cp = [(int(a), (int(p1[0]), int(p1[1])), (int(p2[0]), int(p2[1]))) for an in gs for a, p1, p2 in gs[an]["collision_pairs"]]
    hits = [(h[0], h[1], I.ALPHA_BY_NAME[h[2]], h[3]) for an in gs for h in gs[an]["hits"]]
    out.update({"n_edges": len(edges), "k_diff_support": len(set(dk)), "exact_const_matches": match,
                "SGD_collisions": {an: g["collisions"] for an, g in gs.items()},
                "SGR_table_hits": {an: g["table_hits"] for an, g in gs.items()},
                "PR_from_collisions": I.pr_from_collisions(fam, cp), "PR_from_hits": I.pr_from_hits(fam, hits)})
    out["PR_from_reuse"] = None
    if out["reuse"]:
        seen = {}
        for idx, sg in enumerate(fam.sigs):
            if sg.Rx in seen:
                i, j = seen[sg.Rx], idx
                den = (fam.sigs[j].e - fam.sigs[i].e) % N
                if den:
                    dh = (fam.sigs[j].s - fam.sigs[i].s) * pow(den, -1, N) % N
                    out["PR_from_reuse"] = I.verify_d(dh, fam.P)
                break
            seen[sg.Rx] = idx
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bases", type=int, default=4)
    args = ap.parse_args()
    t0 = time.time()
    d, P = I.seed_key()
    rng = random.Random(99)
    rows_a, rows_b = {}, {}
    for R in R_LIST:
        rows_a[str(R)] = analyse(build_flips(d, P, R, args.bases, rng, min(R - 1, 13)))
        rows_b[str(R)] = analyse(build_flips(d, P, R, args.bases, rng, 13))
        a, b_ = rows_a[str(R)], rows_b[str(R)]
        print(f"R={R:2d} | A(w=min(R-1,13)): reuse={a['reuse']} support={a['k_diff_support']} exact={a['exact_const_matches']}/{a['n_edges']} "
              f"SGD={a['SGD_collisions']} SGR={a['SGR_table_hits']} PRc={a['PR_from_collisions']['recovered']} PRh={a['PR_from_hits']['recovered']} | "
              f"B(w=13): reuse={b_['reuse']} support={b_['k_diff_support']} exact={b_['exact_const_matches']}/{b_['n_edges']} "
              f"SGD={b_['SGD_collisions']} SGR={b_['SGR_table_hits']} PRc={b_['PR_from_collisions']['recovered']} PRh={b_['PR_from_hits']['recovered']} "
              f"reuse-recover={b_['PR_from_reuse']}", flush=True)
    path = os.path.join(I.RESULTS, "i1_lastword.json")
    with open(path, "w") as f:
        json.dump({"meta": {"date": time.strftime("%Y-%m-%d %H:%M"), "bases": args.bases, "message_bytes": 55},
                   "A_last_read_word": rows_a, "B_word13": rows_b}, f, indent=1, default=lambda o: int(o) if hasattr(o, "item") else str(o))
    print("wrote", path, f"total {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
