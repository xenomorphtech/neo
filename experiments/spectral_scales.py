"""Rational coefficient tests for the interval and clustered spectra filters."""
from fractions import Fraction as F
from numpy.polynomial import Polynomial as Poly

X=Poly([F(0),F(1)])
ONE=Poly([F(1)])

def value(p,x):
    v=F(0)
    for c in reversed(p.coef):
        assert isinstance(c,(F,int)),type(c)
        v=v*x+c
    return v


def size(p):
    return sum(abs(x) for x in p.coef)


def H(k,p):
    h=ONE
    while k>1:
        h=3*h-4*p*h**3
        k//=3
    return h


def gap(G,a,s):
    b=s*s
    assert 1<=G*G*a and 4*a<=b<=F(1,2)
    L=k=1
    while 3*L*s<=1:
        L*=3
    while k*k<16*G*G*a:
        k*=3
    d=4*L*L*a
    B=(7/d)**k
    q=(1+s)/(1-s)
    j=0
    shift=(1+b-2*X)*F(1,1-b)
    t,u=ONE,shift
    while q**j<6*G*s*B:
        t,u=u,2*shift*u-t
        j+=1
    h=H(L,X)
    inner=X*h**2
    p=h*H(k,inner*(1/d))*t*(1/(L*k*value(t,F(0))))
    assert value(p,F(0))==1
    assert size(p)<=7**(L*(k+1))*B*11**j
    for x in [F(i,48) for i in range(49)]+[a,b]:
        y=value(inner,x)
        assert 0<=y<=1
        if x<=a:
            assert L**2*x<=4*y<=4*d
        v=value(p,x)
        assert abs(v)<=B
        if x<=a or x>=b:
            assert abs(v)<=1 and G**2*x*v*v<=1, (x,v,type(v),p.coef.dtype)
    print('Gap filter at',a,b,'degree',p.degree())


def clusters(G,upper):
    p=ONE
    for u in upper:
        k=1
        while 2**k<G*size(p):
            k+=1
        p=p*(ONE-X*(1/u))**k
    assert value(p,F(0))==1
    for u in upper:
        for i in range(11):
            assert G*abs(value(p,u*F(10+i,20)))<=1
    print('Cluster filter degree',p.degree())


if __name__=='__main__':
    gap(4,F(1,16),F(1,2))
    gap(8,F(1,64),F(1,3))
    gap(16,F(1,256),F(1,5))
    clusters(8,[F(1,32),F(1,2)])
