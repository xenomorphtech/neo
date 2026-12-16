"""D4.4 — combining attacker-chosen aux (D1) with a known additive tweak δ.

Block-1 difference with aux pair (a, a') and tweak δ (same m, same P held fixed for the model):
    Δ = Δh ⊕ T,    Δh = hash_aux(a) ⊕ hash_aux(a')  (known, uniform-looking),
                   T  = (d + δ) ⊕ d                 (unknown: depends on the secret's low bits).

Lemma (exact, verified exhaustively below at w = 8, 10, 12):
    for every target pattern L ≠ 0 not touching the top bit,
        max_δ  P_d[ (d + δ) ⊕ d = L ]  =  2^-wt(L),     attained by δ = L (no-carry event d ∧ L = 0).
    (Mod 2^w the top bit is free — its carry-out is discarded — so the exact count is
    2^(w − wt(L) + L_{w−1}); at width 256 under mod-n arithmetic there is no free bit, only the
    wrap term of tweak_difference.py, so the clean form applies to every window pattern.)
Proof sketch: (d+δ) ⊕ d = δ ⊕ c with c the carry vector; bit i of the XOR difference is 1 exactly at
the "free" positions (δ_i ≠ c_i) where the carry-out c_{i+1} = d_i is a fresh coin; at the other
positions the carry is preserved and the difference bit is 0.  Hitting a prescribed L therefore
costs one coin per set bit of L and nothing else.
Consequence: using the tweak to CANCEL b bits of Δh (anywhere in the low window the tweak can
reach) succeeds with probability at most 2^-b — one factor 2 per bit — and the success is not
observable by the attacker (it depends on secret bits of d).

Compared with brute force on aux: lowering the minimum weight from w to w − 1 by hashing more aux
values multiplies the number of pairs needed by F(w)/F(w−1) ≈ (257 − w)/w, which is < 2 for
w > 85.7.  So in the weight range that q ≤ 2^90 aux hashes actually reach (w ≥ 10 or so, see the
curve) the tweak is the cheaper route per bit ONLY below w ≈ 86, it only touches the low window of
word 7, and it costs 2^b *repetitions of the whole downstream attack*, not 2^b hashes.

This script computes exactly:
  w(q)            expected minimum weight over q(q−1)/2 pairs (Δh uniform)                 [D1 baseline]
  w_T(q, b, j)    same with a free δ < 2^j and a luck budget 2^-b (cancel ≤ b window bits)   [D4+D1]
  w(q · 2^(b/2))  baseline given the same factor 2^b of extra pairs instead                 [fair comparison]
and the exhaustive lemma check.  Output: experiments/results/d4_d1_combination.json
"""
from __future__ import annotations

import json
import math
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(os.path.dirname(HERE), "results")
W = 256


def log_binom(n: int, k: int) -> float:
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def binom_cdf_log(n: int, w: int) -> float:
    """log2 P[Bin(n,1/2) <= w] with exact rational arithmetic (n <= 256)."""
    if w < 0:
        return -math.inf
    if w >= n:
        return 0.0
    s = sum(math.comb(n, k) for k in range(0, w + 1))
    return math.log2(s) - n


def expected_min_weight(logF, M_log2: float, wmax: int = W) -> float:
    """E[min of M i.i.d. weights] = sum_w P[min > w] = sum_w (1 - F(w))^M, with log2 F given."""
    total = 0.0
    M = 2.0**M_log2
    for w in range(0, wmax + 1):
        lf = logF(w)
        if lf == -math.inf:
            total += 1.0
            continue
        F = 2.0**lf
        if F >= 1.0:
            break
        # (1-F)^M = exp(M * log1p(-F))
        term = math.exp(M * math.log1p(-F)) if F < 1 else 0.0
        total += term
        if term < 1e-300:
            break
    return total


def logF_baseline(w: int) -> float:
    return binom_cdf_log(W, w)


def make_logF_tweak(b: int, j: int):
    """W' = wt_out + max(0, wt_in - b), wt_out ~ Bin(256-j), wt_in ~ Bin(j), independent."""
    pin = [math.comb(j, i) / 2**j for i in range(j + 1)]
    cache: dict = {}

    def logF(w: int) -> float:
        if w in cache:
            return cache[w]
        acc = 0.0
        for i, p in enumerate(pin):
            red = max(0, i - b)
            lf = binom_cdf_log(W - j, w - red)
            if lf != -math.inf:
                acc += p * 2.0**lf
        val = math.log2(acc) if acc > 0 else -math.inf
        cache[w] = val
        return val
    return logF


def lemma_check(w: int) -> dict:
    """Exhaustive: for all δ, L in [0,2^w): counts[δ][L] = #{d : (d+δ)⊕d = L}; verify
    max_δ counts[δ][L] = 2^(w - wt(L)) for every L ≠ 0, and the maximiser δ = L attains it."""
    n = 1 << w
    d = np.arange(n, dtype=np.int64)
    best = np.zeros(n, dtype=np.int64)
    at_L = np.zeros(n, dtype=np.int64)
    for delta in range(n):
        L = ((d + delta) & (n - 1)) ^ d
        cnt = np.bincount(L, minlength=n)
        best = np.maximum(best, cnt)
        at_L[delta] = cnt[delta]  # δ = L
    wt = np.bitwise_count(np.arange(n, dtype=np.uint64)).astype(np.int64)
    top = (np.arange(n) >> (w - 1)) & 1
    pred = (1 << (w - wt))            # clean form (no free top bit)
    pred_top = (1 << (w - wt + top))  # exact mod-2^w form
    no_top = top == 0
    ok_max = bool((best[1:][no_top[1:]] == pred[1:][no_top[1:]]).all())
    ok_attained = bool((at_L[1:][no_top[1:]] == pred[1:][no_top[1:]]).all())
    ok_all_mod2w = bool((best[1:] == pred_top[1:]).all())
    return {"w": w, "max_delta_P_eq_2^-wt(L)_for_L_below_top_bit": ok_max, "delta_eq_L_attains": ok_attained,
            "exact_mod2w_form_2^(w-wt+Ltop)_all_L": ok_all_mod2w, "L0_count_is_2^w_at_delta0": int(best[0]) == n}


def main():
    t0 = time.time()
    out: dict = {}
    # ---- lemma
    out["lemma_exhaustive"] = [lemma_check(w) for w in (8, 10, 12)]
    print("lemma:", out["lemma_exhaustive"])

    # ---- marginal cost per bit of the aux brute force: F(w)/F(w-1)
    ratios = {w: 2.0 ** (logF_baseline(w) - logF_baseline(w - 1)) for w in (16, 32, 48, 64, 85, 86, 100, 110, 120, 128)}
    out["aux_pairs_factor_per_bit"] = {str(w): r for w, r in ratios.items()}
    out["crossover_weight_where_factor_is_2"] = 257 / 3
    print("factor per bit:", {w: round(r, 3) for w, r in ratios.items()})

    # ---- curves
    qs = list(range(20, 91, 5))
    budgets = [0, 1, 2, 4, 8, 16, 32]
    windows = [16, 32]
    rows = []
    for lq in qs:
        M_log2 = 2 * lq - 1  # q^2/2 pairs
        base = expected_min_weight(logF_baseline, M_log2)
        row = {"log2_q": lq, "log2_pairs": M_log2, "w_baseline": base, "tweak": {}, "fair_baseline": {}}
        for j in windows:
            for b in budgets:
                if b == 0:
                    continue
                wt_ = expected_min_weight(make_logF_tweak(b, j), M_log2)
                row["tweak"][f"j{j}_b{b}"] = wt_
        for b in budgets:
            if b == 0:
                continue
            row["fair_baseline"][f"b{b}"] = expected_min_weight(logF_baseline, M_log2 + b)
        rows.append(row)
        print(f"q=2^{lq:2d}: w={base:7.2f} | tweak j=32: " +
              " ".join(f"b{b}:{row['tweak'][f'j32_b{b}']:6.2f}" for b in budgets[1:]) +
              " | same 2^b extra pairs: " + " ".join(f"b{b}:{row['fair_baseline'][f'b{b}']:6.2f}" for b in budgets[1:]))
    out["curves"] = rows

    # ---- the tweak alone (deterministic aux, Δh = 0): weight-k difference with prob 2^-k; what q does
    # the aux attacker need for the same expected minimum weight?
    alone = {}
    for k in (1, 2, 4, 8, 16):
        # smallest log2 q with w(q) <= k
        lo, hi = 1.0, 130.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if expected_min_weight(logF_baseline, 2 * mid - 1) <= k:
                hi = mid
            else:
                lo = mid
        alone[str(k)] = {"P_tweak_delta1_wt_le_k": 1 - 2.0**-k, "log2_q_aux_for_same_min_weight": hi}
    out["tweak_alone_vs_aux"] = alone
    print("tweak alone vs aux:", json.dumps(alone))

    out["seconds"] = time.time() - t0
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, "d4_d1_combination.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(f"done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
