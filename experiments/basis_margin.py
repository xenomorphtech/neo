"""Exact deletion witnesses for a nested basis of convex polynomial scores.
Only the candidate nodes are chosen with floating point. All tests are rational.
"""
from fractions import Fraction as F
from functools import lru_cache
from loss_margin import (C,R,L,U,coefficients,evaluate,lagrange,product_poly,
                         proposed_nodes)


def weights(n):
    """Coefficients of T_n in the measurement basis modulo affine terms."""
    if n==2:
        return [F(1)]
    s=sum(i**4 for i in range(3,n+1))
    return [F(1-s)]+[F(i**4) for i in range(3,n+1)]


def transform(poly):
    """Ascending monomial coefficients -> basis coefficients modulo affine."""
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


@lru_cache(None)
def features(x,n):
    t=[F(1),(x-C)/R]
    for k in range(2,n+1):
        t.append(2*t[1]*t[-1]-t[-2])
    return [t[2]]+[t[2]+(t[k]-t[k-1])/k**4 for k in range(3,n+1)]


@lru_cache(None)
def scales(n):
    """Maximum loss of each generator, by convexity and endpoint splitting."""
    return [(2*a+b)/3-c for a,b,c in zip(features(L,n),features(U,n),features(F(1),n))]


def size(n):
    return sum(abs(x)*s for x,s in zip(weights(n),scales(n)))


def example(n,h=None,eps=None):
    if h is None:
        h=F(1,4*n)
    if eps is None:
        eps=h*h
    odd=n%2
    nodes,extrema=proposed_nodes(n,h)
    a,b=extrema[0],extrema[-1]
    mid=min(extrema,key=lambda x:abs(x-C))
    assert L<=a<mid<b<=U and L<=nodes[0] and nodes[-1]<=U
    assert a<nodes[odd]<1<nodes[-1]<b
    beta=F(1,n*n) if odd else F(0)
    w=[F(0)]*odd+[F(1,2*(n-odd))]*(n-odd)
    w[odd]+=(sum(x*y for x,y in zip(nodes,w))+nodes[-1]/2-1)/(nodes[-1]-nodes[odd])
    w[-1]+=1-sum(w)
    def masses(y,t):
        low=(b-y-t*(b-mid))/(b-a)
        return low,t,1-t-low
    def losses(v,t):
        assert sum(v)==sum(yi*wi for yi,wi in zip(nodes,v))==1
        assert min(v[odd:])>0 and (not odd or v[0]==0) and t>=0
        for y in nodes[odd:]:
            lo,z,hi=masses(y,t)
            assert lo>0 and hi>0 and lo*a+z*mid+hi*b==y
        atoms=list(zip((a,mid,b),masses(F(1),t)))+[(y,-m) for y,m in zip(nodes,v)]
        return [sum(m*features(x,n)[j] for x,m in atoms) for j in range(n-1)]
    base=losses(w,beta)
    target=base.copy()
    target[-1]+=eps/n**4
    gap=sum(x*y for x,y in zip(weights(n),target))-2
    assert gap>0
    p=product_poly(nodes)
    cards=[lagrange(p,x)+[F(0)] for x in nodes]
    def J(poly):
        return evaluate(poly,mid)-sum(t*evaluate(poly,x)
            for t,x in zip(masses(mid,F(0)),(a,mid,b)))
    jp=J(p)
    jl=[J(card) for card in cards]
    cp=transform(p)
    ci=[transform(card) for card in cards]
    witnesses={}
    for j in range(n-1):
        z=[card[j]/cp[j] for card in ci]
        corr=[x-y*jp for x,y in zip(jl,z)]
        shift=eps/coefficients(n)[-1]
        db=-shift*z[0]/corr[0] if odd else F(0)
        v=[mass+shift*x+db*y for mass,x,y in zip(w,z,corr)]
        val=losses(v,beta+db)
        assert [k for k in range(n-1) if val[k]!=target[k]]==[j]
        witnesses[j+2]=(list(zip(nodes[odd:],v[odd:])),beta+db)
    return target,witnesses,gap,(a,mid,b)


if __name__=='__main__':
    print('d,basis_lower,basis_upper,power_upper,ratio_lower')
    for n in range(10,34):
        assert transform(coefficients(n))==weights(n)
        _,_,gap,_=example(n)
        lower=gap/size(n)
        upper=4/size(n-1)
        power=4/sum(abs(c)*((2*L**k+U**k)/3-1)
                    for k,c in enumerate(coefficients(n-1)) if k>=2)
        assert 0<lower<=upper
        print(n-1,*(f'{float(v):.10g}' for v in (lower,upper,power,lower/power)),sep=',',flush=True)
