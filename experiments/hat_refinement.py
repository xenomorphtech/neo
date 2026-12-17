"""Exact dyadic interpolation and finite residual projection tests."""
from fractions import Fraction as F
import numpy as np


def value(c,x):
    return sum(a*x**j for j,a in enumerate(c))


def linear(c,x,n):
    i = min(int(x*n),n-1)
    u = x*n-i
    return (1-u)*value(c,F(i,n))+u*value(c,F(i+1,n))


def exact():
    # Convex polynomials on [0,1] with second derivatives bounded by 12.
    count = 0
    for c in ((0,0,6),(1,-1,1,1),(0,0,0,0,1)):
        for n in (4,8,16,32):
            for j in range(41):
                x = F(j,40)
                u = x*n-min(int(x*n),n-1)
                h = 2*min(u,1-u)
                error = value(c,x)-linear(c,x,n)
                assert abs(error)<=6*u*(1-u)/n**2
                i = min(int(x*n),n-1)
                mid = F(2*i+1,2*n)
                coeff = value(c,mid)-linear(c,mid,n)
                assert linear(c,x,2*n)-linear(c,x,n)==h*coeff
                assert abs(error) <= F(3,2)*4*u*(1-u)/n**2
                count += 1
    return count


def adaptive():
    count = 0
    n = 4
    old = {F(i,n) for i in range(n+1)}
    knots = sorted(old | {F(1,11), F(1,6), F(2,5), F(9,10)})
    for c in ((0,0,6),(1,-1,1,1),(0,0,0,0,1)):
        for j in range(101):
            x = F(j,100)
            i = next(i for i in range(len(knots)-1) if knots[i+1]>=x)
            l,h = knots[i:i+2]
            u = (x-l)/(h-l)
            refined = (1-u)*value(c,l)+u*value(c,h)
            correction = sum(t*(value(c,z)-linear(c,z,n))
                             for t,z in ((1-u,l),(u,h)) if z not in old)
            assert refined == linear(c,x,n)+correction
            assert abs(value(c,x)-refined)<=6*(x-l)*(h-x)
            left = F(min(int(x*n),n-1),n)
            assert (x-l)*(h-x)<=(x-left)*(left+F(1,n)-x)
            count += 1
    return count


def trial(seed):
    rng = np.random.default_rng(seed)
    n = 48
    rank = 1+seed%13
    q,_ = np.linalg.qr(rng.normal(size=(n,rank)))
    q = q@q.T
    v = rng.normal(size=(16,n))
    x = v/np.sqrt(abs(v).sum(axis=0).max()*abs(v).sum(axis=1)[:,None])
    lam,u = np.linalg.eigh(x.T@x)
    r = (u*(1-4*lam/3)**2)@u.T
    z = rng.random(n)
    e = rng.uniform(-1,1,(n,n))*z
    y = np.trace(q@e@r)
    assert y*y <= rank*n*np.dot(z,z)+1e-8
    assert abs(np.trace(e@r)) <= np.linalg.norm(r,1)*z.sum()+1e-8
    assert np.linalg.norm(q@r-r@q)>1e-6
    # Splitting the projected trace according to near-knot columns.
    for part in (z<0.25,z>=0.25):
        sub = e*part
        assert np.trace(q@sub@r)**2 <= rank*n*np.dot(z[part],z[part])+1e-8


if __name__ == '__main__':
    for i in range(96):
        trial(i)
    print('Hat refinement:',exact(),'uniform and',adaptive(),'adaptive interpolation checks, 96 projections and 192 column restrictions')
