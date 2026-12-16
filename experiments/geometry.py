"""Structural geometry of the SHA-256 *shape* as used by the BIP-340 tagged hashes.

The tagged hash is Merkle-Damgard with Davies-Meyer compression and a public, non-standard IV:
the state S1 after the public tag block.  Whatever a "hash-level" weakness is, it must show up
as a relation among these public constants or in the way the compression mixes the block
`t ‖ P` (key words in rounds 0-7, pubkey words in rounds 8-15, message from block 2 on).

Exact checks (no sampling error):
  G1  relations among the public states H0, S1(aux), S1(nonce), S1(challenge): equality, XOR weight,
      bit-rotation relations S1_x = rot_k(S1_y), cyclic word-shift + uniform word-rotation relations,
      constant XOR relations, low-weight feedforward outputs C(H0, tag) ⊕ H0.
  G2  Davies-Meyer fixed points of the tag blocks on any of the public states; reused public
      constants (round constants K_t, IV words) appearing inside a state; repeated words.
  G3  reach geometry of block 1: for R rounds, which output state words depend on which key words
      t_j (random sampling for dependence, which is decisive when a dependence exists; absence is
      certified separately by Z3 for R ≤ 4 and follows from the schedule for all R).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random

import sha256_rounds as SR

HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(7)


def rotl32(x, k):
    k %= 32
    return ((x << k) | (x >> (32 - k))) & 0xFFFFFFFF


def words_of(block):
    return [int.from_bytes(block[i:i + 4], "big") for i in range(0, len(block), 4)]


def popcount(x):
    return bin(x).count("1")


def state_popcount(s):
    return sum(popcount(w) for w in s)


TAGS = {name: hashlib.sha256(f"BIP0340/{name}".encode()).digest() * 2 for name in ("aux", "nonce", "challenge")}
STATES = {"H0": list(SR.H0)}
for name, blk in TAGS.items():
    STATES[f"S1_{name}"] = list(SR.compress(SR.H0, blk, 64))

report = {"G1": {}, "G2": {}, "G3": {}}

# ---------------------------------------------------------------- G1 relations among public states
names = list(STATES)
g1 = {}
for i, a in enumerate(names):
    for b in names[i + 1:]:
        sa, sb = STATES[a], STATES[b]
        diff = [x ^ y for x, y in zip(sa, sb)]
        rec = {
            "xor_weight_total": sum(popcount(w) for w in diff),
            "xor_weight_per_word": [popcount(w) for w in diff],
            "equal_words": [k for k in range(8) if sa[k] == sb[k]],
            "xor_constant_across_words": len(set(diff)) == 1,
            "hamming_distance_in_words": sum(1 for w in diff if w != 0),
        }
        # bit-rotation relations of the whole 256-bit state (as a big-endian integer)
        A = int.from_bytes(b"".join(w.to_bytes(4, "big") for w in sa), "big")
        B = int.from_bytes(b"".join(w.to_bytes(4, "big") for w in sb), "big")
        mask = (1 << 256) - 1
        best = min((popcount((((A << k) | (A >> (256 - k))) & mask) ^ B), k) for k in range(256))
        rec["min_weight_over_bit_rotations"] = {"weight": best[0], "k": best[1],
                                                 "expected_random": 128}
        # cyclic word shift + uniform per-word rotation
        bestw = (10**9, None)
        for shift in range(8):
            for rot in range(32):
                w = sum(popcount(rotl32(sa[(j + shift) % 8], rot) ^ sb[j]) for j in range(8))
                if w < bestw[0]:
                    bestw = (w, (shift, rot))
        rec["min_weight_over_cyclic_word_shift_and_rotation"] = {"weight": bestw[0], "params": bestw[1],
                                                                  "expected_random": 128}
        # feedforward anomaly: is S1_b close to S1_a ⊕ const?  (xor_constant_across_words covers exact;
        # weight of (S1_a ⊕ S1_b ⊕ median word) as a soft check)
        g1[f"{a}~{b}"] = rec
# feedforward outputs before adding the previous state (low weight would be an anomaly)
for name, blk in TAGS.items():
    E = SR.compress(SR.H0, blk, 64)
    fw = [e ^ h for e, h in zip(E, SR.H0)]   # = E_tag(H0)  (the block-cipher output)
    g1[f"feedforward_{name}"] = {"weight": state_popcount(fw), "expected_random": 128,
                                 "zero_words": [k for k in range(8) if fw[k] == 0]}
report["G1"] = g1

# ---------------------------------------------------------------- G2 fixed points / reused constants / repeats
g2 = {}
for name, blk in TAGS.items():
    for sname, s in STATES.items():
        out = SR.compress(s, blk, 64)
        if list(out) == s:
            g2.setdefault("davies_meyer_fixed_points", []).append({"tag": name, "state": sname})
allK = set(SR.K)
allIV = set(SR.H0)
for sname, s in STATES.items():
    for k, w in enumerate(s):
        if w in allK:
            g2.setdefault("words_equal_to_round_constants", []).append({"state": sname, "word": k})
        if w in allIV and sname != "H0":
            g2.setdefault("words_equal_to_IV_words", []).append({"state": sname, "word": k})
    g2.setdefault("repeated_words", {}).setdefault(sname, []).extend(
        [k for k in range(8) if s.count(s[k]) > 1])
    g2.setdefault("word_popcounts", {})[sname] = [popcount(w) for w in s]
report["G2"] = {"anomalies": g2 or "none",
                "details": g2}

# ---------------------------------------------------------------- G3 reach geometry of block 1
P = words_of(bytes.fromhex("F9308A019258C31049344F85F89D5229B531C845836F99B08601F113BCE036F9"))
S1 = STATES["S1_nonce"]


P_BYTES = bytes.fromhex("F9308A019258C31049344F85F89D5229B531C845836F99B08601F113BCE036F9")


def block1_state(R, t_words):
    block = b"".join(int(x).to_bytes(4, "big") for x in t_words) + P_BYTES
    return list(SR.compress(S1, block, R))


g3 = {}
for R in range(1, 9):
    table = [[0] * 8 for _ in range(8)]   # table[i][j] = 1 if output word i depends on key word j
    samples = [[random.getrandbits(32) for _ in range(8)] for _ in range(200)]
    outs = [block1_state(R, t) for t in samples]
    for j in range(8):
        for t, out in zip(samples, outs):
            t2 = list(t)
            t2[j] = random.getrandbits(32)
            out2 = block1_state(R, t2)
            for i in range(8):
                if out2[i] != out[i]:
                    table[i][j] = 1
    g3[R] = {"depends": table,
             "inert_key_words_by_schedule": [j for j in range(8) if j >= R]}
report["G3"] = g3

os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
with open(os.path.join(HERE, "results", "geometry.json"), "w") as f:
    json.dump(report, f, indent=1, default=str)

# ---------------------------------------------------------------- printed summary
print("G1 relations among public states (expected XOR weight for unrelated states: 128)")
for k, v in g1.items():
    if k.startswith("feedforward"):
        print(f"  {k}: weight {v['weight']}, zero words {v['zero_words']}")
    else:
        print(f"  {k}: xor weight {v['xor_weight_total']}, equal words {v['equal_words']}, "
              f"min over rotations {v['min_weight_over_bit_rotations']['weight']} (k={v['min_weight_over_bit_rotations']['k']}), "
              f"min over word-shift+rot {v['min_weight_over_cyclic_word_shift_and_rotation']['weight']}")
print("G2 anomalies:", report["G2"]["anomalies"] if report["G2"]["anomalies"] != "none" else "none")
print("G3 reach geometry (rows = output words a..h, cols = key words t0..t7; 1 = depends):")
for R in range(1, 9):
    print(f"  R={R}: inert by schedule {g3[R]['inert_key_words_by_schedule']}")
    for row in g3[R]["depends"]:
        print("       ", "".join(map(str, row)))
