"""Exact checks of RENEWAL.md. The code uses only integer counts and ratios."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from random import Random

from four_agreement import spaces
from probe_slice import graph


def schedule():
    P = F(155611,100000)
    w,s,t,u,v,f = map(F,('3.50563','.01132','.49435','.449','.2676','.349'))
    assert P/(2-P)<w and P*F('2.24') < F('3.486')
    assert F('.513')*10-F('3.486')>1
    assert t<4-w and 2*t+s>1
    assert 2*t+F('1.56155')*(F('1.63')-s)>w
    assert F('.63')+F('.76')-t<F('.90')
    margins = [2*(2*t+1-s)-w-u, 4*(t+u)-w-v, 2*(t+2*u+2*v)-w-f,
               2*(t+u+v+f)+F("1.56155")*v-w]
    assert min(margins)>0
    assert F('.90')+5*s<1 and F('.38')+4*s<u
    assert t/2<v and (u+s)/2+2*s<v
    assert 2*f>F('.63') and t>u>f>v and 1-s>t
    assert F('.5')+2*s-v-2*(1-s-t)<0
    for path in product("AB",repeat=3):
        labels,b,z = t,t,1-s
        for side,target in zip(path,(u,v,f)):
            assert 2*(labels+b+z)-w > target
            labels += target
            if side == "B":
                b = target
            elif target != f:
                assert target < z
                z = target
        assert z>=v and 2*labels+F('1.56155')*v>w
    print('All 8 axis schedules passed')
    print('Four budget margins:',*[str(m) for m in margins])


def moment(n,d):
    q = 1 << n
    maps = Random(d).sample(graph(n),d)
    counts = [Counter(A[x] for A in maps) for x in range(1,q)]
    p = [F(sum(a*a for a in c.values()),d*d) for c in counts]
    D = sum(a*a for a in p)
    M = F(q*q,d)
    Y = [sum(p[x-1]*F(counts[x-1][A[x]],d) for x in range(1,q)) for A in maps]
    assert sum(Y)==d*D
    assert D**2 <= sum(y*y for y in Y)/d <= M*M*D+F(q,d)*sum(p)**2
    for x in range(1,q):
        for y in range(1,x):
            assert max(Counter((A[x],A[y]) for A in maps).values()) <= q
    print(f'q={q} d={d}: all two-input atoms and degree moment verified')


def charges():
    rng = Random(9645)
    kernels = list(spaces(8))
    for _ in range(200):
        family = rng.choices(kernels,k=rng.randrange(1,12))
        old = [rng.randrange(10) for _ in range(8)]
        occupied = [i for i,c in enumerate(old) if c]
        kept = [rng.randrange(x+1) for x in old]
        before = sum(c*c for c in kept)
        charge = 0
        for i in occupied:
            charge += old[i]*max((sum(i^j in D for D in family)
                                   for j in occupied if j!=i),default=0)
        jumps = 0
        for D in family:
            bins = Counter()
            untouched = Counter()
            for i in occupied:
                y = min(i^z for z in D)
                bins[y] += kept[i]
                if all(i==j or i^j not in D for j in occupied):
                    untouched[y] += kept[i]
            assert max(untouched.values(),default=0) <= max(kept)
            after = sum(a*a for a in bins.values())
            assert after>=before
            jumps += after-before
            for cap in range(1,11):
                loss = sum(a for a in bins.values() if a>cap)
                assert cap*loss<=after
        assert jumps <= charge*sum(old)
    print('200 weighted child families: charge, untouched cap and retrimming verified')


if __name__ == '__main__':
    schedule()
    moment(3,219)
    moment(4,517)
    charges()
