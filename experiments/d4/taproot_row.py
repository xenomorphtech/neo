"""D4 follow-up: the Taproot-shaped related-key row at reduced rounds (REPORT §9 inferred it from the
weight law; this measures it).  Pair = (internal signing key, Taproot output signing key) of the SAME
internal key: seckey = even-y normalised d; t = int(hash_TapTweak(P ‖ h)) (BIP-341, h = 32 random bytes,
resample if t ≥ n); d_Q = (seckey + t) mod n; d_sign = BIP-340 normalisation of d_Q (even-y of Q).
Both sign with the SAME aux (deterministic / repeated aux precondition) and the same message; nonce
blocks are (seckey ⊕ h_aux) ‖ x(P) and (d_sign ⊕ h_aux) ‖ x(Q).  Statistics, null and planted
calibration exactly as reduced_round_study.py (D4 §2)."""
import json, sys, time, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bip340 as B, reduced_nonce as RN, reduced_round_study as RS

def taproot_pairs(seed, n_keys):
    rng = np.random.default_rng(seed); keys = []
    while len(keys) < n_keys:
        d = int.from_bytes(rng.bytes(32), 'big') % B.N
        if d == 0: continue
        seckey = B.normalized_secret(d)                       # BIP-341 taproot_tweak_seckey step 1
        P = B.secp256k1_point(seckey); px = P[0].to_bytes(32, 'big')
        h = rng.bytes(32)
        t = int.from_bytes(B.tagged_hash("TapTweak", px + h), 'big')
        if t >= B.N: continue                                 # BIP-341: fail if t >= n
        dQ = (seckey + t) % B.N
        Q = B.secp256k1_point(dQ)
        d_sign = dQ if Q[1] % 2 == 0 else B.N - dQ            # BIP-340 signing normalisation
        keys.append((seckey, P[0], d_sign, Q[0], t, (seckey + t) >= B.N))
    return keys

def make_pairs(keys, n, rng, R):
    idx = rng.integers(0, len(keys), size=n)
    D  = RN.ints_to_words([k[0] for k in keys])[idx]
    P  = RN.ints_to_words([k[1] for k in keys])[idx]
    D2 = RN.ints_to_words([k[2] for k in keys])[idx]
    Q  = RN.ints_to_words([k[3] for k in keys])[idx]
    A = rng.integers(0, 256, size=(n, 32), dtype=np.uint8)
    M = rng.integers(0, 256, size=(n, 32), dtype=np.uint8)
    H = RN.aux_hash_vec(A, R)
    T, T2 = D ^ H, D2 ^ H
    wt = np.unpackbits((T ^ T2).view(np.uint8), axis=1).sum(1)
    return RN.nonce_vec(T, P, M, R), RN.nonce_vec(T2, Q, M, R), wt

def main():
    logn = int(sys.argv[1]) if len(sys.argv) > 1 else 17
    rounds = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "4,5,6,7,8,9,10,12,16,64").split(",")]
    n = 1 << logn; seed = 424242; t0 = time.time()
    keys = taproot_pairs(seed, 256)
    inwt = [bin(k[0] ^ k[2]).count("1") for k in keys]
    same_parity = sum(1 for k in keys if (k[2] - k[0] - k[4]) % B.N == 0)   # d_sign = seckey + t (no BIP-340 flip)
    wraps = sum(1 for k in keys if k[5])
    print(f"256 Taproot key pairs in {time.time()-t0:.1f}s; input XOR weight (seckey ⊕ d_sign): mean {np.mean(inwt):.1f}, "
          f"min {min(inwt)}, max {max(inwt)}; wrap d+t>=n: {wraps}/256; Q even-y (no flip): {same_parity}/256", flush=True)
    out = {"n_pairs": n, "keys": 256, "seed": seed, "setting": "Taproot (BIP-341) tweak of the same internal key, same aux, same message, real P/Q",
           "input_xor_weight": {"mean": float(np.mean(inwt)), "min": int(min(inwt)), "max": int(max(inwt))},
           "wrap_count": wraps, "no_flip_count": same_parity, "null": [], "planted": [], "rows": []}
    for s in range(3):
        a, b = RS.null_pairs(n, np.random.default_rng(1000 + s)); st = RS.pair_stats(a, b); st["flags"] = RS.deviation_flags(st)
        out["null"].append(st); print(f"[null {s}] xor max|z|={st['xor_max_abs_z']:.2f} mod minp={st['mod_min_p']:.1e} k max|z|={st['k_max_abs_z']:.2f} any={st['flags']['any']}", flush=True)
    for eps in (0.005, 0.01, 0.02):
        a, b = RS.planted_pairs(n, np.random.default_rng(2000), eps); st = RS.pair_stats(a, b, with_k=False); st["flags"] = RS.deviation_flags(st); st["eps"] = eps
        out["planted"].append(st); print(f"[planted eps={eps}] xor max|z|={st['xor_max_abs_z']:.2f} detected={st['flags']['any']}", flush=True)
    for R in rounds:
        t1 = time.time(); Rn, Rn2, wt = make_pairs(keys, n, np.random.default_rng(seed + R), R)
        st = RS.pair_stats(Rn, Rn2); st["flags"] = RS.deviation_flags(st)
        row = {"R": R, "seconds": time.time() - t1, "pair_input_xor_weight_mean": float(wt.mean()), **st}; out["rows"].append(row)
        print(f"[taproot R={R:2d}] xor max|z|={st['xor_max_abs_z']:6.2f} ident={st['xor_identical_pairs']} meanwt={st['xor_mean_weight']:6.1f} | "
              f"mod minp={st['mod_min_p']:.1e} maxmult={st['mod_max_multiplicity']} x256={st['xor256_max_multiplicity']} m256={st['mod256_max_multiplicity']} | "
              f"k max|z|={st['k_max_abs_z']:5.2f} eq={st['k_equal_pairs']} small={st['k_small_diff_lt_2^64']} | "
              f"flags xor={int(st['flags']['xor'])} mod={int(st['flags']['mod'])} k={int(st['flags']['k'])}  ({row['seconds']:.1f}s)", flush=True)
    out["floor"] = max([r["R"] for r in out["rows"] if r["flags"]["any"]], default=None)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "d4_taproot_row.json")
    json.dump(out, open(path, "w"), indent=1, default=float); print("floor (largest R flagged):", out["floor"], "->", path)

if __name__ == "__main__":
    main()
