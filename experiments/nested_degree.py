"""Exact tests for the bounded-curvature triangular basis."""
from fractions import Fraction as F
from functools import lru_cache
import sys
from basis_margin import C,R,L,U,coefficients
from extremal_basis import check

c=F(99,100)
scale=2400

def a(m):
    return (1+m//2)*(c if m%2 else F(1))

@lru_cache(None)
def weights(n):
    w=[scale*k*k*a(n-k) for k in range(3,n+1)]
    return [a(n-2)-sum(w)]+w

def transform(poly):
    p=list(poly)
    v=[F(0)]*(len(p)-2)
    for k in range(len(p)-1,1,-1):
        t=coefficients(k)
        factor=p[k]/t[k]
        for i,x in enumerate(t):
            p[i]-=factor*x
        for i,x in enumerate(weights(k)):
            v[i]+=factor*x
    assert not any(p[2:])
    return v

def features(x,n):
    t=[F(0),F(0),2*((x-C)/R)**2-1]
    g=t[2]
    out=[g]
    for j in range(3,n+1):
        t.append(2*((x-C)/R)*t[-1]-(((x-C)/R) if j==3 else t[-2]))
        g=t[j]-2*t[j-2]+(t[j-4] if j>=4 else 0)-c*g
        out.append(t[2]+g/(scale*j*j))
    return out

def size(n):
    m=[(2*x+y)/3-z for x,y,z in zip(features(L,n),features(U,n),features(F(1),n))]
    assert all(F(4,3)<=x<=F(20,9) for x in m)
    return sum(abs(x)*y for x,y in zip(weights(n),m))

if __name__=='__main__':
    for n in range(3,65):
        assert transform(coefficients(n))==weights(n)
        assert sum(abs(t) for t in weights(n))*5>=F(n*n*(n*n-1),3)
        for s in (F(-1),F(2,7),F(1)):
            v=features(C+R*s,n)
            x,y=F(1),s
            for j in range(2,n+1):
                x,y=y,2*s*y-x
                assert sum(b*t for b,t in zip(weights(j),v))==y
    for n in (16,17,24,25,32,33):
        print(n-1,float(check(n,sys.modules[__name__])),flush=True)
