"""Pure-math reference module: a Davies-Meyer ARX compression at word width u (no protocol semantics).

This is `arx.py` (32-bit) generalised to words of u bits so that the full state space
8u bits can be enumerated exactly for u = 3..6.  At u = 32 it is identical to arx.py.

State: 8 words of u bits.  Block: 16 words of u bits.  Round:

    S1 = rotr(e,r1) ^ rotr(e,r2) ^ rotr(e,r3)     Ch  = (e & f) ^ (~e & g)
    t1 = h + S1 + Ch + K[t] + w[t]
    S0 = rotr(a,s1) ^ rotr(a,s2) ^ rotr(a,s3)     Maj = (a & b) ^ (a & c) ^ (b & c)
    t2 = S0 + Maj
    (a,b,c,d,e,f,g,h) -> (t1+t2, a, b, c, d+t1, e, f, g)          (mod 2^u)

Schedule (GF(2)-linear part + modular additions), with the four small rotations scaled too:
    w[t] = w[t-16] + (rotr(w[t-15],q1) ^ rotr(w[t-15],q2) ^ (w[t-15] >> q3))
                    + w[t-7] + (rotr(w[t-2],p1) ^ rotr(w[t-2],p2) ^ (w[t-2] >> p3))   (mod 2^u)

Rotation scaling (`scale` parameter):
  'floor': r_u = floor(r * u / 32)                      (the default)
  'round': r_u = min(u-1, max(1, round(r * u / 32)))    (never 0, never identity)
Rotations are reduced mod u.  Round constants and the IV are the 32-bit values truncated
to their low u bits; the message length in the padding block is 8u*4 = 32u (the number of
bits in a 4-word message) — see WIDTH.md.

`rounds(s, x, R, u)`   = state after R rounds (no feedforward).
`compress(s, x, R, u)` = rounds(s, x, R, u) + s word-wise mod 2^u.
`compress_batch(S, x, R, u)` = vectorised over a (N, 8) uint32 array of states.
"""
import sys

K32 = [
    0x428A2F98, 0x71374491, 0xB5C0FBCF, 0xE9B5DBA5, 0x3956C25B, 0x59F111F1, 0x923F82A4, 0xAB1C5ED5,
    0xD807AA98, 0x12835B01, 0x243185BE, 0x550C7DC3, 0x72BE5D74, 0x80DEB1FE, 0x9BDC06A7, 0xC19BF174,
    0xE49B69C1, 0xEFBE4786, 0x0FC19DC6, 0x240CA1CC, 0x2DE92C6F, 0x4A7484AA, 0x5CB0A9DC, 0x76F988DA,
    0x983E5152, 0xA831C66D, 0xB00327C8, 0xBF597FC7, 0xC6E00BF3, 0xD5A79147, 0x06CA6351, 0x14292967,
    0x27B70A85, 0x2E1B2138, 0x4D2C6DFC, 0x53380D13, 0x650A7354, 0x766A0ABB, 0x81C2C92E, 0x92722C85,
    0xA2BFE8A1, 0xA81A664B, 0xC24B8B70, 0xC76C51A3, 0xD192E819, 0xD6990624, 0xF40E3585, 0x106AA070,
    0x19A4C116, 0x1E376C08, 0x2748774C, 0x34B0BCB5, 0x391C0CB3, 0x4ED8AA4A, 0x5B9CCA4F, 0x682E6FF3,
    0x748F82EE, 0x78A5636F, 0x84C87814, 0x8CC70208, 0x90BEFFFA, 0xA4506CEB, 0xBEF9A3F7, 0xC67178F2,
]
IV32 = [0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A, 0x510E527F, 0x9B05688C, 0x1F83D9AB, 0x5BE0CD19]
# Public state S1 and public block half C (32-bit values; truncated to u bits at other widths).
S1_32 = [0x46615B35, 0xF4BFBFF7, 0x9F8DC671, 0x83627AB3, 0x60217180, 0x57358661, 0x21A29E54, 0x68B07B4C]
C_32 = [0xF9308A01, 0x9258C310, 0x49344F85, 0xF89D5229, 0xB531C845, 0x836F99B0, 0x8601F113, 0xBCE036F9]

S1_ROT = (6, 11, 25)
S0_ROT = (2, 13, 22)
SIG0_ROT = (7, 18, 3)
SIG1_ROT = (17, 19, 10)


def _scale(r, u, scale):
    if u == 32:
        return r
    if scale == 'floor':
        return (r * u) // 32
    if scale == 'round':
        return min(u - 1, max(1, (r * u + 16) // 32))
    raise ValueError('scale must be floor or round')


def rots(u, scale='floor'):
    """(S1 rots, S0 rots, sigma0 (rot,rot,shift), sigma1 (rot,rot,shift)) at width u, reduced mod u."""
    s1 = tuple(_scale(r, u, scale) % u for r in S1_ROT)
    s0 = tuple(_scale(r, u, scale) % u for r in S0_ROT)
    g0 = (_scale(SIG0_ROT[0], u, scale) % u, _scale(SIG0_ROT[1], u, scale) % u, min(u - 1, _scale(SIG0_ROT[2], u, scale)))
    g1 = (_scale(SIG1_ROT[0], u, scale) % u, _scale(SIG1_ROT[1], u, scale) % u, min(u - 1, _scale(SIG1_ROT[2], u, scale)))
    return s1, s0, g0, g1


class ARX:
    def __init__(self, u=32, scale='floor'):
        if not 3 <= u <= 32:
            raise ValueError('u in 3..32')
        self.u = u
        self.mask = (1 << u) - 1
        self.top = 1 << (u - 1)
        self.K = [k & self.mask for k in K32]
        self.IV = [v & self.mask for v in IV32]
        self.S1 = [v & self.mask for v in S1_32]
        self.C = [v & self.mask for v in C_32]
        self.s1r, self.s0r, self.g0, self.g1 = rots(u, scale)
        self.PAD = [self.top] + [0] * 14 + [32 * u & self.mask]
        self.scale = scale

    def rotr(self, x, n):
        n %= self.u
        return ((x >> n) | (x << (self.u - n))) & self.mask if n else x

    def schedule(self, x):
        w = list(v & self.mask for v in x)
        a, b, c = self.g0
        d, e, f = self.g1
        for t in range(16, 64):
            s0 = self.rotr(w[t - 15], a) ^ self.rotr(w[t - 15], b) ^ (w[t - 15] >> c)
            s1 = self.rotr(w[t - 2], d) ^ self.rotr(w[t - 2], e) ^ (w[t - 2] >> f)
            w.append((w[t - 16] + s0 + w[t - 7] + s1) & self.mask)
        return w

    def rounds(self, s, x, R):
        w = self.schedule(x)
        a, b, c, d, e, f, g, h = (v & self.mask for v in s)
        r1, r2, r3 = self.s1r
        q1, q2, q3 = self.s0r
        m = self.mask
        for t in range(R):
            S1_ = self.rotr(e, r1) ^ self.rotr(e, r2) ^ self.rotr(e, r3)
            ch = (e & f) ^ ((~e) & g)
            t1 = (h + S1_ + ch + self.K[t] + w[t]) & m
            S0 = self.rotr(a, q1) ^ self.rotr(a, q2) ^ self.rotr(a, q3)
            maj = (a & b) ^ (a & c) ^ (b & c)
            t2 = (S0 + maj) & m
            a, b, c, d, e, f, g, h = (t1 + t2) & m, a, b, c, (d + t1) & m, e, f, g
        return [a, b, c, d, e, f, g, h]

    def compress(self, s, x, R):
        r = self.rounds(s, x, R)
        return [(u + v) & self.mask for u, v in zip(r, s)]

    def projection(self, which, bit):
        """Bit positions touched by a flip of `bit` through Sigma1 (which=1) or Sigma0 (which=0):
        {bit - r mod u : r in rotations}."""
        rs = self.s1r if which == 1 else self.s0r
        return sorted(set((bit - r) % self.u for r in rs))


def compress_batch(S, x, R, u=32, scale='floor'):
    """Vectorised compress over states.  S: (N, 8) uint32 numpy array; x: 16 ints.  Returns (N, 8) uint32."""
    import numpy as np
    A = ARX(u, scale)
    w = A.schedule(x)
    m = np.uint32(A.mask)
    uu = np.uint32(u)
    def rotr(v, n):
        n %= u
        return v if n == 0 else (np.right_shift(v, np.uint32(n)) | np.left_shift(v, np.uint32(u - n)))
    a, b, c, d, e, f, g, h = (S[:, i].copy() for i in range(8))
    r1, r2, r3 = A.s1r
    q1, q2, q3 = A.s0r
    for t in range(R):
        S1_ = rotr(e, r1) ^ rotr(e, r2) ^ rotr(e, r3)
        ch = (e & f) ^ ((~e) & g)
        t1 = (h + S1_ + ch + np.uint32(A.K[t]) + np.uint32(w[t])) & m
        S0 = rotr(a, q1) ^ rotr(a, q2) ^ rotr(a, q3)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = (S0 + maj) & m
        a, b, c, d, e, f, g, h = (t1 + t2) & m, a, b, c, (d + t1) & m, e, f, g
    return np.stack([a, b, c, d, e, f, g, h], 1)


def selftest():
    ok = True
    # 1. u = 32 identical to the 32-bit reference arx.py when importable
    try:
        import arx
        import random
        random.seed(1)
        A = ARX(32)
        for _ in range(20):
            s = [random.getrandbits(32) for _ in range(8)]
            x = [random.getrandbits(32) for _ in range(16)]
            R = random.choice([1, 2, 3, 8, 17, 64])
            if A.rounds(s, x, R) != arx.rounds(s, x, R) or A.compress(s, x, R) != arx.compress(s, x, R):
                ok = False; print('FAIL u=32 parity vs arx.py')
    except ImportError:
        print('arx.py not present: skipping u=32 parity (checked by coordinator)')
    # 2. batch parity with scalar at several widths
    import numpy as np
    rng = np.random.default_rng(0)
    for u in (3, 4, 8, 32):
        A = ARX(u)
        S = rng.integers(0, 1 << u, size=(40, 8), dtype=np.uint32)
        x = [int(v) for v in rng.integers(0, 1 << u, size=16)]
        for R in (1, 3, 9):
            v = compress_batch(S, x, R, u)
            s = np.array([A.rounds([int(q) for q in row], x, R) for row in S], dtype=np.uint32)
            if not (v == s).all():
                ok = False; print(f'FAIL batch parity u={u} R={R}')
    # 3. one-active-round law at every width: flipping the top bit of the last schedule word gives
    #    offset (T,0,0,0,T,0,0,0) for EVERY state.
    for u in (3, 4, 5, 8, 32):
        for scale in ('floor', 'round'):
            A = ARX(u, scale)
            T = A.top
            base = [0] * 8 + [T] + [0] * 6 + [32 * u & A.mask]
            for R in (2, 5, 9):
                B = list(base); Bp = list(base); Bp[R - 1] ^= T
                S = rng.integers(0, 1 << u, size=(256, 8), dtype=np.uint32)
                off = (compress_batch(S, B, R, u, scale).astype(np.int64) - compress_batch(S, Bp, R, u, scale).astype(np.int64)) % (1 << u)
                want = np.array([T, 0, 0, 0, T, 0, 0, 0], dtype=np.int64)
                if not (off == want).all():
                    ok = False; print(f'FAIL one-active-round law u={u} scale={scale} R={R}')
    # 4. two-active-round law at u = 32: support 256, equiprobable (sample 2^16, all 256 values present,
    #    each in [320, 512] i.e. within a wide binomial band around 256).
    u = 32; A = ARX(32); T = A.top
    base = [0] * 8 + [T] + [0] * 6 + [256]
    R = 3
    B = list(base); Bp = list(base); Bp[R - 2] ^= T
    S = rng.integers(0, 1 << 32, size=(1 << 16, 8), dtype=np.uint32)
    off = compress_batch(S, B, R, u).astype(np.int64) - compress_batch(S, Bp, R, u).astype(np.int64)
    keys = set(map(tuple, (off % (1 << 32)).tolist()))
    if len(keys) != 256:
        ok = False; print('FAIL two-active-round support', len(keys))
    import collections
    cnt = collections.Counter(map(tuple, (off % (1 << 32)).tolist()))
    if min(cnt.values()) < 150 or max(cnt.values()) > 400:
        ok = False; print('FAIL two-active-round equiprobability', min(cnt.values()), max(cnt.values()))
    # 5. exhaustive at u = 3: the full 2^24-state map is well defined and the one-round law holds for all states
    A = ARX(3)
    B = list(A.PAD); Bp = list(B); Bp[0] ^= A.top
    for start in range(0, 1 << 24, 1 << 18):
        indices = np.arange(start, start + (1 << 18), dtype=np.uint32)
        allS = ((indices[:, None] >> np.arange(0, 24, 3, dtype=np.uint32)) & 7)
        off = (compress_batch(allS, B, 1, 3).astype(np.int64) - compress_batch(allS, Bp, 1, 3).astype(np.int64)) % 8
        if not (off == np.array([A.top, 0, 0, 0, A.top, 0, 0, 0])).all():
            ok = False; print('FAIL exhaustive u=3 one-round law')
            break
    print('OK' if ok else 'FAILED')
    return ok


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(0 if selftest() else 1)
    A = ARX(32)
    print([hex(v) for v in A.compress(A.S1, [0] * 8 + A.C, 64)])
