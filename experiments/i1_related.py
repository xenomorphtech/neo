"""I1 related-key edge (direction4.md §1, E-key): d and d + delta under the same aux and message.

D4 (REPORT §9): for small delta the XOR image (d+delta) XOR d has expected weight 2 inside one word.
Two signers with the same (a, m) therefore give nonce-hash inputs differing by a weight-<=2 XOR
difference in one word of t.  The attacker observes both signatures and scans for group-visible
relations (S-GD / S-GR / PR-c).  Prediction: at R = 1 the modular nonce difference has support
<= 4 (the signs of the <= 2 flipped bits), at R = 2 the two-active-round law gives 256 -> still
visible at N = 1000 pairs, from R = 3 dead.  Floor of the group lens here is expected well below
D4's rand-level floor (R = 6-7), because the group layer shows only modular relations.

Run:  ../.venv/bin/python -W ignore i1_related.py
Output: results/i1_related.json
"""
from __future__ import annotations

import json
import os
import random
import time

import i1_persistence as I

N = I.N


def build(d, P_base, d2, P2, R, n_pairs, rng, delta_word, bit):
    """Edges: (signature under d, signature under d + delta) with the same random (a, m)."""
    sigs, edges = [], []
    for _ in range(n_pairs):
        a, m = rng.randbytes(32), rng.randbytes(32)
        sigs.append(I.sign_R(d, P_base, m, a, R))
        sigs.append(I.sign_R(d2, P2, m, a, R))
        edges.append((len(sigs) - 2, len(sigs) - 1, "rk"))
    return I.Family(f"rk_w{delta_word}b{bit}_R{R}", sigs, edges, R, d, P_base)


def main():
    t0 = time.time()
    d, P_base = I.seed_key()
    rng = random.Random(4242)
    out = {"meta": {"date": time.strftime("%Y-%m-%d %H:%M"),
                    "note": "BIP-340 words are big-endian: integer bit b of d sits in block-1 word (255-b)//32, "
                            "bit (255-b)%32 (from the word's LSB).  A tweak 2^b is confined to word 7 iff b < 32."},
           "rows": []}
    # uniform key: tweaks in words 7 and 6 (D4's weight-<=2 regime without any assumption on d)
    spec = [(31, "uniform key"), (0, "uniform key"), (32, "uniform key")]
    # model experiment (rule 5): a small key d < 2^250 so that d + 2^224 < n keeps the weight at 1-2
    d_small = int.from_bytes(rng.randbytes(31), "big") % (1 << 250) + 1
    _, ysmall = I.point_mult(d_small)
    for b, mode in spec:
        delta = 1 << b
        d2 = (d + delta) % N
        _, P2y = I.point_mult(d2)
        P2 = P2y.to_bytes(32, "big")
        for R in (1, 2, 3, 4, 6, 7, 8, 64):
            fam = build(d, P_base, d2, P2, R, 1000, rng, (255 - b) // 32, (255 - b) % 32)
            row = analyse(fam, f"2^{b}", mode, R, delta)
            out["rows"].append(row)
            print(row_line(row), flush=True)
    # model experiment: tweak in word 0 (bit 224) under a small key
    for b in (224, 224 + 31):
        delta = 1 << b
        d2 = (d_small + delta) % N
        _, P2y = I.point_mult(d2)
        P2 = P2y.to_bytes(32, "big")
        for R in (1, 2, 3, 64):
            fam = build(d_small, ysmall.to_bytes(32, "big"), d2, P2, R, 1000, rng, (255 - b) // 32, (255 - b) % 32)
            row = analyse(fam, f"2^{b}", "small key (< 2^250), model experiment", R, delta)
            out["rows"].append(row)
            print(row_line(row), flush=True)
    path = os.path.join(I.RESULTS, "i1_related.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=1, default=lambda o: int(o) if hasattr(o, "item") else str(o))
    print("wrote", path, f"total {time.time()-t0:.0f}s")


def pr_related(fam, cpairs, delta):
    """Two-key constant-difference recovery.  The j-side signature is under d + delta (known tweak), the
    i-side under d.  On a collision pair-of-pairs the virtual nonce K = k_j - alpha*k_i coincides, and
        s_j - alpha*s_i - e_j*delta  =  K + (e_j - alpha*e_i)*d,
    so two pairs give a 2x2 system in (K, d) — `const_diff_recover` with the known e_j*delta absorbed.
    d-hat is verified against P (and d-hat + delta against P')."""
    tried, ok = 0, []
    for alpha, (i1, j1), (i2, j2) in cpairs:
        a, b_, c, d_ = fam.sigs[i1], fam.sigs[j1], fam.sigs[i2], fam.sigs[j2]
        S1 = (b_.s - alpha * a.s - b_.e * delta) % N
        E1 = (b_.e - alpha * a.e) % N
        S2 = (d_.s - alpha * c.s - d_.e * delta) % N
        E2 = (d_.e - alpha * c.e) % N
        den = (E1 - E2) % N
        if den == 0:
            continue
        dh = (S1 - S2) * pow(den, -1, N) % N
        tried += 1
        if I.verify_d(dh, fam.P):
            ok.append(int(dh))
    return dict(candidates=tried, recovered=len(ok), d_recovered=ok[0] if ok else None)


def analyse(fam, delta_label, mode, R, delta):
    edges = [(i, j) for i, j, _ in fam.edges]
    dk = [(fam.sigs[j].k - fam.sigs[i].k) % N for i, j in edges]
    identical = sum(1 for v in dk if v == 0)
    gs = I.group_scan(fam, edges, I.PM_ALPHAS)
    cp = [(int(a), (int(p1[0]), int(p1[1])), (int(p2[0]), int(p2[1]))) for an in gs for a, p1, p2 in gs[an]["collision_pairs"]]
    hits = [(h[0], h[1], I.ALPHA_BY_NAME[h[2]], h[3]) for an in gs for h in gs[an]["hits"] if h[3] != 0]
    return {"delta": delta_label, "mode": mode, "R": R,
            "identical_nonces": identical, "k_diff_support": len(set(dk)),
            "SGD": {an: g["collisions"] for an, g in gs.items() if g["collisions"]},
            "SGR_nonzero_beta_hits": len(hits), "PRc_one_key_formula": I.pr_from_collisions(fam, cp),
            "PR_related_two_key": pr_related(fam, cp, delta), "PRh": I.pr_from_hits(fam, hits)}


def row_line(r):
    return (f"delta={r['delta']:>6} [{r['mode']}] R={r['R']:2d} identical={r['identical_nonces']:4d} support={r['k_diff_support']:4d} "
            f"SGD={r['SGD']} SGR(nonzero beta)={r['SGR_nonzero_beta_hits']} "
            f"PRc(one-key)={r['PRc_one_key_formula']['recovered']}/{r['PRc_one_key_formula']['candidates']} "
            f"PR-related(two-key)={r['PR_related_two_key']['recovered']}/{r['PR_related_two_key']['candidates']}")


if __name__ == "__main__":
    main()
