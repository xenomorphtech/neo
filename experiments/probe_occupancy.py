"""Exact checks for PROBE_OCCUPANCY.md."""
from collections import Counter
from itertools import product
from random import Random
from masked_probe import field


def quotient_check():
    # All weights in eighths, total mass between 1/2 and 1, on four sites.
    # Use all binary linear maps to a one-bit space, paired into families.
    n = 0
    for weights in product(range(9),repeat=4):
        if not 4<=sum(weights)<=8:
            continue
        D = [i for i,w in enumerate(weights) if w]
        for h,k in product(range(4),repeat=2):
            touches = []
            charge = 0
            for i in D:
                hits = [sum(((i^j)&r).bit_count()%2==0 for r in (h,k))
                        for j in D if i!=j]
                charge += weights[i]*max(hits,default=0)
            for r in (h,k):
                bins = Counter((i&r).bit_count()%2 for i in D)
                touched = sum(weights[i] for i in D if bins[(i&r).bit_count()%2]>1)
                assert charge>=touched
                touches.append(touched)
            assert sum(touches)<=4*charge
            n += 1
    print(n,'weighted compression checks passed')


def families():
    # Test the changing field lines at every nonzero probe in GF(64).
    mul,power = field(6)
    s = [a for a in range(64) if power(a,8)==a]
    ts = [a for a in range(1,64) if power(a,21)!=1]
    assert len(ts)==42 and len(s)==8
    maps = [[u^mul(t,power(u,4)) for u in range(64)] for t in ts]
    assert all(len(set(g))==64 for g in maps)
    for u in range(1,64):
        counts = Counter()
        for g in maps:
            line = {mul(w,g[u]) for w in s}
            zs = {z for z in range(64) if g[z] in line}
            assert len(zs)==8 and {0,u}<=zs
            counts.update(zs-{0,u})
        assert sum(counts.values())==252 and max(counts.values())<=6
    print('All 63 probes and 42 twists checked')


def high_coefficient():
    # Compare the bilinear form against its adjoint expression over GF(2^24).
    n = 24
    q = 1<<n
    mul,power = field(n)
    rng = Random(104)
    def trace(x):
        y = 0
        for _ in range(n):
            y ^= x
            x = mul(x,x)
        assert y in (0,1)
        return y
    def frob(x,j):
        return power(x,1<<(j%n))
    for _ in range(36):
        t = rng.randrange(1,q)
        while power(t,(q-1)//3)==1:
            t = rng.randrange(1,q)
        x,z = rng.randrange(q), rng.randrange(q)
        a = [rng.randrange(1,q) for _ in range(3)]
        def twist(y):
            return y^mul(t,frob(y,2))
        u,v = twist(x),twist(z)
        coeff = [0]*n
        direct = 0
        for j,b in enumerate(a,1):
            h = 3*j
            direct ^= mul(b,mul(frob(u,h),v)^mul(u,frob(v,h)))
            for l,r in ((h,0),(0,h)):
                for i,k in product((0,2),repeat=2):
                    c = mul(b,mul(frob(t,l) if i else 1,frob(t,r) if k else 1))
                    coeff[(l+i-r-k)%n] ^= frob(c,-r-k)
        assert coeff[11]==mul(a[2],frob(t,9)) and not coeff[12]
        value = 0
        for j,b in enumerate(coeff):
            value ^= mul(b,frob(x,j))
        assert trace(direct)==trace(mul(z,value))
    print('36 high coefficient and adjoint checks passed')


if __name__=='__main__':
    quotient_check()
    families()
    high_coefficient()
