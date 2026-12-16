"""Empirical study of the BIP-340 nonce function.

Studies
  1  distributional tests on the real construction (bias, byte uniformity, bit-pair
     correlations with the masked key t / aux a / secret d, byte-level Walsh-Hadamard
     affine correlations, stuck bits, serial dependence, collisions)
  2  strict-avalanche (influence) tests on the hash data path  a -> t -> rand
  3  ground truth: the same tests on planted weaknesses (reduced-round SHA-256, a
     near-miss message schedule, a planted linear relation)
  4  exhaustive small-width validation of the modulo-reduction bias formula
Results are written to results/ as JSON plus a markdown summary.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import time

import numpy as np
from scipy import stats

import sha256_rounds as SR

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "results")
MSG_LENS = [0, 1, 31, 32, 33, 55, 56, 57, 64, 65, 200, 1000]  # padding / block boundaries


# ----------------------------------------------------------------------------- generators
class NonceGen:
    """Nonce generator parameterised by the underlying hash sha: bytes -> bytes.

    hash_name(x) = sha(sha(tag) || sha(tag) || x)   with tag in {BIP0340/aux, BIP0340/nonce}
    t            = bytes(d) XOR hash_aux(a);  rand = hash_nonce(t || P || m)
    """

    def __init__(self, sha, name: str):
        self.sha = sha
        self.name = name
        self.tag_aux = sha(b"BIP0340/aux") * 2
        self.tag_nonce = sha(b"BIP0340/nonce") * 2

    def aux_hash(self, a: bytes) -> bytes:
        return self.sha(self.tag_aux + a)

    def rand(self, t: bytes, P: bytes, m: bytes) -> bytes:
        return self.sha(self.tag_nonce + t + P + m)

    def t(self, d: bytes, a: bytes) -> bytes:
        h = self.aux_hash(a)
        return bytes(x ^ y for x, y in zip(d, h))


REAL = NonceGen(lambda b: hashlib.sha256(b).digest(), "SHA-256")
PLANTED = {}  # name -> callable(t, P, m, rng) -> rand   (registered in groundtruth study)


# ----------------------------------------------------------------------------- sampling
def key_pool(n_keys: int, seed: int):
    """Real BIP-340 keys: list of (d, P) with P = bytes(d'G), d normalised to even-y."""
    import bip340 as B
    rng = np.random.default_rng(seed)
    keys = []
    for _ in range(n_keys):
        sk = int.from_bytes(rng.bytes(16), "big") * 2**128 + int.from_bytes(rng.bytes(16), "big")
        sk = sk % (B.N - 1) + 1
        P = B.pubkey_bytes(sk)
        d = B.normalized_secret(sk)
        keys.append((d.to_bytes(32, "big"), P))
    return keys


def sample(gen: NonceGen, n: int, keys, seed: int, msg_lens=MSG_LENS, planted=None):
    """Draw n samples; returns dict of byte arrays (n,32) for t, a, d, rand and m_len."""
    rng = np.random.default_rng(seed)
    n_keys = len(keys)
    T = np.empty((n, 32), dtype=np.uint8)
    A = np.empty((n, 32), dtype=np.uint8)
    D = np.empty((n, 32), dtype=np.uint8)
    Rn = np.empty((n, 32), dtype=np.uint8)
    ML = np.empty(n, dtype=np.int64)
    lens = np.array(msg_lens)
    raw = rng.integers(0, 256, size=(n, 32), dtype=np.uint8)
    kidx = rng.integers(0, n_keys, size=n)
    mlens = lens[rng.integers(0, len(lens), size=n)]
    sha, tag_aux, tag_nonce = gen.sha, gen.tag_aux, gen.tag_nonce
    for i in range(n):
        a = raw[i].tobytes()
        d, P = keys[kidx[i]]
        h = sha(tag_aux + a)
        t = bytes(x ^ y for x, y in zip(d, h))
        m = bytes(rng.integers(0, 256, size=int(mlens[i]), dtype=np.uint8))
        r = sha(tag_nonce + t + P + m)
        if planted is not None:
            r = planted(t, P, m, r, rng)
        T[i] = np.frombuffer(t, dtype=np.uint8)
        A[i] = raw[i]
        D[i] = np.frombuffer(d, dtype=np.uint8)
        Rn[i] = np.frombuffer(r, dtype=np.uint8)
        ML[i] = mlens[i]
    return {"t": T, "a": A, "d": D, "rand": Rn, "m_len": ML}


# ----------------------------------------------------------------------------- statistics
def to_bits(B: np.ndarray) -> np.ndarray:
    """(n,32) uint8 bytes -> (n,256) uint8 bits, big-endian bit order (BIP-340 int)."""
    return np.unpackbits(B, axis=1)


def bit_bias_stats(bits: np.ndarray) -> dict:
    n = bits.shape[1] and bits.shape[0]
    means = bits.mean(axis=0)
    z = (means - 0.5) * 2 * math.sqrt(n)
    chi2 = float((z**2).sum())
    return {
        "n": int(n),
        "max_abs_z": float(np.abs(z).max()),
        "argmax_bit": int(np.abs(z).argmax()),
        "chi2_256": chi2,
        "chi2_p": float(stats.chi2.sf(chi2, 256)),
        "min_minority_count": int(min(bits.sum(axis=0).min(), (1 - bits).sum(axis=0).min())),
        "expected_min_minority": float(n / 2 - 2.9 * math.sqrt(n) / 2),
    }


def byte_chi2(B: np.ndarray) -> dict:
    n = B.shape[0]
    exp = n / 256
    chi2s = []
    for j in range(32):
        c = np.bincount(B[:, j], minlength=256)
        chi2s.append(float(((c - exp) ** 2 / exp).sum()))
    chi2s = np.array(chi2s)
    return {
        "per_position_chi2_min": float(chi2s.min()),
        "per_position_chi2_max": float(chi2s.max()),
        "expected_range_df255": [float(stats.chi2.ppf(0.0005, 255)), float(stats.chi2.ppf(0.9995, 255))],
        "positions_outside": int(((chi2s < stats.chi2.ppf(0.001, 255)) | (chi2s > stats.chi2.ppf(0.999, 255))).sum()),
        "total_chi2": float(chi2s.sum()),
        "total_df": 32 * 255,
        "total_p": float(stats.chi2.sf(chi2s.sum(), 32 * 255)),
    }


def pair_correlation(X: np.ndarray, Y: np.ndarray, chunk=16384) -> np.ndarray:
    """Correlation matrix (Xbits^T Ybits)/n for bit matrices (n,k) uint8 0/1."""
    k = X.shape[1]
    l = Y.shape[1]
    acc = np.zeros((k, l), dtype=np.float64)
    for s in range(0, X.shape[0], chunk):
        xc = X[s:s + chunk].astype(np.float32) - 0.5
        yc = Y[s:s + chunk].astype(np.float32) - 0.5
        acc += xc.T @ yc
    return 4.0 * acc / X.shape[0]  # (2x-1)(2y-1) expectation


def fwht(v: np.ndarray) -> np.ndarray:
    h = 1
    while h < len(v):
        for i in range(0, len(v), h * 2):
            a = v[i:i + h].copy()
            b = v[i + h:i + 2 * h].copy()
            v[i:i + h] = a + b
            v[i + h:i + 2 * h] = a - b
        h *= 2
    return v


def byte_affine_correlation(rand_bits: np.ndarray, in_bytes: np.ndarray) -> dict:
    """For every output bit b and input byte j: max over u in GF(2)^8 of
    | bias( rand_b XOR <u, in_byte_j> ) | = | (1/n) sum_i (-1)^(rand_b(i) + <u, in_j(i)>) |."""
    n, _ = rand_bits.shape
    max_bias = 0.0
    arg = None
    all_max = []
    for b in range(256):
        s = (1.0 - 2.0 * rand_bits[:, b]).astype(np.float64)  # (-1)^rand_b
        for j in range(32):
            hist = np.bincount(in_bytes[:, j], weights=s, minlength=256)
            tr = np.abs(fwht(hist.copy())) / n
            mj = int(tr.argmax())
            all_max.append(float(tr.max()))
            if tr.max() > max_bias:
                max_bias = float(tr.max())
                arg = (b, j, mj)
    all_max = np.array(all_max)
    # null: each statistic ~ N(0, 1/n) in bias units
    z = all_max * math.sqrt(n)
    M = len(all_max)
    return {
        "n": int(n),
        "statistics": M,
        "max_abs_bias": max_bias,
        "argmax_(bit, byte, u)": arg,
        "max_z": float(z.max()),
        "expected_max_z": float(math.sqrt(2 * math.log(M))),
        "frac_z_above_3": float((np.abs(z) > 3).mean()),
        "expected_frac_above_3": 0.0027,
    }


def pair_corr_summary(C: np.ndarray, n: int) -> dict:
    z = C * math.sqrt(n)
    M = C.size
    return {
        "max_abs_corr": float(np.abs(C).max()),
        "max_abs_z": float(np.abs(z).max()),
        "expected_max_abs_z": float(math.sqrt(2 * math.log(M))),
        "frac_z_above_3": float((np.abs(z) > 3).mean()),
        "expected_frac_above_3": 0.0027,
        "argmax": [int(x) for x in np.unravel_index(np.abs(C).argmax(), C.shape)],
    }


def stuck_bit_test(bits: np.ndarray) -> dict:
    n = bits.shape[0]
    ones = bits.sum(axis=0)
    minority = np.minimum(ones, n - ones)
    return {"min_minority": int(minority.min()), "argmin_bit": int(minority.argmin()),
            "expected_min_minority_mean": float(n / 2 - math.sqrt(n / 2) * 2.9),
            "all_bits_both_values": bool((minority > 0).all())}


def serial_test(bits: np.ndarray) -> dict:
    """Bias of rand_i XOR rand_{i+1} per bit (tests pairwise serial dependence)."""
    x = bits[:-1] ^ bits[1:]
    z = (x.mean(axis=0) - 0.5) * 2 * math.sqrt(x.shape[0])
    return {"max_abs_z": float(np.abs(z).max()), "chi2_256": float((z**2).sum()),
            "p": float(stats.chi2.sf(float((z**2).sum()), 256))}


def collisions(Rn: np.ndarray) -> dict:
    n = Rn.shape[0]
    uniq = len({row.tobytes() for row in Rn})
    return {"n": int(n), "distinct": uniq, "collisions": int(n - uniq),
            "expected_under_uniform": float(n * (n - 1) / 2 / 2**256)}


# ----------------------------------------------------------------------------- study 1
def study1(n: int, n_keys: int, seed: int, log) -> dict:
    t0 = time.time()
    keys = key_pool(n_keys, seed)
    t_keys = time.time() - t0
    t0 = time.time()
    S = sample(REAL, n, keys, seed + 1)
    t_samp = time.time() - t0
    log(f"[study1] keys {n_keys} ({t_keys:.1f}s), samples {n} ({t_samp:.1f}s, {1e6*t_samp/n:.1f} us/sample)")
    rt = to_bits(S["rand"])
    at = to_bits(S["a"])
    tt = to_bits(S["t"])
    dt = to_bits(S["d"])
    res = {"n": n, "n_keys": n_keys, "us_per_sample": 1e6 * t_samp / n}
    res["T1_bit_bias"] = bit_bias_stats(rt)
    log(f"[study1] T1 bit bias: max|z|={res['T1_bit_bias']['max_abs_z']:.2f} (expect ~3), chi2 p={res['T1_bit_bias']['chi2_p']:.3f}")
    res["T2_byte_chi2"] = byte_chi2(S["rand"])
    log(f"[study1] T2 byte chi2: total chi2={res['T2_byte_chi2']['total_chi2']:.0f} df={res['T2_byte_chi2']['total_df']} p={res['T2_byte_chi2']['total_p']:.3f}; positions outside 0.1%-99.9% band: {res['T2_byte_chi2']['positions_outside']}/32")
    t0 = time.time()
    C_rt = pair_correlation(rt, tt)
    res["T3_rand_vs_t"] = pair_corr_summary(C_rt, n)
    log(f"[study1] T3 rand x t bit-pair corr: max|z|={res['T3_rand_vs_t']['max_abs_z']:.2f} (expect ~{res['T3_rand_vs_t']['expected_max_abs_z']:.2f}), frac|z|>3={res['T3_rand_vs_t']['frac_z_above_3']:.4f} ({time.time()-t0:.1f}s)")
    C_ra = pair_correlation(rt, at)
    res["T3_rand_vs_a"] = pair_corr_summary(C_ra, n)
    log(f"[study1] T3 rand x a bit-pair corr: max|z|={res['T3_rand_vs_a']['max_abs_z']:.2f}, frac|z|>3={res['T3_rand_vs_a']['frac_z_above_3']:.4f}")
    C_rd = pair_correlation(rt, dt)
    res["T3_rand_vs_d"] = pair_corr_summary(C_rd, n)
    log(f"[study1] T3 rand x d bit-pair corr: max|z|={res['T3_rand_vs_d']['max_abs_z']:.2f}, frac|z|>3={res['T3_rand_vs_d']['frac_z_above_3']:.4f} (d from {n_keys} keys)")
    # aux hash path: t = d XOR h(a)  =>  bit-pair correlation t x a must be null as well
    res["T3_t_vs_a"] = pair_corr_summary(pair_correlation(tt, at), n)
    res["T3_t_vs_d"] = pair_corr_summary(pair_correlation(tt, dt), n)
    log(f"[study1] T3 t x a max|z|={res['T3_t_vs_a']['max_abs_z']:.2f}; t x d max|z|={res['T3_t_vs_d']['max_abs_z']:.2f}")
    t0 = time.time()
    res["T3b_byte_affine_rand_vs_t"] = byte_affine_correlation(rt, S["t"])
    log(f"[study1] T3b byte-level affine rand x t: max|bias|={res['T3b_byte_affine_rand_vs_t']['max_abs_bias']:.5f} max z={res['T3b_byte_affine_rand_vs_t']['max_z']:.2f} (expect ~{res['T3b_byte_affine_rand_vs_t']['expected_max_z']:.2f}) over {res['T3b_byte_affine_rand_vs_t']['statistics']} stats ({time.time()-t0:.1f}s)")
    res["T6_stuck_bits"] = stuck_bit_test(rt)
    log(f"[study1] T6 stuck bits: min minority count={res['T6_stuck_bits']['min_minority']} at bit {res['T6_stuck_bits']['argmin_bit']} (mean expectation ~{res['T6_stuck_bits']['expected_min_minority_mean']:.0f}); all bits take both values: {res['T6_stuck_bits']['all_bits_both_values']}")
    res["T5_serial"] = serial_test(rt)
    log(f"[study1] T5 serial (rand_i xor rand_i+1): max|z|={res['T5_serial']['max_abs_z']:.2f}, p={res['T5_serial']['p']:.3f}")
    res["T4_collisions"] = collisions(S["rand"])
    log(f"[study1] T4 collisions: {res['T4_collisions']['collisions']} (expected {res['T4_collisions']['expected_under_uniform']:.1e})")
    # conditional on message length (fixed-length subpopulations)
    cond = {}
    for L in MSG_LENS:
        sel = S["m_len"] == L
        if sel.sum() > 1000:
            cond[str(L)] = bit_bias_stats(rt[sel])["max_abs_z"]
    res["T1_by_msg_len_max_abs_z"] = cond
    log(f"[study1] T1 per message length max|z|: {json.dumps(cond)}")
    return res


# ----------------------------------------------------------------------------- study 2
def study2(trials: int, msg_lens, seed: int, log) -> dict:
    """Strict avalanche: for a fresh random (a, d, P, m) per trial, flip every bit of a
    and every bit of t; record flips of t and rand.  Input a -> t is the aux hash path,
    t -> rand is the nonce hash path, d -> t is XOR (1-to-1 bit flip)."""
    rng = np.random.default_rng(seed)
    keys = key_pool(16, seed)
    gen = REAL
    out = {}
    for L in msg_lens:
        flips_t = np.zeros((256, 256), dtype=np.int64)     # a-bit i -> t-bit b
        flips_r = np.zeros((256, 256), dtype=np.int64)     # t-bit i -> rand-bit b
        for _ in range(trials):
            d, P = keys[int(rng.integers(0, len(keys)))]
            a = rng.integers(0, 256, size=32, dtype=np.uint8).tobytes()
            m = rng.integers(0, 256, size=L, dtype=np.uint8).tobytes()
            t = gen.t(d, a)
            r0 = gen.rand(t, P, m)
            t0i = np.frombuffer(t, dtype=np.uint8)
            r0i = np.frombuffer(r0, dtype=np.uint8)
            for i in range(256):
                byte, bit = i // 8, 7 - (i % 8)
                a2 = bytearray(a)
                a2[byte] ^= 1 << bit
                t2 = gen.t(d, bytes(a2))
                ft = to_bits(np.stack([np.frombuffer(t2, dtype=np.uint8), t0i]))
                flips_t[i] += ft[0] ^ ft[1]
                t3 = bytearray(t)
                t3[byte] ^= 1 << bit
                r1 = gen.rand(bytes(t3), P, m)
                fr = to_bits(np.stack([np.frombuffer(r1, dtype=np.uint8), r0i]))
                flips_r[i] += fr[0] ^ fr[1]
        sd = math.sqrt(trials) / 2
        za = (flips_t - trials / 2) / sd
        zr = (flips_r - trials / 2) / sd
        infl_a = flips_t.sum(axis=1) / (256 * trials)   # influence of a-bit i on t (all bits)
        infl_t = flips_r.sum(axis=1) / (256 * trials)   # influence of t-bit i on rand
        out[str(L)] = {
            "trials": trials,
            "a_to_t": {
                "max_abs_z_pairs": float(np.abs(za).max()),
                "chi2_pairs": float((za**2).sum()), "df_pairs": 256 * 256,
                "p_pairs": float(stats.chi2.sf(float((za**2).sum()), 256 * 256)),
                "influence_per_bit_min": float(infl_a.min()), "influence_per_bit_max": float(infl_a.max()),
                "influence_sd": float(1 / (2 * math.sqrt(256 * trials))),
                "min_pair_flip_count": int(flips_t.min()), "max_pair_flip_count": int(flips_t.max()),
            },
            "t_to_rand": {
                "max_abs_z_pairs": float(np.abs(zr).max()),
                "chi2_pairs": float((zr**2).sum()), "df_pairs": 256 * 256,
                "p_pairs": float(stats.chi2.sf(float((zr**2).sum()), 256 * 256)),
                "influence_per_bit_min": float(infl_t.min()), "influence_per_bit_max": float(infl_t.max()),
                "influence_sd": float(1 / (2 * math.sqrt(256 * trials))),
                "min_pair_flip_count": int(flips_r.min()), "max_pair_flip_count": int(flips_r.max()),
            },
        }
        log(f"[study2] |m|={L:4d}: a->t max|z|={out[str(L)]['a_to_t']['max_abs_z_pairs']:.2f} chi2/df={out[str(L)]['a_to_t']['chi2_pairs']/65536:.3f} "
            f"infl/bit in [{infl_a.min():.4f},{infl_a.max():.4f}] (sd {out[str(L)]['a_to_t']['influence_sd']:.4f}) | "
            f"t->rand max|z|={out[str(L)]['t_to_rand']['max_abs_z_pairs']:.2f} chi2/df={out[str(L)]['t_to_rand']['chi2_pairs']/65536:.3f} "
            f"infl/bit in [{infl_t.min():.4f},{infl_t.max():.4f}] (sd {out[str(L)]['t_to_rand']['influence_sd']:.4f})")
    return out


# ----------------------------------------------------------------------------- study 3
def study3(n: int, seed: int, log) -> dict:
    keys = key_pool(64, seed)
    # (name, generator, planted post-processing, sample-count divisor)
    gens = [("SHA-256 (real)", REAL, None, 1)]
    for R in [1, 2, 3, 4, 6, 8]:
        gens.append((f"reduced rounds R={R}", NonceGen(lambda b, R=R: SR.sha256_rounds(b, rounds=R), f"R{R}"), None, 1))
    for R in [12, 24]:
        gens.append((f"reduced rounds R={R}", NonceGen(lambda b, R=R: SR.sha256_rounds(b, rounds=R), f"R{R}"), None, 4))
    gens.append(("64 rounds, altered sigma0 rotations (near-miss)",
                 NonceGen(lambda b: SR.sha256_rounds(b, rounds=64, sigma0_rots=(6, 19)), "near-miss"), None, 4))

    def planted_linear(t, P, m, r, rng):
        rb = bytearray(r)
        if rng.random() < 0.75:
            rb[0] = (rb[0] & 0xFE) | (t[0] & 1)
        return bytes(rb)
    gens.append(("SHA-256 + planted linear bit (P[rand_0 = t_0] = 3/4)", REAL, planted_linear, 1))

    rows = []
    for name, gen, planted, div in gens:
        n_eff = n // div
        t0 = time.time()
        S = sample(gen, n_eff, keys, seed + 7, planted=planted)
        t_samp = time.time() - t0
        rt = to_bits(S["rand"])
        tt = to_bits(S["t"])
        b1 = bit_bias_stats(rt)
        c2 = byte_chi2(S["rand"])
        c3 = pair_corr_summary(pair_correlation(rt, tt), n_eff)
        s6 = stuck_bit_test(rt)
        # exact p-values (log10) with a floor
        def lp(x):
            return float(np.log10(max(x, 1e-300)))
        rows.append({
            "generator": name, "n": int(n_eff), "us_per_sample": 1e6 * t_samp / n_eff,
            "T1_max_abs_z": b1["max_abs_z"], "T1_log10_p_chi2": lp(b1["chi2_p"]),
            "T2_log10_p": lp(c2["total_p"]),
            "T3_max_abs_z": c3["max_abs_z"], "T3_log10_p_maxz": float(stats.norm.logsf(c3["max_abs_z"]) / math.log(10)),
            "T6_min_minority": s6["min_minority"],
            "detected": bool(b1["chi2_p"] < 1e-6 or c2["total_p"] < 1e-6 or c3["max_abs_z"] > 6 or s6["min_minority"] == 0),
        })
        r = rows[-1]
        log(f"[study3] {name:55s} n={n_eff:6d} {r['us_per_sample']:7.1f}us | T1 max|z|={r['T1_max_abs_z']:6.2f} log10p={r['T1_log10_p_chi2']:7.1f} | T2 log10p={r['T2_log10_p']:7.1f} | T3 max|z|={r['T3_max_abs_z']:6.2f} log10p={r['T3_log10_p_maxz']:7.1f} | T6 min={r['T6_min_minority']:6d} | detected={r['detected']}")
    return {"rows": rows}


# ----------------------------------------------------------------------------- study 4
def study4(log) -> dict:
    """Exact (exhaustive) check of P[x mod n = k] = (1 + [k < r]) / 2^w and
    TV = (r/N)(1 - r/n) for small widths, plus a Monte-Carlo check at width 32."""
    out = {"exhaustive": [], "monte_carlo_32": {}}
    for w in [8, 10, 12, 14, 16]:
        N = 2**w
        for r in sorted({1, 2, N // 8, N // 4, int(1.27 * 2 ** (w / 2))}):
            if r >= N:
                continue
            n = N - r
            x = np.arange(N, dtype=np.int64)
            k = x % n
            counts = np.bincount(k, minlength=n)
            expected = np.ones(n, dtype=np.int64) + (np.arange(n) < r)
            assert (counts == expected).all()
            P = counts / N
            tv = 0.5 * np.abs(P - 1.0 / n).sum()
            formula = (r / N) * (1 - r / n)
            out["exhaustive"].append({"w": w, "N": N, "n": int(n), "r": int(r), "tv_empirical": float(tv),
                                      "tv_formula": float(formula), "max_count_error": 0})
            assert abs(tv - formula) < 1e-15
    log(f"[study4] exhaustive: formula exact on {len(out['exhaustive'])} (w, r) instances up to w=16 (all counts match, TV matches to 1e-15)")
    # Monte Carlo at width 32: n = 2^32 - 2^17 - 977 (r ~ 2^17, so TV ~ 2^-15, observable)
    rng = np.random.default_rng(1)
    w = 32
    N = 2**w
    r = 2**17 + 977
    n = N - r
    xs = rng.integers(0, 2**64, size=2**22, dtype=np.uint64) & np.uint64(0xFFFFFFFF)
    k = (xs % np.uint64(n)).astype(np.int64)
    low = (k < r).sum()
    p_low_pred = 2 * r / N           # P[k < r] under x uniform on [0, 2^32)
    p_low_unif = r / n               # under uniform on Z_n
    M = len(k)
    z_pred = (low - M * p_low_pred) / math.sqrt(M * p_low_pred * (1 - p_low_pred))
    z_unif = (low - M * p_low_unif) / math.sqrt(M * p_low_unif * (1 - p_low_unif))
    out["monte_carlo_32"] = {"samples": M, "n": int(n), "r": int(r), "count_k_lt_r": int(low),
                             "predicted_count_mod_reduction": float(M * p_low_pred),
                             "count_if_uniform": float(M * p_low_unif),
                             "z_vs_mod_reduction_model": float(z_pred), "z_vs_uniform_model": float(z_unif),
                             "tv_formula": float((r / N) * (1 - r / n))}
    log(f"[study4] MC w=32: #{{k<r}}={low} predicted(mod model)={M*p_low_pred:.0f} if-uniform={M*p_low_unif:.0f}; z(mod model)={z_pred:.2f}, z(uniform)={z_unif:.1f}")
    # the real constants
    n_real = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
    Nr = 2**256
    rr = Nr - n_real
    tv_real = (rr / Nr) * (1 - rr / n_real)   # exact rational, evaluated as float
    from fractions import Fraction
    tv_exact = Fraction(rr, Nr) * (1 - Fraction(rr, n_real))
    out["real"] = {"n_hex": hex(n_real), "r_hex": hex(rr), "r_log2": float(math.log2(rr)),
                   "tv": float(tv_exact), "tv_log2": float(math.log2(float(tv_exact))),
                   "samples_to_detect_tv": float(1 / float(tv_exact) ** 2),
                   "bip_claim": 1.27 * 2**-128, "matches_bip_claim": abs(float(tv_exact) - 1.27 * 2**-128) < 0.01 * 2**-128}
    log(f"[study4] real n: r = 2^{out['real']['r_log2']:.3f}, TV = 2^{out['real']['tv_log2']:.3f} (BIP-340 footnote: 1.27*2^-128 = 2^{math.log2(1.27)-128:.3f}); samples needed ~ 2^{math.log2(out['real']['samples_to_detect_tv']):.1f}")
    return out


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20, help="log2 samples for study 1")
    ap.add_argument("--n3", type=int, default=14, help="log2 samples for study 3 generators")
    ap.add_argument("--trials", type=int, default=256, help="trials per message length for study 2")
    ap.add_argument("--keys", type=int, default=1024)
    ap.add_argument("--seed", type=int, default=20260101)
    ap.add_argument("--studies", default="1,2,3,4")
    ap.add_argument("--tag", default="main")
    args = ap.parse_args()
    os.makedirs(RESULTS, exist_ok=True)
    logf = open(os.path.join(RESULTS, f"{args.tag}.log"), "w")

    def log(s):
        print(s, flush=True)
        logf.write(s + "\n")
        logf.flush()

    log(f"# run {time.strftime('%Y-%m-%d %H:%M:%S')} args={vars(args)}")
    results = {}
    wanted = set(args.studies.split(","))
    if "1" in wanted:
        results["study1"] = study1(2**args.n, args.keys, args.seed, log)
    if "2" in wanted:
        results["study2"] = study2(args.trials, MSG_LENS, args.seed + 11, log)
    if "3" in wanted:
        results["study3"] = study3(2**args.n3, args.seed + 23, log)
    if "4" in wanted:
        results["study4"] = study4(log)
    with open(os.path.join(RESULTS, f"{args.tag}.json"), "w") as f:
        json.dump(results, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    log("# done")


if __name__ == "__main__":
    main()
