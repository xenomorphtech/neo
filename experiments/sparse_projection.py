"""Exact tests of incidence products and finite schedules in theory/CASCADE.md."""
from fractions import Fraction as Q
from random import Random
import numpy as np


def schedule(k):
    """Solve 2 n_k = p with n_j = a - b p and s_j = c - e p."""
    a,b,c,e = 1,0,0,0
    for _ in range(k):
        a,b,c,e = 4*a+c,4*b+e+2,2*a+c,2*b+e+1
    p = Q(2*a,2*b+1)
    n,s = Q(1),Q(0)
    for _ in range(k):
        t = 2*n-p
        assert 0 < t and s+2*t < n
        n,s = s+2*t,s+t
    assert 2*n == p and s < n
    return p


def check(d, steps):
    rng = Random(1000+d)
    X = np.eye(d,dtype=object)
    total = Q(1)
    recon = np.zeros_like(X)
    for width,t in steps:
        old = X.shape[0]
        G = np.zeros((width,old),dtype=object)
        for j in range(old):
            G[rng.sample(range(width),t),j] = 1
        Y = G @ X
        U = t*X.T - Y.T @ G
        # Count overlaps on active supports independently of path multiplicity.
        overlaps = G.T @ G - t*np.eye(old,dtype=object)
        counts = (X.T > 0).astype(object) @ overlaps
        assert U.max() <= 0 and abs(U).max() <= X.max()*counts.max()
        assert np.array_equal(U @ X + Y.T @ Y, t*(X.T @ X))
        assert all(X.sum(axis=0) == total)
        total *= t
        recon += (U @ X)/total
        X = Y
    assert all(X.sum(axis=0) == total)
    recon += (X.T @ X)/total
    assert all(isinstance(v,Q) for v in recon.flat)
    assert np.array_equal(recon,np.eye(d,dtype=object))
    print(f'd={d}, {len(steps)} projections, maximum path multiplicity {X.max()}')


if __name__=='__main__':
    costs = [schedule(k) for k in range(1,41)]
    assert costs[:3] == [Q(8,5),Q(36,23),Q(164,105)]
    assert all(x>y for x,y in zip(costs,costs[1:]))
    assert all(p*p+p>4 for p in costs)
    assert costs[-1]**2+costs[-1]-4 < Q(1,10**35)
    print('Exact schedules verified through depth 40')
    check(13,[(10,3),(7,2)])
    check(41,[(32,5),(25,3),(22,2)])
    check(100,[(80,7),(65,4),(54,3),(50,2),(48,2)])
