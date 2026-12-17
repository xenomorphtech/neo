"""Exact deletion checks for dimension-dependent degree-optimal scores."""
from fractions import Fraction as F
from math import pi,cos
from basis_margin import C,R,L,U,coefficients,lagrange,product_poly
from functools import lru_cache

A,B=1000,25000

def row(j,n):
    if j==n:
        rest=[24*i*i*A*n for i in range(3,n)]+[B*n**4]
        return [-sum(rest)]+rest
    def a(r):
        return 0 if r%2 else 1+r//2
    rest=[24*i*i*a(j-i) for i in range(3,j+1)]
    return [a(j-2)-sum(rest)]+rest+[0]*(n-j)

@lru_cache(None)
def features(x,n):
    t=[F(1),(x-C)/R]
    for j in range(2,n+1):
        t.append(2*t[1]*t[-1]-t[-2])
    t[0]=t[1]=F(0)
    g=[t[j]-2*t[j-2]+(t[j-4] if j>=4 else 0) for j in range(3,n)]
    return [t[2]]+[t[2]+y/(24*j*j) for j,y in enumerate(g,3)]+[
        t[2]+(t[n]-A*n*sum(g))/(B*n**4)]

def check(n):
    x=[C+R*F(round(2**45*cos(i*pi/n)),2**45) for i in range(n+1)]
    p=product_poly(x)
    cards=[]
    for y in x:
        f=lagrange(p,y)
        v=[F(0)]*(n-1)
        for j in range(n,1,-1):
            r=coefficients(j)
            mult=f[j]/r[j]
            for k,w in enumerate(r):
                f[k]-=mult*w
            for k,w in enumerate(row(j,n)):
                v[k]+=mult*w
        assert not any(f[2:])
        cards.append(v)
    eps=F(1,100)
    coeff=row(n,n)
    out=list(range(1,n-n%2,2))
    mid=min(out,key=lambda i:abs(x[i]-C))
    a,b=x[n-n%2],x[0]
    extra=[i for i in range(1,n+1) if i not in out and x[i]!=a]
    v=[F(0)]*(n+1)
    for i in out+extra:
        r=4*eps/A*(F(1,n)+F(1,min(i,n-i)**2)) if i<n else 3*eps/A
        v[i]=r if i in extra else -r
    v[mid]-=F(1,10)
    idle=eps/10
    rem=1-idle+sum(v[i] for i in out)
    low=(rem*x[1]-sum(v[i]*x[i] for i in out)+idle*C-1)/(x[1]-x[out[-1]])
    assert 0<low<rem
    v[out[-1]]-=low
    v[1]-=rem-low
    v[0]=sum((a-y)*t for y,t in zip(x,v))/(b-a)
    v[n-n%2]=-sum(v)
    def losses(u):
        assert sum(u)==sum(y*t for y,t in zip(x,u))==0
        rest=1+sum(u[i] for i in out)
        moment=1+sum(x[i]*u[i] for i in out)
        assert rest*L<moment<rest*U
        assert all(u[i]>0 for i in extra)
        for i in out:
            mass=-u[i]
            value=mass*x[i]
            if i==mid:
                mass-=sum(u[j] for j in extra)
                value-=sum(u[j]*x[j] for j in extra)
            assert mass*a<value<mass*b
        return [sum(t*features(y,n)[j] for t,y in zip(u,x)) for j in range(n-1)]
    target=losses(v)
    target[-1]+=eps/coeff[-1]
    gap=sum(t*w for t,w in zip(target,coeff))-2
    assert gap>eps/2
    for k,w in enumerate(coeff):
        u=[t+eps*(r[-1]/coeff[-1]-r[k]/w) for t,r in zip(v,cards)]
        actual=losses(u)
        assert [i for i in range(n-1) if actual[i]!=target[i]]==[k]
    scales=[(2*u+v)/3-w for u,v,w in zip(features(L,n),features(U,n),features(F(1),n))]
    assert all(F(4,3)<=t<=F(20,9) for t in scales)
    return gap/sum(abs(t)*s for t,s in zip(coeff,scales))

if __name__=='__main__':
    for n in (16,17,24,25,32,33):
        print('last score',n-1,float(check(n)),flush=True)
