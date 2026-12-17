"""Integer checks for theory/THREE_SCALE.md. No asymptotic fit."""
from fractions import Fraction as Q
from random import Random
import numpy as np


def check(d, n, m, s, seed):
    rng = Random(seed)
    supports = [set(rng.sample(range(n), s)) for _ in range(d)]
    incident = [[i for i, support in enumerate(supports) if a in support]
                for a in range(n)]
    # Python integers throughout, including all matrix products.
    H = np.array([[int(a in c) for c in supports] for a in range(n)], dtype=object)
    P = np.zeros((d,n), dtype=object)
    F = np.zeros((d,d), dtype=object)
    for i, support in enumerate(supports):
        for a in support:
            for k in incident[a]:
                if k == i:
                    continue
                for b in supports[k] - {a}:
                    P[i,b] += 1
                    for j in incident[b]:
                        if j != k:
                            F[i,j] += 1
    I = np.eye(d, dtype=object)
    R = H.T @ H - s*I
    assert np.array_equal(P @ H, (s-1)*R + F)
    assert np.array_equal(P, R @ H.T - H.T*(H.sum(axis=1)-1))
    assert all(sum(P[i]) <= s*(s-1)*max(map(len,incident)) for i in range(d))
    assert P.max() <= F.max()+s
    denom = s*(s-1)
    D = (s-1)*H.T-P
    assert np.array_equal(D @ H + F, denom*I)
    G = np.array([[rng.choice([-1,1]) for _ in range(n)] for _ in range(m)], dtype=object)
    # First factors are unnormalized. Divide their columns by a common
    # maximum and move that maximum into the second factors.
    left = D @ G.T
    blocks = [(left,G @ H), (m*D-left @ G,H), (m*F,I)]
    assert np.array_equal(sum(U @ V for U,V in blocks), m*denom*I)
    costs = []
    for U,V in blocks:
        scale = abs(U).max()
        mass = Q(scale * abs(V).sum(axis=0).max(), m*denom)
        costs.append(U.shape[1]**2*mass)
    print(f'd={d} s={s} max walks={F.max()} block costs={costs}')


def exponents():
    # Powers of d, ignoring logarithmic factors.
    s, n, m = Q(19,92), Q(84,92), Q(71,92)
    assert 1+4*s-2*n == 0
    norm = (1-n-s)/2
    costs = (2*m+norm+s/2, 2*n+s+norm-m/2, 2-2*s)
    assert set(costs) == {Q(73,46)}
    assert 1+max(costs) < Q(13,5)


if __name__=='__main__':
    exponents()
    for case in [(9,5,3,2), (32,19,12,3), (71,49,23,4), (128,96,48,5)]:
        check(*case,seed=1745)
