"""D4.2 — signature-side effect of an additive key tweak at reduced rounds.

Pairs (d, d + δ) with the SAME aux a and the SAME message m (32 bytes), hence the same mask h and
    t = d ⊕ h,   t' = (d + δ) ⊕ h,   Δt = (d + δ) ⊕ d  (low weight, see tweak_difference.py).
Two variants of block 1:
    real     : (t ‖ P) vs (t' ‖ P') with P = x(dG), P' = x((d+δ)G) — ΔP pseudo-random (words 8..15)
    P fixed  : (t ‖ P) vs (t' ‖ P)  — isolates the effect of Δt (model experiment, says so)
For R in a grid we measure, on (rand, rand') and on (k, k') = (int(rand) mod n, int(rand') mod n):
    xor      : per-bit bias of rand ⊕ rand' (max |z|, χ²_256), P[rand = rand']
    modular  : per 32-bit word  Δ_i = rand_i − rand'_i mod 2^32:
                 most-frequent-value multiplicity, χ² on the low byte, χ² on the high byte,
                 χ² on the signed bit-length bucket of Δ_i (ARX-friendly "small signed difference")
    k        : k' − k mod n: bit bias (max |z|), χ² low byte, χ² high byte, #pairs with
               |k' − k| < 2^64 (centred; BSGS-visible from R' − R), #pairs with k = k'
Every statistic is calibrated on a synthetic null (independent uniform rand, rand'; 3 seeds) and the
deviation flag uses Bonferroni-corrected p < 1e-9.  A planted weak generator (one output bit copied
with probability 1/2 + ε) gives the smallest effect the battery catches at this N.

Attacker's eye: rand/k are not observed directly; what is observed is R = kG, R' = k'G and
s, s'.  k = k' (identical R) and small k' − k (BSGS on R' − R) are directly visible; a bias in
rand ⊕ rand' is the model-level precursor.  See REPORT.md for the mapping.

Output: experiments/results/d4_reduced_round.json
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import bip340 as B  # noqa: E402
import reduced_nonce as RN  # noqa: E402

RESULTS = os.path.join(os.path.dirname(HERE), "results")
N_SECP = B.N

DELTAS = {
    "1": 1, "2^5": 1 << 5, "2^16": 1 << 16, "2^31": 1 << 31,          # word 7 (LSW)
    "2^32": 1 << 32, "2^64": 1 << 64, "2^128": 1 << 128,               # words 6, 5, 3
    "2^224": 1 << 224, "2^255": 1 << 255,                              # word 0 (MSW)
}
R_GRID = [1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 14, 16, 20, 24, 64]


# --------------------------------------------------------------------------- curve helpers
def point_add(p1, p2):
    (x1, y1), (x2, y2) = p1, p2
    if x1 == x2:
        if (y1 + y2) % B.P_FIELD == 0:
            raise ValueError("infinity")
        lam = (3 * x1 * x1) * B._inv(2 * y1) % B.P_FIELD
    else:
        lam = (y2 - y1) * B._inv(x2 - x1) % B.P_FIELD
    x3 = (lam * lam - x1 - x2) % B.P_FIELD
    y3 = (lam * (x1 - x3) - y1) % B.P_FIELD
    return x3, y3


def key_pool(n_keys: int, seed: int):
    rng = np.random.default_rng(seed)
    keys = []
    for _ in range(n_keys):
        d = int.from_bytes(rng.bytes(32), "big") % (N_SECP - 1) + 1
        keys.append((d, B.secp256k1_point(d)))
    return keys


# --------------------------------------------------------------------------- statistics
def bits_of_words(Wd: np.ndarray) -> np.ndarray:
    return np.unpackbits(RN.words_to_bytes(Wd), axis=1)


def chi2_uniform(values: np.ndarray, nbins: int) -> tuple[float, float]:
    c = np.bincount(values.astype(np.int64), minlength=nbins)[:nbins]
    exp = values.size / nbins
    chi2 = float(((c - exp) ** 2 / exp).sum())
    return chi2, float(stats.chi2.sf(chi2, nbins - 1))


def signed_bitlen_bucket_chi2(M: np.ndarray) -> tuple[float, float, int]:
    """Δ as signed int32; bucket = bit length of |Δ| (0..32).  Null: P[b] = 2^(b-1)/2^31 for b>=1
    (both signs), P[0] = 2^-32 (plus the −2^31 corner, folded into b = 32).  Merge buckets with
    expected count < 5."""
    s = M.astype(np.int64)
    s = np.where(s >= 2**31, s - 2**32, s)
    mag = np.abs(s)
    bl = np.where(mag == 0, 0, np.floor(np.log2(np.maximum(mag, 1))).astype(np.int64) + 1)
    counts = np.bincount(bl, minlength=33)[:33].astype(np.float64)
    n = M.size
    # |Δ| = 0: 1 value; bit length b in 1..31: 2^(b-1) magnitudes x 2 signs = 2^b values;
    # b = 32: only Δ = -2^31 (1 value).  Total 1 + (2^32 - 2) + 1 = 2^32.
    probs = np.array([2.0**-32] + [2.0**b / 2.0**32 for b in range(1, 32)] + [2.0**-32])
    assert abs(probs.sum() - 1.0) < 1e-12
    exp = probs * n
    # merge low buckets upward until expected >= 5
    obs_m, exp_m = [], []
    acc_o = acc_e = 0.0
    for b in range(33):
        acc_o += counts[b]
        acc_e += exp[b]
        if acc_e >= 5:
            obs_m.append(acc_o)
            exp_m.append(acc_e)
            acc_o = acc_e = 0.0
    if acc_e > 0:
        obs_m[-1] += acc_o
        exp_m[-1] += acc_e
    obs_m, exp_m = np.array(obs_m), np.array(exp_m)
    chi2 = float(((obs_m - exp_m) ** 2 / exp_m).sum())
    return chi2, float(stats.chi2.sf(chi2, len(obs_m) - 1)), len(obs_m)


def pair_stats(Rn: np.ndarray, Rn2: np.ndarray, with_k: bool = True) -> dict:
    """All statistics on a pair of (N,8) uint32 nonce arrays."""
    N = Rn.shape[0]
    out: dict = {"n": int(N)}
    # --- XOR
    X = Rn ^ Rn2
    xb = bits_of_words(X)
    means = xb.mean(axis=0)
    z = (means - 0.5) * 2 * math.sqrt(N)
    chi2 = float((z**2).sum())
    out["xor_max_abs_z"] = float(np.abs(z).max())
    out["xor_argmax_bit"] = int(np.abs(z).argmax())
    out["xor_p_maxz_bonf"] = float(min(1.0, 256 * 2 * stats.norm.sf(np.abs(z).max())))
    out["xor_chi2_256"] = chi2
    out["xor_chi2_p"] = float(stats.chi2.sf(chi2, 256))
    out["xor_bits_abs_z_gt_5"] = int((np.abs(z) > 5).sum())
    out["xor_identical_pairs"] = int((X == 0).all(axis=1).sum())
    out["xor_mean_weight"] = float(xb.sum(axis=1).mean())
    # most frequent full 256-bit XOR difference (a differential holding with prob p gives ~pN repeats;
    # null: N^2/2^257 ~ 0 repeats)
    out["xor256_max_multiplicity"] = int(np.unique(np.ascontiguousarray(X).view(f"V{4 * 8}"), return_counts=True)[1].max())
    # most frequent full 256-bit modular difference rand' - rand mod 2^256
    ints = RN.words_to_ints(Rn)
    ints2 = RN.words_to_ints(Rn2)
    D256 = RN.ints_to_words([(b - a) % 2**256 for a, b in zip(ints, ints2)])
    out["mod256_max_multiplicity"] = int(np.unique(np.ascontiguousarray(D256).view(f"V{4 * 8}"), return_counts=True)[1].max())
    out["mod256_small_lt_2^64"] = int(sum(1 for a, b in zip(ints, ints2) if abs(b - a) < 2**64))
    # --- modular per word
    with np.errstate(over="ignore"):
        M = (Rn.astype(np.uint64) - Rn2.astype(np.uint64)) & np.uint64(0xFFFFFFFF)
    M = M.astype(np.uint32)
    mod = {"max_multiplicity": [], "max_mult_value": [], "low_byte_chi2": [], "low_byte_p": [],
           "high_byte_chi2": [], "high_byte_p": [], "signed_bl_chi2": [], "signed_bl_p": [], "zero_words": []}
    for i in range(8):
        col = M[:, i]
        vals, cnts = np.unique(col, return_counts=True)
        j = int(cnts.argmax())
        mod["max_multiplicity"].append(int(cnts[j]))
        mod["max_mult_value"].append(int(vals[j]))
        c, p = chi2_uniform(col & np.uint32(0xFF), 256)
        mod["low_byte_chi2"].append(c)
        mod["low_byte_p"].append(p)
        c, p = chi2_uniform(col >> np.uint32(24), 256)
        mod["high_byte_chi2"].append(c)
        mod["high_byte_p"].append(p)
        c, p, nb = signed_bitlen_bucket_chi2(col)
        mod["signed_bl_chi2"].append(c)
        mod["signed_bl_p"].append(p)
        mod["zero_words"].append(int((col == 0).sum()))
    out["mod"] = mod
    out["mod_min_p"] = float(min(min(mod["low_byte_p"]), min(mod["high_byte_p"]), min(mod["signed_bl_p"])))
    out["mod_max_multiplicity"] = int(max(mod["max_multiplicity"]))
    # expected max multiplicity under null (N draws from 2^32): birthday ~ N^2/2^33 collisions
    out["mod_null_expected_pairs_colliding"] = float(N * (N - 1) / 2 / 2**32)
    # --- k' - k mod n
    if with_k:
        ks = RN.words_to_ints(Rn)
        ks2 = RN.words_to_ints(Rn2)
        dk = [((b % N_SECP) - (a % N_SECP)) % N_SECP for a, b in zip(ks, ks2)]
        eq = sum(1 for x in dk if x == 0)
        small = sum(1 for x in dk if x < 2**64 or N_SECP - x < 2**64)
        DK = RN.ints_to_words(dk)
        kb = bits_of_words(DK)
        kz = (kb.mean(axis=0) - 0.5) * 2 * math.sqrt(N)
        kz[0] = 0.0  # top bit of (k'-k mod n) is 1 with prob ~1/2 exactly? n ~ 2^256 - small: bit 255 is uniform-ish; keep but n < 2^256 so fine
        out["k_max_abs_z"] = float(np.abs(kz).max())
        out["k_p_maxz_bonf"] = float(min(1.0, 256 * 2 * stats.norm.sf(np.abs(kz).max())))
        lowb = np.array([x & 0xFF for x in dk])
        highb = np.array([x >> 248 for x in dk])
        c, p = chi2_uniform(lowb, 256)
        out["k_low_byte_chi2"], out["k_low_byte_p"] = c, p
        c, p = chi2_uniform(highb, 256)
        out["k_high_byte_chi2"], out["k_high_byte_p"] = c, p
        out["k_equal_pairs"] = int(eq)
        out["k_small_diff_lt_2^64"] = int(small)
    return out


def deviation_flags(st: dict, thr: float = 1e-9) -> dict:
    f = {
        "xor": bool(st["xor_p_maxz_bonf"] < thr or st["xor_chi2_p"] < thr or st["xor_identical_pairs"] > 0),
        "mod": bool(st["mod_min_p"] < thr or st["mod_max_multiplicity"] > 8
                    or st["mod256_max_multiplicity"] > 2 or st["mod256_small_lt_2^64"] > 0),
        "xor256_repeat": bool(st["xor256_max_multiplicity"] > 2),
    }
    if "k_max_abs_z" in st:
        f["k"] = bool(st["k_p_maxz_bonf"] < thr or st["k_low_byte_p"] < thr or st["k_high_byte_p"] < thr
                      or st["k_equal_pairs"] > 0 or st["k_small_diff_lt_2^64"] > 0)
    f["any"] = any(f.values())
    return f


# --------------------------------------------------------------------------- pair generation
def make_pairs(keys, delta: int, n: int, rng, R: int, fixed_P: bool, single_bit: bool = False,
               state1: bool = False, fixed_m: bool = False, sign: bool = False):
    """Return (rand, rand') (N,8) uint32 for N pairs (d, d+δ), same a, same m.
    single_bit: keep only keys whose carry run is empty, so (d+δ) ⊕ d = δ exactly (δ a power of two);
    this is the d-known calibration rung (model experiment).
    state1: return the raw state after block 1 instead of rand (model quantity, not observable).
    fixed_m: one attacker-chosen message (32 zero bytes) for all pairs instead of a fresh random one.
    sign: trail-guided rung — keep only pairs whose bit of t at the difference position is 0, so the
    modular difference t' - t of that word is exactly +δ_word (block-2 input difference is then the
    fixed signed value (+2^b, 0, 0, 0, +2^b, 0, 0, 0) at R = word+1).  Needs single_bit."""
    dG = B.secp256k1_point(delta)
    ds, Ps, Ps2 = [], [], []
    for d, pt in keys:
        if d + delta >= N_SECP:
            continue
        if single_bit and ((d + delta) ^ d) != delta:
            continue
        ds.append(d)
        Ps.append(pt[0])
        Ps2.append(point_add(pt, dG)[0])
    K = len(ds)
    idx = rng.integers(0, K, size=n)
    D = RN.ints_to_words(ds)[idx]
    D2 = RN.ints_to_words([d + delta for d in ds])[idx]
    P = RN.ints_to_words(Ps)[idx]
    P2 = P if fixed_P else RN.ints_to_words(Ps2)[idx]
    A = rng.integers(0, 256, size=(n, 32), dtype=np.uint8)
    M = np.zeros((n, 32), dtype=np.uint8) if fixed_m else rng.integers(0, 256, size=(n, 32), dtype=np.uint8)
    H = RN.aux_hash_vec(A, R)
    T = D ^ H
    T2 = D2 ^ H
    if sign:
        lo = (delta & -delta).bit_length() - 1
        wi, bi = 7 - lo // 32, lo % 32
        keep = ((T[:, wi] >> np.uint32(bi)) & np.uint32(1)) == 0
        T, T2, P, P2, M = T[keep], T2[keep], P[keep], P2[keep], M[keep]
    if state1:
        return RN.nonce_vec_state1(T, P, R), RN.nonce_vec_state1(T2, P2, R)
    Rn = RN.nonce_vec(T, P, M, R)
    Rn2 = RN.nonce_vec(T2, P2, M, R)
    return Rn, Rn2


def null_pairs(n: int, rng):
    a = rng.integers(0, 2**32, size=(n, 8), dtype=np.uint64).astype(np.uint32)
    b = rng.integers(0, 2**32, size=(n, 8), dtype=np.uint64).astype(np.uint32)
    return a, b


def planted_pairs(n: int, rng, eps: float):
    """Independent uniform pair, then bit 0 of word 0 of rand' set equal to rand's with prob 1/2+eps."""
    a, b = null_pairs(n, rng)
    sel = rng.random(n) < 2 * eps
    b[sel, 0] = (b[sel, 0] & np.uint32(0xFFFFFFFE)) | (a[sel, 0] & np.uint32(1))
    return a, b


# --------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--logn", type=int, default=17)
    ap.add_argument("--keys", type=int, default=256)
    ap.add_argument("--seed", type=int, default=424242)
    ap.add_argument("--deltas", default=",".join(DELTAS))
    ap.add_argument("--rounds", default=",".join(map(str, R_GRID)))
    ap.add_argument("--variants", default="real,fixedP")
    ap.add_argument("--tag", default="d4_reduced_round")
    ap.add_argument("--no-k", action="store_true")
    args = ap.parse_args()
    n = 1 << args.logn
    rng = np.random.default_rng(args.seed)
    t0 = time.time()
    keys = key_pool(args.keys, args.seed)
    print(f"key pool {args.keys} keys in {time.time() - t0:.1f}s; N = 2^{args.logn} pairs per setting")
    out: dict = {"n_pairs": n, "n_keys": args.keys, "seed": args.seed, "convention": "all blocks R rounds",
                 "null": [], "planted": [], "rows": []}

    # synthetic null calibration (3 seeds)
    for s in range(3):
        a, b = null_pairs(n, np.random.default_rng(1000 + s))
        st = pair_stats(a, b, with_k=not args.no_k)
        st["flags"] = deviation_flags(st)
        out["null"].append(st)
        print(f"[null seed {s}] xor max|z|={st['xor_max_abs_z']:.2f} chi2p={st['xor_chi2_p']:.3f} "
              f"mod minp={st['mod_min_p']:.2e} maxmult={st['mod_max_multiplicity']} "
              + (f"k max|z|={st['k_max_abs_z']:.2f} lowp={st['k_low_byte_p']:.3f}" if not args.no_k else "")
              + f" any={st['flags']['any']}")
    # planted power calibration
    for eps in (0.005, 0.01, 0.02, 0.05):
        a, b = planted_pairs(n, np.random.default_rng(2000), eps)
        st = pair_stats(a, b, with_k=False)
        st["flags"] = deviation_flags(st)
        st["eps"] = eps
        out["planted"].append(st)
        print(f"[planted eps={eps}] xor max|z|={st['xor_max_abs_z']:.2f} p={st['xor_p_maxz_bonf']:.2e} "
              f"detected={st['flags']['any']}")

    deltas = {k: DELTAS[k] for k in args.deltas.split(",")}
    rounds = [int(r) for r in args.rounds.split(",")]
    variants = args.variants.split(",")
    for dname, delta in deltas.items():
        for variant in variants:
            # variants: real | fixedP | fixedP_1bit (d-known: exact single-bit Δt) | state1 (block-1 state, fixed P, 1-bit)
            #           | fixedP_1bit_fixedm (as fixedP_1bit with one attacker-chosen message for all pairs)
            #           | fixedP_1bit_sign[_fixedm] (trail-guided: sign of the modular difference fixed, see make_pairs)
            fixed = variant != "real"
            single = variant in ("fixedP_1bit", "state1", "fixedP_1bit_fixedm", "fixedP_1bit_sign", "fixedP_1bit_sign_fixedm")
            st1 = variant == "state1"
            fm = variant.endswith("_fixedm")
            sg = "_sign" in variant
            if single and (delta & (delta - 1)):
                continue
            for R in rounds:
                t1 = time.time()
                Rn, Rn2 = make_pairs(keys, delta, n, np.random.default_rng(args.seed + R), R, fixed,
                                     single_bit=single, state1=st1, fixed_m=fm, sign=sg)
                st = pair_stats(Rn, Rn2, with_k=not args.no_k)
                st["flags"] = deviation_flags(st)
                row = {"delta": dname, "variant": variant, "R": R, "seconds": time.time() - t1, **st}
                out["rows"].append(row)
                print(f"[{dname:6s} {variant:6s} R={R:2d}] xor max|z|={st['xor_max_abs_z']:6.2f} "
                      f"ident={st['xor_identical_pairs']:6d} meanwt={st['xor_mean_weight']:6.1f} | "
                      f"mod minp={st['mod_min_p']:.1e} maxmult={st['mod_max_multiplicity']:3d} "
                      f"x256={st['xor256_max_multiplicity']} m256={st['mod256_max_multiplicity']} | "
                      + (f"k max|z|={st['k_max_abs_z']:5.2f} eq={st['k_equal_pairs']} small={st['k_small_diff_lt_2^64']} | "
                         if not args.no_k else "")
                      + f"flags xor={int(st['flags']['xor'])} mod={int(st['flags']['mod'])}"
                      + (f" k={int(st['flags']['k'])}" if not args.no_k else "") + f"  ({row['seconds']:.1f}s)", flush=True)
    # floor table: largest R with any deviation per (delta, variant)
    floor = {}
    for dname in deltas:
        for variant in variants:
            rows = [r for r in out["rows"] if r["delta"] == dname and r["variant"] == variant]
            floor[f"{dname}|{variant}"] = {
                "max_R_any": max([r["R"] for r in rows if r["flags"]["any"]], default=None),
                "max_R_xor": max([r["R"] for r in rows if r["flags"]["xor"]], default=None),
                "max_R_mod": max([r["R"] for r in rows if r["flags"]["mod"]], default=None),
                "max_R_k": max([r["R"] for r in rows if r["flags"].get("k")], default=None),
                "max_R_identical_nonces": max([r["R"] for r in rows if r["xor_identical_pairs"] == n], default=None),
            }
    out["floor"] = floor
    out["seconds_total"] = time.time() - t0
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, f"{args.tag}.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(floor, indent=1))
    print(f"done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
