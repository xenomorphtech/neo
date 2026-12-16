"""Shared layout and compression models for direction D5.

Layout (identical to experiments/z3_structure.py, phase-1 convention: *every* block, tag block
included, is processed with R rounds):

    block 0 = tag_nonce ‖ tag_nonce (public)      -> S1 (constant for fixed R)
    block 1 = t ‖ P    (256-bit masked key, fixed pubkey P)
    block 2 = padding  (m = "")
    output  = 8 words a..h after the feed-forward of block 2.

Two implementations share one code path (`compress_generic`): pure Python ints (scalar, for z3
cross-checks and exact tables) and numpy uint32 arrays (vectorised over a batch of t, used by the
cube tester, neutral-bit scan and the statistical battery).  Variants (D5.5) are parameters:

    rounds          : rounds per compression (1..64)
    lin_chmaj       : Ch and Maj replaced by XOR (linearised step function)
    no_expansion    : W_t = W_{t mod 16} (no message expansion)
    sigma0_rots     : rotation constants of σ0 (default (7, 18))
    sigma1_rots     : rotation constants of σ1 (default (17, 19))
"""
from __future__ import annotations

import hashlib
import os
import struct
import sys
from dataclasses import dataclass, replace

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.dirname(HERE)
if EXP not in sys.path:
    sys.path.insert(0, EXP)
import sha256_rounds as SR  # noqa: E402

RESULTS = os.path.join(EXP, "results")
MASK = 0xFFFFFFFF
K = SR.K
H0 = SR.H0

P_BYTES = bytes.fromhex("F9308A019258C31049344F85F89D5229B531C845836F99B08601F113BCE036F9")
P_WORDS = list(struct.unpack(">8I", P_BYTES))
TAG = hashlib.sha256(b"BIP0340/nonce").digest() * 2
TAG_WORDS = list(struct.unpack(">16I", TAG))
PAD = b"\x80" + b"\x00" * 55 + (1024).to_bytes(8, "big")
PAD_WORDS = list(struct.unpack(">16I", PAD))


@dataclass(frozen=True)
class Variant:
    rounds: int = 64
    lin_chmaj: bool = False
    no_expansion: bool = False
    sigma0_rots: tuple = (7, 18)
    sigma1_rots: tuple = (17, 19)
    name: str = "sha256"

    def with_rounds(self, R: int) -> "Variant":
        return replace(self, rounds=R)


STD = Variant()


def rotr(x, n):
    """Works for Python ints (masked) and numpy uint32 arrays."""
    return ((x >> n) | ((x << (32 - n)) & MASK)) & MASK


def expand_schedule(w, V: Variant):
    """Return 64 schedule words from 16 (ints or arrays)."""
    w = list(w)
    for t in range(16, 64):
        if V.no_expansion:
            w.append(w[t % 16])
            continue
        x, z = w[t - 15], w[t - 2]
        s0 = rotr(x, V.sigma0_rots[0]) ^ rotr(x, V.sigma0_rots[1]) ^ (x >> 3)
        s1 = rotr(z, V.sigma1_rots[0]) ^ rotr(z, V.sigma1_rots[1]) ^ (z >> 10)
        w.append((w[t - 16] + s0 + w[t - 7] + s1) & MASK)
    return w


def compress_generic(state, w16, V: Variant, trace: list | None = None):
    """One compression of V.rounds rounds. state: 8 words, w16: 16 words (ints or uint32 arrays).
    If `trace` is a list, the (a, e) pair after every round is appended to it."""
    R = V.rounds
    w = expand_schedule(w16, V) if R > 16 else list(w16)
    a, b, c, d, e, f, g, h = state
    for t in range(R):
        S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)
        S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)
        if V.lin_chmaj:
            ch = e ^ f ^ g
            maj = a ^ b ^ c
        else:
            ch = (e & f) ^ (~e & g)
            maj = (a & b) ^ (a & c) ^ (b & c)
        t1 = (h + S1 + ch + K[t] + w[t]) & MASK
        t2 = (S0 + maj) & MASK
        h, g, f, e, d, c, b, a = g, f, e, (d + t1) & MASK, c, b, a, (t1 + t2) & MASK
        if trace is not None:
            trace.append((a, e))
    return tuple((x + y) & MASK for x, y in zip((a, b, c, d, e, f, g, h), state))


_S1_CACHE: dict = {}


def S1_of(V: Variant):
    """State after the public tag block (constant for a given variant)."""
    key = (V.rounds, V.lin_chmaj, V.no_expansion, V.sigma0_rots, V.sigma1_rots)
    if key not in _S1_CACHE:
        _S1_CACHE[key] = compress_generic(H0, TAG_WORDS, V)
    return _S1_CACHE[key]


def F_words(t_words, V: Variant, trace: list | None = None):
    """Scalar: 8 output words of the nonce hash (m = "") as a function of the 8 words of t."""
    S1 = S1_of(V)
    S2 = compress_generic(S1, list(t_words) + P_WORDS, V, trace)
    return compress_generic(S2, PAD_WORDS, V, trace)


def F_bytes(t: bytes, V: Variant) -> bytes:
    return struct.pack(">8I", *F_words(struct.unpack(">8I", t), V))


def F_np(T: np.ndarray, V: Variant, trace: list | None = None) -> np.ndarray:
    """Vectorised: T is (N, 8) uint32 (word-major, big-endian word order t_0..t_7).
    Returns (N, 8) uint32 output words."""
    T = np.ascontiguousarray(T, dtype=np.uint32)
    N = T.shape[0]
    S1 = S1_of(V)
    const = lambda v: np.full(N, v, dtype=np.uint32)  # noqa: E731
    state = tuple(const(v) for v in S1)
    w = [T[:, j] for j in range(8)] + [const(v) for v in P_WORDS]
    with np.errstate(over="ignore"):
        S2 = compress_generic(state, w, V, trace)
        out = compress_generic(S2, [const(v) for v in PAD_WORDS], V, trace)
    return np.stack(out, axis=1)


def sha_variant(data: bytes, V: Variant) -> bytes:
    """Full hash function (padding + MD chaining) for the variant; used by study.py's NonceGen."""
    state = H0
    padded = SR.sha256_pad(data)
    for i in range(0, len(padded), 64):
        state = compress_generic(state, struct.unpack(">16I", padded[i:i + 64]), V)
    return struct.pack(">8I", *state)


def words_to_bits(words) -> list[int]:
    """8 words -> 256 bits, MSB-first per word (bit index b = 32*i + (31 - k) for bit k of word i),
    identical to z3_structure.state_bits."""
    return [(w >> i) & 1 for w in words for i in range(31, -1, -1)]


def bits_np(W: np.ndarray) -> np.ndarray:
    """(N, 8) uint32 -> (N, 256) uint8 bits, same order as words_to_bits."""
    return np.unpackbits(W.astype(">u4").view(np.uint8).reshape(W.shape[0], 32), axis=1)


def random_T(rng: np.random.Generator, N: int) -> np.ndarray:
    return rng.integers(0, 2**32, size=(N, 8), dtype=np.uint64).astype(np.uint32)


def self_test():
    """Cross-check: scalar == sha256_rounds, numpy == scalar, R = 64 == hashlib."""
    import random
    random.seed(1)
    # scalar model vs phase-1 model (z3_structure.py's py_hash) for several R
    import z3_structure as ZS
    for R in (1, 2, 3, 5, 17, 64):
        V = STD.with_rounds(R)
        for _ in range(3):
            t = random.randbytes(32)
            assert list(F_words(struct.unpack(">8I", t), V)) == ZS.py_hash(R, t), R
        # numpy vs scalar
        rng = np.random.default_rng(R)
        T = random_T(rng, 64)
        out = F_np(T, V)
        for n in range(0, 64, 13):
            assert list(out[n]) == list(F_words([int(x) for x in T[n]], V)), (R, n)
    # full function equals hashlib
    for n in (0, 3, 55, 56, 64, 65, 200):
        d = random.randbytes(n)
        assert sha_variant(d, STD) == hashlib.sha256(d).digest()
    # altered-sigma variant equals sha256_rounds' parameterisation
    Va = Variant(rounds=64, sigma0_rots=(6, 19), name="sigma")
    d = random.randbytes(100)
    assert sha_variant(d, Va) == SR.sha256_rounds(d, 64, sigma0_rots=(6, 19))
    # variants: numpy == scalar
    for V in (Variant(rounds=20, lin_chmaj=True), Variant(rounds=24, no_expansion=True)):
        rng = np.random.default_rng(7)
        T = random_T(rng, 8)
        out = F_np(T, V)
        for n in range(8):
            assert list(out[n]) == list(F_words([int(x) for x in T[n]], V)), V
    return True


if __name__ == "__main__":
    print("self_test:", self_test())
