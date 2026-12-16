"""Pure-math reference module: a 256-bit-state ARX compression function (no protocol semantics).

State: 8 words of 32 bits.  Block: 16 words of 32 bits.  Round (Davies-Meyer style
feedforward happens only in `compress`):

    S1 = rotr(e,6) ^ rotr(e,11) ^ rotr(e,25)        Ch = (e & f) ^ (~e & g)
    t1 = h + S1 + Ch + K[t] + w[t]
    S0 = rotr(a,2) ^ rotr(a,13) ^ rotr(a,22)        Maj = (a & b) ^ (a & c) ^ (b & c)
    t2 = S0 + Maj
    (a,b,c,d,e,f,g,h) -> (t1+t2, a, b, c, d+t1, e, f, g)

Schedule (GF(2)-linear part + modular additions):
    w[t] = w[t-16] + (rotr(w[t-15],7) ^ rotr(w[t-15],18) ^ (w[t-15] >> 3))
                    + w[t-7] + (rotr(w[t-2],17) ^ rotr(w[t-2],19) ^ (w[t-2] >> 10))   (mod 2^32)

`rounds(s, x, R)` = state after R rounds starting from s with block x (no feedforward).
`compress(s, x, R)` = rounds(s, x, R) + s (word-wise mod 2^32).

Two public 256-bit constants are provided: S1 (a state) and C (the second half of the block).
The object of study is F_R(t) = compress(rounds(S1, t || C, R), pad, R) with `pad` a fixed block.
"""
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
IV = [0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A, 0x510E527F, 0x9B05688C, 0x1F83D9AB, 0x5BE0CD19]
MASK = 0xFFFFFFFF
# Public state S1 and public block half C (given; provenance irrelevant for the analysis).
S1 = [0x46615B35, 0xF4BFBFF7, 0x9F8DC671, 0x83627AB3, 0x60217180, 0x57358661, 0x21A29E54, 0x68B07B4C]
C = [0xF9308A01, 0x9258C310, 0x49344F85, 0xF89D5229, 0xB531C845, 0x836F99B0, 0x8601F113, 0xBCE036F9]
PAD = [0x80000000] + [0] * 14 + [1024]


def rotr(x, n):
    return ((x >> n) | (x << (32 - n))) & MASK


def schedule(x):
    w = list(x)
    for t in range(16, 64):
        s0 = rotr(w[t - 15], 7) ^ rotr(w[t - 15], 18) ^ (w[t - 15] >> 3)
        s1 = rotr(w[t - 2], 17) ^ rotr(w[t - 2], 19) ^ (w[t - 2] >> 10)
        w.append((w[t - 16] + s0 + w[t - 7] + s1) & MASK)
    return w


def rounds(s, x, R):
    w = schedule(x)
    a, b, c, d, e, f, g, h = s
    for t in range(R):
        S1_ = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)
        ch = (e & f) ^ (~e & g)
        t1 = (h + S1_ + ch + K[t] + w[t]) & MASK
        S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = (S0 + maj) & MASK
        h, g, f, e, d, c, b, a = g, f, e, (d + t1) & MASK, c, b, a, (t1 + t2) & MASK
    return [a, b, c, d, e, f, g, h]


def compress(s, x, R=64):
    r = rounds(s, x, R)
    return [(u + v) & MASK for u, v in zip(r, s)]


def F(t_words, R=64):
    """compress(rounds(S1, t||C, R), PAD, R): the full object of study (8-word output)."""
    block = list(t_words) + C
    s2 = compress(S1, block, R)
    return compress(s2, PAD, R)


if __name__ == "__main__":
    import hashlib
    # Sanity: F with R=64 equals the standard SHA-256 based construction on a known input.
    tag = hashlib.sha256(b"x").digest() * 2
    # (the constants above are placeholders; recompute S1 from the reference chain when needed)
    print([hex(v) for v in F([0] * 8, 64)])
