"""Sanity check for the D3 x D4 setting (Hermes session; pure ARX, no protocol semantics).

Facts tested:
 F1  block-1 output modular difference after a +A difference in W_7 (A = 2^b), R = 8..12:
     exact per-word pattern (which words equal / equal exactly +-A / free).
 F2  same-message agreement C_R(S + dS, B) == C_R(S, B) never happens for R = 8..11 (and count at 12, 16).
 F3  existential cross-message steered agreement at R = 8 via z3 (dS fixed, dW_0..7 free), then
     Monte-Carlo probability of the found dW pattern over random S.
"""
import sys, time
import numpy as np
import z3

M = np.uint32(0xFFFFFFFF)
K = [0x428A2F98, 0x71374491, 0xB5C0FBCF, 0xE9B5DBA5, 0x3956C25B, 0x59F111F1, 0x923F82A4, 0xAB1C5ED5,
     0xD807AA98, 0x12835B01, 0x243185BE, 0x550C7DC3, 0x72BE5D74, 0x80DEB1FE, 0x9BDC06A7, 0xC19BF174,
     0xE49B69C1, 0xEFBE4786, 0x0FC19DC6, 0x240CA1CC, 0x2DE92C6F, 0x4A7484AA, 0x5CB0A9DC, 0x76F988DA]
K = np.array(K, dtype=np.uint32)


def rotr(x, n):
    return (x >> np.uint32(n)) | (x << np.uint32(32 - n))


def rounds(S, W, R):
    """S: (N,8) uint32; W: (16,) or (N,16) uint32. Returns state after R rounds (no feedforward)."""
    a, b, c, d, e, f, g, h = [S[:, i].copy() for i in range(8)]
    for t in range(R):
        w = W[:, t] if W.ndim == 2 else W[t]
        S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)
        ch = (e & f) ^ (~e & g)
        t1 = h + S1 + ch + K[t] + w
        S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = S0 + maj
        a, b, c, d, e, f, g, h = (t1 + t2), a, b, c, (d + t1), e, f, g
    return np.stack([a, b, c, d, e, f, g, h], axis=1)


def compress(S, W, R):
    return rounds(S, W, R) + S


def zrounds(S, W, R):
    a, b, c, d, e, f, g, h = S
    for t in range(R):
        S1 = z3.RotateRight(e, 6) ^ z3.RotateRight(e, 11) ^ z3.RotateRight(e, 25)
        ch = (e & f) ^ (~e & g)
        t1 = h + S1 + ch + z3.BitVecVal(int(K[t]), 32) + W[t]
        S0 = z3.RotateRight(a, 2) ^ z3.RotateRight(a, 13) ^ z3.RotateRight(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = S0 + maj
        a, b, c, d, e, f, g, h = (t1 + t2), a, b, c, (d + t1), e, f, g
    return [a, b, c, d, e, f, g, h]


rng = np.random.default_rng(12345)
N = 1 << 16
b = 0
A = np.uint32(1 << b)
S = rng.integers(0, 2**32, size=(N, 8), dtype=np.uint64).astype(np.uint32)
W = rng.integers(0, 2**32, size=(N, 16), dtype=np.uint64).astype(np.uint32)
W2 = W.copy(); W2[:, 7] = W[:, 7] + A            # +A modular difference in word 7 (sign +)
print("F1: block-1 output modular difference per word (fraction of pairs with diff==0 / diff==+A / other)")
for R in range(8, 13):
    dS = compress(S, W2, R).astype(np.int64) - compress(S, W, R).astype(np.int64)
    dS = dS % 2**32
    z = (dS == 0).mean(0); pA = (dS == int(A)).mean(0); nA = (dS == 2**32 - int(A)).mean(0)
    row = " ".join(f"w{i}:0={z[i]:.3f}/+A={pA[i]:.3f}/-A={nA[i]:.3f}" for i in range(8))
    print(f"  R={R:2d}  allzero={np.all(dS == 0, axis=1).mean():.5f}  {row}")

print("F2: same-message agreement count C_R(S+dS,B)==C_R(S,B) over N=2^16")
for R in range(8, 13):
    dS = (compress(S, W2, R).astype(np.int64) - compress(S, W, R).astype(np.int64)) % 2**32
    S2 = S.astype(np.int64)
    dS8 = dS.astype(np.uint32)
    out0 = compress(S, W, R)
    out1 = compress(S + dS8, W, R)          # S + (modular difference)
    eq = np.all(out0 == out1, axis=1).sum()
    print(f"  R={R:2d}  agreements={eq}")

print("F3: z3 existential steered cross-message agreement at R = 8 (dS = +A in words a,e)")
t0 = time.time()
Sx = [z3.BitVec(f"s{i}", 32) for i in range(8)]
Wx = [z3.BitVec(f"w{i}", 32) for i in range(16)]
Wy = [z3.BitVec(f"v{i}", 32) for i in range(16)]
sol = z3.Solver()
# padding for a 32-byte payload: W_8 = 0x80000000, W_9..14 = 0, W_15 = bit length (same for both)
for W_ in (Wx, Wy):
    sol.add(W_[8] == z3.BitVecVal(0x80000000, 32))
    for i in range(9, 15): sol.add(W_[i] == 0)
    sol.add(W_[15] == z3.BitVecVal(16 * 32, 32))
dS = [z3.BitVecVal(int(A), 32), 0, 0, 0, z3.BitVecVal(int(A), 32), 0, 0, 0]
Sx2 = [Sx[i] + dS[i] for i in range(8)]
o0 = [x + y for x, y in zip(zrounds(Sx, Wx, 8), Sx)]
o1 = [x + y for x, y in zip(zrounds(Sx2, Wy, 8), Sx2)]
for i in range(8): sol.add(o0[i] == o1[i])
res = sol.check()
print("  z3:", res, f"({time.time()-t0:.1f}s)")
if res == z3.sat:
    m = sol.model()
    Sv = np.array([m[x].as_long() for x in Sx], dtype=np.uint32)
    Wv = np.array([m[x].as_long() for x in Wx], dtype=np.uint32)
    Wvy = np.array([m[x].as_long() for x in Wy], dtype=np.uint32)
    dW = (Wvy.astype(np.int64) - Wv.astype(np.int64)) % 2**32
    dWx = Wvy ^ Wv
    print("  found S   :", [hex(v) for v in Sv])
    print("  found W   :", [hex(v) for v in Wv[:8]])
    print("  found W'  :", [hex(v) for v in Wvy[:8]])
    print("  dW mod    :", [hex(v) for v in dW[:8]])
    print("  dW xor    :", [hex(v) for v in dWx[:8]])
    ok = np.all(compress(Sv[None, :], Wv, 8) == compress((Sv + np.array([int(A),0,0,0,int(A),0,0,0], dtype=np.uint32))[None, :], Wvy, 8))
    print("  numpy check of the z3 solution:", ok)
    # Monte-Carlo probability of this dW pattern over random S
    for sign in (+1, -1):
        dSm = np.array([sign * int(A), 0, 0, 0, sign * int(A), 0, 0, 0], dtype=np.int64) % 2**32
        dSm = dSm.astype(np.uint32)
        Wp = (W.astype(np.int64) + 0) % 2**32   # random base blocks for the MC (same padding words)
        Wp[:, 8] = 0x80000000; Wp[:, 9:15] = 0; Wp[:, 15] = 16 * 32
        Wq = ((Wp.astype(np.int64) + dW[None, :]) % 2**32).astype(np.uint32)
        cnt = np.all(compress(S + dSm, Wq, 8) == compress(S, Wp, 8), axis=1).sum()
        print(f"  MC with this dW pattern, sign {sign:+d}: agreements {cnt}/{N}")
    # generic unsteered baseline
    cnt = np.all(compress(S + np.array([int(A),0,0,0,int(A),0,0,0], dtype=np.uint32), W, 8) == compress(S, W, 8), axis=1).sum()
    print(f"  baseline (same random block both): agreements {cnt}/{N}")
