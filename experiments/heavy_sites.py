"""Exact checks for HEAVY_SITES.md, with all cardinalities and exponents rational."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from random import Random

from four_agreement import spaces
from masked_probe import field
from probe_cone import transform
from probe_local import binary_rank


def parameters():
    for h,pp,ww in [(4,155611,3505621),(5,155609,3505418),(6,155594,3503896),
                    (7,155581,3502578),(8,155570,3501463),(9,155562,3500653),
                    (10,155556,3500046),(10,155611,None)]:
        P = F(pp,100000)
        r = F('1.56155')
        if ww is None:
            w,t,s,u,v,f,k = map(F, ('3.486','.513','.0001','.51','.50','.55','.58'))
            m = 1-F('1.999')/22
            assert w>F('2.24')*P
        else:
            w = F(ww,1000000)
            t = 4-w-F('.000001')
            s = 1-2*t+F('.000002')
            u = 2*(2*t+1-s)-w-F('.00001')
            v = 4*(t+u)-w-F('.0001')
            f = 2*(t+2*u+2*v)-w-F('.0001')
            k = (w-2*t)/r-1+s+F('.00005')
            m = 1-F('2.239')/(2*h+2)
            assert w>P/(2-P)
        assert 2*t+s>1 and 4-w>t and t<k<2*u and s<=F('.01132')
        assert 2*(2*t+1-s)-w>u and 4*(t+u)-w>v and 2*(t+2*u+2*v)-w>f
        assert 2*t+r*(1+k-s)>w and m+k-t+5*s<1
        assert m/2+4*s<u and t/2<v and (u+s)/2+2*s<v
        assert F('.5')+2*s-v-2*(1-s-t)<0
        assert 1-s>t>u>v>F('.267') and f>max(k/2,v)
        assert v-3*s>F('.23') and 8*F('.23')>w/2
        for path in product('AB',repeat=3):
            L,b,z = t,t,1-s
            for side,target in zip(path,(u,v,f)):
                assert 2*(L+b+z)-w>target
                L += target
                if side=='B':
                    b = target
                elif target!=f:
                    assert target<z
                    z = target
            assert z>=v and 2*L+r*v>w
        print(f'agreements={2**h}, w={w}, all schedules and margins passed')


def verify_family():
    # Distinct binary linearized polynomials of degree at most 8. Force
    # a large atom by imposing a zero at x=1 on a portion of the family.
    q,h = 16,3
    mul,power = field(4)
    rng = Random(47)
    coeff = set()
    while len(coeff)<1024:
        a,b,c,d = (rng.randrange(q) for _ in range(4))
        if len(coeff)<512:
            d = a^b^c
        coeff.add((a,b,c,d))
    maps = [[mul(a,x)^mul(b,power(x,2))^mul(c,power(x,4))^mul(d,power(x,8))
             for x in range(q)] for a,b,c,d in coeff]
    n = len(maps)
    counts = [Counter(A[x] for A in maps) for x in range(q)]
    k = h+1
    for cut in (75,100,250,400,600):
        hits = [[x for x in range(1,q) if counts[x][A[x]]>=cut] for A in maps]
        total = sum(map(len,hits))
        sites = sum(c>=cut for row in counts[1:] for c in row.values())
        assert sites*cut<=total
        tuples = 0
        for support in hits:
            tuples += sum(binary_rank(xs)==k for xs in product(support,repeat=k))
        assert tuples<=sites**k
        assert n**(k-1)*tuples>=max(0,total-n*2**h)**k
        if (2*n)**k<n*cut**k:
            assert total<=2*n*2**h
        light = [[c if c<cut else 0 for c in (row[y] for y in range(q))]
                 for row in counts]
        signs = [transform(row) for row in light]
        original = [transform([row[y] for y in range(q)]) for row in counts]
        g = [0]+[sum(v*v for v in row) for row in signs[1:]]
        assert max(g)<=q*cut*n
        assert sum(map(abs,transform(g)))**2 <= q*q*max(g)*sum(g)
        for B in spaces(q):
            for y in range(q):
                raw = sum(original[x][y]**2 for x in B if x)
                tail = sum(signs[x][y]**2 for x in B if x)
                assert raw<=2*tail+2*total*n
    print('Five heavy-site splits on 1024 maps, all reverse energies verified')


if __name__=='__main__':
    parameters()
    verify_family()
