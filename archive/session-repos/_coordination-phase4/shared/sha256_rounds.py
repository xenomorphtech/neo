"""Round-parameterised SHA-256 (pure Python ints), used as a *ground-truth* generator.

sha256_rounds(data, rounds=64) must equal hashlib.sha256(data).  Reduced-round variants
(rounds in 1..63) and "near-miss" variants (altered message-schedule rotations) are
structurally weak hash functions whose weaknesses are *known by construction*, so a test
suite that claims to detect structural deviations must detect them.  This module is what
makes the empirical study falsifiable.
"""
from __future__ import annotations

import struct

K = [
    0x428A2F98, 0x71374491, 0xB5C0FBCF, 0xE9B5DBA5, 0x3956C25B, 0x59F111F1, 0x923F82A4, 0xAB1C5ED5,
    0xD807AA98, 0x12835B01, 0x243185BE, 0x550C7DC3, 0x72BE5D74, 0x80DEB1FE, 0x9BDC06A7, 0xC19BF174,
    0xE49B69C1, 0xEFBE4786, 0x0FC19DC6, 0x240CA1CC, 0x2DE92C6F, 0x4A7484AA, 0x5CB0A9DC, 0x76F988DA,
    0x983E5152, 0xA831C66D, 0xB00327C8, 0xBF597FC7, 0xC6E00BF3, 0xD5A79147, 0x06CA6351, 0x14292967,
    0x27B70A85, 0x2E1B2138, 0x4D2C6DFC, 0x53380D13, 0x650A7354, 0x766A0ABB, 0x81C2C92E, 0x92722C85,
    0xA2BFE8A1, 0xA81A664B, 0xC24B8B70, 0xC76C51A3, 0xD192E819, 0xD6990624, 0xF40E3585, 0x106AA070,
    0x19A4C116, 0x1E376C08, 0x2748774C, 0x34B0BCB5, 0x391C0CB3, 0x4ED8AA4A, 0x5B9CCA4F, 0x682E6FF3,
    0x748F82EE, 0x78A5636F, 0x84C87814, 0x8CC70208, 0x90BEFFFA, 0xA4506CEB, 0xBEF9A3F7, 0xC67178F2,
]
H0 = (0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A, 0x510E527F, 0x9B05688C, 0x1F83D9AB, 0x5BE0CD19)
MASK = 0xFFFFFFFF


def rotr(x: int, n: int) -> int:
    return ((x >> n) | (x << (32 - n))) & MASK


def sha256_pad(data: bytes) -> bytes:
    bitlen = 8 * len(data)
    padded = data + b"\x80"
    padded += b"\x00" * ((56 - len(padded) % 64) % 64)
    return padded + struct.pack(">Q", bitlen)


def compress(state: tuple[int, ...], block: bytes, rounds: int = 64,
             sigma0_rots=(7, 18), sigma1_rots=(17, 19)) -> tuple[int, ...]:
    """One compression with the first `rounds` rounds and (optionally) altered schedule rotations."""
    w = list(struct.unpack(">16I", block))
    for t in range(16, 64):
        s0 = rotr(w[t - 15], sigma0_rots[0]) ^ rotr(w[t - 15], sigma0_rots[1]) ^ (w[t - 15] >> 3)
        s1 = rotr(w[t - 2], sigma1_rots[0]) ^ rotr(w[t - 2], sigma1_rots[1]) ^ (w[t - 2] >> 10)
        w.append((w[t - 16] + s0 + w[t - 7] + s1) & MASK)
    a, b, c, d, e, f, g, h = state
    for t in range(rounds):
        S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)
        ch = (e & f) ^ (~e & g)
        t1 = (h + S1 + ch + K[t] + w[t]) & MASK
        S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = (S0 + maj) & MASK
        h, g, f, e, d, c, b, a = g, f, e, (d + t1) & MASK, c, b, a, (t1 + t2) & MASK
    return tuple((x + y) & MASK for x, y in zip((a, b, c, d, e, f, g, h), state))


def sha256_rounds(data: bytes, rounds: int = 64, sigma0_rots=(7, 18), sigma1_rots=(17, 19)) -> bytes:
    state = H0
    padded = sha256_pad(data)
    for i in range(0, len(padded), 64):
        state = compress(state, padded[i:i + 64], rounds, sigma0_rots, sigma1_rots)
    return struct.pack(">8I", *state)


if __name__ == "__main__":
    import hashlib
    import os
    # vectors: lengths 0..200 bytes -> 201 random inputs + the NIST/standard vectors
    vectors = [b"", b"abc", b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq",
               bytes(range(64)), bytes(range(65)), bytes(range(120)), b"a" * 200]
    for n in range(0, 200):
        vectors.append(os.urandom(n))
    for v in vectors:
        assert sha256_rounds(v) == hashlib.sha256(v).digest(), v
    print(f"OK: sha256_rounds(rounds=64) matches hashlib on {len(vectors)} vectors "
          f"(lengths 0..200 incl. padding boundaries)")
