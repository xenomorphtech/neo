"""Synthetic 256-bit experiments. Rows are 32 bytes in digest order."""
import hashlib
import struct

import numpy as np

IV = (0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
      0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19)
K = (
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5,
    0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3,
    0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc,
    0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7,
    0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13,
    0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3,
    0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5,
    0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208,
    0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
)
MASK = 0xffffffff


def _rotate(x, n):
    return (x >> n) | ((x << (32 - n)) & MASK)


def _compress(state, w, rounds, altered):
    """Shared arithmetic on Python ints or vectors of unsigned 32-bit words."""
    a, b, c, d, e, f, g, h = state
    r, s = (8, 19) if altered else (7, 18)
    for t in range(rounds):
        if t >= 16:
            x, z = w[t - 15], w[t - 2]
            s0 = _rotate(x, r) ^ _rotate(x, s) ^ (x >> 3)
            s1 = _rotate(z, 17) ^ _rotate(z, 19) ^ (z >> 10)
            w.append((w[t - 16] + s0 + w[t - 7] + s1) & MASK)
        big1 = _rotate(e, 6) ^ _rotate(e, 11) ^ _rotate(e, 25)
        big0 = _rotate(a, 2) ^ _rotate(a, 13) ^ _rotate(a, 22)
        t1 = (h + big1 + ((e & f) ^ (~e & g)) + K[t] + w[t]) & MASK
        t2 = (big0 + ((a & b) ^ (a & c) ^ (b & c))) & MASK
        a, b, c, d, e, f, g, h = (
            (t1 + t2) & MASK, a, b, c, (d + t1) & MASK, e, f, g)
    return tuple((x + y) & MASK for x, y in zip(state, (a, b, c, d, e, f, g, h)))


def sha256(message, rounds=64, altered=False):
    """Pure Python scalar implementation with per-block feed-forward."""
    if not 1 <= rounds <= 64:
        raise ValueError("rounds must be in 1..64")
    size = len(message)
    padded = message + b'\x80' + bytes((55 - size) % 64) + struct.pack('>Q', 8 * size)
    state = IV
    for off in range(0, len(padded), 64):
        state = _compress(state, list(struct.unpack_from('>16I', padded, off)),
                          rounds, altered)
    return struct.pack('>8I', *state)


def contexts(n, seed):
    """Two equal panels, one row per index per panel. Reuse prefixes across N."""
    if n < 2 or n % 2:
        raise ValueError("paired experiment requires even n >= 2")
    return np.vstack([np.random.default_rng([seed, stream]).integers(
        256, size=(n // 2, 32), dtype=np.uint8) for stream in (0, 1)])


def _indices(n):
    return np.tile(np.arange(n // 2, dtype='>u8'), 2)


def g0(c):
    messages = np.empty((len(c), 40), dtype=np.uint8)
    messages[:, :32] = c
    messages[:, 32:] = _indices(len(c)).view(np.uint8).reshape(-1, 8)
    data = b''.join(hashlib.sha256(row).digest() for row in messages)
    return np.frombuffer(data, dtype=np.uint8).reshape(-1, 32)


def g1(c, seed, baseline=None):
    y = g0(c) if baseline is None else baseline
    y = y.copy()
    for panel, (inputs, outputs) in enumerate(zip(np.split(c, 2), np.split(y, 2))):
        rng = np.random.default_rng([seed, 2 + panel])
        mask = rng.integers(4, size=len(inputs), dtype=np.uint8) < 3
        outputs[:, 0] ^= (outputs[:, 0] ^ inputs[:, 0]) & mask
    return y


def g2(c, rounds, altered=False):
    """One padded 40-byte message per row. G2b uses rounds=64, altered=True."""
    if not 1 <= rounds <= 64:
        raise ValueError("rounds must be in 1..64")
    result = np.empty((len(c), 8), dtype='>u4')
    indices = _indices(len(c)).view('>u4').reshape(-1, 2)
    for i in range(0, len(c), 16384):
        part = slice(i, i + 16384)
        w = list(c[part].view('>u4').T.astype(np.uint32, order='C'))
        w.extend(indices[part].T.astype(np.uint32, order='C'))
        # Arrays keep the schedule arithmetic modulo 2^32, including padding.
        w.extend(np.full_like(w[0], v) for v in (1 << 31, 0, 0, 0, 0, 320))
        state = tuple(np.full_like(w[0], v) for v in IV)
        result[part] = np.stack(_compress(state, w, rounds, altered), axis=1)
    return result.view(np.uint8)
