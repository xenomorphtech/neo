"""D5.1 — classification of the nonce-hash output over Z/2^32 (the ARX-native algebra).

Phase 1 (REPORT.md 5b) classified output *bits* as constant / GF(2)-affine / other and found
"affinity gone by R = 3".  SHA-256 is ARX: at R = 1 the state words b, f after the padding block
are  const + t_0 (mod 2^32)  — modular-affine, 64 bits — of which only bit 0 of each word is
GF(2)-affine.  This module does the classification in the right algebra:

  A. whole-word modular affinity   w_i(t) = c + Σ_j a_j t_j (mod 2^32)          [sample-fit, z3 UNSAT]
  B. the same after a GF(2)-linear bijection M of the word (rotations, Σ0, Σ1 and their inverses)
  C. partial structure: for a single input word j, w_i(t + x e_j) - w_i(t) = a_j x for all t, x
     (modular-affine in t_j with the other words arbitrary), and the same for differences
     w_i - w_k of two output words (which can cancel the fresh key word).
  D. min-weight census for single-bit flips of t in three algebras (XOR weight, modular
     difference: nonzero words and minimal signed-digit weight, signed-bit patterns), by sampling
     (N per flip) plus z3 certificates for the deterministic/zero claims.

Results: experiments/results/d5_modular.json
"""
from __future__ import annotations

import json
import os
import struct
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
from common import MASK, STD, F_words, F_np, random_T, rotr  # noqa: E402

sys.path.insert(0, C.EXP)
import z3_structure as ZS  # noqa: E402
from z3 import BitVec, BitVecVal, Solver, RotateRight, Or, unsat, sat, Extract, Sum, If  # noqa: E402

RESULTS = C.RESULTS
WORD_NAMES = "abcdefgh"
Z3_TIMEOUT_MS = int(os.environ.get("Z3_TIMEOUT_MS", "180000"))


# ----------------------------------------------------------------------------- GF(2) word maps
def Sig0(x):
    return rotr(x, 2) ^ rotr(x, 13) ^ rotr(x, 22)


def Sig1(x):
    return rotr(x, 6) ^ rotr(x, 11) ^ rotr(x, 25)


def gf2_matrix(fn) -> np.ndarray:
    """32x32 matrix over GF(2) of a linear word map (columns = images of unit vectors)."""
    M = np.zeros((32, 32), dtype=np.uint8)
    for k in range(32):
        y = fn(1 << k)
        for r in range(32):
            M[r, k] = (y >> r) & 1
    return M


def gf2_inv(M: np.ndarray) -> np.ndarray:
    n = M.shape[0]
    A = np.concatenate([M.copy() % 2, np.eye(n, dtype=np.uint8)], axis=1)
    r = 0
    for c in range(n):
        piv = next((i for i in range(r, n) if A[i, c]), None)
        if piv is None:
            raise ValueError("singular")
        A[[r, piv]] = A[[piv, r]]
        for i in range(n):
            if i != r and A[i, c]:
                A[i] ^= A[r]
        r += 1
    return A[:, n:]


def apply_matrix(M: np.ndarray, x):
    """Apply a GF(2) 32x32 matrix to an int or uint32 array."""
    if isinstance(x, np.ndarray):
        bits = ((x[:, None] >> np.arange(32, dtype=np.uint32)) & 1).astype(np.uint8)  # (N,32)
        y = (bits @ M.T.astype(np.int64)) % 2
        return (y.astype(np.uint64) << np.arange(32, dtype=np.uint64)).sum(axis=1).astype(np.uint32)
    y = 0
    for r in range(32):
        if sum(int(M[r, k]) & ((x >> k) & 1) for k in range(32)) % 2:
            y |= 1 << r
    return y


MASKS = {"id": None}
for _r in range(1, 32):
    MASKS[f"rotr{_r}"] = ("rot", _r)
MASKS["Sig0"] = ("fn", Sig0)
MASKS["Sig1"] = ("fn", Sig1)
_INV0, _INV1 = gf2_inv(gf2_matrix(Sig0)), gf2_inv(gf2_matrix(Sig1))
MASKS["Sig0_inv"] = ("mat", _INV0)
MASKS["Sig1_inv"] = ("mat", _INV1)


def apply_mask(spec, x):
    if spec is None:
        return x
    kind, p = spec
    if kind == "rot":
        return rotr(x, p)
    if kind == "fn":
        return p(x)
    return apply_matrix(p, x)


# ----------------------------------------------------------------------------- A/B: whole-word affinity
def fit_affine(R: int, V=STD, N_verify: int = 1000, seed: int = 1):
    """For each output word and each GF(2) mask M, fit M(w_i) = c + Σ a_j t_j from unit vectors and
    verify on N_verify random t.  Returns per word: list of (mask, c, a) that verify."""
    Vr = V.with_rounds(R)
    rng = np.random.default_rng(seed)
    T = random_T(rng, N_verify)
    OUT = F_np(T, Vr)                                    # (N, 8)
    zero = np.zeros((1, 8), dtype=np.uint32)
    units = np.eye(8, dtype=np.uint32)
    base = F_np(zero, Vr)[0]
    unit_out = F_np(units, Vr)                           # (8, 8): row j = F(e_j)
    res = {}
    for i in range(8):
        hits = []
        for mname, spec in MASKS.items():
            c = int(apply_mask(spec, np.array([base[i]], dtype=np.uint32))[0])
            a = [(int(apply_mask(spec, np.array([unit_out[j, i]], dtype=np.uint32))[0]) - c) & MASK for j in range(8)]
            pred = (c + sum((a[j] * T[:, j].astype(np.uint64)) for j in range(8))) & MASK
            got = apply_mask(spec, OUT[:, i].astype(np.uint32)).astype(np.uint64)
            if np.all(pred == got):
                hits.append({"mask": mname, "c": c, "a": a})
        res[WORD_NAMES[i]] = hits
    return res


def z3_word(R: int, i: int, tw):
    return ZS.z3_hash(R, tw)[i]


def z3_mask(spec, x):
    if spec is None:
        return x
    kind, p = spec
    if kind == "rot":
        return RotateRight(x, p)
    if kind == "fn":
        if p is Sig0:
            return RotateRight(x, 2) ^ RotateRight(x, 13) ^ RotateRight(x, 22)
        return RotateRight(x, 6) ^ RotateRight(x, 11) ^ RotateRight(x, 25)
    # matrix: XOR of selected input bits per output bit
    bits = []
    for r in range(31, -1, -1):
        acc = None
        for k in range(32):
            if p[r, k]:
                e = Extract(k, k, x)
                acc = e if acc is None else acc ^ e
        bits.append(acc if acc is not None else BitVecVal(0, 1))
    from z3 import Concat
    return Concat(*bits)


def certify_affine(R: int, i: int, spec, c: int, a: list[int], timeout_ms=Z3_TIMEOUT_MS):
    """z3: UNSAT of  exists t: M(w_i(t)) != c + Σ a_j t_j  proves the modular-affine claim."""
    tw = [BitVec(f"t{j}", 32) for j in range(8)]
    w = z3_mask(spec, z3_word(R, i, tw))
    rhs = BitVecVal(c, 32)
    for j in range(8):
        if a[j]:
            rhs = rhs + BitVecVal(a[j], 32) * tw[j]
    s = Solver()
    s.set("timeout", timeout_ms)
    s.add(w != rhs)
    t0 = time.time()
    r = s.check()
    return {"result": "proved" if r == unsat else ("refuted" if r == sat else "unknown"),
            "seconds": round(time.time() - t0, 2)}


# ----------------------------------------------------------------------------- C: partial structure
def partial_structure(R: int, V=STD, N: int = 512, seed: int = 2):
    """For every (output word i, input word j): is  w_i(t + x e_j) - w_i(t)  independent of t and
    equal to a_j x ?  Also for differences w_i - w_k.  Sampled on N random (t, x) pairs."""
    Vr = V.with_rounds(R)
    rng = np.random.default_rng(seed)
    T = random_T(rng, N)
    X = rng.integers(0, 2**32, size=N, dtype=np.uint64).astype(np.uint32)
    O = F_np(T, Vr).astype(np.uint64)
    out = {"affine_in_word": {}, "independent_of_word": {}, "pair_diff_affine_in_word": {},
           "pair_diff_independent_of_word": {}}
    for j in range(8):
        T2 = T.copy()
        T2[:, j] = (T2[:, j].astype(np.uint64) + X) & MASK
        O2 = F_np(T2, Vr).astype(np.uint64)
        D = (O2 - O) & MASK                              # (N, 8) modular differences
        for i in range(8):
            d = D[:, i]
            # independence of t_j: d == 0 always
            if np.all(d == 0):
                out["independent_of_word"].setdefault(WORD_NAMES[i], []).append(j)
                continue
            # affine in t_j: d = a x with a = d/x for an odd x sample
            odd = np.nonzero(X & 1)[0]
            if len(odd) == 0:
                continue
            k = odd[0]
            a = (int(d[k]) * pow(int(X[k]), -1, 2**32)) & MASK
            if np.all(((a * X.astype(np.uint64)) & MASK) == d):
                out["affine_in_word"].setdefault(WORD_NAMES[i], []).append({"j": j, "a": a})
        for i in range(8):
            for k2 in range(i + 1, 8):
                dd = (D[:, i] - D[:, k2]) & MASK
                key = f"{WORD_NAMES[i]}-{WORD_NAMES[k2]}"
                if np.all(dd == 0):
                    out["pair_diff_independent_of_word"].setdefault(key, []).append(j)
                else:
                    odd = np.nonzero(X & 1)[0]
                    k = odd[0]
                    a = (int(dd[k]) * pow(int(X[k]), -1, 2**32)) & MASK
                    if np.all(((a * X.astype(np.uint64)) & MASK) == dd):
                        out["pair_diff_affine_in_word"].setdefault(key, []).append({"j": j, "a": a})
    return out


def certify_partial(R: int, i: int, j: int, a: int, k2: int | None = None, timeout_ms=Z3_TIMEOUT_MS):
    """z3: UNSAT of  exists t, x: g(t + x e_j) - g(t) != a x,  g = w_i or w_i - w_k2."""
    tw = [BitVec(f"t{m}", 32) for m in range(8)]
    x = BitVec("x", 32)
    tw2 = list(tw)
    tw2[j] = tw2[j] + x
    h1, h2 = ZS.z3_hash(R, tw), ZS.z3_hash(R, tw2)
    g1 = h1[i] if k2 is None else h1[i] - h1[k2]
    g2 = h2[i] if k2 is None else h2[i] - h2[k2]
    s = Solver()
    s.set("timeout", timeout_ms)
    s.add((g2 - g1) != BitVecVal(a, 32) * x)
    t0 = time.time()
    r = s.check()
    return {"result": "proved" if r == unsat else ("refuted" if r == sat else "unknown"),
            "seconds": round(time.time() - t0, 2)}


# ----------------------------------------------------------------------------- D: min-weight census
def sd_weight(x: np.ndarray) -> np.ndarray:
    """Minimal signed-digit weight of residues x mod 2^32 (digits in {-1,0,1} at positions 0..31,
    final carry discarded).  Two-state DP over the bits, vectorised."""
    x = x.astype(np.uint64)
    INF = 99
    w0 = np.zeros(x.shape, dtype=np.int32)          # best weight with carry-in 0
    w1 = np.full(x.shape, INF, dtype=np.int32)      # best weight with carry-in 1
    for k in range(32):
        b = ((x >> np.uint64(k)) & np.uint64(1)).astype(np.int32)
        # carry-in 0: value b. b=0 -> d=0,c=0 ; b=1 -> d=+1,c=0 or d=-1,c=1
        # carry-in 1: value b+1. b=0 -> 1: d=+1,c=0 or d=-1,c=1 ; b=1 -> 2: d=0, c=1
        # paths into carry-out 0:
        #   b=0: from c=0 with d=0 (w0) ; from c=1 with d=+1 (w1+1)
        #   b=1: from c=0 with d=+1 (w0+1) ; from c=1: value 2 -> d=0, c_out=1 (not into 0)
        n0 = np.where(b == 0, np.minimum(w0, w1 + 1), w0 + 1)
        # paths into carry-out 1:
        #   b=0: from c=1 with d=-1 (w1+1)
        #   b=1: from c=0 with d=-1 (w0+1) ; from c=1 with d=0 (w1)
        n1 = np.where(b == 0, w1 + 1, np.minimum(w0 + 1, w1))
        w0, w1 = n0, n1
    return np.minimum(w0, w1)


def _sd_weight_check():
    """Brute-force check of sd_weight on 12-bit analogue is awkward; instead check identities:
    weight(2^k) = 1, weight(2^32-1) = 1, weight(0) = 0, weight(x) <= popcount(x)."""
    xs = np.array([0, 1, 1 << 31, (1 << 32) - 1, 0b1011, 0b0111, 0b11111110, 0xFFFF0000, 0x7FFFFFFF], dtype=np.uint64)
    w = sd_weight(xs)
    assert list(w) == [0, 1, 1, 1, 3, 2, 2, 1, 2], list(w)
    rng = np.random.default_rng(0)
    r = rng.integers(0, 2**32, size=10000, dtype=np.uint64)
    pc = np.array([bin(int(v)).count("1") for v in r])
    assert np.all(sd_weight(r) <= pc)
    # minimality against exhaustive 8-bit analogue (same DP structure, 8 positions)
    def brute(v):
        best = 99
        for digs in range(3 ** 8):
            s, wgt, dd = 0, 0, digs
            for k in range(8):
                d = dd % 3 - 1
                dd //= 3
                s += d << k
                wgt += d != 0
            if (s - v) % 256 == 0:
                best = min(best, wgt)
        return best
    # emulate 8-bit by scaling: residues mod 2^8 placed at the top bits so the discarded carry matches
    for v in range(0, 256, 7):
        got = int(sd_weight(np.array([v << 24], dtype=np.uint64))[0])
        assert got == brute(v), (v, got, brute(v))
    return True


def flip_census(R: int, V=STD, N: int = 4096, seed: int = 3, bits=range(256)):
    """For each input bit i: over N random t, statistics of F(t ⊕ e_i) vs F(t) in three algebras."""
    Vr = V.with_rounds(R)
    rng = np.random.default_rng(seed)
    T = random_T(rng, N)
    O = F_np(T, Vr)
    Ob = C.bits_np(O).astype(np.int8)
    rows = []
    for i in bits:
        j, k = i // 32, 31 - (i % 32)
        T2 = T.copy()
        T2[:, j] ^= np.uint32(1 << k)
        O2 = F_np(T2, Vr)
        O2b = C.bits_np(O2).astype(np.int8)
        xor = (Ob ^ O2b).sum(axis=1)
        Dm = (O2.astype(np.uint64) - O.astype(np.uint64)) & MASK   # (N, 8)
        nz = (Dm != 0).sum(axis=1)
        sdw = sd_weight(Dm.reshape(-1)).reshape(N, 8).sum(axis=1)
        # distinct modular-difference vectors and signed-bit patterns
        dm_rows = np.ascontiguousarray(Dm).view(np.dtype((np.void, Dm.dtype.itemsize * 8))).ravel()
        _, cnt = np.unique(dm_rows, return_counts=True)
        sgn = (O2b - Ob).astype(np.int8)                           # (N, 256) in {-1,0,1}
        sg_rows = np.ascontiguousarray(sgn).view(np.dtype((np.void, 256))).ravel()
        _, cnt_s = np.unique(sg_rows, return_counts=True)
        rows.append({
            "bit": i,
            "xor_min": int(xor.min()), "xor_mean": float(xor.mean()),
            "modwords_min": int(nz.min()), "modwords_mean": float(nz.mean()),
            "sdw_min": int(sdw.min()), "sdw_mean": float(sdw.mean()),
            "mod_distinct": int(len(cnt)), "mod_top_prob": float(cnt.max() / N),
            "signed_distinct": int(len(cnt_s)), "signed_top_prob": float(cnt_s.max() / N),
            "mod_deterministic_words": [WORD_NAMES[w] for w in range(8) if len(np.unique(Dm[:, w])) == 1],
            "mod_deterministic_nonzero_words": [WORD_NAMES[w] for w in range(8)
                                                if len(np.unique(Dm[:, w])) == 1 and Dm[0, w] != 0],
        })
    return rows


def certify_modular_deterministic(R: int, i: int, word: int, value: int, timeout_ms=Z3_TIMEOUT_MS):
    """z3: UNSAT of exists t: w_word(t ⊕ e_i) - w_word(t) != value."""
    tw = [BitVec(f"t{m}", 32) for m in range(8)]
    tw2 = list(tw)
    tw2[i // 32] = tw2[i // 32] ^ BitVecVal(1 << (31 - (i % 32)), 32)
    h1, h2 = ZS.z3_hash(R, tw), ZS.z3_hash(R, tw2)
    s = Solver()
    s.set("timeout", timeout_ms)
    s.add((h2[word] - h1[word]) != BitVecVal(value, 32))
    t0 = time.time()
    r = s.check()
    return {"result": "proved" if r == unsat else ("refuted" if r == sat else "unknown"),
            "seconds": round(time.time() - t0, 2)}


def certify_min_modwords(R: int, i: int, k: int, timeout_ms=Z3_TIMEOUT_MS):
    """z3: does some t make at most k output words change (modularly == XOR-wise) under e_i?"""
    tw = [BitVec(f"t{m}", 32) for m in range(8)]
    tw2 = list(tw)
    tw2[i // 32] = tw2[i // 32] ^ BitVecVal(1 << (31 - (i % 32)), 32)
    h1, h2 = ZS.z3_hash(R, tw), ZS.z3_hash(R, tw2)
    s = Solver()
    s.set("timeout", timeout_ms)
    # NB: z3py's `<=` on bit-vectors is *signed*; use ULE (an 8-word sum in 4 bits would wrap to -8).
    from z3 import ULE
    s.add(ULE(Sum([If(h1[w] == h2[w], BitVecVal(0, 8), BitVecVal(1, 8)) for w in range(8)]), BitVecVal(k, 8)))
    t0 = time.time()
    r = s.check()
    res = {"result": "sat" if r == sat else ("unsat" if r == unsat else "unknown"),
           "seconds": round(time.time() - t0, 2)}
    if r == sat:  # verify the witness against the Python model (guards against encoding slips)
        m = s.model()
        t = [m.eval(w, model_completion=True).as_long() for w in tw]
        t2 = list(t)
        t2[i // 32] ^= 1 << (31 - i % 32)
        o1, o2 = F_words(t, STD.with_rounds(R)), F_words(t2, STD.with_rounds(R))
        changed = sum(a != b for a, b in zip(o1, o2))
        assert changed <= k, ("z3 witness does not verify", changed, k)
        res["witness_t"] = [f"{x:08x}" for x in t]
        res["witness_changed_words"] = changed
    return res


# ----------------------------------------------------------------------------- main
def log(s):
    print(s, flush=True)


def main():
    assert _sd_weight_check()
    rounds = [int(x) for x in os.environ.get("ROUNDS", "1,2,3,4,5,6,7,8").split(",")]
    out = {"layout": "tag block -> t||P -> padding, R rounds per compression (phase-1 convention)",
           "A_whole_word_affine": {}, "B_mask_affine": {}, "C_partial": {}, "D_census": {},
           "D_certificates": {}, "notes": []}
    t_all = time.time()
    # ---- A/B
    for R in rounds:
        fits = fit_affine(R)
        certs = {}
        whole = {}
        for wname, hits in fits.items():
            if not hits:
                continue
            whole[wname] = hits
            # certify identity mask first, else the first mask found
            for h in hits:
                if h["mask"] == "id" or hits[0] is h:
                    cert = certify_affine(R, WORD_NAMES.index(wname), MASKS[h["mask"]], h["c"], h["a"])
                    certs[f"{wname}:{h['mask']}"] = cert
                    log(f"R={R} word {wname} mask {h['mask']}: modular-affine, a={[hex(v) for v in h['a']]} -> z3 {cert}")
        id_hits = {w: [h for h in hs if h["mask"] == "id"] for w, hs in whole.items()}
        n_const = sum(1 for w, hs in id_hits.items() if hs and not any(hs[0]["a"]))
        n_id = sum(1 for w, hs in id_hits.items() if hs and any(hs[0]["a"]))
        n_mask_only = sum(1 for w, hs in whole.items() if not any(h["mask"] == "id" for h in hs))
        out["A_whole_word_affine"][R] = {"words": id_hits, "n_constant_words": n_const,
                                         "n_affine_nonconstant_words": n_id, "n_affine_nonconstant_bits": 32 * n_id,
                                         "z3": certs}
        out["B_mask_affine"][R] = {"words_mask_only": {w: [h["mask"] for h in hs] for w, hs in whole.items()
                                                        if not any(h["mask"] == "id" for h in hs)},
                                   "n_words_mask_only": n_mask_only,
                                   "masks_tested": list(MASKS.keys())}
        log(f"R={R}: constant words: {n_const}; modular-affine non-constant words: {n_id} ({32*n_id} bits); mask-only: {n_mask_only}")
    # ---- C
    for R in rounds:
        ps = partial_structure(R)
        certs = {}
        for wname, lst in ps["affine_in_word"].items():
            for e in lst:
                key = f"{wname}:t{e['j']}"
                certs[key] = certify_partial(R, WORD_NAMES.index(wname), e["j"], e["a"])
                log(f"R={R} {wname} affine in t{e['j']} (a={e['a']:#x}) -> z3 {certs[key]}")
        for key, lst in ps["pair_diff_independent_of_word"].items():
            wi, wk = key.split("-")
            # only report / certify pairs whose words each *depend* on t_j individually
            dep_i = e_dep = True
            for j in lst:
                if j in ps["independent_of_word"].get(wi, []) and j in ps["independent_of_word"].get(wk, []):
                    continue
                ck = f"{key}:t{j}"
                certs[ck] = certify_partial(R, WORD_NAMES.index(wi), j, 0, k2=WORD_NAMES.index(wk))
                log(f"R={R} {key} independent of t{j} although both words depend on it -> z3 {certs[ck]}")
        out["C_partial"][R] = {"sampled": ps, "z3": certs}
        n_aff = sum(len(v) for v in ps["affine_in_word"].values())
        n_ind = sum(len(v) for v in ps["independent_of_word"].values())
        log(f"R={R}: partial: {n_aff} (word, t_j) modular-affine pairs; {n_ind} (word, t_j) independent pairs; "
            f"pair-diff independent: { {k: v for k, v in ps['pair_diff_independent_of_word'].items()} }")
    # ---- D census
    N = int(os.environ.get("CENSUS_N", "4096"))
    for R in rounds:
        t0 = time.time()
        rows = flip_census(R, N=N)
        active = [r for r in rows if r["xor_mean"] > 0]          # bits that have entered the compression
        det_mod = [r["bit"] for r in active if r["mod_distinct"] == 1]
        det_sgn = [r["bit"] for r in active if r["signed_distinct"] == 1]
        summary = {
            "N": N,
            "active_bits": len(active),
            "xor_min_over_bits": int(min(r["xor_min"] for r in rows)),
            "xor_mean": float(np.mean([r["xor_mean"] for r in rows])),
            "modwords_min_over_bits": int(min(r["modwords_min"] for r in rows)),
            "modwords_mean": float(np.mean([r["modwords_mean"] for r in rows])),
            "sdw_min_over_bits": int(min(r["sdw_min"] for r in rows)),
            "sdw_mean": float(np.mean([r["sdw_mean"] for r in rows])),
            "bits_with_deterministic_modular_difference": len(det_mod),
            "bits_with_deterministic_signed_difference": len(det_sgn),
            "bits_with_mod_top_prob_ge_1/4": int(sum(r["mod_top_prob"] >= 0.25 for r in active)),
            "bits_with_signed_top_prob_ge_1/4": int(sum(r["signed_top_prob"] >= 0.25 for r in active)),
            "max_mod_top_prob": float(max(r["mod_top_prob"] for r in active)),
            "max_signed_top_prob": float(max(r["signed_top_prob"] for r in active)),
            "active_bits_with_some_deterministic_nonzero_word_difference": int(sum(
                bool(r["mod_deterministic_nonzero_words"]) for r in active)),
            "inert_bits (xor_min == 0 and mean == 0)": int(sum(r["xor_mean"] == 0 for r in rows)),
            "seconds": round(time.time() - t0, 1),
        }
        out["D_census"][R] = {"summary": summary, "per_bit": rows}
        log(f"R={R} census: xor min {summary['xor_min_over_bits']} mean {summary['xor_mean']:.1f} | "
            f"mod words min {summary['modwords_min_over_bits']} mean {summary['modwords_mean']:.2f} | "
            f"sd-weight min {summary['sdw_min_over_bits']} mean {summary['sdw_mean']:.1f} | "
            f"deterministic mod-diff bits {len(det_mod)}, deterministic signed bits {len(det_sgn)}, "
            f"max top-prob mod {summary['max_mod_top_prob']:.3f} signed {summary['max_signed_top_prob']:.3f} "
            f"({summary['seconds']}s)")
    # ---- D certificates (small R): deterministic modular differences and min nonzero words
    cert_rounds = [R for R in rounds if R <= int(os.environ.get("CERT_MAX_R", "4"))]
    for R in cert_rounds:
        rows = out["D_census"][R]["per_bit"]
        certs = {"deterministic_word_diffs": {}, "min_modwords": {}}
        # deterministic per-word modular differences: certify for representative bits (0, 31, 32, 95)
        for r in rows:
            if r["bit"] in (0, 31, 32, 63, 64, 95) and r["mod_deterministic_words"]:
                Vr = STD.with_rounds(R)
                t = [0] * 8
                t2 = list(t)
                t2[r["bit"] // 32] ^= 1 << (31 - r["bit"] % 32)
                o1, o2 = F_words(t, Vr), F_words(t2, Vr)
                for wn in r["mod_deterministic_words"]:
                    w = WORD_NAMES.index(wn)
                    val = (o2[w] - o1[w]) & MASK
                    if val == 0:
                        continue  # inert words are certified by the min_modwords / phase-1 results
                    c = certify_modular_deterministic(R, r["bit"], w, val)
                    certs["deterministic_word_diffs"][f"bit{r['bit']}:{wn}"] = {"value": val, **c}
                    log(f"R={R} bit {r['bit']} word {wn}: modular difference deterministic = {val:#x} -> z3 {c}")
        # min number of changed words for representative bits: binary bracket with z3
        for i in (0, 31, 32, 64, 96, 128, 255):
            lo = -1
            res = None
            for k in range(0, 8):
                c = certify_min_modwords(R, i, k, timeout_ms=min(Z3_TIMEOUT_MS, 120000))
                if c["result"] == "unsat":
                    lo = k
                    continue
                res = {"witness_words_changed_le": k if c["result"] == "sat" else None,
                       "proved_greater_than": lo, "status": c["result"], "seconds": c["seconds"]}
                break
            if res is None:
                res = {"witness_words_changed_le": None, "proved_greater_than": lo, "status": "unsat_all"}
            certs["min_modwords"][i] = res
            log(f"R={R} bit {i}: min #changed words: {res}")
        out["D_certificates"][R] = certs
    out["total_seconds"] = round(time.time() - t_all, 1)
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, "d5_modular.json"), "w") as f:
        json.dump(out, f, indent=1, default=lambda o: int(o) if isinstance(o, (np.integer,)) else str(o))
    log(f"wrote {os.path.join(RESULTS, 'd5_modular.json')} ({out['total_seconds']}s)")


if __name__ == "__main__":
    main()
