"""Exact checks for the tail window and the projected quadratic construction."""
from fractions import Fraction as Q
from itertools import product
from masked_probe import field
from probe_local import binary_rank


def schedule():
    lo,hi = Q('4.91728599309353'),Q('4.91728599309354')
    assert lo**3-5*lo**2+2 < 0 < hi**3-5*hi**2+2
    rlo,rhi = 5-hi+2/hi,5-lo+2/lo
    for r in (rlo,rhi):
        r2,r3 = 5*r-2,25*r-12
        s = (8*r+4*r3)/5
        assert Q('.97195658520') < s < Q('.97195658521')
        assert Q('.97888486900') < 2*r < Q('.97888486901')
        f = r-s/2
        assert Q('.0034')<f<Q('.0036') and s/4-2*f == r3
        assert Q('.001')<f and r2+Q('.004') < r
        assert Q('.53')-Q('.13')/2 < Q('.471')
        assert Q('.53')+r2-1 < Q('.471')
        assert 16*Q('.0034')*Q('1.5') > Q('.06')*r3
        assert Q('.47')<Q('.471')<2*r3
        for n in range(100,2000):
            k = int(n*r)+1
            if k-n*r >= Q(1,4):
                continue
            t = Q(k,n)
            gap = t-r
            b = r2-2*gap
            assert 0<n-2*k<k and r3<b<t
            assert 2*(2-t)<4-t
            assert 2*(1+2*t-1/Q(n))-b < 4-t
            assert 2*(t+b-r-r2)==-2*gap
            assert t+2*b-r-2*r2==-3*gap
            assert t+b-r-r2==-gap
    print('Tail window, simultaneous cutoffs and perturbed Walsh schedules passed')


def model(k,l):
    # E=F_2, with the first l basis vectors as the coefficient subspace.
    B,D = 2**k,2**l
    q = B*B*D
    mul,_ = field(k)
    big,_ = field(2*k+l)
    def trace(x):
        v = 0
        for _ in range(k):
            v ^= x
            x = mul(x,x)
        assert v in (0,1)
        return v
    proj = [sum(trace(mul(x,1<<i))<<i for i in range(l)) for x in range(B)]
    assert set(proj)==set(range(D))
    def value(a,b,c,u):
        x,y,z = u%B,(u//B)%B,u//(B*B)
        first = mul(a,x)^mul(b,y)
        second = trace(mul(a,y)) ^ ((b&z).bit_count()%2)
        return first + B*(second + 2*(big(c,u)%(q//(2*B))))
    basis = [1<<i for i in range(2*k+l)]
    matrices = []
    for j,n in enumerate((k,l,2*k+l)):
        for i in range(n):
            v = [0]*3
            v[j] = 1<<i
            matrices.append([value(*v,u) for u in basis])
    def eval_map(m,u):
        out = 0
        for i,v in enumerate(m):
            if u>>i & 1:
                out ^= v
        return out
    def transpose(m):
        return [sum(((v>>j)&1)<<i for i,v in enumerate(m)) for j in range(len(basis))]
    rates = []
    for family in (matrices,list(map(transpose,matrices))):
        c = [q>>binary_rank(eval_map(m,u) for m in family) for u in range(q)]
        assert sum(c)<=5*q and sum(v>1 for v in c)<=2*B*B
        rates.append(c)
    assert sum(rates[0])==sum(rates[1])
    for t in range(B):
        for x in range(1,B):
            y = mul(x,t)
            for z in range(D):
                u = x+B*(y+B*z)
                assert rates[0][u]==(2 if z==proj[mul(t,y)] else 1)
    for y,z in product(range(B),range(D)):
        expected = B//D if y else (B if z else q)
        assert rates[0][B*(y+B*z)]==expected
    for u,v,w in product(range(B),range(B),range(D)):
        if u or v or w:
            hits = sum((u^mul(v,t)^mul(w,mul(t,t)))==0 for t in range(B))
            assert hits<=2
    print(f'k={k}, l={l}: {2*q} collision rates and {q-1} displacement counts verified')


if __name__=='__main__':
    schedule()
    model(3,1)
    model(4,2)
    model(4,3)
