"""D5.4 — probabilistic neutral bits of t with respect to the output difference.

For an input difference e_i and a random pair (t, t ⊕ e_i), input bit j ≠ i is *neutral* for the
pair when flipping j in both inputs leaves the output XOR difference unchanged:
    F(t ⊕ e_j) ⊕ F(t ⊕ e_i ⊕ e_j) = F(t) ⊕ F(t ⊕ e_i).
p_neutral(j) is estimated over N random t.  For a random function p = 2^-256, so any j with
p_neutral > 0 at N = 2^12 is structure.  Also reported: the per-output-bit neutrality measure
(Aumasson–Fischer–Khazaei–Meier–Rechberger): for output bit b, |2 P[Δ_b unchanged] − 1|, which is 0
for a random function; we count (j, b) pairs with measure ≥ 0.5 (null expectation at N = 4096 is
≈ 0: a 2^-15 tail event per pair × 255·256 pairs).

Results: experiments/results/d5_neutral.json
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
from common import STD, F_np, random_T, bits_np  # noqa: E402

RESULTS = C.RESULTS


def flip(T, bit):
    T2 = T.copy()
    T2[:, bit // 32] ^= np.uint32(1 << (31 - bit % 32))
    return T2


def neutral_scan(R: int, i: int, V=STD, N: int = 4096, seed: int = 0, measure_thresh=0.5):
    Vr = V.with_rounds(R)
    rng = np.random.default_rng([seed, R, i])
    T = random_T(rng, N)
    D0 = bits_np(F_np(T, Vr)) ^ bits_np(F_np(flip(T, i), Vr))            # (N, 256) reference difference
    full_neutral = {}
    pair_count = 0
    max_measure = 0.0
    per_j_measure_max = []
    for j in range(256):
        if j == i:
            continue
        Tj = flip(T, j)
        Dj = bits_np(F_np(Tj, Vr)) ^ bits_np(F_np(flip(Tj, i), Vr))
        same = (Dj == D0)                                                   # (N, 256)
        p_full = float(np.all(same, axis=1).mean())
        if p_full > 0:
            full_neutral[j] = p_full
        meas = np.abs(2 * same.mean(axis=0) - 1)                            # (256,)
        pair_count += int((meas >= measure_thresh).sum())
        max_measure = max(max_measure, float(meas.max()))
        per_j_measure_max.append(float(meas.max()))
    inert_words = set(range(R, 8)) if R < 8 else set()   # t_j unread when j >= R (block 1 reads one word per round)
    i_inert = (i // 32) in inert_words                     # the difference itself is invisible: everything is trivially neutral
    nontrivial = {} if i_inert else {j: p for j, p in full_neutral.items() if j // 32 not in inert_words}
    return {"R": R, "bit": i, "N": N,
            "n_full_neutral_bits": len(full_neutral),
            "n_inert_input_bits": 32 * len(inert_words), "difference_bit_inert": i_inert,
            "n_nontrivial_full_neutral_bits": len(nontrivial),
            "nontrivial_full_neutral_bits": {str(k): v for k, v in sorted(nontrivial.items(), key=lambda kv: -kv[1])[:40]},
            "full_neutral_bits": {str(k): v for k, v in sorted(full_neutral.items(), key=lambda kv: -kv[1])[:40]},
            "n_full_neutral_prob_ge_half": int(sum(v >= 0.5 for v in full_neutral.values())),
            "n_pairs_measure_ge_thresh": pair_count, "measure_thresh": measure_thresh,
            "max_measure": max_measure,
            "n_input_bits_with_measure_ge_thresh": int(sum(m >= measure_thresh for m in per_j_measure_max))}


def calibration(N=4096, seed=9):
    """Random function: same statistics on fresh random outputs."""
    rng = np.random.default_rng(seed)
    D0 = rng.integers(0, 2, size=(N, 256), dtype=np.uint8)
    cnt = 0
    mx = 0.0
    full = 0
    for j in range(255):
        Dj = rng.integers(0, 2, size=(N, 256), dtype=np.uint8)
        same = Dj == D0
        full += int(np.all(same, axis=1).any())
        meas = np.abs(2 * same.mean(axis=0) - 1)
        cnt += int((meas >= 0.5).sum())
        mx = max(mx, float(meas.max()))
    return {"N": N, "n_full_neutral_bits": full, "n_pairs_measure_ge_thresh": cnt, "max_measure": mx}


def main():
    rounds = [int(x) for x in os.environ.get("ROUNDS", "4,5,6,7,8,9,10,12,14,16").split(",")]
    bits = [int(x) for x in os.environ.get("BITS", "0,31,100,255").split(",")]
    N = int(os.environ.get("N", "4096"))
    out = {"rounds": {}, "calibration_random_function": calibration(N)}
    print("calibration:", out["calibration_random_function"], flush=True)
    t0 = time.time()
    for R in rounds:
        out["rounds"][R] = {}
        for i in bits:
            t1 = time.time()
            r = neutral_scan(R, i, N=N)
            out["rounds"][R][i] = r
            print(f"R={R} bit {i}: full-neutral bits {r['n_full_neutral_bits']} (non-inert: {r['n_nontrivial_full_neutral_bits']}, >=1/2: {r['n_full_neutral_prob_ge_half']}), "
                  f"(j,b) pairs with measure>=0.5: {r['n_pairs_measure_ge_thresh']}, max measure {r['max_measure']:.3f} "
                  f"({time.time()-t1:.0f}s)", flush=True)
        agg = {"n_full_neutral_bits_max": max(out["rounds"][R][i]["n_full_neutral_bits"] for i in bits),
               "n_nontrivial_full_neutral_bits_max": max(out["rounds"][R][i]["n_nontrivial_full_neutral_bits"] for i in bits),
               "n_pairs_measure_ge_thresh_sum": sum(out["rounds"][R][i]["n_pairs_measure_ge_thresh"] for i in bits),
               "max_measure": max(out["rounds"][R][i]["max_measure"] for i in bits)}
        out["rounds"][R]["summary"] = agg
    out["seconds"] = round(time.time() - t0, 1)
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, "d5_neutral.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("wrote d5_neutral.json", flush=True)


if __name__ == "__main__":
    main()
