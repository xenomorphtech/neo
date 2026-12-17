"""Dyadic sums and weighted binary graph restrictions for Reciprocal Runs."""
from fractions import Fraction as F
from itertools import product
import numpy as np


def dyadic():
    for j in range(161):
        for a in (1, 3, 7):
            x = F(a, 2**j)
            total = sum(min(2**i*x, F(1, 2**i)) for i in range(110))
            assert total**2 <= 16*x


def graphs():
    rng = np.random.default_rng(3721)
    n, d = 5, 17
    points = np.array(list(product(range(2), repeat=n)))
    q = len(points)
    for _ in range(48):
        maps = rng.integers(2, size=(d, n, n))
        weights = rng.integers(0, 9, size=d)
        weights[0] = 0
        pi = weights/weights.sum()
        signs = 1 - 2*((points @ maps @ points.T) % 2)
        R = np.einsum('i,ixw->xw', pi, signs)**2
        p = R.mean(axis=1)
        # Direct equalities on original outputs.
        out = (points @ maps) % 2
        equal = (out[:, None] == out[None, :]).all(axis=-1)
        assert np.allclose(p, np.einsum('i,j,ijx->x', pi, pi, equal))
        B = np.flatnonzero(points[:, -1] == 0)
        X = B[p[B] > q**(-.4)]
        g = (R[X]/np.sqrt(p[X, None])).sum(axis=0)
        assert np.isclose(g.mean(), np.sqrt(p[X]).sum())
        assert np.abs((1-2*(points@points.T % 2)) @ g/q).sum() <= q**.4*np.sqrt(p[X]).sum()+1e-10
        for a in range(n, 0, -1):
            A = np.flatnonzero(points[:, a:].sum(axis=1) == 0)
            P = R[X][:, A].mean(axis=1)
            assert 2*np.sqrt(P).sum() <= np.sqrt(p[X]).sum()+g[A].mean()+1e-10
            # A is now the input. Restricting B merges output classes.
            def gram(b):
                y = (points[A] @ maps.transpose(0, 2, 1)[:, :, :b]) % 2
                return (y[:, None] == y[None, :]).all(axis=-1).astype(float)
            old, new = gram(n-1), gram(n-2)
            collision = np.einsum('i,j,ijw->w', pi, pi, old)
            assert np.allclose(len(B)*collision, R[B][:, A].sum(axis=0))
            delta = new-old
            scale = np.sqrt(pi[:, None]*pi[None, :])
            change = delta.mean(axis=2)*scale
            touched = delta.any(axis=1)
            assert np.linalg.svd(change, compute_uv=False).sum() <= 2*pi@touched.mean(axis=1)+1e-10
            good = collision <= np.median(collision)
            trimmed = (new*good).mean(axis=2)*scale
            assert (trimmed**2).sum() <= (collision*good).mean()+(change*scale).sum()+1e-10
            assert np.isclose(np.trace(trimmed), good.mean())


if __name__ == '__main__':
    dyadic()
    graphs()
    print('483 rational dyadic sums and 240 weighted restrictions checked')
