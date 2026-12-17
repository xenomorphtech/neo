"""Exact root selection, filtering and moment tests for TAIL_ALTERNATION.md."""
from fractions import Fraction as F
from itertools import product
from math import prod,comb


def roots(xs,ys,a):
    out=[]
    previous=None
    sign=-1
    for x,y in zip(xs,ys):
        if not y:
            continue
        if sign*y<0:
            out.append(a if previous is None else (previous+x)/2)
            sign=-sign
        previous=x
    return out


def h(k,x):
    v=F(1)
    j=1
    while j<k:
        v=3*v-4*x*v**3
        j*=3
    return v/k


def check_words():
    G=12
    a=F(1,G*G)
    xs=[F(1,100),F(1,64),F(1,20),F(1,7),F(1,2),F(1)]
    k=9
    s=4
    A=(1+F(G**2,k**2))**s
    grid=xs+[F(0),a/2,a]
    hs=[h(k,x) for x in grid]
    count=0
    for ys in product([-1,0,1],repeat=len(xs)):
        rr=roots(xs,ys,a)
        if len(rr)>s:
            continue
        assert all(a<=r<=1 for r in rr)
        for i,(x,v) in enumerate(zip(grid,hs)):
            raw=prod((1-x/r for r in rr),start=F(1))
            p=raw*v**(2*s+2)
            if x<=a:
                assert 0<=p<=1
            else:
                assert raw*ys[i]<=0 and p*ys[i]<=0
                assert abs(p)<=A*k*k*x*v**4
        count+=1
    print(count,'ternary sign patterns with zeros checked exactly')


def moments():
    # Interpolation weights evaluate all low-degree polynomials at zero.
    for m in range(2,10):
        xs=[F(i,m) for i in range(1,m+1)]
        w=[prod(y/(y-x) for y in xs if y!=x) for x in xs]
        assert len(roots(xs,w,F(1,2*m)))==m
        for j in range(m):
            assert sum(v*x**j for x,v in zip(xs,w))==int(j==0)
        for i in range(m):
            approx=w.copy()
            approx[i]=0
            rr=roots(xs,approx,F(1,2*m))
            assert len(rr)<m
            ps=[prod((1-x/r for r in rr),start=F(1)) for x in xs]
            assert sum(p*v for p,v in zip(ps,w))==1
            assert sum(p*v for p,v in zip(ps,approx))<=0
            assert max(map(abs,ps))*abs(w[i])>=1
    print('8 exact signed moment systems and 44 single deletions passed')


def cumulative():
    # One root and three signed knots. Compare a polynomial antiderivative
    # with independent integration on each knot interval by exact quadrature.
    a=F(1,16)
    xs=[F(1,8),F(3,8),F(3,4)]
    ys=[3,-5,2]
    for b in [a,F(1,4),F(1,2)]:
        for l in range(1,4):
            D=a**l/l-a**(l+1)/((l+1)*b)
            assert D>=a**l/(l*(l+1))
            def p(x):
                return (-1)**l*sum(comb(l-1,j)*x**(l-1-j)*(-1)**j*
                    ((x**(j+1)-a**(j+1))/(j+1)-
                     (x**(j+2)-a**(j+2))/((j+2)*b)) for j in range(l))/D
            assert p(F(0))==1 and p(a)==0 and 0<=p(a/2)<=1
            total=0
            for i,right in enumerate(xs):
                left=xs[i-1] if i else a
                def integrand(t):
                    return (1-t/b)*sum((x-t)**(l-1)*y for x,y in zip(xs[i:],ys[i:]))
                total+=(right-left)*(integrand(left)+4*integrand((left+right)/2)+integrand(right))/6
            assert sum(p(x)*y for x,y in zip(xs,ys))==(-1)**l*total/D
    print('9 exact cumulative trace identities passed')


if __name__=='__main__':
    check_words()
    moments()
    cumulative()
