"""E1 (MuSig2 layout): the one-bit nonce pair of BIP-327 NonceGen from a secret chaining value.

k_i = int(hash_MuSig/nonce(rand ‖ … ‖ bytes(1, i−1))) mod n,  i = 1, 2  — two evaluations of the same
tagged hash from the SAME secret chaining value (block 1 carries rand), with final blocks differing in
one bit (bit 24 of W₄ for the standard call: 33-byte pk, 32-byte aggpk, 32-byte message, no extra_in;
see experiments/e1/layouts.py, vector-checked).

Part A (word level, uniform secret state): for R rounds per compression, the distribution of the
word-wise modular output offset  out₂ − out₁  ∈ (Z/2³²)⁸  over uniform chaining states S at the last
block.  Because the round function is a bijection of the state for fixed schedule words, the state entering
any round of the last block is uniform for uniform S, so this distribution does not depend on the public
words (message tail, extra_in, padding): no message choice changes it.  We report the most frequent
offset and its probability p_R (sampled), and the exact deterministic regime.

Part B (signature level, real secp256k1, faithful BIP-327 with the R-round hash): the attacker-side
detector  R₂ − R₁ = Δ·G  run on genuine NonceGen outputs; the candidates Δ are the at most 4 scalar
images of the word offset (mod-2²⁵⁶ wrap and the two mod-n reductions).  Empirical p_R from N sessions.

Part C (collapse on a genuine partial signature): in a detected session the adversary completes the
session as the co-signer, obtains the BIP-327 partial signature s, and checks
    s̃·G = R₁ + c̃·a₁·X₁   with  s̃ = (σ·s − b·Δ)·(1+b)⁻¹,  c̃ = σ·e·(1+b)⁻¹,
i.e. the two-nonce share verifies as a ONE-nonce Schnorr share whose nonce point R₁ does not depend on b.

Run:  python delta_pair.py [--rounds 1,2,...] [--N 1048576] [--sessions 2000]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(os.path.dirname(HERE), "experiments")
for p in (EXP, os.path.join(EXP, "d5"), HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import common as C  # noqa: E402  (numpy-vectorised R-round compression, self-tested vs hashlib)
import sha256_rounds as SR  # noqa: E402
import bip327 as M  # noqa: E402

RESULTS = os.path.join(HERE, "results")
os.makedirs(RESULTS, exist_ok=True)


# ---- the last block of the standard call -------------------------------------------------------
def last_block_words(msg_tail12: bytes = bytes(12), idx: int = 0, len_extra: int = 0,
                     total_len: int = 64 + 32 + 1 + 33 + 1 + 32 + 1 + 8 + 32 + 4 + 0 + 1) -> list[int]:
    """Words W₀..W₁₅ of the final block for the standard call (|m| = 32, extra_in absent):
    W₀..W₂ = m[20:32], W₃ = len(extra_in), W₄ = (idx, 0x80, 0, 0), W₅..W₁₃ = 0, W₁₄‖W₁₅ = 8·total_len."""
    assert total_len % 64 == 17, total_len            # 209 bytes after the tag block: index byte at 16
    W = [0] * 16
    W[0:3] = list(np.frombuffer(msg_tail12, dtype=">u4"))
    W[3] = len_extra
    W[4] = (idx << 24) | 0x00800000
    W[15] = 8 * total_len
    return W


def expand_offset(W, V):
    """XOR offset of the full schedule for a one-bit change in W₄ bit 24, *linear* part (no carries):
    not used for the probability, recorded only as the schedule weight of the input offset."""
    return None


# ---- Part A -------------------------------------------------------------------------------------
def part_a(rounds_list, N, seed=20261216):
    out = {}
    W = last_block_words()
    W2 = list(W)
    W2[4] ^= 0x01000000
    for R in rounds_list:
        V = C.Variant(rounds=R)
        rng = np.random.default_rng(seed + R)
        S = tuple(rng.integers(0, 2**32, size=N, dtype=np.uint64).astype(np.uint32) for _ in range(8))
        WB = [np.full(N, w, dtype=np.uint32) for w in W]
        WB2 = [np.full(N, w, dtype=np.uint32) for w in W2]
        with np.errstate(over="ignore"):
            o1 = np.stack(C.compress_generic(S, WB, V), axis=1)
            o2 = np.stack(C.compress_generic(S, WB2, V), axis=1)
        diff = (o2 - o1).astype(np.uint32)           # word-wise modular offset out₂ − out₁
        xor = (o2 ^ o1)
        # pack the 8-word offset (big-endian word order, as printed) into a void key and count
        keys = np.ascontiguousarray(diff).astype(">u4").view(np.dtype((np.void, 32))).ravel()
        vals, counts = np.unique(keys, return_counts=True)
        order = np.argsort(-counts)
        top = []
        for j in order[:3]:
            vec = tuple(int(x) for x in np.frombuffer(vals[j].tobytes(), dtype=">u4"))
            top.append({"offset_words": [f"{x:08x}" for x in vec], "count": int(counts[j]),
                        "p": int(counts[j]) / N})
        n_patterns = int(len(vals))
        xw = np.unpackbits(xor.view(np.uint8), axis=1)
        rec = {
            "rounds": R, "N": N, "distinct_offsets": n_patterns,
            "top": top,
            "mean_xor_weight": float(xw.sum(axis=1).mean()),
            "offset_words_nonzero_mean": float((diff != 0).sum(axis=1).mean()),
        }
        # exactness: if the top pattern has count == N the offset is deterministic
        rec["deterministic"] = bool(top[0]["count"] == N)
        out[R] = rec
        print(f"R={R:2d}: distinct={n_patterns:7d}  top p={top[0]['p']:.4f}  "
              f"offset={' '.join(top[0]['offset_words'])}  det={rec['deterministic']}", flush=True)
    return out


def scalar_candidates(vec_words):
    """All scalar candidates for k₂ − k₁ (mod n) implied by a word-wise modular offset of the two
    256-bit outputs.  A word-wise modular offset δ_i = out₂_i − out₁_i (mod 2³²) does not fix the
    integer difference of the two 256-bit outputs: word i either did not wrap (integer change δ_i) or
    wrapped (integer change δ_i − 2³²); each wrap pattern is a different integer, and the integer
    difference modulo 2²⁵⁶ is the same for all of them.  So the candidates are
        Σ_i (δ_i − ε_i·2³²)·2^{32(7−i)} mod n,   ε ∈ {0,1}^#nonzero-words
    (the two reductions mod n of the outputs add a multiple of n, which vanishes mod n).  Up to
    2⁸ = 256 candidates; the probability of a wrap in word i is δ_i/2³² (for δ_i ≠ 0), so the
    all-zero wrap pattern is the dominant one.  [Correction of the first draft, which allowed only a
    single whole-integer wrap; see archive/session-repos/e1-musig-theory Lemma 10.]"""
    nz = [i for i, w in enumerate(vec_words) if w & 0xFFFFFFFF]
    delta256 = sum((w & 0xFFFFFFFF) << (32 * (7 - i)) for i, w in enumerate(vec_words)) % 2**256
    cands = set()
    for mask in range(1 << len(nz)):
        v = delta256
        for b_, i in enumerate(nz):
            if mask >> b_ & 1:
                v -= 1 << (32 * (7 - i) + 32)
        cands.add(v % M.N)
    return delta256, sorted(cands, key=lambda c: (c != delta256 % M.N, c))


# ---- Part B + C: real BIP-327 with the R-round hash -----------------------------------------------
def make_parties(rng):
    sk1 = rng.randrange(1, M.N).to_bytes(32, "big")
    sk2 = rng.randrange(1, M.N).to_bytes(32, "big")
    pk1, pk2 = M.individual_pubkey(sk1), M.individual_pubkey(sk2)
    pubkeys = M.key_sort([pk1, pk2])
    aggpk = M.get_xonly_pubkey(M.key_agg(pubkeys))
    return sk1, sk2, pubkeys, aggpk


def part_bc(R, sessions, Nsessions=None, seed=7, msg_len=32, verify_collapse=True):
    """Run genuine NonceGen sessions at R rounds; count detector hits for the candidates of the Part-A
    top offset; on the first hits, complete the session and verify the one-nonce collapse equation."""
    M.set_hash(lambda data, R=R: SR.sha256_rounds(data, rounds=R))
    pyrng = __import__("random").Random(seed)
    sk1, sk2, pubkeys, aggpk = make_parties(pyrng)
    pk1, pk2 = M.individual_pubkey(sk1), M.individual_pubkey(sk2)
    a_top = part_a([R], N=1 << 16, seed=seed)[R]["top"][0]["offset_words"]
    vec = [int(x, 16) for x in a_top]
    delta256, cands = scalar_candidates(vec)
    hits = 0
    collapse_ok = 0
    collapse_checked = 0
    hit_examples = []
    t0 = time.time()
    for j in range(sessions):
        m = pyrng.randbytes(msg_len)
        secnonce, pubnonce = M.nonce_gen_internal(pyrng.randbytes(32), sk1, pk1, aggpk, m, None)
        R1 = M.cpoint(pubnonce[0:33])
        R2 = M.cpoint(pubnonce[33:66])
        found = None
        for d in cands:
            if M.point_add(R2, M.point_negate(R1)) == M.point_mul(M.G, d):
                found = d
                break
        if found is None:
            continue
        hits += 1
        if len(hit_examples) < 3:
            hit_examples.append({"session": j, "delta_mod_n": hex(found), "msg": m.hex()})
        if verify_collapse and collapse_checked < 5:
            # adversary (signer 2) completes the session as an honest co-signer would, then checks
            # that the victim's share is a one-nonce share with nonce point R₁
            _, pub2 = M.nonce_gen_internal(pyrng.randbytes(32), sk2, pk2, aggpk, m, None)
            pns = [pubnonce, pub2] if pubkeys[0] == pk1 else [pub2, pubnonce]
            aggnonce = M.nonce_agg(pns)
            Q, gacc, tacc, b, Rfin, e = M.get_session_values(aggnonce, pubkeys, [], [], m)
            s = M.sign(bytearray(secnonce), sk1, aggnonce, pubkeys, [], [], m)
            assert M.partial_sig_verify_internal(s, pubnonce, pk1, aggnonce, pubkeys, [], [], m)
            sigma = 1 if M.has_even_y(Rfin) else M.N - 1
            inv = pow(1 + b, -1, M.N)
            s_tilde = (sigma * int.from_bytes(s, "big") - b * found) * inv % M.N
            c_tilde = sigma * e % M.N * inv % M.N
            a1 = M.key_agg_coeff(pubkeys, pk1)
            X1 = M.cpoint(pk1)
            g = 1 if M.has_even_y(Q) else M.N - 1            # PartialSigVerifyInternal's g' = g·gacc
            gp = g * gacc % M.N
            lhs = M.point_mul(M.G, s_tilde)
            rhs = M.point_add(R1, M.point_mul(X1, c_tilde * a1 % M.N * gp % M.N))
            collapse_checked += 1
            collapse_ok += int(lhs == rhs)
    M.set_hash(lambda data: __import__("hashlib").sha256(data).digest())
    return {
        "rounds": R, "sessions": sessions, "hits": hits, "p_empirical": hits / sessions,
        "delta256_hex": f"{delta256:064x}", "candidates_mod_n": [hex(c) for c in cands],
        "collapse_checked": collapse_checked, "collapse_ok": collapse_ok,
        "hit_examples": hit_examples, "seconds": round(time.time() - t0, 1),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", default="1,2,3,4,5,6,7,8,10,12,16")
    ap.add_argument("--N", type=int, default=1 << 22, help="uniform states per R for Part A (R <= 8)")
    ap.add_argument("--N-high", type=int, default=1 << 20, help="uniform states per R for Part A (R > 8)")
    ap.add_argument("--sessions", type=int, default=1 << 14, help="genuine NonceGen sessions per R for Part B/C")
    ap.add_argument("--max-sig-rounds", type=int, default=6)
    ap.add_argument("--out", default=os.path.join(RESULTS, "delta_pair.json"))
    args = ap.parse_args()
    rl = [int(x) for x in args.rounds.split(",")]
    res = {"layout": {"index_bit": "W₄ bit 24 (standard call: pk33, aggpk32, m32, extra_in absent)",
                      "last_block_words": [f"{w:08x}" for w in last_block_words()]}}
    t0 = time.time()
    res["part_a_word_offsets"] = {}
    for R in rl:
        N = args.N if R <= 8 else args.N_high
        res["part_a_word_offsets"][str(R)] = part_a([R], N=N)[R]
    print(f"part A done in {time.time()-t0:.0f}s", flush=True)
    # Part B/C: genuine NonceGen sessions at the real construction
    res["part_bc_signature_level"] = {}
    for R in rl:
        if R > args.max_sig_rounds:
            continue
        rec = part_bc(R, args.sessions if R >= 6 else 500)
        res["part_bc_signature_level"][str(R)] = rec
        print(f"R={R}: sessions={rec['sessions']} hits={rec['hits']} p_emp={rec['p_empirical']:.5f} "
              f"collapse {rec['collapse_ok']}/{rec['collapse_checked']}  ({rec['seconds']}s)", flush=True)
    with open(args.out, "w") as f:
        json.dump(res, f, indent=1)
    print("wrote", args.out)
