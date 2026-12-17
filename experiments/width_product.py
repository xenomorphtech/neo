"""Product widths, peaked polynomial interpolation and kernel tests."""
from math import ceil, log2, log, pi, sin, sqrt
import numpy as np


def peaked(t, x):
    k = ceil(pi/(2*t))
    k += 1-k%2
    c = sin(pi/(2*k))/t
    assert 0 < c <= 1
    return t*np.sin(k*np.arcsin(c*x))


def filters():
    for d in (2, 4, 8, 16, 64, 256, 1024, 4096):
        for j in {1, 2, d//2}:
            t = sqrt(j/d)
            x = np.sqrt(np.arange(d+1)/d)
            y = peaked(t, x)
            assert abs(y[j]-t) < 1e-12 and np.max(abs(y)) <= t+1e-12
            # The J=1 case permits eliminating all levels except j>=2.
            if j == 1:
                assert np.allclose(x[:2], y[:2])


def product(q):
    i = np.eye(q)
    a = np.ones_like(i)/q
    v = np.vstack((np.kron(np.ones((1,q)), i), np.kron(i, np.ones((1,q)))))/2
    x = v/sqrt(q/2)
    p = np.kron(i-a,i-a)
    assert np.max(abs(x@p)) < 1e-12
    assert abs(np.linalg.norm(p,1)-(2-2/q)**2) < 1e-12
    assert np.isclose(np.trace(p),(q-1)**2)
    t = sqrt(.5)
    h = (1-peaked(t,1))*v @ np.kron(a,a)
    assert np.linalg.matrix_rank(h) == 1
    assert np.isclose(np.linalg.norm((v-h)/sqrt(q/2), 2), t)
    assert abs((v-h)@np.tile([1,-1],q*q//2)).sum() <= t*q*q


def widths():
    for r in range(8,129):
        d = 2**r
        s = ceil((3*r+log2(r))/2)
        q = 2**s
        p = d/q
        assert .5 < p*sqrt(d*log(q)) < 2
        assert p*p/2 < p/64
        # log of f times the kernel projector column norm, with m=N/64.
        assert -.5*(d*log(q)+log(p/64))-log(16)+d*log(2-2/q) < -10


def noncommuting(seed):
    rng = np.random.default_rng(seed)
    n = 96
    identity = np.eye(n)
    factors = [np.linalg.qr(rng.normal(size=(n, w)))[0] for w in (1, 2, 4)]
    projections = [v@v.T for v in factors]
    r = identity
    for p in projections:
        r = r @ (identity-p)
    tail = rng.normal(size=(3,n))
    basis = np.linalg.qr((tail@r).T)[0]
    test = r @ (identity-basis@basis.T)
    assert np.linalg.norm(tail@test) < 1e-10
    assert np.trace(test) >= 3*n/4-3
    op = lambda x: np.linalg.norm(x, 2)
    for i,p in enumerate(projections):
        cost = sum(op(p@q-q@p) for q in projections[:i])
        assert op(p@test) <= cost+1e-10
        v = factors[i].T
        a = abs(v).sum(axis=0).max()
        assert np.linalg.norm(v@test) <= cost*sqrt(n)*a+1e-10


if __name__ == '__main__':
    filters()
    for q in (8,16,32):
        product(q)
    widths()
    for seed in range(32):
        noncommuting(seed)
    print('32 noncommuting tests, 121 dyadic width scales, peaked filters and 3 explicit product kernels passed')
