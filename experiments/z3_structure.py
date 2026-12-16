"""Z3 symbolic analysis of the tagged nonce hash's compression data path.

For message m = "" the nonce hash is SHA256 over three blocks:
    block 0 = tag_nonce (public constant), block 1 = t ‖ P (masked key ‖ pubkey), block 2 = padding.
With R rounds per compression (R = 64 is the real function) the state after block 0 is a
concrete constant S1; block 1 is symbolic in the 256 bits of t; block 2 is concrete.

Per output bit b (function f_b of the 256 bits of t) we determine:
  (a) affinity   : affine iff f(t1)^f(t2)^f(t3)^f(t1^t2^t3) = 0 for all t1,t2,t3.
                   A random triple refutes affinity (Python); Z3 UNSAT proves it.
  (b) dependency : f_b takes both values.  Random pair refutes constancy; Z3 UNSAT proves it.
Per input bit i we determine:
  (c) diffusion  : whether some t leaves some output bit unflipped under the single-bit flip e_i.
                   Random t refutes full diffusion; Z3 UNSAT proves "every output bit flips for every t".
The Z3 encoding is checked against the pure-Python implementation on concrete inputs first.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import time

from z3 import BitVec, BitVecVal, Extract, Or, Solver, unsat, sat, unknown, simplify

import sha256_rounds as SR

HERE = os.path.dirname(os.path.abspath(__file__))
MASK = 0xFFFFFFFF
random.seed(20261216)
TIMEOUT_MS = 60000


def new_solver():
    s = Solver()
    s.set("timeout", TIMEOUT_MS)
    return s


# ----------------------------------------------------------------------------- pure Python model
P_BYTES = bytes.fromhex("F9308A019258C31049344F85F89D5229B531C845836F99B08601F113BCE036F9")
TAG = hashlib.sha256(b"BIP0340/nonce").digest() * 2          # 64 bytes = one block
PAD = b"\x80" + b"\x00" * 55 + (1024).to_bytes(8, "big")        # payload 128 bytes -> 1024 bits


def py_hash(rounds: int, t: bytes) -> list[int]:
    """Final state (8 words) of the R-round tagged nonce hash for m = "" and fixed P."""
    S1 = SR.compress(SR.H0, TAG, rounds)
    S2 = SR.compress(S1, t + P_BYTES, rounds)
    return list(SR.compress(S2, PAD, rounds))


def state_bits(state) -> list[int]:
    return [(w >> i) & 1 for w in state for i in range(31, -1, -1)]


# ----------------------------------------------------------------------------- Z3 model
def z3_compress(state, block_words, rounds):
    w = [BitVecVal(x, 32) if isinstance(x, int) else x for x in block_words]
    for t in range(16, 64):
        from z3 import RotateRight
        s0 = RotateRight(w[t - 15], 7) ^ RotateRight(w[t - 15], 18) ^ (w[t - 15] >> 3)
        s1 = RotateRight(w[t - 2], 17) ^ RotateRight(w[t - 2], 19) ^ (w[t - 2] >> 10)
        w.append(w[t - 16] + s0 + w[t - 7] + s1)
    a, b, c, d, e, f, g, h = [BitVecVal(x, 32) if isinstance(x, int) else x for x in state]
    from z3 import RotateRight
    for t in range(rounds):
        S1 = RotateRight(e, 6) ^ RotateRight(e, 11) ^ RotateRight(e, 25)
        ch = (e & f) ^ (~e & g)
        t1 = h + S1 + ch + SR.K[t] + w[t]
        S0 = RotateRight(a, 2) ^ RotateRight(a, 13) ^ RotateRight(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = S0 + maj
        h, g, f, e, d, c, b, a = g, f, e, d + t1, c, b, a, t1 + t2
    return [a + state[0], b + state[1], c + state[2], d + state[3],
            e + state[4], f + state[5], g + state[6], h + state[7]]


def z3_hash(rounds: int, t_words):
    S1 = SR.compress(SR.H0, TAG, rounds)
    S2 = z3_compress(S1, list(t_words) + [int.from_bytes(P_BYTES[i:i + 4], "big") for i in range(0, 32, 4)], rounds)
    return z3_compress(S2, [int.from_bytes(PAD[i:i + 4], "big") for i in range(0, 64, 4)], rounds)


def z3_bits(state):
    return [Extract(i, i, w) for w in state for i in range(31, -1, -1)]


def words_of(t: bytes):
    return [int.from_bytes(t[i:i + 4], "big") for i in range(0, 32, 4)]


def check_encoding(rounds: int) -> bool:
    """The Z3 model, simplified on concrete inputs, must equal the Python model."""
    for _ in range(3):
        t = random.randbytes(32)
        got = [simplify(w).as_long() for w in z3_hash(rounds, [BitVecVal(x, 32) for x in words_of(t)])]
        if got != py_hash(rounds, t):
            return False
    return True


# ----------------------------------------------------------------------------- analyses
def analyse_rounds(R: int, timeout_ms: int, n_rand: int = 300):
    global TIMEOUT_MS
    TIMEOUT_MS = timeout_ms
    res = {"rounds": R}
    # random-sample classifications (cheap)
    samples = [random.randbytes(32) for _ in range(n_rand)]
    evals = [state_bits(py_hash(R, t)) for t in samples]
    zeros = [BitVecVal(0, 32) for _ in range(8)]
    f0 = state_bits(py_hash(R, bytes(32)))
    # dependency (random)
    const_candidates = [b for b in range(256) if all(e[b] == f0[b] for e in evals)]
    # affinity (random triples)
    aff_candidates = []
    witnesses_nonaff = {}
    for b in range(256):
        if b in const_candidates:
            continue
        ok = True
        for _ in range(n_rand // 3):
            x, y, z = (samples[random.randrange(n_rand)] for _ in range(3))
            xyz = bytes(a ^ c ^ d for a, c, d in zip(x, y, z))
            v = (state_bits(py_hash(R, x))[b] ^ state_bits(py_hash(R, y))[b]
                 ^ state_bits(py_hash(R, z))[b] ^ state_bits(py_hash(R, xyz))[b])
            if v == 1:
                ok = False
                witnesses_nonaff[b] = [x.hex(), y.hex(), z.hex()]
                break
        if ok:
            aff_candidates.append(b)
    res["random_search"] = {"constant_candidates": const_candidates, "affine_candidates": aff_candidates,
                            "non_affine_witnessed": len(witnesses_nonaff)}
    # Z3 certificates
    t0 = time.time()
    tw = [BitVec(f"t{j}", 32) for j in range(8)]
    a_ = [BitVec(f"a{j}", 32) for j in range(8)]
    b_ = [BitVec(f"b{j}", 32) for j in range(8)]
    c_ = [BitVec(f"c{j}", 32) for j in range(8)]
    fb = z3_bits(z3_hash(R, tw))
    proved_const, proved_affine, unknown_c, unknown_a = [], [], [], []
    for b in const_candidates:
        s = new_solver()
        s.add(fb[b] != z3_bits(z3_hash(R, a_))[b])
        r = s.check()
        (proved_const if r == unsat else unknown_c).append(b)
    ga, gb, gc, gabc = z3_bits(z3_hash(R, a_)), z3_bits(z3_hash(R, b_)), z3_bits(z3_hash(R, c_)), \
        z3_bits(z3_hash(R, [a_[j] ^ b_[j] ^ c_[j] for j in range(8)]))
    for b in aff_candidates:
        s = new_solver()
        s.add((ga[b] ^ gb[b] ^ gc[b] ^ gabc[b]) == BitVecVal(1, 1))
        r = s.check()
        (proved_affine if r == unsat else unknown_a).append(b)
    res["z3"] = {"proved_constant": proved_const, "unknown_constant": unknown_c,
                 "proved_affine": proved_affine, "unknown_affine": unknown_a,
                 "seconds": round(time.time() - t0, 1)}
    return res


def diffusion(R: int, timeout_ms: int, n_rand: int = 400, max_bits: int | None = None):
    global TIMEOUT_MS
    TIMEOUT_MS = timeout_ms
    imperfect, proved, unknowns = [], [], []
    t0 = time.time()
    bits = range(256) if max_bits is None else range(max_bits)
    base_samples = [random.randbytes(32) for _ in range(n_rand)]
    for i in bits:
        byte, bit = i // 8, 7 - (i % 8)
        found = None
        for t in base_samples:
            t2 = bytearray(t)
            t2[byte] ^= 1 << bit
            d = [x ^ y for x, y in zip(state_bits(py_hash(R, t)), state_bits(py_hash(R, bytes(t2))))]
            if 0 in d:
                found = t.hex()
                break
        if found is not None:
            imperfect.append({"input_bit": i, "witness_t": found})
            continue
        tw = [BitVec(f"t{j}", 32) for j in range(8)]
        base = z3_bits(z3_hash(R, tw))
        tw2 = list(tw)
        tw2[i // 32] = tw2[i // 32] ^ BitVecVal(1 << (31 - (i % 32)), 32)
        flipped = z3_bits(z3_hash(R, tw2))
        s = new_solver()
        s.add(Or([base[b] == flipped[b] for b in range(256)]))
        r = s.check()
        (proved if r == unsat else unknowns).append(i)
    return {"rounds": R, "imperfect": imperfect, "proved_full_diffusion": proved,
            "unknown": unknowns, "seconds": round(time.time() - t0, 1)}


def main():
    rounds_list = [int(x) for x in os.environ.get("ROUNDS", "1,2,3,4").split(",")]
    timeout_ms = int(os.environ.get("Z3_TIMEOUT_MS", "60000"))
    do_diff = os.environ.get("DIFFUSION", "1") == "1"
    out = {"encoding_check": {}, "structure": [], "diffusion": []}
    for R in rounds_list:
        ok = check_encoding(R)
        out["encoding_check"][R] = ok
        print(f"R={R}: Z3 encoding matches Python model: {ok}", flush=True)
        if not ok:
            continue
        r = analyse_rounds(R, timeout_ms)
        out["structure"].append(r)
        z = r["z3"]
        print(f"R={R}: constant output bits: {len(z['proved_constant'])} proved, {len(z['unknown_constant'])} unknown; "
              f"affine (non-constant) output bits: {len(z['proved_affine'])} proved, {len(z['unknown_affine'])} unknown; "
              f"non-affine witnessed: {r['random_search']['non_affine_witnessed']}  ({z['seconds']}s)", flush=True)
        if do_diff:
            d = diffusion(R, timeout_ms)
            out["diffusion"].append(d)
            print(f"R={R}: diffusion: {len(d['imperfect'])} input bits with imperfect avalanche (witnesses), "
                  f"{len(d['proved_full_diffusion'])} proved full, {len(d['unknown'])} unknown  ({d['seconds']}s)", flush=True)
            if not d["imperfect"] and not d["unknown"]:
                break
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "z3_structure.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
