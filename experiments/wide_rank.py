"""Weighted response with an arbitrary low-rank comparison and dense noise."""
from fractions import Fraction as F
import numpy as np


def trial(seed):
    random = np.random.default_rng(seed)
    n, rows, r = 40, 58, 3
    low = random.normal(size=(rows,r)) @ random.normal(size=(r,n))
    delta = random.normal(size=low.shape)*10**(-seed%5-4)
    if seed%4 == 0:
        delta[:] = 0
    if seed%3 == 0:
        low[0] = delta[0] = 0
    v = low+delta
    a = abs(v).sum(axis=0).max()
    k = 3**(2+seed%3)
    f = a*4.1/k
    weight = 4*(a/(k*f))**2
    d = np.linalg.norm(delta,axis=1)
    e = d.sum()
    b = abs(v).sum(axis=1)
    if e:
        b += n*a*d/e
    scale = np.sqrt(a*np.where(b>0,b,1))
    x = v/scale[:,None]
    z = delta/scale[:,None]
    assert np.linalg.norm(z)**2 <= e**2/(n*a*a)+1e-12
    middle = random.normal(size=(5,n))
    gram = (middle.T/abs(middle).sum(axis=1))@middle/abs(middle).sum(axis=0).max()
    m = gram/2 + weight*x.T@x
    assert np.linalg.norm(m,1) <= 1+1e-12
    p = np.eye(n)
    for _ in range(2+seed%3):
        p = 3*p-4*m@p@p@p
    t = (p/k)@(p/k)
    assert n-np.trace(t) <= len(middle)+r+4*e**2/(n*f*f)+1e-7
    assert np.linalg.norm(x@t,2)*k*np.sqrt(weight) <= 1+1e-8
    u = random.choice([-1,1],size=(n,rows))
    assert np.linalg.norm(u@v@t) <= n*f/np.sqrt(2)+1e-7
    assert np.linalg.norm(middle@t) <= np.sqrt(2*len(middle)*abs(middle).sum()
        *abs(middle).sum(axis=0).max())/k+1e-7


if __name__ == '__main__':
    for i in range(33):
        x = F(i,32)
        h = k = 1
        for _ in range(4):
            assert 0 <= 1-F(h,k)**2 <= k*k*x
            h,k = 3*h-4*x*h**3,3*k
    for i in range(96):
        trial(i)
    print('Wide rank: 132 exact filter bounds and 96 mixed Gram systems')
