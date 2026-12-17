"""Coarse-row certificates and deletion tests for theory/COARSE_TAIL.md."""
from fractions import Fraction as F
from random import Random
import numpy as np
from walsh_graph import dot, evaluate, mul


def margins():
    for x in (F('.00084'), F('.00115')):
        u = F('4.5')/(F('4.5')+x)
        assert F('3.5') < u*(F('3.5')+x)
        for t in (F(0), F('.001')):
            assert (42*x+12*t)*u-F('.02') > F('.015')
            assert F('.02')-2+(2-t)*u > F('.017')
            assert F('.02')-F('1.5')+(F('1.5')-t)*u > F('.017')
    assert F(9,4)/F('.02') < 113
    assert F(9,4)/F('.98') < 3


def graphs():
    # For the small instance, cycle small maps. Only the witness needs testing.
    q,b = 16,8
    raw = np.array([[(i&1)*(x&1) + 2*(mul(i%b,x//2,b) ^
                    mul(i//b,mul(x//2,x//2,b),b)) for i in range(b*b)]
                    for x in range(q)])
    dual = np.zeros_like(raw)
    for y in range(q):
        for j in range(4):
            dual[y] |= np.array([dot(y,v) for v in raw[1<<j]]) << j
    for rows in (raw,dual):
        yield rows, q, np.arange(q)//2
        for h in range(4):
            proj = np.array([evaluate(x,h,4) for x in range(q)])
            small = proj[1]
            if small:
                coarse = np.array([min(z,z^small) for z in range(4)])
                yield proj[rows], 4, coarse


def check(rows, size, coarse, rng):
    m,d = rows.shape
    a = max(np.bincount(coarse))
    code = coarse[rows]
    assert np.array_equal(code[::2],code[1::2])
    W = (code[:,None,:] == coarse[None,:,None]).reshape(m*size,d).astype(float)
    assert np.sum(W**2) == m*d*a
    rank_bound = (m//2)*len(set(coarse))
    _,sing,vt = np.linalg.svd(W,full_matrices=False)
    V = vt[sing>1e-8]
    assert len(V) <= rank_bound
    cutoff = 1/(8*a*rank_bound)
    for _ in range(24):
        X = (rows[:,None,:] == np.arange(size)[None,:,None]).astype(float)
        mask = np.array(rng.choices([0,1],weights=[1,3],k=m*d)).reshape(m,d)
        Z = (X*mask[:,None,:]).reshape(m*size,d)
        rho = mask.mean()
        assert np.sum(W*Z) == mask.sum()
        captured = np.sum((Z@V.T)**2)/(m*d)
        assert rho**2 <= a*captured + 1e-11
        G = Z.T@Z/(m*d)
        vals = np.linalg.eigvalsh(G)
        excess = np.maximum(vals-cutoff,0).sum()
        assert captured <= excess + rank_bound*cutoff + 1e-11
        assert 4*cutoff*excess <= (G**2).sum()+1e-11
        if rho >= .5:
            assert a*excess >= .125-1e-11


if __name__ == '__main__':
    margins()
    rng = Random(219)
    count = 0
    for g in graphs():
        check(*g,rng)
        count += 1
    assert count == 10
    print(f'Coarse tail: rational margins, {count} graphs and {24*count} individual masks')
