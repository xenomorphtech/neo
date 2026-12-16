"""D5.3 — cube testers (Dinur–Shamir style) on t ↦ rand for reduced rounds.

For a cube I ⊆ {0..255} of dimension d, the superpoly  p_I(x) = ⊕_{v ∈ {0,1}^d} F(x | I := v)  is a
function of the 256 - d non-cube bits x.  For a random function p_I is a random function; for a
function of algebraic degree < d it is zero; for low degree it is constant / linear / low-degree.
Tests on every output bit at once (vectorised):

  constant   : p_I(x_1) = ... = p_I(x_n)  over n random non-cube assignments
  linear     : BLR, p(x) ⊕ p(y) ⊕ p(x ⊕ y) ⊕ p(0) = 0 for n random (x, y) pairs
  low degree : degree ≤ 2 via n random 3-dimensional sub-cubes in the non-cube variables summing to 0

A (cube, output bit) pair *fails* a test (= structure detected) when it passes all trials of that
test, which a random function does with probability 2^-(n-1) (constant), 2^-n (linear), 2^-n (deg≤2).
The same trial structure is run on a true random function (fresh numpy random bits per evaluation,
no point is ever evaluated twice) to calibrate the false-positive rate.

Cube families (per dimension d in 4, 8, 12, 16, 20): random over all 256 bits; random inside word 0
(always active); the d least significant bits of word 0 (carry-friendly); one bit per word spread
across words; the d most significant bits of word 0.

Results: experiments/results/d5_cube.json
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
from common import STD, F_np  # noqa: E402

RESULTS = C.RESULTS


def bit_to_word_mask(bits):
    """input bit index (phase-1 numbering: bit b -> word b//32, bit position 31 - b%32) -> (word, mask)."""
    return [(b // 32, np.uint32(1 << (31 - b % 32))) for b in bits]


def cube_families(d: int, rng: np.random.Generator, n_random: int = 3, R: int = 64):
    """R is used to place cubes in the *last* key word that has entered (word min(R-1, 7)); that
    word sees the fewest rounds (R - w* in block 1 plus R in block 2) and is the attacker's choice."""
    fams = []
    wl = min(R - 1, 7)
    if d <= 32:
        fams.append((f"lastword{wl}_lsb", list(range(32 * wl + 32 - d, 32 * wl + 32))))
        fams.append((f"lastword{wl}_random", sorted((32 * wl + rng.choice(32, size=d, replace=False)).tolist())))
    for r in range(n_random):
        fams.append((f"random{r}", sorted(rng.choice(256, size=d, replace=False).tolist())))
    fams.append(("word0_random", sorted(rng.choice(32, size=d, replace=False).tolist())))
    fams.append(("word0_lsb", list(range(32 - d, 32))))
    fams.append(("word0_msb", list(range(0, d))))
    spread = [((k % 8) * 32 + (k // 8) * 4 + int(rng.integers(0, 4))) for k in range(d)]
    fams.append(("across_words", sorted(set(spread)) if len(set(spread)) == d else sorted(rng.choice(256, size=d, replace=False).tolist())))
    return fams


class Evaluator:
    """F evaluator or random-function stand-in with the same interface."""

    def __init__(self, V, random_fn=False, seed=0):
        self.V = V
        self.random_fn = random_fn
        self.rng = np.random.default_rng(seed)
        self.evals = 0

    def __call__(self, T: np.ndarray) -> np.ndarray:
        self.evals += T.shape[0]
        if self.random_fn:
            return self.rng.integers(0, 2**32, size=T.shape, dtype=np.uint64).astype(np.uint32)
        return F_np(T, self.V)


def cube_sum(ev: Evaluator, base: np.ndarray, cube_wm) -> np.ndarray:
    """XOR over the cube of F(base with cube bits set per enumeration). base: (8,) uint32.
    Returns 8 uint32 words of the superpoly value."""
    d = len(cube_wm)
    n = 1 << d
    T = np.tile(base.astype(np.uint32), (n, 1))
    idx = np.arange(n, dtype=np.uint32)
    for k, (w, m) in enumerate(cube_wm):
        sel = ((idx >> np.uint32(k)) & np.uint32(1)).astype(bool)
        T[sel, w] |= m
    out = ev(T)
    return np.bitwise_xor.reduce(out, axis=0)


def random_noncube(rng, cube_wm, n):
    """n random base assignments with cube bits cleared. (n, 8) uint32."""
    B = rng.integers(0, 2**32, size=(n, 8), dtype=np.uint64).astype(np.uint32)
    for w, m in cube_wm:
        B[:, w] &= ~m
    return B


def test_cube(ev: Evaluator, cube_bits, rng, n_const=20, n_blr=20, n_deg=20):
    """Returns dict of 256-bit boolean arrays: constant, linear (non-constant), deg<=2 (non-linear)."""
    wm = bit_to_word_mask(cube_bits)
    # --- constant test
    B = random_noncube(rng, wm, n_const)
    vals = np.stack([cube_sum(ev, b, wm) for b in B])            # (n, 8)
    bits = C.bits_np(vals)                                        # (n, 256)
    constant = np.all(bits == bits[0], axis=0)
    all_zero = constant & (bits[0] == 0)
    # --- BLR linearity (on the superpoly as a function of the non-cube bits)
    zero = np.zeros(8, dtype=np.uint32)
    p0 = C.bits_np(cube_sum(ev, zero, wm)[None])[0]
    lin_ok = np.ones(256, dtype=bool)
    X = random_noncube(rng, wm, n_blr)
    Y = random_noncube(rng, wm, n_blr)
    for x, y in zip(X, Y):
        px = C.bits_np(cube_sum(ev, x, wm)[None])[0]
        py = C.bits_np(cube_sum(ev, y, wm)[None])[0]
        pxy = C.bits_np(cube_sum(ev, x ^ y, wm)[None])[0]
        lin_ok &= (px ^ py ^ pxy ^ p0) == 0
    linear = lin_ok & ~constant
    # --- degree <= 2: sum of p over a random 3-dim affine subcube of the non-cube variables = 0
    deg_ok = np.ones(256, dtype=bool)
    noncube = [b for b in range(256) if b not in set(cube_bits)]
    for _ in range(n_deg):
        base = random_noncube(rng, wm, 1)[0]
        sub = rng.choice(noncube, size=3, replace=False)
        swm = bit_to_word_mask(sub)
        for w, m in swm:
            base[w] &= ~m
        acc = np.zeros(8, dtype=np.uint32)
        for v in range(8):
            b2 = base.copy()
            for k, (w, m) in enumerate(swm):
                if (v >> k) & 1:
                    b2[w] |= m
            acc ^= cube_sum(ev, b2, wm)
        deg_ok &= C.bits_np(acc[None])[0] == 0
    deg2 = deg_ok & ~constant & ~linear
    return {"constant": constant, "all_zero": all_zero, "linear": linear, "deg_le_2": deg2,
            "n_const": n_const, "n_blr": n_blr, "n_deg": n_deg}


def run(V_name: str, V, rounds, dims, seed=0, random_fn=False, n_random_cubes=3, log=print, dim20_rounds=None):
    out = {"variant": V_name, "random_function": random_fn, "rounds": {}}
    for R in rounds:
        Vr = V.with_rounds(R)
        rng = np.random.default_rng([seed, R])
        ev = Evaluator(Vr, random_fn=random_fn, seed=seed * 1000 + R)
        t0 = time.time()
        per_dim = {}
        for d in dims:
            if d >= 20 and dim20_rounds is not None and R not in dim20_rounds:
                continue
            fams = cube_families(d, rng, n_random=n_random_cubes if d < 20 else 1, R=R)
            if d >= 20:
                fams = fams[:4]  # lastword lsb/random, random0, word0_random
            cubes = []
            for name, bits in fams:
                tr = test_cube(ev, bits, rng, n_const=20 if d < 20 else 12, n_blr=20 if d < 20 else 12, n_deg=20 if d < 20 else 8)
                cubes.append({"cube": name, "bits": bits,
                              "n_constant": int(tr["constant"].sum()), "n_all_zero": int(tr["all_zero"].sum()),
                              "n_linear": int(tr["linear"].sum()), "n_deg_le_2": int(tr["deg_le_2"].sum()),
                              "trials": {k: tr[k] for k in ("n_const", "n_blr", "n_deg")}})
            tot_pairs = 256 * len(cubes)
            tr0 = cubes[0]["trials"]
            null_exp = {"constant": tot_pairs * 2.0 ** (1 - tr0["n_const"]),
                        "linear": tot_pairs * 2.0 ** (-tr0["n_blr"]),
                        "deg_le_2": tot_pairs * 2.0 ** (-tr0["n_deg"])}
            counts = {"constant": sum(c["n_constant"] for c in cubes), "linear": sum(c["n_linear"] for c in cubes),
                      "deg_le_2": sum(c["n_deg_le_2"] for c in cubes)}
            # flag: observed failures exceed 10x the null expectation and are at least 2 (Poisson-safe)
            flagged = {k: bool(counts[k] >= 2 and counts[k] > 10 * null_exp[k]) for k in counts}
            per_dim[d] = {"cubes": cubes, "pairs": tot_pairs, "counts": counts, "null_expected": null_exp,
                          "flagged": flagged, "any_flagged": any(flagged.values()),
                          "frac_constant": counts["constant"] / tot_pairs,
                          "frac_linear": counts["linear"] / tot_pairs,
                          "frac_deg_le_2": counts["deg_le_2"] / tot_pairs,
                          "word0_only": {k: sum(c[f"n_{k}" if k != "deg_le_2" else "n_deg_le_2"] for c in cubes if c["cube"].startswith("word0"))
                                         for k in ("constant", "linear", "deg_le_2")}}
        any_fail = any(v["any_flagged"] for v in per_dim.values())
        out["rounds"][R] = {"dims": per_dim, "any_structure": any_fail, "F_evaluations": ev.evals,
                            "seconds": round(time.time() - t0, 1)}
        log(f"[{V_name}{' RANDOM' if random_fn else ''}] R={R}: " + " | ".join(
            f"d={d}: const {v['counts']['constant']} lin {v['counts']['linear']} deg2 {v['counts']['deg_le_2']} (null {sum(v['null_expected'].values()):.3f}){'*' if v['any_flagged'] else ''}"
            for d, v in per_dim.items()) + f"  ({ev.evals} evals, {time.time()-t0:.0f}s)")
    return out


def first_all_pass(res):
    """Smallest R such that no structure is flagged at R and at every larger tested R."""
    Rs = sorted(res["rounds"], key=int)
    flagged = [R for R in Rs if res["rounds"][R]["any_structure"]]
    if not flagged:
        return Rs[0]
    last = flagged[-1]
    later = [R for R in Rs if int(R) > int(last)]
    return later[0] if later else None


def main():
    rounds = [int(x) for x in os.environ.get("ROUNDS", "2,3,4,5,6,7,8,9,10,11,12,14,16,20,24,32").split(",")]
    dims = [int(x) for x in os.environ.get("DIMS", "4,8,12,16,20").split(",")]
    dim20_rounds = [int(x) for x in os.environ.get("DIM20_ROUNDS", "8,10,12,14,16,20").split(",")]
    t0 = time.time()
    real = run("sha256", STD, rounds, dims, seed=1, dim20_rounds=dim20_rounds)
    real["first_R_all_pass"] = first_all_pass(real)
    print(f"sha256: first R at which every cube test passes (and stays passing): {real['first_R_all_pass']}", flush=True)
    # calibration: same trial structure on a random function, a few representative R (R only seeds)
    calib = run("random_function", STD, [8, 16], dims, seed=2, random_fn=True, dim20_rounds=[8, 16])
    out = {"real": real, "calibration_random_function": calib,
           "null_false_positive_per_pair": {"constant": "2^-(n_const-1)", "linear": "2^-n_blr", "deg_le_2": "2^-n_deg"},
           "total_seconds": round(time.time() - t0, 1)}
    os.makedirs(RESULTS, exist_ok=True)
    with open(os.path.join(RESULTS, "d5_cube.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(f"wrote d5_cube.json ({out['total_seconds']}s)")


if __name__ == "__main__":
    main()
