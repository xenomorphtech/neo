"""Exact checks for the separated trace alternation argument."""
from fractions import Fraction as F
from itertools import product
from spectral_scales import X, H, size, value, ONE


def stops(xs, signs, delta):
    roots=[]
    for x,y in zip(xs,signs):
        if y==(-1)**len(roots) and (not roots or x>=roots[-1]+delta):
            roots.append(x)
    return roots


def greedy():
    xs=[F(i,100) for i in (10,11,12,30,41,42,43)]
    a=F(1,12)
    d=32
    count=0
    for delta in (F(1,100),F(2,100),F(4,100)):
        for signs in product((-1,0,1),repeat=len(xs)):
            rr=stops(xs,signs,delta)
            assert all(y-x>=delta for x,y in zip(rr,rr[1:]))
            assert all(signs[xs.index(x)]==(-1)**i for i,x in enumerate(rr))
            if not rr:
                assert max(signs)<=0
                continue
            m=len(rr)
            power=d//m
            power-=(power+1)%2
            assert power%2==1 and d>=power*m>=d//2
            for x,y in zip(xs,signs):
                q=F(1)
                for r in rr:
                    q*=1-x/r
                if any(r<=x<r+delta for r in rr):
                    assert abs(q)**power<=(1+1/a)**d*(delta/a)**power
                else:
                    assert q**power*y<=0
            count+=1
    print(count,'nonempty separated root lists checked exactly')


def response():
    for a,k,G in [(F(1,4),3,6),(F(1,9),9,27),(F(1,16),9,34)]:
        p=H(k,X*(1/a))**2*F(1,k*k)
        assert size(p)<=(7/a)**k
        for i in range(101):
            x=a*i/100
            v=value(p,x)
            assert 0<=v<=1 and x*G**2*v**2<=1
        for b in [a,(1+a)/2,F(1)]:
            q=p*(1-X*(1/b))**5
            assert size(q)<=(7/a)**k*(1+1/a)**5
            assert value(q,F(0))==1
    print('303 rational low interval responses and 9 coefficient comparisons passed')


def local():
    for G,a,s,k,L in [(6,F(1,36),F(1,3),1,3),
                      (12,F(1,36),F(1,3),3,3),
                      (8,F(1,16),F(1,2),3,1)]:
        b=s*s
        D=b/a
        d=1 if G*G*a==1 else 2
        A=(63*D)**(k+d)
        j=0
        shift=(1+b-2*X)*(1/(1-b))
        t,u=ONE,shift
        while ((1+s)/(1-s))**j<6*G*s*A:
            t,u=u,2*shift*u-t
            j+=1
        q=(1-X*(1/a))**d
        filt=(H(k,X*(1/a))*F(1,k))**2
        env=(H(L,X)*F(1,L))**(2*(k+d)+1)
        p=q*filt*env*t*(1/value(t,F(0)))
        assert size(p)<=(7/a)**k*(1+1/a)**d*7**(L*(k+d+1))*11**j
        for x in [F(i,96) for i in range(97)]+[a,b]:
            v=value(p,x)
            if x<=a or x>=b:
                assert abs(v)<=1 and x*G*G*v*v<=1
            else:
                assert v*value(q,x)>=0 and abs(v)<=A
    print('297 rational interval tests passed')


if __name__=='__main__':
    greedy()
    response()
    local()
