"""D4.1 — exact law of the XOR difference induced by an additive key tweak.

The nonce hash input is t = d ⊕ h.  Under an additive tweak (BIP-32 unhardened, Taproot, MuSig2)
the same signer also uses d' = d + δ (mod n) with public δ; with the same aux hash h (deterministic
mode, repeated aux) the two masked secrets differ by

    t ⊕ t' = (d + δ) ⊕ d          (no mod-n wrap: d + δ < n)
    t ⊕ t' = (d + δ − n) ⊕ d      (wrap: d + δ ≥ n, probability δ/(n−1) for d uniform on [1, n−1])

Exact law (carry-chain Markov argument).  Write c for the carry vector of d + δ (c_0 = 0,
c_{i+1} = maj(d_i, δ_i, c_i)).  Then (d + δ) ⊕ d = δ ⊕ c bit-wise, and for uniform d:

    δ_i = 1:  c_{i+1} = d_i ∨ c_i   (c_i=1 → 1;  c_i=0 → Bernoulli(1/2))
    δ_i = 0:  c_{i+1} = d_i ∧ c_i   (c_i=0 → 0;  c_i=1 → Bernoulli(1/2))

so the weight distribution is given by a 2-state transfer matrix with a weight-counting variable;
this file computes it EXACTLY (integer counts) for any δ and any width, and checks it against
exhaustive enumeration at w = 16 and w = 32 and against Monte Carlo at w = 256.

Closed forms that follow:
  δ = 1:        wt = 1 + (number of trailing ones of d);  P[wt = k] = 2^-k (k < w), P[wt = w] = 2^-(w-1)
                (the last term is the mod-2^w wrap d = 2^w − 1; mod n it is replaced by the wrap term).
  δ = 2^j:      same law, the difference occupies bits j, j+1, ..., j+k−1:  P[wt = k] = 2^-k.
  δ general:    wt = wt(δ ⊕ c);  E[wt] → w/2 for a random δ (Taproot-shaped tweak): no low-weight
                difference.  For δ < 2^j the difference is confined to the low j+r bits with
                P[r ≥ s] = 2^-s (carry run out of the top of δ).
  d ↦ n − d:    (n − d) ⊕ d = n ⊕ b with b the borrow vector of n − d; since the top 128 bits of
                secp256k1's n are all 1, the borrow dies geometrically there and those 128 output
                bits are almost all 1: E[wt] ≈ 190, i.e. the even-y negation is a HIGH-weight
                difference, not a low-weight one.

Caveat for Taproot-shaped (full-size) δ: the chain law assumes d uniform WITHOUT wrap.  For δ ≈ 0.9·2^256
the no-wrap event d + δ < n forces d < n − δ, so the MC's no-wrap subset is not uniform and its weight
histogram is not expected to match the chain (observed mean 129.1 vs chain 127.5; wrap subset 125.0);
both are ≈ 128 — the only statement that matters for such δ.  For δ < 2^200 the conditioning is negligible.

Word convention: big-endian, t = t_0 ‖ ... ‖ t_7 with t_7 the least significant 32-bit word; bit i
(LSB = 0) of the integer lies in word 7 − ⌊i/32⌋.

Outputs experiments/results/d4_difference_law.json.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
from fractions import Fraction

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import bip340 as B  # noqa: E402

RESULTS = os.path.join(os.path.dirname(HERE), "results")
N_SECP = B.N


# --------------------------------------------------------------------------- exact transfer-matrix law
def add_xor_weight_law(delta: int, w: int) -> list[int]:
    """Exact counts cnt[k] = #{d in [0, 2^w) : wt(((d + delta) mod 2^w) XOR d) = k}.

    State = (carry into bit i, weight so far); d_i uniform.  Integer arithmetic, exact."""
    # counts[c][k]
    cur = [[0] * (w + 1) for _ in range(2)]
    cur[0][0] = 1
    for i in range(w):
        di = (delta >> i) & 1
        nxt = [[0] * (w + 1) for _ in range(2)]
        for c in range(2):
            row = cur[c]
            bit = di ^ c  # XOR-difference bit i = δ_i ⊕ c_i
            for k in range(w + 1):
                n = row[k]
                if n == 0:
                    continue
                k2 = k + bit
                # carry out: maj(d_i, δ_i, c_i); d_i takes both values (one each)
                for d_i in (0, 1):
                    c2 = (d_i & di) | (d_i & c) | (di & c)
                    nxt[c2][k2] += n
        cur = nxt
    return [cur[0][k] + cur[1][k] for k in range(w + 1)]


def add_xor_confined_prob(delta: int, w: int, hi_bit: int) -> Fraction:
    """P[ ((d+δ) mod 2^w) XOR d  <  2^hi_bit ]  for d uniform on [0, 2^w): the difference is confined
    to the low hi_bit bits iff δ < 2^hi_bit and the carry into bit hi_bit is 0 and no difference bit
    above.  Computed exactly by the same chain (track whether any diff bit ≥ hi_bit is set)."""
    if delta >> hi_bit:
        # δ itself has a bit above: the XOR difference has that bit unless cancelled by carry; use chain
        pass
    # state: (carry, any_high_bit_set)
    cur = {(0, 0): 1}
    for i in range(w):
        di = (delta >> i) & 1
        nxt: dict = {}
        for (c, hi), n in cur.items():
            bit = di ^ c
            hi2 = hi | (1 if (bit and i >= hi_bit) else 0)
            for d_i in (0, 1):
                c2 = (d_i & di) | (d_i & c) | (di & c)
                nxt[(c2, hi2)] = nxt.get((c2, hi2), 0) + n
        cur = nxt
    good = sum(n for (c, hi), n in cur.items() if hi == 0)
    return Fraction(good, 2**w)


def sub_from_const_xor_weight_law(nconst: int, w: int) -> list[int]:
    """Exact counts of wt((nconst − d) XOR d) for d uniform on [0, 2^w) (mod 2^w subtraction).
    (n − d)_i = n_i ⊕ d_i ⊕ b_i, borrow b_{i+1} = maj(¬n_i, d_i, b_i); XOR with d_i gives n_i ⊕ b_i."""
    cur = [[0] * (w + 1) for _ in range(2)]
    cur[0][0] = 1
    for i in range(w):
        ni = (nconst >> i) & 1
        nxt = [[0] * (w + 1) for _ in range(2)]
        for b in range(2):
            row = cur[b]
            bit = ni ^ b
            for k in range(w + 1):
                n = row[k]
                if n == 0:
                    continue
                k2 = k + bit
                for d_i in (0, 1):
                    nn = 1 - ni
                    b2 = (nn & d_i) | (nn & b) | (d_i & b)
                    nxt[b2][k2] += n
        cur = nxt
    return [cur[0][k] + cur[1][k] for k in range(w + 1)]


def law_stats(counts: list[int], w: int) -> dict:
    tot = sum(counts)
    assert tot == 2**w
    probs = [Fraction(c, tot) for c in counts]
    mean = sum(k * p for k, p in enumerate(probs))
    var = sum((k - mean) ** 2 * p for k, p in enumerate(probs))
    # tail P[wt <= k] for selected k
    cum = []
    acc = Fraction(0)
    for k, p in enumerate(probs):
        acc += p
        cum.append(acc)
    return {
        "mean": float(mean),
        "sd": float(math.sqrt(var)),
        "P_wt_le": {str(k): float(cum[k]) for k in [1, 2, 3, 4, 8, 16, 32] if k <= w},
        "P_wt_eq_first8": [float(p) for p in probs[:9]],
        "argmax": int(max(range(w + 1), key=lambda k: counts[k])),
        "pmax": float(max(probs)),
    }


# --------------------------------------------------------------------------- exhaustive checks
def exhaustive_law(delta: int, w: int, chunk: int = 1 << 24) -> list[int]:
    """Exhaustive counts of wt(((d+δ) mod 2^w) XOR d) over all d in [0, 2^w) with numpy."""
    counts = np.zeros(w + 1, dtype=np.int64)
    dt = np.uint64
    mask = dt((1 << w) - 1)
    for start in range(0, 1 << w, chunk):
        d = np.arange(start, min(start + chunk, 1 << w), dtype=dt)
        x = ((d + dt(delta)) & mask) ^ d
        wt = np.bitwise_count(x).astype(np.int64)
        counts += np.bincount(wt, minlength=w + 1)[: w + 1]
    return counts.tolist()


def exhaustive_neg_law(nconst: int, w: int, chunk: int = 1 << 24) -> list[int]:
    """Exhaustive counts of wt((nconst − d) XOR d), d in [1, nconst−1] (the real domain)."""
    counts = np.zeros(w + 1, dtype=np.int64)
    dt = np.uint64
    for start in range(1, nconst, chunk):
        d = np.arange(start, min(start + chunk, nconst), dtype=dt)
        x = (dt(nconst) - d) ^ d
        wt = np.bitwise_count(x).astype(np.int64)
        counts += np.bincount(wt, minlength=w + 1)[: w + 1]
    return counts.tolist()


# --------------------------------------------------------------------------- Monte Carlo at 256
def mc_256(delta: int, n_samples: int, rng, nmod: int | None = None) -> dict:
    """Monte Carlo at width 256 for wt((d + δ) ⊕ d).  If nmod is given the addition is mod nmod and
    d is uniform on [1, nmod−1] (wraps counted separately).  Returns weight histogram etc."""
    ws = np.zeros(257, dtype=np.int64)
    wrap_ws = np.zeros(257, dtype=np.int64)
    wraps = 0
    word_hist = np.zeros(8, dtype=np.int64)  # number of samples whose diff is confined to word i (big-endian)
    multiword = 0
    low_j_counts = {j: 0 for j in (1, 2, 4, 8, 16, 32)}
    for _ in range(n_samples):
        d = int.from_bytes(rng.bytes(32), "big")
        if nmod is not None:
            d = d % (nmod - 1) + 1
            d2 = d + delta
            if d2 >= nmod:
                wraps += 1
                d2 -= nmod
        else:
            d2 = (d + delta) & ((1 << 256) - 1)
        x = d ^ d2
        if nmod is not None and d + delta >= nmod:
            wrap_ws[bin(x).count("1")] += 1
            continue  # wrap samples follow the separate wrap law; keep them out of the no-wrap histogram
        ws[bin(x).count("1")] += 1
        # word confinement
        words = [(x >> (32 * (7 - i))) & 0xFFFFFFFF for i in range(8)]
        nz = [i for i in range(8) if words[i]]
        if len(nz) == 1:
            word_hist[nz[0]] += 1
        elif len(nz) > 1:
            multiword += 1
        for j in low_j_counts:
            if x < (1 << j):
                low_j_counts[j] += 1
    return {
        "n": n_samples,
        "wraps": wraps,
        "n_nowrap": int(ws.sum()),
        "hist_first16": ws[:17].tolist(),
        "hist_full": ws.tolist(),
        "mean": float((ws * np.arange(257)).sum() / max(1, ws.sum())),
        "wrap_mean_wt": float((wrap_ws * np.arange(257)).sum() / max(1, wrap_ws.sum())),
        "confined_to_word": word_hist.tolist(),
        "multiword": multiword,
        "zero_diff": int(ws[0]),
        "P_confined_low_j": {str(j): c / n_samples for j, c in low_j_counts.items()},
    }


# --------------------------------------------------------------------------- main
def main():
    t0 = time.time()
    rng = np.random.default_rng(20261216)
    out: dict = {"n_secp": hex(N_SECP)}

    # ---- 1. exact law at w = 256 for structured δ
    w = 256
    deltas = {"1": 1, "2": 2, "3": 3, "2^5": 1 << 5, "2^16": 1 << 16, "2^31": 1 << 31, "2^32": 1 << 32,
              "2^128": 1 << 128, "2^255": 1 << 255, "12345": 12345, "0xFFFF": 0xFFFF,
              "2^16-1 (all-ones 16)": (1 << 16) - 1}
    for s in range(3):
        deltas[f"random256_{s}"] = int.from_bytes(rng.bytes(32), "big")
    for s in range(2):
        deltas[f"random_small16_{s}"] = int(rng.integers(1, 1 << 16))
    exact = {}
    for name, delta in deltas.items():
        cnt = add_xor_weight_law(delta, w)
        st = law_stats(cnt, w)
        # confinement
        st["P_confined_word7"] = float(add_xor_confined_prob(delta, w, 32))
        st["P_confined_low_j_of_word7"] = {str(j): float(add_xor_confined_prob(delta, w, j)) for j in (1, 2, 4, 8, 16)}
        # bit span of δ, word of δ
        lo = (delta & -delta).bit_length() - 1
        st["delta_lowbit"] = lo
        st["delta_word_bigendian"] = 7 - lo // 32
        st["delta_bitlen"] = delta.bit_length()
        exact[name] = st
        print(f"[exact w=256] δ={name:24s} E[wt]={st['mean']:8.3f} sd={st['sd']:6.3f} "
              f"P[wt<=1]={st['P_wt_le'].get('1', 0):.4f} P[wt<=4]={st['P_wt_le']['4']:.5f} "
              f"P[in word7]={st['P_confined_word7']:.6f}")
    out["exact_w256"] = exact
    # closed form check for δ = 1 and δ = 2^j: P[wt = k] = 2^-k
    cf = {}
    for name in ("1", "2^5", "2^31", "2^128"):
        cnt = add_xor_weight_law(deltas[name], w)
        lo = (deltas[name] & -deltas[name]).bit_length() - 1
        ok = all(cnt[k] * 2**k == 2**w for k in range(1, w - lo)) and cnt[0] == 0
        cf[name] = {"P_wt_eq_k_is_2^-k_for_k_lt_w-j": ok, "top_term_P_wt_eq_w-j": float(Fraction(cnt[w - lo], 2**w)),
                    "expected_top": float(Fraction(1, 2 ** (w - lo - 1)))}
    out["closed_form_delta_pow2"] = cf
    print("closed form 2^-k for δ=2^j:", cf)

    # ---- 2. even-y negation d ↦ n − d at w = 256 (exact on uniform-bit d; real domain differs by 2^-128)
    cnt = sub_from_const_xor_weight_law(N_SECP, 256)
    st = law_stats(cnt, 256)
    st["note"] = "d uniform on [0,2^256) with mod-2^256 subtraction; real domain [1,n-1] differs by O(2^-128)"
    # bits in the top 128: probability each diff bit = 1 (n_i ⊕ b_i; n_i=1 there)
    out["negation_w256"] = st
    print(f"[negation n−d, w=256] E[wt]={st['mean']:.3f} sd={st['sd']:.3f} argmax={st['argmax']}")
    # per-bit law of (n−d) ⊕ d:  P[bit i = 1] = P[n_i ⊕ b_i = 1]; compute borrow probability chain
    pb = Fraction(0)  # P[b_i = 1]
    bit_probs = []
    for i in range(256):
        ni = (N_SECP >> i) & 1
        bit_probs.append(float(1 - pb if ni else pb))
        if ni:
            pb = pb / 2  # b_{i+1} = d_i ∧ b_i
        else:
            pb = pb + (1 - pb) / 2  # b_{i+1} = d_i ∨ b_i
    out["negation_w256"]["P_bit_i_eq_1_first40_lsb_first"] = bit_probs[:40]
    out["negation_w256"]["P_bit_i_eq_1_top8"] = bit_probs[-8:]
    out["negation_w256"]["sum_bit_probs"] = float(sum(bit_probs))

    # ---- 3. exhaustive validation at w = 16 and w = 32
    val = {}
    for wv, nsub in ((16, 65521), (32, 4294967291)):
        rows = []
        dl = [1, 2, 3, 1 << (wv // 2), 1 << (wv - 1), 12345 % (1 << wv), int(rng.integers(1, 1 << wv))]
        for delta in dl:
            t1 = time.time()
            ex = exhaustive_law(delta, wv)
            th = add_xor_weight_law(delta, wv)
            rows.append({"delta": delta, "match": ex == th, "counts_first6": th[:6], "seconds": time.time() - t1})
            print(f"[exhaustive w={wv}] δ={delta:<12d} match={ex == th}  counts[0:6]={th[:6]}")
            assert ex == th, (wv, delta)
        # negation with a surrogate odd modulus n_w (a prime just below 2^w), real domain [1, n_w − 1]
        t1 = time.time()
        exn = exhaustive_neg_law(nsub, wv)
        thn = sub_from_const_xor_weight_law(nsub, wv)
        # the chain law is over d in [0, 2^w) mod 2^w; the real domain is [1, n−1]: compare means
        mean_ex = sum(k * c for k, c in enumerate(exn)) / (nsub - 1)
        mean_th = sum(k * c for k, c in enumerate(thn)) / 2**wv
        val[str(wv)] = {"add_rows": rows, "negation": {"n": nsub, "mean_exhaustive_real_domain": mean_ex,
                                                        "mean_chain_uniform_bits": mean_th,
                                                        "abs_diff": abs(mean_ex - mean_th),
                                                        "seconds": time.time() - t1}}
        print(f"[exhaustive w={wv}] negation n={nsub}: mean(real domain)={mean_ex:.5f} chain={mean_th:.5f}")
    out["exhaustive_validation"] = val

    # ---- 4. Monte Carlo at w = 256, N = 2^20, with the real mod-n addition and wrap accounting
    n_mc = 1 << 20
    mc = {}
    for name in ("1", "2^5", "2^31", "2^32", "random256_0", "12345"):
        t1 = time.time()
        r = mc_256(deltas[name], n_mc, np.random.default_rng(7), nmod=N_SECP)
        th = add_xor_weight_law(deltas[name], 256)
        # chi2 on first bins with expected >= 5
        exp = np.array([float(Fraction(c, 2**256)) * r["n_nowrap"] for c in th])
        obs = np.array(r["hist_full"], dtype=float)
        sel = exp >= 5
        # merge tail
        # bins with expected >= 5 individually; the rest merged into one tail bin
        chi2 = float(((obs[sel] - exp[sel]) ** 2 / exp[sel]).sum()) if sel.any() else 0.0
        tail_e, tail_o = exp[~sel].sum(), obs[~sel].sum()
        if tail_e >= 5:
            chi2 += float((tail_o - tail_e) ** 2 / tail_e)
        from scipy import stats as _st
        r["chi2_p"] = float(_st.chi2.sf(chi2, max(1, int(sel.sum()) + (1 if tail_e >= 5 else 0) - 1)))
        r["exact_mean"] = float(sum(k * Fraction(c, 2**256) for k, c in enumerate(th)))
        r["chi2_vs_exact_bins_exp_ge5"] = chi2
        r["bins_used"] = int(sel.sum())
        r["seconds"] = time.time() - t1
        mc[name] = r
        print(f"[MC w=256 N=2^20] δ={name:12s} mean={r['mean']:.4f} exact={r['exact_mean']:.4f} "
              f"chi2={chi2:.1f}/{int(sel.sum())} bins p={r['chi2_p']:.3f} wraps={r['wraps']} (wrap mean wt {r['wrap_mean_wt']:.1f}) "
              f"confined_to_word={r['confined_to_word']}")
    out["monte_carlo_w256"] = mc

    # ---- 5. the wrap term d + δ ≥ n, exactly for small δ: d ∈ [n − δ, n − 1]
    wrap = {}
    for name in ("1", "2^5", "12345", "0xFFFF"):
        delta = deltas[name]
        ws = []
        for d in range(N_SECP - delta, N_SECP):
            ws.append(bin((d + delta - N_SECP) ^ d).count("1"))
        wrap[name] = {"P_wrap": float(Fraction(delta, N_SECP - 1)), "log2_P_wrap": math.log2(delta) - math.log2(N_SECP - 1),
                      "wt_given_wrap_min": min(ws), "wt_given_wrap_mean": sum(ws) / len(ws), "wt_given_wrap_max": max(ws)}
    out["wrap_term"] = wrap
    print("wrap term:", json.dumps(wrap))

    # ---- 6. case analysis under BIP-340 even-y normalisation of both keys
    # Signer A uses d_A = ±d, signer B uses d_B = ±(d+δ) (signs chosen by the parity of y(d·G), y((d+δ)·G)).
    # Cases (each 1/4 for random keys, and PUBLIC — parities are known from the full/tweaked public keys):
    #   (+,+): t⊕t' = (d+δ)⊕d                 low weight (law above)
    #   (−,−): (n−d−δ)⊕(n−d) = (x−δ)⊕x        same law (subtraction of δ: symmetric)
    #   (+,−), (−,+): (n−d−δ)⊕d, (d+δ)⊕(n−d)  high weight ≈ negation law
    cnt_sub = add_xor_weight_law((-1) % (1 << 256), 256)  # x − 1 = x + (2^256 − 1) mod 2^256: check symmetry for δ = 1
    cnt_add = add_xor_weight_law(1, 256)
    out["normalisation_cases"] = {
        "P_low_weight_case": 0.5,
        "sub_delta1_equals_add_delta1_law": cnt_sub == cnt_add,
        "note": "mixed-parity cases give the negation-type law (E[wt] ≈ 190); the attacker knows the case from the public keys' parities",
    }
    print("subtraction law equals addition law for δ=1:", cnt_sub == cnt_add)

    out["seconds_total"] = time.time() - t0
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, "d4_difference_law.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(f"done in {time.time() - t0:.1f}s -> results/d4_difference_law.json")


if __name__ == "__main__":
    main()
