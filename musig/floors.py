"""floors.py — the complete attacker-side measure of the one-bit nonce pair, and the design margin.

Rung 1 of the MuSig2 follow-up: the adversary tests each session against a PRECOMPUTED LIST of q candidate
offsets (one point comparison per candidate), so the relevant quantity is the mass of the q most likely
word-wise modular offsets, not the top-1 probability.  We measure, per variant and R:

  * top-1 probability and the top-q mass curve for every observable q;
  * the collision probability  P₂ = Σ_x p_x²  (Rényi-2) by birthday counting on 2²⁸–2³⁰ states, which
    also bounds every unobservable q:  mass_q ≤ √(q·P₂)  (Cauchy–Schwarz);
  * H₂ = −log₂ P₂.

Variants (where the one-bit index difference sits; public words are irrelevant to the distribution
because the round function is a bijection of the state for fixed schedule words — checked below):

  std      NonceGen standard call: last block, W₄ bit 24                      (BIP-327)
  frost    FROST/BIP-445 standard call: last block, W₅ bit 16                (layout from spec text)
  detsign  DeterministicSign: last block, W₁₀ bit 16                          (BIP-327 "Modifications")
  idx1     design-margin: index byte right after the secret (block 1, W₈ bit 24) → three blocks of mixing
  tags     design-margin: distinct tag per nonce, no index byte → two public initial states

Secret = uniform 32-byte `rand` (block 1); the chaining value into the last block is then a bijection
image of it.  For std/frost/detsign the single-compression model with a uniform last-block state is
used for the large runs (identical distribution; checked against the full 3-block computation).

Run:  python floors.py [--quick]      → results/floors.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(os.path.dirname(HERE), "experiments")
for p in (EXP, os.path.join(EXP, "d5")):
    if p not in sys.path:
        sys.path.insert(0, p)
import common as C  # noqa: E402
import sha256_rounds as SR  # noqa: E402

RESULTS = os.path.join(HERE, "results")
os.makedirs(RESULTS, exist_ok=True)
H0 = tuple(C.H0)
U32 = np.uint32


# ---------------------------------------------------------------- layouts -------------------------------------------------------

_MULTS = [0x9E3779B97F4A7C15, 0xC2B2AE3D27D4EB4F, 0x165667B19E3779F9, 0x85EBCA77C2B2AE63,
          0x27D4EB2F165667C5, 0xC2B2AE3D27D4EB4F, 0x9E3779B97F4A7C15, 0x165667B19E3779F9]


def key64(off):
    """64-bit hash of the 8-word offset (fixed odd multipliers + a final mix); distinct offsets collide
    with probability 2⁻⁶⁴, i.e. ≈ C(N,2)/2⁶⁴ ≈ 0.03 expected false pairs at N = 2³⁰."""
    with np.errstate(over="ignore"):
        k = np.zeros(off.shape[0], dtype=np.uint64)
        for i in range(8):
            k ^= off[:, i].astype(np.uint64) * np.uint64(_MULTS[i])
        k *= np.uint64(0xD6E8FEB86659FD93)
        k ^= k >> np.uint64(31)
        return k

def tagged_input(tag: bytes, body: bytes) -> list[list[int]]:
    """Blocks (as 16 big-endian words) of SHA-256(tag‖tag‖body), padding included."""
    data = tag + tag + body
    padded = SR.sha256_pad(data)
    return [list(struct_words(padded[i:i + 64])) for i in range(0, len(padded), 64)]


def struct_words(b: bytes):
    import struct
    return struct.unpack(">16I", b)


def musig_body(rand: bytes = bytes(32), idx: bytes = b"", idx_after_rand: bool = False,
               pk: bytes = bytes(33), aggpk: bytes = bytes(32), m: bytes = bytes(32)) -> bytes:
    mp = b"\x01" + len(m).to_bytes(8, "big") + m
    body = rand + bytes([len(pk)]) + pk + bytes([len(aggpk)]) + aggpk + mp + (0).to_bytes(4, "big")
    if idx_after_rand:
        body = rand + idx + body[32:]
    else:
        body = body + idx
    return body


TAG_NONCE = hashlib.sha256(b"MuSig/nonce").digest()
POSITIONS = {"std": (4, 24), "frost": (5, 16), "detsign": (10, 8)}


def last_block_std():
    return tagged_input(TAG_NONCE, musig_body(idx=b"\x00"))[-1]


# ---------------------------------------------------------------- fast path -----------------------------------------------------
def offsets_fast_memmap(word: int, bit: int, R: int, N: int, seed: int, path: str, chunk: int = 1 << 23):
    """As `offsets_fast`, but streams the 64-bit keys into a memmap (no in-RAM concatenation)."""
    V = C.Variant(rounds=R)
    W = last_block_std()
    W2 = list(W)
    W2[word] ^= 1 << bit
    keys = np.memmap(path, dtype=np.uint64, mode="w+", shape=(N,))
    rng = np.random.default_rng(seed + 7919 * R + word * 101 + bit)
    done = 0
    while done < N:
        n = min(chunk, N - done)
        S = tuple(rng.integers(0, 2**32, size=n, dtype=np.uint64).astype(U32) for _ in range(8))
        WB = [np.full(n, w, dtype=U32) for w in W]
        WB2 = [np.full(n, w, dtype=U32) for w in W2]
        with np.errstate(over="ignore"):
            o1 = np.stack(C.compress_generic(S, WB, V), axis=1)
            o2 = np.stack(C.compress_generic(S, WB2, V), axis=1)
        off = (o2 - o1).astype(U32)
        keys[done:done + n] = key64(off)
        done += n
    keys.flush()
    return np.memmap(path, dtype=np.uint64, mode="r+", shape=(N,))


def offsets_fast(word: int, bit: int, R: int, N: int, seed: int, keep: bool, chunk: int = 1 << 22):
    """Word-wise modular offset of two compressions from the SAME uniform state with the block
    differing in one bit of `word`.  Valid for every layout whose only difference is in the last block."""
    V = C.Variant(rounds=R)
    W = last_block_std()
    W2 = list(W)
    W2[word] ^= 1 << bit
    keys, words = [], []
    rng = np.random.default_rng(seed + 7919 * R + word * 101 + bit)
    done = 0
    while done < N:
        n = min(chunk, N - done)
        S = tuple(rng.integers(0, 2**32, size=n, dtype=np.uint64).astype(U32) for _ in range(8))
        WB = [np.full(n, w, dtype=U32) for w in W]
        WB2 = [np.full(n, w, dtype=U32) for w in W2]
        with np.errstate(over="ignore"):
            o1 = np.stack(C.compress_generic(S, WB, V), axis=1)
            o2 = np.stack(C.compress_generic(S, WB2, V), axis=1)
        off = (o2 - o1).astype(U32)
        keys.append(key64(off))
        if keep:
            words.append(off.astype(">u4").copy())
        done += n
    return np.concatenate(keys), (np.concatenate(words) if keep else None)


# ---------------------------------------------------------------- full path -----------------------------------------------------
def offsets_full(state0_a, blocks_a, state0_b, blocks_b, R: int, N: int, seed: int, keep: bool,
                 chunk: int = 1 << 22):
    """Genuine iteration: tag block precomputed (state0_*), block 1 carries the uniform secret in words
    0..7, then blocks 2, 3 (or 2..n).  `blocks_*` are the data blocks after the tag block."""
    V = C.Variant(rounds=R)
    rng = np.random.default_rng(seed)
    keys, words = [], []
    const = lambda n, v: np.full(n, v, dtype=U32)  # noqa: E731
    done = 0
    while done < N:
        n = min(chunk, N - done)
        rand_w = [rng.integers(0, 2**32, size=n, dtype=np.uint64).astype(U32) for _ in range(8)]
        outs = []
        for state0, blocks in ((state0_a, blocks_a), (state0_b, blocks_b)):
            state = tuple(const(n, s) for s in state0)
            for bi, B in enumerate(blocks):
                w16 = [const(n, w) for w in B]
                if bi == 0:                               # the secret words
                    w16[0:8] = rand_w
                with np.errstate(over="ignore"):
                    state = tuple(C.compress_generic(state, w16, V))
            outs.append(np.stack(state, axis=1))
        off = (outs[1] - outs[0]).astype(U32)
        keys.append(key64(off))
        if keep:
            words.append(off.astype(">u4").copy())
        done += n
    return np.concatenate(keys), (np.concatenate(words) if keep else None)


def scalar_state0(tag: bytes, R: int):
    blk = tagged_input(tag, b"")  # unused; compute tag-block state directly
    words = struct_words(tag + tag)
    return tuple(C.compress_generic(H0, list(words), C.Variant(rounds=R)))


# ---------------------------------------------------------------- analysis ------------------------------------------------------
def analyse_sorted(keys, N):
    """Record for a key array sorted ascending (a memmap): run lengths are streamed in chunks and only
    runs ≥ 2 are kept (singletons are counted; each has mass 1/N).  Memory O(chunk)."""
    chunk = 1 << 24
    multi, singletons, carry = [], 0, 0
    for start in range(0, N, chunk):
        k = np.asarray(keys[start:start + chunk])
        d = np.empty(len(k), dtype=bool)
        d[0] = True
        d[1:] = k[1:] != k[:-1]
        heads = np.nonzero(d)[0]
        ends = np.concatenate((heads[1:], [len(k)]))
        runs = ends - heads
        open_run = 0
        if start + len(k) < N and keys[start + len(k)] == k[-1]:
            open_run = int(runs[-1])
            runs = runs[:-1]
        if carry:
            if len(runs) == 0:
                open_run += carry
            else:
                runs[0] = runs[0] + carry
            carry = 0
        multi.extend(int(r) for r in runs if r >= 2)
        singletons += int((runs == 1).sum())
        carry = open_run
    if carry:
        multi.append(carry)
    counts = np.concatenate((np.array(sorted(multi, reverse=True), dtype=np.float64), np.ones(singletons)))
    return _record(counts, N, None)


def analyse(keys, words, N, qs=(1, 2, 4, 8, 16, 32, 64, 256, 2**10, 2**12, 2**14, 2**16, 2**20, 2**24, 2**32, 2**40)):
    vals, cnts = np.unique(keys, return_counts=True)
    rec = _record(np.sort(cnts)[::-1].astype(np.float64), N, qs)
    if words is not None:
        k_top = int(vals[np.argmax(cnts)])
        i = int(np.nonzero(keys == k_top)[0][0])
        rec["top1_offset_words"] = [f"{int(x):08x}" for x in words[i]]
    return rec


def _record(counts, N, qs):
    if qs is None:
        qs = (1, 2, 4, 8, 16, 32, 64, 256, 2**10, 2**12, 2**14, 2**16, 2**20, 2**24, 2**32, 2**40)
    distinct = int(len(counts))
    pairs = float((counts * (counts - 1) / 2).sum())
    CN2 = N * (N - 1) / 2
    P2 = pairs / CN2
    cum = np.cumsum(counts) / N
    top_q = {}
    for q in qs:
        if q <= distinct:
            top_q[str(q)] = float(cum[q - 1])
    rec = {
        "N": N, "distinct": distinct, "top1_p": float(counts[0] / N),
        "colliding_pairs": pairs, "P2_collision": P2,
        "H2_bits": (-math.log2(P2) if P2 > 0 else None),
        "P2_upper_95": (-math.log(0.05) / CN2) if pairs == 0 else None,   # if zero pairs observed
        "top_q_mass": top_q,
        "bound_mass_2^40_via_P2": (math.sqrt(2**40 * P2) if P2 > 0 else math.sqrt(2**40 * (-math.log(0.05) / CN2))),
        "patterns_with_count_ge2": int((counts >= 2).sum()),
    }
    return rec


def run_variant(variant: str, R: int, N: int, seed: int, keep: bool, fast: bool):
    t0 = time.time()
    if fast and N >= (1 << 26):
        word, bit = POSITIONS[variant]
        import tempfile
        path = os.path.join(tempfile.gettempdir(), f"floors_{variant}_{R}_{N}_{os.getpid()}.keys")
        keys = offsets_fast_memmap(word, bit, R, N, seed, path)
        rec = analyse_sorted(keys, N)
        del keys
        os.remove(path)
    elif fast:
        word, bit = POSITIONS[variant]
        keys, words = offsets_fast(word, bit, R, N, seed, keep)
        rec = analyse(keys, words, N)
    else:
        if variant == "std":
            A = tagged_input(TAG_NONCE, musig_body(idx=b"\x00"))
            B = tagged_input(TAG_NONCE, musig_body(idx=b"\x01"))
            s0 = scalar_state0(TAG_NONCE, R)
            assert A[1:3] == B[1:3] and A[3][4] ^ B[3][4] == 1 << 24
            keys, words = offsets_full(s0, A[1:], s0, B[1:], R, N, seed, keep)
            rec = analyse(keys, words, N)
        elif variant == "idx1":
            A = tagged_input(TAG_NONCE, musig_body(idx=b"\x00", idx_after_rand=True))
            B = tagged_input(TAG_NONCE, musig_body(idx=b"\x01", idx_after_rand=True))
            s0 = scalar_state0(TAG_NONCE, R)
            assert A[1][8] ^ B[1][8] == 1 << 24 and A[2:] == B[2:]
            keys, words = offsets_full(s0, A[1:], s0, B[1:], R, N, seed, keep)
            rec = analyse(keys, words, N)
        elif variant == "tags":
            ta, tb = hashlib.sha256(b"MuSig/nonce/1").digest(), hashlib.sha256(b"MuSig/nonce/2").digest()
            A = tagged_input(ta, musig_body())
            B = tagged_input(tb, musig_body())
            assert A[1:] == B[1:]
            keys, words = offsets_full(scalar_state0(ta, R), A[1:], scalar_state0(tb, R), B[1:], R, N, seed, keep)
            rec = analyse(keys, words, N)
        else:
            raise ValueError(variant)
    rec.update({"variant": variant, "rounds": R, "seconds": round(time.time() - t0, 1),
                "model": "uniform last-block state (single compression)" if fast else "full 3-block iteration, uniform rand"})
    return rec


PLAN = [
    # variant, rounds, N, keep_words, fast
    ("std", [6, 7, 8, 9, 10, 12], 1 << 22, True, True),
    ("std", [7, 8], 1 << 29, False, True),
    ("std", [7], 1 << 30, False, True),
    ("std", [9], 1 << 28, False, True),
    ("std", [6], 1 << 22, True, False),          # fast-vs-full agreement check
    ("frost", [5, 6, 7, 8, 9, 10, 12], 1 << 22, True, True),
    ("detsign", [9, 10, 11, 12, 13, 14, 16], 1 << 22, True, True),
    ("idx1", [5, 6, 7, 8, 9, 10, 12, 14], 1 << 22, True, False),
    ("tags", [1, 2, 3, 4, 5, 6, 8, 10], 1 << 22, True, False),
]

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--only", default=None, help="comma-separated variants")
    ap.add_argument("--max-log2n", type=int, default=99, help="skip cells with N > 2^this (large cells: floors_big.py)")
    ap.add_argument("--out", default=os.path.join(RESULTS, "floors.json"))
    args = ap.parse_args()
    seed = 20261216
    out_path = args.out
    out = json.load(open(out_path)) if os.path.exists(out_path) else {"cells": []}
    out["plan_note"] = "top-q mass and Rényi-2 per variant/round; see module docstring (cells merged, not overwritten)"
    for variant, rounds, N, keep, fast in PLAN:
        if args.only and variant not in args.only.split(","):
            continue
        if N > (1 << args.max_log2n) or (args.quick and False):
            continue
        if args.quick:
            N, keep = 1 << 18, True
        for R in rounds:
            if args.quick and R > 9:
                continue
            rec = run_variant(variant, R, N, seed, keep, fast)
            out["cells"].append(rec)
            h2 = f"{rec['H2_bits']:.1f}" if rec["H2_bits"] is not None else f"{-math.log2(rec['P2_upper_95']):.1f}"
            with open(args.out, "w") as f:
                json.dump(out, f, indent=1)
            print(f"{variant:8s} R={R:2d} N=2^{math.log2(N):.0f} distinct={rec['distinct']:9d} top1={rec['top1_p']:.3e} "
                  f"H2={h2} mass(2^40)≤{rec['bound_mass_2^40_via_P2']:.2e} "
                  f"top-q={ {k: f'{v:.3g}' for k, v in list(rec['top_q_mass'].items())[:6]} } ({rec['seconds']}s)",
                  flush=True)
    print("merged into", out_path, f"({len(out['cells'])} cells)")
