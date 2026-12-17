"""Exact local and multi-step checks for theory/POSITIVE_BARRIER.md."""
from fractions import Fraction as Q
from itertools import product
from random import Random
import numpy as np


def incidence(rng, n, m):
    G = np.full((m,n),Q(0),dtype=object)
    options = [[Q(1)], [Q(3,5), Q(4,5)], [Q(1,3), Q(2,3), Q(2,3)]]
    for j in range(n):
        v = rng.choice(options[:m])
        G[rng.sample(range(m),len(v)),j] = v
    return G


def check(d, widths, r, seed):
    rng = Random(seed)
    X = np.eye(d,dtype=object)*Q(1)
    # (source, current row, amplitude, has used a light edge)
    paths = [(i,i,Q(1),False) for i in range(d)]
    budget = lost = Q(0)
    prefix = np.zeros_like(X)
    for m in widths:
        n = len(X)
        G = incidence(rng,n,m)
        if seed%2 == 0:
            # Reserve an isolated path so some heavy paths survive every stage.
            G[0,:] = G[:,0] = Q(0)
            G[0,0] = Q(1)
            G[1:,1:] = incidence(rng,n-1,m-1)
        R = G.T @ G - np.eye(n,dtype=object)
        assert R.min() >= 0 and not np.diag(R).any()
        U = X.T @ R
        c = U.max(axis=0)
        a = (c @ X).max()
        assert (U @ X).max() <= a
        budget += a
        prefix += U @ X
        bad = {h for h in range(n) if c[h] >= r*r*max(X[h])}
        for row in G:
            assert sum(row[h]>r for h in range(n) if h not in bad)<=1
        prev = lost
        after = []
        for i,h,b,light in paths:
            if h in bad:
                lost += b*b/d
                continue
            for j,g in enumerate(G[:,h]):
                if g:
                    after.append((i,j,b*g,light or g<=r))
        assert (lost-prev)*r*r <= a
        X = G @ X
        assert np.array_equal(X.T @ X,np.eye(d,dtype=object)+prefix)
        assert X.sum(axis=1) @ X.sum(axis=1) <= d+d*d*budget
        paths = after
    assert lost + sum(b*b/d for _,_,b,_ in paths)==1
    heavy = [(i,j) for i,j,b,light in paths if not light]
    assert len(set(j for _,j in heavy))==len(heavy)
    assert all(b<=r for _,_,b,light in paths if light)
    assert Q(len(heavy),d)**2 <= Q(len(X),d)
    return lost, len(heavy)


def asymmetric(seed):
    rng = Random(seed)
    d = 11
    Z = X = Y = np.eye(d,dtype=object)*Q(1)
    r = Q(3,5)
    for m in [14,8,6,4]:
        n = len(X)
        G = incidence(rng,n,m)
        w = np.array([[Q(rng.randrange(1,8),rng.randrange(1,8)) for _ in range(n)]
                      for _ in range(m)],dtype=object)
        A,B = G*w,G/w
        R = A.T @ B - np.eye(n,dtype=object)
        assert R.min()>=0 and not np.diag(R).any()
        c = (Z.T @ R).max(axis=0)
        bad = c >= r*r*Z.max(axis=1)
        assert (r*r*(Y[bad]**2).sum(axis=0) <= c @ X).all()
        assert ((G[:,~bad]>r).sum(axis=1)<=1).all()
        Z,X,Y = A @ Z,B @ X,G @ Y
        assert (Y**2 <= Z*X).all()
        assert (Y.sum(axis=1)**2 <= Z.sum(axis=1)*X.sum(axis=1)).all()


if __name__=='__main__':
    results = [check(12,widths,r,seed)
               for widths,r,seed in product([[16,9,5,3],[9,7,3,2],[7,4,6,2]],
                                             [Q(1,2),Q(2,3),Q(4,5)],range(10))]
    assert any(h for _,h in results) and any(0<x<1 for x,_ in results)
    for seed in range(20):
        asymmetric(seed)
    print('20 asymmetric chains verified')
    print(f'{len(results)} exact positive chains including width expansions')
