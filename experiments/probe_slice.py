"""Exact conditional collision and heavy-site tests for PROBE_SLICE.md."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from random import Random

from masked_probe import field


def graph(n):
    q = 1 << n
    mul,power = field(n)
    square = [power(x,2) for x in range(q)]
    return [tuple(mul(a,x)^mul(b,square[x])^mul(c,square[square[x]])
                  for x in range(q)) for a,b,c in product(range(q), repeat=3)]


def sliced(maps, weights, B, r):
    q = len(maps[0])
    total = sum(weights)
    H = 1 << r
    loads = []
    for u in range(1,q):
        sites = Counter()
        for A,w in zip(maps, weights):
            sites[A[u]] += w
        masses = sorted((F(v,total) for v in sites.values()), reverse=True)
        load = sum(p*p/(1+(H-1)*p) for p in masses)
        loads.append(load)
        assert load >= F(1,len(masses)+H-1)
        m = 0
        for t,p in enumerate(masses,1):
            m += p
            assert load >= m*m/(t+(H-1)*m)
        for s in (1,2,3):
            b = F(s,q)
            excess = sum(max(0,p-b) for p in masses)
            assert load >= 4*b*excess/(1+(H-1)*b)**2
    assert max(sum(x==0 for x in A) for A in maps if any(A)) <= B
    # Every difference lies in the same degree-four polynomial family.
    signatures = [[sum(((A[1<<i]&z).bit_count()%2)<<i for i in range(q.bit_length()-1))
                   for z in range(q)] for A in maps]
    cost = diag = 0
    for zs in product(range(q), repeat=r):
        cells = defaultdict(list)
        for i,sig in enumerate(signatures):
            cells[tuple(sig[z] for z in zs)].append(i)
        for ids in cells.values():
            size = sum(weights[i] for i in ids)
            diag += F(sum(weights[i]**2 for i in ids),size*total)
            for u in range(q):
                counts = Counter()
                for i in ids:
                    counts[maps[i][u]] += weights[i]
                cost += F(sum(c*c for c in counts.values()),size*total)
    cost /= q**r
    diag /= q**r
    assert 1+H*sum(loads) <= cost <= B+(q-B)*diag
    assert diag <= min(1,F(q**r*max(weights),total))
    return q**r


def completion(code, q, rng):
    assert len(code) == q**3
    for u in range(1,q):
        for v in range(1,u):
            cells = Counter((A[u],A[v]) for A in code)
            assert len(cells)==q*q and set(cells.values())=={q}
    # Mix two reference families. The shift is linear in the binary input.
    shifted = [tuple(y^(x>>1) for x,y in enumerate(A)) for A in code]
    counts = Counter(code+shifted)
    for size in (q, q**2, q**3):
        maps = rng.sample(list(counts),size)
        signs = sum(sum((-1)**((A[u]&z).bit_count()) for A in maps)**2
                    for u in range(1,q) for z in range(1,q))
        assert size**2+signs <= sum(F(2*q**3,counts[A]) for A in maps)
    print(f'q={q}: all paired evaluations and three mixture bounds verified')


if __name__ == '__main__':
    rng = Random(199)
    tests = 0
    for n in (2,3,4):
        code = graph(n)
        assert len(set(code)) == len(code) or n == 2
        code = list(dict.fromkeys(code))
        assert max(sum(x==0 for x in A) for A in code if any(A)) <= 4
        for _ in range(10):
            subset = rng.sample(code,rng.randrange(2,min(100,len(code))))
            weights = [rng.randrange(1,10) for A in subset]
            for r in (1,2):
                tests += sliced(subset,weights,min(4,2**(n-1)),r)
        tests += sliced(code,[1]*len(code),min(4,2**(n-1)),1)
        if n>=3:
            completion(code,2**n,rng)
    print(tests,'adjoint tuples, exact weighted collision, site and cap bounds')
