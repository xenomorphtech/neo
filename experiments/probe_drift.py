"""Exact finite checks for PROBE_DRIFT.md."""
from fractions import Fraction as Q
from itertools import product
from walsh_graph import dot, mul
from probe_balance import transpose


def schedule():
    den = 107349
    t = [47599,47599]
    r = 2*den-t[0]
    for i in range(7):
        t.append(4*t[0]-r if i==0 else 5*t[-1]-2*t[-3])
    assert r == 167099 and t[-1] == 2973
    t.extend([t[-1]]*3)
    u = [2*t[0]-den]*2
    for j in range(2,len(t)):
        n = sum(t[2:j])+t[j-1]+t[j-2]
        assert 2*n >= r+t[j]
        u.append(max(u[-1],Q(t[j-2]+u[j-2],2)-t[j]))
        assert u[j] <= 0 and t[j] <= t[j-1]
        assert t[j]+u[j] <= t[j-1]+u[j-1]
    assert 2*t[-1]>t[-3] and u[-1]==0
    # Monotonicity of the Walsh cubic on [4.9,5] gives this bracket.
    lo,hi = Q(491728,100000),Q(491729,100000)
    def cubic(x):
        return x**3-5*x**2+2
    assert cubic(lo)<0<cubic(hi)
    for _ in range(40):
        m = (lo+hi)/2
        if cubic(m)<0:
            lo = m
        else:
            hi = m
    def gap(x):
        return 2-2/(x-2/x)-Q(r,den)
    assert Q(610,10**10)<gap(lo)<gap(hi)<Q(611,10**10)
    print('Schedule checked, exponent gap',float(gap(lo)))


def fourier():
    # All linear reductions from 3 bits to 2, including deficient rank.
    maps = []
    for a,b,c in product(range(4),repeat=3):
        P = [(a*(x&1))^(b*((x>>1)&1))^(c*(x>>2)) for x in range(8)]
        W = set(transpose(P,4))
        maps.append((W,[x for x in range(1,8) if P[x]==0]))
    for mask in range(256):
        Z = {x for x in range(8) if mask>>x&1}
        F = [sum((-1)**dot(x,y) for y in Z) for x in range(8)]
        assert sum(x*x for x in F)==8*len(Z)
        assert sum(map(abs,F))**2<=64*len(Z)
        for W,ker in maps:
            diff = 8*len(W&Z)-len(W)*len(Z)
            assert diff==len(W)*sum(F[x] for x in ker)
            assert max(0,diff)<=len(W)*sum(abs(F[x]) for x in ker)
    print('16384 exact subspace restrictions verified')


def triples(q):
    # Coordinate frequency of the linear functional on three coefficients.
    def freq(u,z):
        out = []
        for _ in range(3):
            out.append(sum(b*dot(z,mul(b,u,q))
                           for b in (1<<i for i in range(q.bit_length()-1))))
            u = mul(u,u,q)
        return tuple(out)
    assert len({freq(u,z) for u,z in product(range(1,q),repeat=2)})==(q-1)**2
    # The four-term example vanishes at 1 modulo a one-dimensional space.
    def family_value(u,b,c,e,w):
        u2 = mul(u,u,q)
        u4 = mul(u2,u2,q)
        u8 = mul(u4,u4,q)
        return mul(w,u,q)^mul(b,u2^u,q)^mul(c,u4^u,q)^mul(e,u8^u,q)
    if q==16:
        fs = [[family_value(u,b,0,0,w) for u in range(q)]
              for b,w in product(range(q),range(2))]
        dual = [transpose(f,q) for f in fs]
        for z in range(1,q):
            assert len({f[z] for f in dual}) == (q if z&1 else q//2)
        assert all(len({f[u] for f in fs})==q for u in range(2,q))
    print('Distinct frequencies checked at q =',q)


if __name__=='__main__':
    schedule()
    fourier()
    for q in (4,8,16):
        triples(q)
