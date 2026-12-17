"""Probe: exact structure of the signed output offset at two active rounds.

Object: Davies-Meyer ARX compression (arx.py reference), one uniform input state,
two blocks differing in the top bit of the penultimate evaluated schedule word.
"""
import sys, collections, numpy as np
sys.path.insert(0, '/home/sdancer/neo/archive/session-repos/arx-astra')
import arx
M = np.uint32(0xFFFFFFFF)
def rotr(x, n): return np.right_shift(x, np.uint32(n)) | np.left_shift(x, np.uint32(32 - n))
def vec_rounds(S, B, R):
    w = arx.schedule(list(B))
    a, b, c, d, e, f, g, h = [S[:, i].copy() for i in range(8)]
    for t in range(R):
        S1_ = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25); ch = (e & f) ^ (~e & g)
        t1 = (h + S1_ + ch + np.uint32(arx.K[t]) + np.uint32(w[t])) & M
        S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22); maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = (S0 + maj) & M
        a, b, c, d, e, f, g, h = (t1 + t2) & M, a, b, c, (d + t1) & M, e, f, g
    return np.stack([a, b, c, d, e, f, g, h], 1)
rng = np.random.default_rng(7)
# 1. parity with scalar
S = rng.integers(0, 1 << 32, size=(50, 8), dtype=np.uint32)
B = [int(x) for x in rng.integers(0, 1 << 32, size=16)]
for R in (1, 3, 8):
    v = vec_rounds(S, B, R)
    s = np.array([arx.rounds([int(x) for x in row], B, R) for row in S], dtype=np.uint32)
    print("parity R", R, bool((v == s).all()))
# 2. last round only: state entering the last round uniform (copy A), copy B = A + (T,0,0,0,T,0,0,0), T = top bit
N = 1 << 20
X = rng.integers(0, 1 << 32, size=(N, 8), dtype=np.uint32)
D = np.zeros((1, 8), dtype=np.uint32); D[0, 0] = 0x80000000; D[0, 4] = 0x80000000
def last_round(X, wlast):
    a, b, c, d, e, f, g, h = [X[:, i].copy() for i in range(8)]
    S1_ = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25); ch = (e & f) ^ (~e & g)
    t1 = (h + S1_ + ch + np.uint32(arx.K[2]) + np.uint32(wlast)) & M
    S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22); maj = (a & b) ^ (a & c) ^ (b & c)
    t2 = (S0 + maj) & M
    return np.stack([(t1 + t2) & M, a, b, c, (d + t1) & M, e, f, g], 1), t1, t2, ch, maj, S1_, S0
YA, t1A, t2A, chA, majA, s1A, s0A = last_round(X, 0)
YB, t1B, t2B, chB, majB, s1B, s0B = last_round((X + D) & M, 0)
def off64(u, v): return (u.astype(np.int64) - v.astype(np.int64)) % (1 << 32)
o1, o2 = off64(t1A, t1B), off64(t2A, t2B)
oa, oe = off64(YA[:, 0], YB[:, 0]), off64(YA[:, 4], YB[:, 4])
print("distinct: t1", len(set(o1.tolist())), "t2", len(set(o2.tolist())), "a", len(set(oa.tolist())), "e", len(set(oe.tolist())), "(a,e) pairs", len(set(zip(oa.tolist(), oe.tolist()))))
for name, o in (("t1", o1), ("t2", o2), ("a", oa), ("e", oe)):
    bits = sorted({i for x in set(o.tolist()) for i in range(32) if x >> i & 1})
    print(f"  {name}-offset: bit positions ever set {bits}; most common {[f'{x:08x}' for x,_ in collections.Counter(o.tolist()).most_common(4)]}")
print("component offsets (distinct):", "S1", len(set(off64(s1A, s1B).tolist())), "Ch", len(set(off64(chA, chB).tolist())), "S0", len(set(off64(s0A, s0B).tolist())), "Maj", len(set(off64(majA, majB).tolist())))
print("Ch offsets:", sorted(set(off64(chA, chB).tolist())), " Maj offsets:", sorted(set(off64(majA, majB).tolist())))
print("S1 offsets:", [f'{x:08x}' for x in sorted(set(off64(s1A, s1B).tolist()))])
print("S0 offsets:", [f'{x:08x}' for x in sorted(set(off64(s0A, s0B).tolist()))])
# does (a-offset, e-offset) correlate with (b31^c31, f31^g31)?
U = ((X[:, 5] ^ X[:, 6]) >> 31) & 1   # f31 ^ g31  -> Ch flip
V = ((X[:, 1] ^ X[:, 2]) >> 31) & 1   # b31 ^ c31  -> Maj flip
print("P(U=1)", U.mean(), "P(V=1)", V.mean())
cnt = collections.Counter(zip(U.tolist(), V.tolist(), oe.tolist()))
for key, c in sorted(cnt.items()): print("  U,V,e-off:", key[0], key[1], f"{key[2]:08x}", c)
EOF = None
