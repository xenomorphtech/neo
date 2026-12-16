"""Reduced-round BIP-340 nonce derivation, vectorised with numpy.

Convention (same as study.py / REPORT §5b): *every* SHA-256 compression — the inner SHA256(tag),
the tag‖tag block, the t‖P block, the message/padding blocks of both tagged hashes — runs the
first R rounds of the 64.  R = 64 reproduces bip340.py exactly (checked in self-test).

Layout for |m| = 32 bytes:
    hash_aux(a)       : [tag‖tag] [a ‖ 0x80 ‖ 0^23 ‖ len=768]
    hash_nonce(t‖P‖m) : [tag‖tag] [t ‖ P] [m ‖ 0x80 ‖ 0^23 ‖ len=1280]
The state after the public tag block is a constant S1_R, cached per R.

All 256-bit quantities are (N, 8) uint32 arrays of big-endian words (word 0 most significant).
"""
from __future__ import annotations

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import sha256_rounds as SR  # noqa: E402
try:
    import bip340 as B  # optional: only for the R = 64 cross-check
except ImportError:
    B = None

K = np.array(SR.K, dtype=np.uint32)
H0 = np.array(SR.H0, dtype=np.uint32)


def _rotr(x: np.ndarray, n: int) -> np.ndarray:
    return (x >> np.uint32(n)) | (x << np.uint32(32 - n))


def compress_vec(state: np.ndarray, W: np.ndarray, R: int) -> np.ndarray:
    """Vectorised SHA-256 compression: state (N,8) uint32, W (N,16) uint32 message words.
    Runs the first R rounds (1 <= R <= 64) then the Davies–Meyer feed-forward."""
    N = state.shape[0]
    w = [W[:, i].astype(np.uint32) for i in range(16)]
    with np.errstate(over="ignore"):
        for t in range(16, R):
            s0 = _rotr(w[t - 15], 7) ^ _rotr(w[t - 15], 18) ^ (w[t - 15] >> np.uint32(3))
            s1 = _rotr(w[t - 2], 17) ^ _rotr(w[t - 2], 19) ^ (w[t - 2] >> np.uint32(10))
            w.append(w[t - 16] + s0 + w[t - 7] + s1)
        a, b, c, d, e, f, g, h = [state[:, i].astype(np.uint32) for i in range(8)]
        for t in range(R):
            S1 = _rotr(e, 6) ^ _rotr(e, 11) ^ _rotr(e, 25)
            ch = (e & f) ^ (~e & g)
            t1 = h + S1 + ch + K[t] + w[t]
            S0 = _rotr(a, 2) ^ _rotr(a, 13) ^ _rotr(a, 22)
            maj = (a & b) ^ (a & c) ^ (b & c)
            t2 = S0 + maj
            h, g, f, e, d, c, b, a = g, f, e, d + t1, c, b, a, t1 + t2
        out = np.stack([a, b, c, d, e, f, g, h], axis=1) + state
    return out.astype(np.uint32)


def bytes_to_words(B: np.ndarray) -> np.ndarray:
    """(N, 4k) uint8 big-endian -> (N, k) uint32."""
    B = np.ascontiguousarray(B, dtype=np.uint8)
    return B.view(">u4").astype(np.uint32)


def words_to_bytes(Wd: np.ndarray) -> np.ndarray:
    return np.ascontiguousarray(Wd.astype(">u4")).view(np.uint8)


def ints_to_words(xs, nwords: int = 8) -> np.ndarray:
    """List of Python ints -> (N, nwords) uint32 big-endian words."""
    out = np.empty((len(xs), nwords), dtype=np.uint32)
    for i, x in enumerate(xs):
        for j in range(nwords):
            out[i, nwords - 1 - j] = (x >> (32 * j)) & 0xFFFFFFFF
    return out


def words_to_ints(Wd: np.ndarray) -> list[int]:
    res = []
    for row in Wd:
        x = 0
        for v in row:
            x = (x << 32) | int(v)
        res.append(x)
    return res


_TAG_STATE: dict = {}


def tag_state(tag: str, R: int) -> np.ndarray:
    """S1_R = compress_R(H0, SHA256_R(tag) ‖ SHA256_R(tag)) as an (8,) uint32 array."""
    key = (tag, R)
    if key not in _TAG_STATE:
        th = SR.sha256_rounds(tag.encode(), rounds=R)
        st = SR.compress(SR.H0, th + th, rounds=R)
        _TAG_STATE[key] = np.array(st, dtype=np.uint32)
    return _TAG_STATE[key]


def _pad_block_32(data32: np.ndarray, total_len_bytes: int) -> np.ndarray:
    """Final block for a 32-byte tail: data ‖ 0x80 ‖ zeros ‖ 64-bit length.  (N,16) uint32."""
    N = data32.shape[0]
    blk = np.zeros((N, 64), dtype=np.uint8)
    blk[:, :32] = data32
    blk[:, 32] = 0x80
    blk[:, 56:64] = np.frombuffer((8 * total_len_bytes).to_bytes(8, "big"), dtype=np.uint8)
    return bytes_to_words(blk)


def aux_hash_vec(A: np.ndarray, R: int) -> np.ndarray:
    """hash_aux(a) with R rounds; A (N,32) uint8 -> (N,8) uint32."""
    N = A.shape[0]
    st = np.broadcast_to(tag_state("BIP0340/aux", R), (N, 8)).copy()
    return compress_vec(st, _pad_block_32(A, 64 + 32), R)


def nonce_vec(T: np.ndarray, P: np.ndarray, M: np.ndarray, R: int) -> np.ndarray:
    """hash_nonce(t ‖ P ‖ m) with R rounds, |m| = 32 bytes.  T, P (N,8) uint32; M (N,32) uint8."""
    N = T.shape[0]
    st = np.broadcast_to(tag_state("BIP0340/nonce", R), (N, 8)).copy()
    st = compress_vec(st, np.concatenate([T, P], axis=1), R)
    return compress_vec(st, _pad_block_32(M, 64 + 64 + 32), R)


def nonce_vec_state1(T: np.ndarray, P: np.ndarray, R: int) -> np.ndarray:
    """State after block 1 only (t ‖ P) — the raw first-stage state."""
    N = T.shape[0]
    st = np.broadcast_to(tag_state("BIP0340/nonce", R), (N, 8)).copy()
    return compress_vec(st, np.concatenate([T, P], axis=1), R)


def self_test(n: int = 64, seed: int = 1) -> None:
    import hashlib
    pass  # bip340 already imported at module level (optional)
    rng = np.random.default_rng(seed)
    # 1. compress_vec vs SR.compress at several R
    for R in (1, 3, 8, 17, 40, 64):
        st = rng.integers(0, 2**32, size=(n, 8), dtype=np.uint64).astype(np.uint32)
        blk = rng.integers(0, 256, size=(n, 64), dtype=np.uint8)
        got = compress_vec(st, bytes_to_words(blk), R)
        for i in range(n):
            ref = SR.compress(tuple(int(x) for x in st[i]), blk[i].tobytes(), rounds=R)
            assert tuple(int(x) for x in got[i]) == ref, (R, i)
    if B is None:
        print("reduced_nonce self-test OK: compress_vec == sha256_rounds.compress (R=1..64); bip340 cross-check skipped")
        return
    # 2. R = 64 nonce equals bip340.nonce_input (real keys)
    ds, Ps, As, Ms = [], [], [], []
    for _ in range(8):
        sk = int.from_bytes(rng.bytes(32), "big") % (B.N - 1) + 1
        ds.append(B.normalized_secret(sk))
        Ps.append(B.pubkey_bytes(sk))
        As.append(rng.integers(0, 256, size=32, dtype=np.uint8).tobytes())
        Ms.append(rng.integers(0, 256, size=32, dtype=np.uint8).tobytes())
    A = np.frombuffer(b"".join(As), dtype=np.uint8).reshape(-1, 32)
    M = np.frombuffer(b"".join(Ms), dtype=np.uint8).reshape(-1, 32)
    H = aux_hash_vec(A, 64)
    D = ints_to_words(ds)
    T = D ^ H
    Pw = bytes_to_words(np.frombuffer(b"".join(Ps), dtype=np.uint8).reshape(-1, 32))
    Rn = nonce_vec(T, Pw, M, 64)
    for i in range(8):
        t_ref, rand_ref = B.nonce_input(ds[i], As[i], Ps[i], Ms[i])
        assert words_to_bytes(T[i:i + 1]).tobytes() == t_ref, i
        assert words_to_bytes(Rn[i:i + 1]).tobytes() == rand_ref, i
        assert hashlib.sha256(hashlib.sha256(b"BIP0340/aux").digest() * 2 + As[i]).digest() == words_to_bytes(H[i:i + 1]).tobytes()
    # 3. reduced-round nonce equals the scalar reduced-round composition used by study.py
    for R in (1, 2, 5, 8, 12):
        Rn = nonce_vec(T, Pw, M, R)
        sha = lambda b, R=R: SR.sha256_rounds(b, rounds=R)
        tagn = sha(b"BIP0340/nonce") * 2
        for i in range(8):
            t_bytes = words_to_bytes(T[i:i + 1]).tobytes()
            assert sha(tagn + t_bytes + Ps[i] + Ms[i]) == words_to_bytes(Rn[i:i + 1]).tobytes(), (R, i)
    print("reduced_nonce self-test OK: compress_vec == sha256_rounds.compress (R=1..64); "
          "R=64 nonce == bip340.nonce_input on 8 real keys; reduced R == study.py convention")


if __name__ == "__main__":
    self_test()
