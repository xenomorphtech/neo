"""Trace tests on every pair of four-bit subspaces and exact power bookkeeping."""
from fractions import Fraction as F
from itertools import product
import numpy as np
from four_agreement import spaces


def ledger():
    x = F(1, 2100)
    w, b, y = F('3.5')+x, F('2.02')*x, 51*x
    t = 4-w
    u = 2*(t+1+t-b)-w-b
    e = x-y/2+b
    assert x-b/2 < 0 and e+b < 0 and F('.5')-u+e/2 < 0
    assert u == F('.5')-F('11.06')*x
    assert t-b+u-y == 1-F('65.08')*x > 0
    r = F('1.561')
    assert r*r+r < 4
    slack = 2*(t+u)+r*(t-b+u-y)-w
    assert slack > F('.00066')
    assert F(14, 9) < 2*w/(1+w) == F(14702, 9451) < r
    print('Spectral restriction exact suffix slack', slack)


def finite():
    rng = np.random.default_rng(42189)
    n, d = 4, 19
    q = 2**n
    pts = np.array(list(product(range(2), repeat=n)))
    sets = [sorted(A) for A in spaces(q)]
    assert len(sets) == 67
    count = 0
    for kind in range(3):
        maps = rng.integers(2, size=(d, n, n))
        if kind == 1:
            maps[:, :, :2] = 0
        if kind == 2:
            maps[:5] = maps[0]
        signs = (1-2*((pts @ maps @ pts.T) % 2)).transpose(1, 2, 0)
        full = signs.reshape(-1, d)
        G = full.T @ full/(d*q*q)
        eig, vectors = np.linalg.eigh(G)
        cap = .8/d
        P = vectors[:, eig > cap]
        low = np.eye(d)-P @ P.T
        trace = ((signs @ P)**2).sum(axis=-1)/d
        assert np.isclose(trace.mean(), eig[eig > cap].sum())
        assert trace.mean()*cap <= (G*G).sum()+1e-12
        for A, B in product(sets, repeat=2):
            rows = signs[np.ix_(A, B)]
            size = len(A)*len(B)
            X = rows.reshape(-1, d)
            child = X.T @ X/(d*size)
            # Equality classes in either orientation give the same Gram.
            for block in (rows, rows.transpose(1, 0, 2)):
                code = np.packbits(block > 0, axis=1)
                eq = (code[:, :, :, None] == code[:, :, None, :]).all(axis=1)
                assert np.allclose(eq.mean(axis=0)/d, child)
            mass = trace[np.ix_(A, B)].mean()
            assert np.isclose(np.trace(P.T @ child @ P), mass)
            assert np.linalg.eigvalsh(low @ (G*q*q-child*size) @ low).min() >= -1e-10
            ranks = np.arange(1, d+1)
            phi = np.linalg.eigvalsh(child)[::-1].cumsum()
            assert np.all(phi <= 2*mass+2*ranks*cap*q*q/size+1e-10)
            count += 1
    print(count, 'subspace pairs checked for sign Grams and projector bounds')


if __name__ == '__main__':
    ledger()
    finite()
