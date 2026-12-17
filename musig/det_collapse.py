"""Item 7 — the alternative BIP-327 nonce derivations keep the one-bit structure.

DeterministicSign:  k_i = int(hash_MuSig/deterministic/nonce(sk' ‖ aggothernonce ‖ aggpk ‖ bytes(8,len m) ‖ m
                                      ‖ bytes(1, i−1))) mod n,   i = 1, 2
   → the same one-bit pair; the input is longer (aggothernonce is 66 bytes), so the index byte lands at
   byte 234 = block 3, word 10, bit 8 (instead of block 3, word 4, bit 24): the deterministic-offset regime
   lasts to R = 11 instead of R = 5.  `aggothernonce` is attacker-supplied (untrusted); that moves the
   public block words but, by the bijection argument, not the offset distribution over the uniform secret.

CounterNonceGen: the BIP's modification replaces rand' by a counter and *requires* sk; the input
format (hence the one-bit pair at W₄ bit 24) is NonceGen's unchanged — same geometry, same collapse.

Here: genuine `deterministic_sign` (bip327.py, official vectors at SHA-256) with the adversary choosing
`aggothernonce`, at R rounds; the detector on the predicted offset at (10, 8); the collapse equation on
the genuine share.

Run: python det_collapse.py --rounds 5,11
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bip327 as M  # noqa: E402
import sha256_rounds as SR  # noqa: E402
from delta_pair import scalar_candidates  # noqa: E402
from floors import analyse, offsets_fast  # noqa: E402

RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
DET_POSITION = (10, 8)        # word, bit of the index byte in the last block (see docstring)


def det_index_position():
    """Exact: block/word/bit of the index byte of hash_MuSig/deterministic/nonce for |m| = 32."""
    total = 64 + 32 + 66 + 32 + 8 + 32 + 1          # tag ‖ sk' ‖ aggothernonce ‖ aggpk ‖ len ‖ m ‖ idx
    blk, off = divmod(total - 1, 64)
    w, b = divmod(off, 4)
    return blk, off, w, 8 * (3 - b) + 0             # idx ∈ {0,1}: bit 0 of the byte


def run(R, sessions, seed=11):
    M.set_hash(lambda data, R=R: SR.sha256_rounds(data, rounds=R))
    rng = random.Random(seed)
    sk1 = rng.randrange(1, M.N).to_bytes(32, "big")
    sk2 = rng.randrange(1, M.N).to_bytes(32, "big")
    pk1, pk2 = M.individual_pubkey(sk1), M.individual_pubkey(sk2)
    pubkeys = M.key_sort([pk1, pk2])
    aggpk = M.get_xonly_pubkey(M.key_agg(pubkeys))
    # predicted offset from the uniform-secret-state model at the DeterministicSign position
    keys, words = offsets_fast(DET_POSITION[0], DET_POSITION[1], R, 1 << 18, seed, True)
    rec = analyse(keys, words, 1 << 18)
    vec = [int(x, 16) for x in rec["top1_offset_words"]]
    _, cands = scalar_candidates(vec)
    Q = M.key_agg(pubkeys)[0]
    gacc = 1
    g = 1 if M.has_even_y(Q) else M.N - 1
    gp = g * gacc % M.N
    a1 = M.key_agg_coeff(pubkeys, pk1)
    X1 = M.cpoint(pk1)
    hits, checked, ok = 0, 0, 0
    for j in range(sessions):
        m = rng.randbytes(32)
        _, other = M.nonce_gen_internal(rng.randbytes(32), sk2, pk2, aggpk, m, None)   # adversary's nonce
        aggother = M.nonce_agg([other])
        pubnonce, psig = M.deterministic_sign(sk1, aggother, pubkeys, [], [], m, None)
        D1 = M.cpoint(pubnonce[0:33])
        D2 = M.cpoint(pubnonce[33:66])
        found = None
        for d in cands:
            if M.point_add(D2, M.point_negate(D1)) == M.point_mul(M.G, d):
                found = d
                break
        if found is None:
            continue
        hits += 1
        if checked < 5:
            aggnonce = M.nonce_agg([pubnonce, aggother] if pubkeys[0] == pk1 else [aggother, pubnonce])
            _, _, _, b, Rfin, e = M.get_session_values(aggnonce, pubkeys, [], [], m)
            sigma = 1 if M.has_even_y(Rfin) else M.N - 1
            inv = pow(1 + b, -1, M.N)
            st = (sigma * int.from_bytes(psig, "big") - b * found) * inv % M.N
            ct = sigma * e % M.N * inv % M.N
            ok += int(M.point_mul(M.G, st) == M.point_add(D1, M.point_mul(X1, ct * a1 % M.N * gp % M.N)))
            checked += 1
    M.set_hash(lambda data: hashlib.sha256(data).digest())
    return {"rounds": R, "sessions": sessions, "hits": hits, "p_empirical": hits / sessions,
            "model_top1_p": rec["top1_p"], "model_top1_offset": rec["top1_offset_words"],
            "collapse_ok": ok, "collapse_checked": checked}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", default="5,10,11,12")
    ap.add_argument("--sessions", type=int, default=400)
    args = ap.parse_args()
    blk, off, w, bit = det_index_position()
    out = {"index_byte": {"block": blk, "offset": off, "word": w, "bit": bit}, "cells": []}
    print(f"DeterministicSign index byte: block {blk}, offset {off}, W{w} bit {bit}")
    for R in [int(x) for x in args.rounds.split(",")]:
        r = run(R, args.sessions)
        out["cells"].append(r)
        print(f"R={R:2d}: sessions={r['sessions']} hits={r['hits']} p_emp={r['p_empirical']:.4f} "
              f"(model top-1 {r['model_top1_p']:.3g}) collapse {r['collapse_ok']}/{r['collapse_checked']}")
    with open(os.path.join(RESULTS, "det_collapse.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("wrote", os.path.join(RESULTS, "det_collapse.json"))
