"""Pre-registered replication of the single D2 screening flag.

Flag (D2, family F4_fixed_dm_halfzero_aux): Pearson z = 5.31 between bit 224 of k and bit 95 of e
(bits zero-based from the LSB). Within-family Bonferroni p = 0.0074; across families 0.044.

Protocol (fixed before looking at fresh data):
  * recompute the statistic on the original F4 file to confirm the convention;
  * generate FRESH F4-family data with a new seed, 16 groups x 2^14 = 2^18 rows (4x the original);
  * compute the same statistic on the fresh data only, report z, r, the 2x2 table and a one-sided
    p-value; combine original + fresh by inverse-normal (Stouffer) on this single pair.
Decision rule: the flag is a finding only if the fresh z exceeds 3.5 in the same direction
(pre-registered); otherwise it is noise and the program has no unreplicated flag.
"""
import json
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bip340 as B  # noqa: E402
import gen_sigs as G  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
KB, EB = 224, 95


def bit(arr4, b):
    return ((arr4[:, b // 64] >> np.uint64(b % 64)) & np.uint64(1)).astype(np.float64)


def pearson_z(x, y):
    n = len(x)
    r = float(np.corrcoef(x, y)[0, 1])
    return r, r * np.sqrt(n), n


def table(x, y):
    return [[int(((x == i) & (y == j)).sum()) for j in (0, 1)] for i in (0, 1)]


def generate(groups, per_group, seed):
    rng = random.Random(seed)
    T, E = [], []
    for _ in range(groups):
        d, P = G.new_key(rng)
        m = rng.randbytes(32)
        for _ in range(per_group):
            a = rng.randbytes(16) + bytes(16)
            k, e, s, par, _ = G.sign_raw(d, P, m, B.nonce_input(d, a, P, m)[1])
            T.append(k)
            E.append(e)
    return G.u64_arr(T), G.u64_arr(E)


def main():
    out = {"pair": {"k_bit": KB, "e_bit": EB}, "decision_rule": "fresh z > 3.5 same direction"}
    # 1. original data
    z0 = np.load(os.path.join(HERE, "results", "sigs", "F4_fixed_dm_halfzero_aux.npz"))
    r0, zz0, n0 = pearson_z(bit(z0["k"], KB), bit(z0["e"], EB))
    out["original"] = {"n": n0, "r": r0, "z": zz0, "table": table(bit(z0["k"], KB), bit(z0["e"], EB))}
    print(f"original  N={n0}  r={r0:+.5f}  z={zz0:+.3f}  table={out['original']['table']}", flush=True)
    # 2. fresh data
    seed = 20261217
    t0 = time.time()
    k1, e1 = generate(16, 2 ** 14, seed)
    np.savez_compressed(os.path.join(HERE, "results", "d2_replication_fresh.npz"), k=k1, e=e1)
    r1, zz1, n1 = pearson_z(bit(k1, KB), bit(e1, EB))
    out["fresh"] = {"seed": seed, "n": n1, "r": r1, "z": zz1, "table": table(bit(k1, KB), bit(e1, EB)),
                    "seconds": round(time.time() - t0, 1)}
    print(f"fresh     N={n1}  r={r1:+.5f}  z={zz1:+.3f}  table={out['fresh']['table']}  ({out['fresh']['seconds']} s)", flush=True)
    # 3. combined (Stouffer, single pre-registered pair)
    from math import erf, sqrt
    zc = (zz0 + zz1) / sqrt(2)
    p_one = 0.5 * (1 - erf(zz1 / sqrt(2)))
    out["combined"] = {"stouffer_z": zc, "fresh_one_sided_p": p_one}
    print(f"combined Stouffer z = {zc:+.3f}; fresh one-sided p = {p_one:.2e}", flush=True)
    verdict = "REPLICATED" if zz1 > 3.5 else "NOISE (not replicated)"
    out["verdict"] = verdict
    print("verdict:", verdict)
    with open(os.path.join(HERE, "results", "d2_replication.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
