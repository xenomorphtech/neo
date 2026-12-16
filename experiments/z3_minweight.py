"""Minimum differential weight of the tagged nonce hash's compression (Z3, bit-vectors).

For a single-bit flip e_i of the masked key t, define
    w_min(R, i) = min over t of popcount( F_R(t ⊕ e_i) ⊕ F_R(t) ),
the smallest number of output bits an adversary can make change with one input-bit flip.
Z3 decides "exists t with weight ≤ k" (SAT gives a witness) and "weight ≤ k is impossible"
(UNSAT proves w_min > k).  A doubling/bisection search brackets w_min per input bit.

This is the structural quantity the empirical SAC test cannot see: SAC measures the *average*
flip probability (≈ 1/2 from R ≈ 8 on), whereas w_min measures the worst case an adversary can
target.  For the real function (R = 64) the solver does not scale; the reduced-round curve shows
how w_min grows with R and where the worst case reaches the birthday-free regime.
"""
from __future__ import annotations

import json
import os
import sys
import time

from z3 import BitVec, BitVecVal, If, Solver, Sum, unsat, sat, unknown

import sha256_rounds as SR
from z3_structure import TAG, PAD, P_BYTES, z3_hash, z3_bits, py_hash, state_bits

HERE = os.path.dirname(os.path.abspath(__file__))


def min_weight_query(R, i, k, timeout_ms):
    """Return 'sat' (witness), 'unsat' (w_min > k) or 'unknown', plus the witness t."""
    tw = [BitVec(f"t{j}", 32) for j in range(8)]
    base = z3_bits(z3_hash(R, tw))
    tw2 = list(tw)
    tw2[i // 32] = tw2[i // 32] ^ BitVecVal(1 << (31 - (i % 32)), 32)
    flipped = z3_bits(z3_hash(R, tw2))
    diffs = [If(base[b] == flipped[b], BitVecVal(0, 16), BitVecVal(1, 16)) for b in range(256)]
    s = Solver()
    s.set("timeout", timeout_ms)
    s.add(Sum(diffs) <= BitVecVal(k, 16))
    r = s.check()
    if r == sat:
        m = s.model()
        t = b"".join(m.eval(w, model_completion=True).as_long().to_bytes(4, "big") for w in tw)
        return "sat", t.hex()
    return (str(r), None)


def bracket(R, i, timeout_ms, hi=256):
    """Smallest k with a witness; UNSAT below it proves w_min > k-1."""
    lo_proved = -1          # w_min > lo_proved
    best_witness = None
    k = 0
    while k < hi:
        r, w = min_weight_query(R, i, k, timeout_ms)
        if r == "sat":
            return {"witness_weight": k, "witness_t": w, "proved_greater_than": lo_proved}
        if r == "unsat":
            lo_proved = k
            k = k + 1 if k < 2 else min(2 * k, hi - 1)
        else:
            return {"witness_weight": None, "proved_greater_than": lo_proved, "unknown_at": k}
    return {"witness_weight": None, "proved_greater_than": lo_proved, "unknown_at": None}


def main():
    rounds_list = [int(x) for x in os.environ.get("ROUNDS", "1,2,3,4,6,8").split(",")]
    timeout_ms = int(os.environ.get("Z3_TIMEOUT_MS", "20000"))
    bits = [int(x) for x in os.environ.get("BITS", "0,1,31,32,64,128,255").split(",")]
    out = {}
    for R in rounds_list:
        out[R] = {}
        t0 = time.time()
        for i in bits:
            res = bracket(R, i, timeout_ms)
            out[R][i] = res
            print(f"R={R} input bit {i:3d}: witness weight {res['witness_weight']}, "
                  f"proved w_min > {res['proved_greater_than']}  ({time.time()-t0:.1f}s)", flush=True)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "z3_minweight.json"), "w") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
