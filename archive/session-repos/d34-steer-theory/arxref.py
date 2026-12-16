"""Reference module: a 256-bit-state ARX compression function and a two-block iteration (pure math).

State  S        : 8 words of 32 bits, (a, b, c, d, e, f, g, h).
Block  B        : 16 words of 32 bits.
Round r (no feed-forward):
    S1 = e rotr 6 ^ e rotr 11 ^ e rotr 25          Ch  = (e & f) ^ (~e & g)
    t1 = h + S1 + Ch + K[r] + w[r]                  (mod 2^32)
    S0 = a rotr 2 ^ a rotr 13 ^ a rotr 22          Maj = (a & b) ^ (a & c) ^ (b & c)
    t2 = S0 + Maj                                   (mod 2^32)
    (a, b, c, d, e, f, g, h) -> (t1 + t2, a, b, c, d + t1, e, f, g)
Schedule (words 16..63):
    w[t] = w[t-16] + (w[t-15] rotr 7 ^ w[t-15] rotr 18 ^ w[t-15] >> 3)
                  + w[t-7]  + (w[t-2] rotr 17 ^ w[t-2] rotr 19 ^ w[t-2] >> 10)     (mod 2^32)
Davies-Meyer feed-forward:  compress(S, B, R) = rounds(S, B, R) + S   (word-wise mod 2^32).
Two-block iteration:       out(S, B1, B2, R) = compress(compress(S, B1, R), B2, R).
Padding of an L-byte payload (0 <= L <= 55) into one block: payload words, then 0x80000000,
zero words, and the bit length (prefix + L) * 8 in word 15, where `prefix` bytes were hashed
before the payload (default 128 = two leading blocks).
`K`, `IV` are the standard public constants. Everything here is computation about this map.
"""
import numpy as np

K = [0x428A2F98, 0x71374491, 0xB5C0FBCF, 0xE9B5DBA5, 0x3956C25B, 0x59F111F1, 0x923F82A4, 0xAB1C5ED5,
     0xD807AA98, 0x12835B01, 0x243185BE, 0x550C7DC3, 0x72BE5D74, 0x80DEB1FE, 0x9BDC06A7, 0xC19BF174,
     0xE49B69C1, 0xEFBE4786, 0x0FC19DC6, 0x240CA1CC, 0x2DE92C6F, 0x4A7484AA, 0x5CB0A9DC, 0x76F988DA,
     0x983E5152, 0xA831C66D, 0xB00327C8, 0xBF597FC7, 0xC6E00BF3, 0xD5A79147, 0x06CA6351, 0x14292967,
     0x27B70A85, 0x2E1B2138, 0x4D2C6DFC, 0x53380D13, 0x650A7354, 0x766A0ABB, 0x81C2C92E, 0x92722C85,
     0xA2BFE8A1, 0xA81A664B, 0xC24B8B70, 0xC76C51A3, 0xD192E819, 0xD6990624, 0xF40E3585, 0x106AA070,
     0x19A4C116, 0x1E376C08, 0x2748774C, 0x34B0BCB5, 0x391C0CB3, 0x4ED8AA4A, 0x5B9CCA4F, 0x682E6FF3,
     0x748F82EE, 0x78A5636F, 0x84C87814, 0x8CC70208, 0x90BEFFFA, 0xA4506CEB, 0xBEF9A3F7, 0xC67178F2]
IV = [0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A, 0x510E527F, 0x9B05688C, 0x1F83D9AB, 0x5BE0CD19]
KNP = np.array(K, dtype=np.uint32)

# ---------- scalar (python ints) ----------
M32 = 0xFFFFFFFF


def rotr(x, n):
    return ((x >> n) | (x << (32 - n))) & M32


def schedule(w):
    w = list(w)
    for t in range(16, 64):
        s0 = rotr(w[t - 15], 7) ^ rotr(w[t - 15], 18) ^ (w[t - 15] >> 3)
        s1 = rotr(w[t - 2], 17) ^ rotr(w[t - 2], 19) ^ (w[t - 2] >> 10)
        w.append((w[t - 16] + s0 + w[t - 7] + s1) & M32)
    return w


def rounds(S, B, R):
    w = schedule(B)
    a, b, c, d, e, f, g, h = S
    for t in range(R):
        S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)
        ch = (e & f) ^ (~e & g)
        t1 = (h + S1 + ch + K[t] + w[t]) & M32
        S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = (S0 + maj) & M32
        a, b, c, d, e, f, g, h = (t1 + t2) & M32, a, b, c, (d + t1) & M32, e, f, g
    return [a, b, c, d, e, f, g, h]


def compress(S, B, R):
    return [(x + y) & M32 for x, y in zip(rounds(S, B, R), S)]


def inverse_rounds(Sout, B, R):
    """Invert R rounds given the block (the round chain is a bijection of the state)."""
    w = schedule(B)
    A, Bc, C, D, E, F, G, H = Sout
    for t in reversed(range(R)):
        # new = (t1 + t2, a, b, c, d + t1, e, f, g)  =>  old a,b,c = new[1..3], old e,f,g = new[5..7]
        a, b, c, e, f, g = Bc, C, D, F, G, H
        t1 = (A - _t2(a, b, c)) & M32
        d = (E - t1) & M32
        S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)
        ch = (e & f) ^ (~e & g)
        h = (t1 - S1 - ch - K[t] - w[t]) & M32
        A, Bc, C, D, E, F, G, H = a, b, c, d, e, f, g, h
    return [A, Bc, C, D, E, F, G, H]


def _t2(a, b, c):
    S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)
    return (S0 + ((a & b) ^ (a & c) ^ (b & c))) & M32


# ---------- numpy (uint32), vectorised over a leading axis ----------
def _rotr(x, n):
    return (x >> np.uint32(n)) | (x << np.uint32(32 - n))


def compress_np(S, B, R):
    """S: (..., 8) uint32 ; B: (..., 16) uint32 (broadcastable). Returns (..., 8) uint32."""
    w = [B[..., i] for i in range(16)]
    for t in range(16, min(64, R)):
        s0 = _rotr(w[t - 15], 7) ^ _rotr(w[t - 15], 18) ^ (w[t - 15] >> np.uint32(3))
        s1 = _rotr(w[t - 2], 17) ^ _rotr(w[t - 2], 19) ^ (w[t - 2] >> np.uint32(10))
        w.append(w[t - 16] + s0 + w[t - 7] + s1)
    a, b, c, d, e, f, g, h = [S[..., i] for i in range(8)]
    for t in range(R):
        S1 = _rotr(e, 6) ^ _rotr(e, 11) ^ _rotr(e, 25)
        ch = (e & f) ^ (~e & g)
        t1 = h + S1 + ch + KNP[t] + w[t]
        S0 = _rotr(a, 2) ^ _rotr(a, 13) ^ _rotr(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = S0 + maj
        a, b, c, d, e, f, g, h = (t1 + t2), a, b, c, (d + t1), e, f, g
    out = np.stack([a, b, c, d, e, f, g, h], axis=-1)
    return out + S


def two_block_np(S, B1, B2, R):
    return compress_np(compress_np(S, B1, R), B2, R)


def payload_block(payload: bytes, prefix: int = 128) -> list:
    """Pad a 0..55-byte payload into one 16-word block; `prefix` bytes were hashed before it
    (the length word is (prefix + L) * 8)."""
    assert 0 <= len(payload) <= 55
    data = payload + b"\x80" + b"\x00" * (55 - len(payload)) + ((len(payload) + prefix) * 8).to_bytes(8, "big")
    assert len(data) == 64
    return [int.from_bytes(data[i:i + 4], "big") for i in range(0, 64, 4)]


def words_to_bytes(Wd) -> bytes:
    return b"".join(int(x).to_bytes(4, "big") for x in Wd)


def bytes_to_words(data: bytes) -> list:
    return [int.from_bytes(data[i:i + 4], "big") for i in range(0, len(data), 4)]


def self_test():
    import hashlib
    msg1 = bytes(range(64)); pay = b"hello world, this is a payload of 32 by"
    out = compress(compress(IV, bytes_to_words(msg1), 64), payload_block(pay, prefix=64), 64)
    assert words_to_bytes(out) == hashlib.sha256(msg1 + pay).digest(), "R=64 mismatch vs hashlib"
    Sn = np.array([IV], dtype=np.uint32)
    B1 = np.array([bytes_to_words(msg1)], dtype=np.uint32)
    B2 = np.array([payload_block(pay, prefix=64)], dtype=np.uint32)
    assert np.array_equal(two_block_np(Sn, B1, B2, 64)[0].astype(np.int64), np.array(out, dtype=np.int64))
    for R in (1, 7, 8, 16, 23, 24, 40):
        assert np.array_equal(two_block_np(Sn, B1, B2, R)[0].astype(np.int64),
                              np.array(compress(compress(IV, bytes_to_words(msg1), R), payload_block(pay, prefix=64), R))), R
    # round chain is a bijection: inverse_rounds inverts rounds
    for R in (1, 8, 17, 40):
        S = [0x01020304, 0x11121314, 0x21222324, 0x31323334, 0x41424344, 0x51525354, 0x61626364, 0x71727374]
        assert inverse_rounds(rounds(S, bytes_to_words(msg1), R), bytes_to_words(msg1), R) == S, R
    rng = np.random.default_rng(1); N = 1 << 12
    S = rng.integers(0, 2**32, size=(N, 8), dtype=np.uint64).astype(np.uint32)
    B = rng.integers(0, 2**32, size=(N, 16), dtype=np.uint64).astype(np.uint32)
    B2 = B.copy(); B2[:, 7] = B[:, 7] + np.uint32(1)
    d = (compress_np(S, B2, 8).astype(np.int64) - compress_np(S, B, 8).astype(np.int64)) % 2**32
    assert np.array_equal(d, np.broadcast_to(np.array([1, 0, 0, 0, 1, 0, 0, 0]), d.shape)), "R=8 difference law"
    Sd = d.astype(np.uint32)
    for R in (8, 9, 10, 11, 12):
        assert not np.any(np.all(compress_np(S + Sd, B, R) == compress_np(S, B, R), axis=1)), R
    assert np.array_equal(compress_np(S[:64], B[:64], 8).astype(np.int64), np.array([compress(list(map(int, s)), list(map(int, b)), 8) for s, b in zip(S[:64], B[:64])], dtype=np.int64))
    print("arxref.self_test: all assertions passed")


if __name__ == "__main__":
    self_test()
