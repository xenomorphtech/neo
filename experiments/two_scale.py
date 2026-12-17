"""Exact checks of the two-scale smooth-generator design in theory/TWO_SCALE.md.
The examples use GF(4), GF(8), GF(16) and rational probabilities.
"""
from fractions import Fraction as F
from math import isqrt


def mul(x,y,q,poly):
    z=0
    while y:
        if y&1:
            z^=x
        y>>=1
        x<<=1
        if x>=q:
            x^=poly
    return z


def code(q,d):
    poly={4:7,8:11,16:19}[q]
    assert all(len({mul(x,y,q,poly) for y in range(q)})==q for x in range(1,q))
    assert d<=q**3
    # Cycle through the quadratic coefficients before taking new linear labels.
    for i in range(d):
        a,b,c=i%q,i//q%q,i//(q*q)
        yield [1-2*((mul(a,mul(x,y,q,poly),q,poly)^mul(b,x,q,poly)^mul(c,y,q,poly))&1)
               for x in range(q) for y in range(q)]


def check(q,d):
    m=q*q
    rows=list(code(q,d))
    p=d//2
    lam=[F(1)]*p + [-F(p,d-p)]*(d-p)
    norm=sum(x*x for x in lam)
    assert sum(lam)==0 and min(map(abs,lam))>=F(1,2)
    # Project away the separator and check both families of columns.
    def project(v):
        alpha=sum(x*y for x,y in zip(v,lam))/norm
        r=[x-y*alpha for x,y in zip(v,lam)]
        assert sum(x*y for x,y in zip(r,lam))==0
        return r
    coarse=[project(v) for v in zip(*rows)]
    assert all(abs(x)<=3 for v in coarse for x in v)
    delta=F(1,2**21)/(m*m+F(d*d,q))
    target=[F(1,4096)+delta*v/norm for v in lam]
    assert sum(x*y for x,y in zip(target,lam))==delta
    # Sum of masses of the plus/minus slots. Opposite signs handle negative terms.
    for i,r in enumerate(rows):
        e=[F(j==i) for j in range(d)]
        a=[F(sum(x*y for x,y in zip(r,s)),m) for s in rows]
        assert all(abs(x-y)<=F(1,q) for x,y in zip(a,e))
        residual=project([x-y for x,y in zip(e,a)])
        assert all(abs(x)<=F(3,q) for x in residual)
        # Paired slots with centers symmetric about one. Slot radius = 1/(64N).
        # Unit curvature gains h^2/2. Signed code columns are scaled by 1/6.
        sc=F(1,8192*m*m)
        sf=F(1,8192*d*d)
        coeff=-delta/lam[i]
        mass_coarse=6*abs(coeff)/sc
        mass_fine=6*abs(coeff)/(q*sf)
        t=F(1,4096)-mass_coarse*sc-mass_fine*sf
        # A neutral slot about 1, with radius 1/16.
        assert t>0 and mass_coarse+mass_fine+512*t<1
        # Linearity of P gives sum r_j * P V_j / m = P a.
        y=project(a)
        out=[F(1,4096)+coeff*(u+v) for u,v in zip(y,residual)]
        assert all(x==target[j]+(coeff if j==i else 0) for j,x in enumerate(out))
    return delta/sum(map(abs,lam))


if __name__=='__main__':
    for q,d in [(4,15),(4,32),(8,63),(8,128),(16,129)]:
        print(f'q={q}, d={d}, raw separation at least {check(q,d)}')
