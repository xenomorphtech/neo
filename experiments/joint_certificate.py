"""Rational interval proof of pairwise feasibility and joint infeasibility.
Run with Python 3.10+ without -O. No external packages.
"""
from fractions import Fraction as F
from math import isqrt
from joint_loss import support

TARGET = (F(9,100), F(1,50), F(3,500))
# Each tuple is a group mean y bracketed by low/high input ratios.
# Add a singleton at 2 when needed to make the overall mean one.
PAIRS = {
    (0,1): [None, (8,7,10), (8,6,10)],
    (0,2): [None, (8,6,10), (8,6,12)],
    (1,2): [(6,4,9), (5,4,7), (5,4,6)]
}
SCALE = 10**16


def bounds(x):
    """Outward bounds for (TV, KL, squared Hellinger) generators."""
    assert F(1,2)<=x<=2
    z=(x-1)/(x+1)
    # log x = 2 atanh z. Bound the omitted series by a geometric tail.
    count=20
    mid=2*sum(z**(2*i+1)/(2*i+1) for i in range(count))
    tail=2*abs(z)**(2*count+1)/((2*count+1)*(1-z*z))
    r=isqrt((x.numerator*SCALE**2)//x.denominator)
    assert F(r,SCALE)**2<=x<F(r+1,SCALE)**2
    tv=abs(x-1)/2
    return ((tv,tv),(x*(mid-tail),x*(mid+tail)),(1-F(r+1,SCALE),1-F(r,SCALE)))


def add(a,b):
    return a[0]+b[0],a[1]+b[1]


def sub(a,b):
    return a[0]-b[1],a[1]-b[0]


def mul(a,b):
    prod=[x*y for x in a for y in b]
    return min(prod),max(prod)


def det(a,b):
    return sub(mul(a[0],b[1]),mul(a[1],b[0]))


def witness(spec):
    if spec is None:
        return [(F(1),F(1),F(1))]
    y,l,h=[F(i,8) for i in spec]
    w=1/(2-y)
    rows=[(w*(h-y)/(h-l),l,y),(w*(y-l)/(h-l),h,y)]
    if w<1:
        rows.append((1-w,F(2),F(2)))
    assert all(m>0 for m,_,_ in rows)
    assert sum(m for m,_,_ in rows)==sum(m*x for m,x,_ in rows)==1
    for b in {r[2] for r in rows}:
        assert sum(m*(x-b) for m,x,y in rows if y==b)==0
    return rows


def triangle(pair):
    vectors=[]
    for spec in PAIRS[pair]:
        v=[(-TARGET[j],-TARGET[j]) for j in pair]
        for m,x,y in witness(spec):
            bx,by=bounds(x),bounds(y)
            v=[add(val,mul((m,m),sub(bx[j],by[j]))) for j,val in zip(pair,v)]
        vectors.append(v)
    # Barycentric numerators at the origin are cyclic determinants.
    d=[det(vectors[i-2],vectors[i-1]) for i in range(3)]
    if d[0][1]<0:
        d=[(-b,-a) for a,b in d]
    assert all(a>0 for a,b in d)
    total=(sum(a for a,b in d),sum(b for a,b in d))
    return [mul(val,(1/total[1],1/total[0])) for val in d]


def tangent_check():
    """Two tangent inequalities for the proof without a grid."""
    for x in [F(17,20), F(23,20)]:
        _,kl,hs=bounds(x)
        logx=mul(kl,(1/x,1/x))
        root=sub((1,1),hs)
        inv=(1/root[1],1/root[0])
        # H(x)=11 x log x + 30(sqrt(x)-1) -26(x-1)
        # H'(x)=11 log x + 15/sqrt(x) -15.
        deriv=sub(add(mul((11,11),logx),mul((15,15),inv)),(15,15))
        if x<1:
            assert deriv[1]<F(-1,2)
        else:
            assert deriv[0]>F(1,2)
        val=sub(sub(mul((11,11),kl),mul((30,30),hs)),(26*(x-1),)*2)
        at_one=add(val,mul(deriv,(1-x,1-x)))
        assert at_one[0]>F(-1,25)


def separator():
    n=64
    x=[F(i,n) for i in range(n//2,2*n+1)]
    v=[]
    for r in x:
        tv,kl,hs=bounds(r)
        v.append(add(sub(tv,mul((11,11),kl)),mul((30,30),hs)))
    # Both stages use upper bounds. All arithmetic in support is rational.
    upper,_=support(x,[hi for lo,hi in v],[-lo for lo,hi in v])
    assert isinstance(upper,F)
    # The knot at 1 is on the grid. On either side |g''| <= 22+30*0.71.
    bound=upper+F(433,10)/(4*n*n)
    target=TARGET[0]-11*TARGET[1]+30*TARGET[2]
    assert bound<F(1,25)<target==F(1,20)
    return upper,bound


if __name__=='__main__':
    tangent_check()
    print('Both tangent bounds passed')
    for pair in PAIRS:
        weights=triangle(pair)
        print(pair,*(f'{float((a+b)/2):.9f}' for a,b in weights))
    top,cap=separator()
    print(f'Grid upper {float(top):.10f}, continuum upper {float(cap):.10f} < 0.04 < 0.05')
