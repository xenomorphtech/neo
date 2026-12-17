"""Exact path ledger, Walsh multiplicity and row cross-term checks."""
from fractions import Fraction as F
from random import Random
from collections import Counter
import numpy as np
from walsh_graph import mul, dot


def margins():
    lo,hi = F('1.5615528128'),F('1.5615528129')
    assert lo**2+lo < 4 < hi**2+hi
    for r in (lo,hi):
        x = (r-F('1.5'))/(13+16*r)
        w,p = F('3.5')+x,10*x
        assert F('1.5562757587') < w/F('2.25') < F('1.5562757588')
        assert F('1.5557155430') < 2*w/(1+w) < F('1.5557155432')
        i,z = F('.5')-x,F('1.5')-x
        g = 2*(i+z)-w
        assert 0 < p < F('.02') and i > p
        assert w-2*F('1.9')+F('.21') < -p
        assert 2*F('.21')+2*r > w
        assert F('1.4')+F('.5')+11*x-2 < -p
        assert w-2*(i+F('1.4'))+F('.21') < -p
        assert 2*i+F('1.65')*r > w and F('1.65')+1-i < F('2.2')
        assert 2*(i+F('.21'))+z*r > w
        assert z-i-g == F('.5')+5*x and z-i-2*g == p
        assert 2*(i+g)+r*(1-16*x) == w


def scramble(rng):
    # Invertible row operations on the index bits.
    e = [1 << k for k in range(7)]
    for _ in range(80):
        i,j = rng.sample(range(7),2)
        e[i] ^= e[j]
    return [sum(dot(a,i)<<k for k,a in enumerate(e)) for i in range(128)]


def block(i,x):
    return mul(i%4,x,4)^mul((i//4)%4,mul(x,x,4),4)


def check(rng):
    d,q = 128,16
    while True:
        perm = scramble(rng)
        f = np.array([[block(perm[i],x%4)+4*block(i,x//4) for i in range(d)]
                      for x in range(q)])
        inputs = [x for x in range(q) if x%4 and x//4]
        if all(len(set(f[x]))==q for x in inputs):
            break
    freq = Counter()
    centered = []
    for x in inputs:
        for t in inputs:
            freq[sum(dot(t,f[x,1<<k])<<k for k in range(7))] += 1
        y = np.arange(q)[:,None]
        X = (y==f[x]).astype(int)
        R = 4*(y%4==f[x]%4)+4*(y//4==f[x]//4)-1
        centered.append(q*X-R)
        cross = R@R.T
        assert np.all(np.abs(cross).sum(axis=1) <= 9*q*q*X.sum(axis=1))
        # Some rows were touched before this step and must be omitted.
        keep = np.array([rng.random() < .8 for _ in range(q)])
        groups = np.array([[rng.randrange(5) for _ in range(q)] for _ in range(9)])
        pair = (groups[:,:,None]==groups[:,None,:])
        for T in pair:
            np.fill_diagonal(T,False)
        partner = pair.sum(axis=0).max(axis=1)
        K = rng.randrange(1,6)
        large = (pair.sum(axis=2)>=K)
        mass = X.sum(axis=1)
        assert K*(large*mass*keep).sum() <= q*(partner*mass).sum()
        before = np.diag(cross).sum()
        after = 0
        for T,bad in zip(pair,large):
            mask = keep & ~bad
            after += np.sum((T+np.eye(q,dtype=int))*cross*mask[None,:]*mask[:,None])
        assert after <= len(groups)*before+9*q*q*(partner*mass).sum()
    Z = np.vstack(centered)/(q*np.sqrt(q*d))
    vals = np.linalg.eigvalsh(Z.T@Z)
    expected = sorted(freq.values())
    assert np.allclose(vals*q*q, [0]*(d-len(freq))+expected, atol=1e-9)
    return max(expected)


if __name__ == '__main__':
    margins()
    rng = Random(1620)
    mult = Counter(check(rng) for _ in range(60))
    print('Coarse transfer: rational ledger, 540 row tests, 4860 children, multiplicities',dict(mult))
