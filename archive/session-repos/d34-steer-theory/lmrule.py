"""Verified additive-difference rule for XOR differences through addition mod 2^n (run this file: exhaustive check)."""
"""Verify a derived rule for XOR differences through addition mod 2^n (Lipmaa-Moriai type).

Rule. For x' = x ^ a, y' = y ^ b, z = x + y, z' = x' + y', z ^ z' = g.  Put d_i = g_i ^ a_i ^ b_i
for i = 0..n-1 (carry-difference sequence). The differential (a, b -> g) is valid, and then has
probability 2^{-W} over uniform (x, y), where W is computed as follows (invalid => probability 0):

    d_0 must be 0.
    for i = 0 .. n-2:
        a_i != b_i          : d_{i+1} is a fresh fair bit                 -> W += 1
        a_i = b_i = 0       : d_{i+1} = d_i AND (x_i ^ y_i)
                                d_i = 0  ->  d_{i+1} must be 0 (else invalid), cost 0
                                d_i = 1  ->  W += 1
        a_i = b_i = 1       : d_{i+1} = d_i OR NOT (x_i ^ y_i)
                                d_i = 1  ->  d_{i+1} must be 1 (else invalid), cost 0
                                d_i = 0  ->  W += 1
    (no condition on the carry d_n leaving the top bit)
"""
import numpy as np


def lm_weight(a, b, g, n):
    d = [((g >> i) & 1) ^ ((a >> i) & 1) ^ ((b >> i) & 1) for i in range(n)]
    if d[0] != 0:
        return None
    W = 0
    for i in range(n - 1):
        ai, bi = (a >> i) & 1, (b >> i) & 1
        if ai != bi:
            W += 1
        elif ai == 0:
            if d[i] == 0:
                if d[i + 1] != 0:
                    return None
            else:
                W += 1
        else:
            if d[i] == 1:
                if d[i + 1] != 1:
                    return None
            else:
                W += 1
    return W


def brute(n, step_a=1, step_b=1):
    N = 1 << n
    xs = np.arange(N, dtype=np.int64)
    bad = 0; checked = 0; dist = {}
    for a in range(0, N, step_a):
        for b in range(0, N, step_b):
            x = xs[:, None]; y = xs[None, :]
            z = (x + y) & (N - 1)
            z2 = ((x ^ a) + (y ^ b)) & (N - 1)
            cnt = np.bincount((z ^ z2).ravel(), minlength=N)
            for gv in range(N):
                w = lm_weight(a, b, gv, n)
                expected = 0 if w is None else (N * N) >> w
                checked += 1
                if cnt[gv] != expected:
                    bad += 1
                    if bad <= 5:
                        print("MISMATCH", n, a, b, gv, "count", cnt[gv], "expected", expected, "W", w)
                else:
                    dist[w] = dist.get(w, 0) + 1
    print(f"n={n}: {checked} (a,b,g) triples checked, mismatches={bad}, weight histogram={dist}")
    return bad


if __name__ == "__main__":
    tot = sum(brute(n) for n in (1, 2, 3, 4, 5))
    tot += brute(6, 3, 5)
    tot += brute(7, 5, 7)
    print("RULE OK" if tot == 0 else "RULE WRONG")
