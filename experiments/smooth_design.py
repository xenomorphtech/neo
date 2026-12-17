"""Exact discrete checks of the curvature-slot construction for dyadic d."""
from fractions import Fraction as F


def dot(x,y):
    return sum(a*b for a,b in zip(x,y,strict=True))


def check(d):
    assert d>=4 and d&(d-1)==0
    signs=[[(-1)**((i&j).bit_count()) for i in range(d)] for j in range(d)]
    one,lam,*v=signs
    assert all(dot(a,b)==d*(i==j) for i,a in enumerate(signs) for j,b in enumerate(signs))
    h=F(1,16*(d-2))
    s=h*h/2
    tau=F(1,256*d)
    target=[s*(F(1,4)+tau*r) for r in lam]
    assert dot(lam,target)==s*tau*d>0
    for omit in range(d):
        u=[tau*(r-(d*lam[omit] if i==omit else 0)) for i,r in enumerate(lam)]
        assert dot(lam,u)==0
        t=F(1,4)+sum(u)/d
        b=[dot(a,u)/d for a in v]
        spare=t-2*sum(map(abs,b))
        assert 0<=spare<=t<=F(1,2)
        m=[]
        for j,bj in enumerate(b):
            for sign in (1,-1):
                m.append(2*max(0,sign*bj)+(spare/2 if j==0 else 0))
        assert sum(m)==t and min(m)>=0
        centers=[F(3,4)+(4*i+2)*h for i in range(len(m))]
        singleton=(1-dot(m,centers))/(1-t)
        assert F(3,4)<=singleton<=F(5,4)
        assert all(F(3,4)<y-h<y+h<F(5,4) for y in centers)
        assert sum(w*((y-h)+(y+h))/2 for w,y in zip(m,centers))+(1-t)*singleton==1
        for i in range(d):
            actual=s*sum(w*(1+F((-1)**j*v[j//2][i],2)) for j,w in enumerate(m))
            assert actual==target[i]-(s*tau*d*lam[i] if i==omit else 0)
    return s*tau


if __name__=='__main__':
    for d in (4,8,16,32,64):
        print(f'd={d}: {d} exact projections, raw separation at least {check(d)}')
