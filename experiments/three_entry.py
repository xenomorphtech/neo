"""Compressed trace filters and the two-step elimination on sparse columns."""
from fractions import Fraction
from math import comb
import numpy as np
from sparse_localization import projection


def op(a):
    return np.linalg.norm(a, 2)


def check(seed):
    rng = np.random.default_rng(seed)
    n = 96
    # Retain a rectangle on which the small scales have a two-entry cover.
    prefix = rng.normal(size=(6, n))
    keep = rng.permutation(n)[:64]
    for j in keep:
        prefix[rng.choice(6,4,replace=False),j] = 0
    d = len(keep)
    a = prefix[:, keep]
    r = np.eye(d)-projection(a)
    assert op(abs(r)) <= 1+6*np.log(13)
    blocks = []
    m = np.zeros_like(r)
    for width, weight in [(4,.6),(8,.3)]:
        v = rng.normal(size=(width,n))[:,keep]
        u = rng.uniform(-1,1,(d,width))
        charge = abs(v).sum(axis=0).max()
        gram = (v.T/abs(v).sum(axis=1))@v/charge
        blocks.append((u,v,gram,charge,weight))
        m += weight*gram
    assert op(m@r-r@m)>1e-5
    c = r@m@r
    k = 3**(1+seed%4)
    p = np.eye(d)
    for _ in range(1+seed%4):
        p = 3*p - 4*c@p@p@p
    test = r@(p/k)@(p/k)
    f = rng.normal(size=(d,2))@rng.normal(size=(2,d))
    t = test@(np.eye(d)-projection(f@test))
    assert op(a@t)<1e-8 and op(f@t)<1e-8
    assert np.trace(t) >= d-6-12-2-1e-8
    assert op(t.T@m@t)*k*k <= 1+1e-7
    for u,v,gram,charge,weight in blocks:
        assert op(t.T@gram@t)*weight*k*k <= 1+1e-7
        assert abs(np.trace(u@v@t)) <= d*charge*np.sqrt(len(v)/weight)/k
    # The uncompressed filter need not preserve the kernel of the prefix.
    assert op(a@m@r)>1e-5


def hit(seed):
    rng = np.random.default_rng(seed)
    a,b,n,tail = 24,36,1440,4
    v = np.zeros((b,n))
    owners = rng.integers(a,size=n)
    for j,i in enumerate(owners):
        v[i,j] = 1
        v[rng.choice(np.delete(np.arange(b),i),2,replace=False),j] = rng.choice([-1,1],2)
    top = np.argsort(np.bincount(owners,minlength=a))[-tail:]
    cols = np.isin(owners,top)
    assert cols.sum()*a >= n*tail
    selected = v[:,cols]
    removed = selected[top].copy()
    selected[top] = 0
    assert np.all(np.count_nonzero(selected,axis=0)<=2)
    assert np.linalg.matrix_rank(removed)<=tail
    assert op(abs(projection(selected))) <= 6*np.log(2*b+1)


def selection_probability():
    for m in range(2,33):
        for rows in (m, 2*m, 3*m+1, 7*m):
            for targets in range(m//2+1):
                exact = Fraction(comb(rows-targets, m-targets), comb(rows, m))
                assert exact >= Fraction(m, 2*rows)**targets


if __name__ == '__main__':
    selection_probability()
    for i in range(48):
        check(i)
        hit(i)
    print('48 compressed noncommuting trace filters and 48 sparse column selections passed')
