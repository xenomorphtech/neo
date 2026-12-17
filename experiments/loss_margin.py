"""Exact margin certificates. Trigonometry proposes dyadic nodes only.
Run python3 experiments/loss_margin.py. No third-party packages needed.
"""
from fractions import Fraction as F
from math import cos, pi
from functools import lru_cache

L, U = F(1,2), F(2)
C, R = F(5,4), F(3,4)


@lru_cache(None)
def coefficients(n):
    """Ascending coefficients of T_n((4x-5)/3)."""
    a,b=[F(1)],[-C/R,1/R]
    for _ in range(2,n+1):
        v=[F(0)]*(len(b)+1)
        for i,z in enumerate(b):
            v[i]-=2*C/R*z
            v[i+1]+=2/R*z
        for i,z in enumerate(a):
            v[i]-=z
        a,b=b,v
    return b


def evaluate(p,x):
    s=F(0)
    for a in reversed(p):
        s=x*s+a
    return s


def norm(n,r):
    return sum(abs(a)*r**k for k,a in enumerate(coefficients(n)) if k>=2)


def universal_upper(n,r):
    return 4/norm(n-1,r)


def product_poly(nodes):
    p=[F(1)]
    for x in nodes:
        p=[u-v*x for u,v in zip([F(0)]+p,p+[F(0)])]
    return p


def lagrange(p,x):
    # Exact synthetic division by x_i followed by normalization.
    c=[p[-1]]
    for a in p[-2:0:-1]:
        c.append(a+x*c[-1])
    assert p[0]+x*c[-1]==0
    c.reverse()
    denom=evaluate(c,x)
    return [a/denom for a in c]


def proposed_nodes(n,h):
    def point(t):
        return F(round((1.25+.75*cos(t))*2**36),2**36)
    nodes=sorted(point(((2*i+1)*pi+float(h))/n) for i in range(n))
    extrema=sorted(point(2*i*pi/n) for i in range(n//2+1))
    return nodes,extrema


def example(n,h=F(1,4),eps=F(1,8),check_moments=True):
    """Degree n = dimension + 1. Returns target, all grouped witnesses, gap."""
    assert n>=6
    odd=n%2
    nodes,extrema=proposed_nodes(n,h)
    a,b=extrema[0],extrema[-1]
    mid=min(extrema,key=lambda x:abs(x-C))
    assert L<=a<mid<b<=U and L<=nodes[0] and nodes[-1]<=U
    assert a<nodes[odd]<1<nodes[-1]<b
    beta=F(1,n*n) if odd else F(0)
    # Start with half the mass uniform, then repair its mean at the ends.
    w=[F(0)]*odd+[F(1,2*(n-odd))]*(n-odd)
    w[odd]+=(sum(x*y for x,y in zip(nodes,w))+nodes[-1]/2-1)/(nodes[-1]-nodes[odd])
    w[-1]+=1-sum(w)
    assert min(w[odd:])>0
    def split(y,t):
        low=(b-y-t*(b-mid))/(b-a)
        return (low,t,1-t-low)
    def distribution(weights,t):
        assert sum(weights)==1 and sum(v*x for v,x in zip(weights,nodes))==1
        assert min(weights[odd:])>0 and (not odd or weights[0]==0)
        assert t>=0
        for y in nodes[odd:]:
            low,z,high=split(y,t)
            assert low>0 and high>0 and low*a+z*mid+high*b==y
        return (split(F(1),t),weights)
    def moment(dist,k):
        inp,out=dist
        return (sum(m*x**k for m,x in zip(inp,(a,mid,b)))-
                sum(m*y**k for m,y in zip(out,nodes)))
    base=distribution(w,beta)
    c=coefficients(n)
    target=[moment(base,k) for k in range(n+1)]
    target[n]+=eps/c[n]
    gap=sum(z*v for z,v in zip(c,target))-2
    assert gap>0
    # Interpolate on rounded nodes. The product need not have equal values
    # at the three proposed maxima, so keep the full J(P) correction.
    p=product_poly(nodes)
    cards=[lagrange(p,x)+[F(0)] for x in nodes]
    def J(poly):
        return evaluate(poly,mid)-sum(t*evaluate(poly,x)
            for t,x in zip(split(mid,F(0)),(a,mid,b)))
    jp=J(p)
    jl=[J(poly) for poly in cards]
    witnesses={}
    for k in range(2,n+1):
        coeff=[card[k]/p[k] for card in cards]
        corr=[x-z*jp for x,z in zip(jl,coeff)]
        db=-eps*coeff[0]/(c[n]*corr[0]) if odd else F(0)
        v=[mass+eps*z/c[n]+db*y for mass,z,y in zip(w,coeff,corr)]
        dist=distribution(v,beta+db)
        if check_moments:
            for j in range(2,n+1):
                assert (moment(dist,j)==target[j])==(j!=k)
        witnesses[k]=(list(zip(nodes[odd:],v[odd:])),beta+db)
    return target,witnesses,gap,(a,mid,b)


if __name__=='__main__':
    print('d,raw_lower,raw_upper,scaled_lower,scaled_upper,separator_gap')
    for n in range(10,34):
        _,_,gap,_=example(n)
        bounds=[v for r in (1,2) for v in (gap/norm(n,r),universal_upper(n,r))]
        print(n-1,*(f'{float(v):.9g}' for v in (*bounds,gap)),sep=',')
