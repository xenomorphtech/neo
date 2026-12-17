"""Exact finite tests for FOUR_AGREEMENT.md."""
from fractions import Fraction as F
from random import Random

from probe_cone import transform
from probe_slice import graph


def schedule():
    p = F(14,9)+F(2,100000)
    budget, s, t, u, v = map(F, ('3.50021','.0005','.49978','.4963','.480'))
    assert p/(2-p) < budget and F('2.24')*p < F('3.485')
    r = F('1.56155')
    assert r*r+r < 4 and 2*t+r*(F('1.604')-s) > budget
    assert 4-budget > t and t+s/2 > F('.5')
    assert F('.604') + F('.88') - t < F('.985')
    for e, target in [(2*(2*t+1)-budget-5*s,u),
                      (2*(2*t+2*u)-budget-7*s,v),
                      (2*(t+2*u+2*v)-budget-9*s,1)]:
        assert e > target
    assert F('.985')/2+3*s < u and F('.985')+5*s < 1
    assert v+2*(F('.64')-t) > F('.5')
    assert 2*5*F('.514')-F('3.485') > 1
    print('Rational four-step budgets, spectral cutoff and exceptional density checks passed')


def spaces(q):
    seen = {frozenset([0])}
    todo = list(seen)
    while todo:
        B = todo.pop()
        yield B
        for x in range(q):
            C = B.union(y^x for y in B)
            if C not in seen:
                seen.add(C)
                todo.append(C)


def check(n, d):
    q = 1 << n
    maps = Random(d).sample(graph(n),d)
    # g[u] is d^2 times the nonzero row energy.
    rows = []
    for x in range(q):
        counts = [0]*q
        for A in maps:
            counts[A[x]] += 1
        rows.append([w*w for w in transform(counts)])
    g = [0]+[sum(row[1:]) for row in rows[1:]]
    assert max(g) <= q**3*d
    assert sum(map(abs,transform(g)))**2 <= q*q*sum(g)*max(g)
    # Trim at the median for small inputs to exercise nonempty tails.
    cutoff = sorted(g)[q//2]
    count = 0
    for B in spaces(q):
        b = len(B)
        good = [x for x in B if x and g[x] <= cutoff]
        gram_sq = 0
        for A in maps:
            for C in maps:
                hits = sum(A[x]==C[x] for x in good)
                assert A==C or hits<=3
                gram_sq += hits**2
        assert F(gram_sq,b*b*d*d) <= F(1,d)+F(3*(d*d+cutoff),b*q*d*d)
        # Reverse degrees after restricting the forward probes to B.
        total = 0
        for z in range(1,q):
            bins = {}
            for A in maps:
                y = tuple((A[x]&z).bit_count()%2 for x in B)
                bins[y] = bins.get(y,0)+1
            degree = b*sum(a*a for a in bins.values())-d*d
            assert degree==sum(rows[x][z] for x in B if x)
            total += degree
        assert total == sum(g[x] for x in B)
        count += 1
    print(f'q={q}, d={d}, {count} subspaces, trimmed Gram and reverse degrees exact')


if __name__ == '__main__':
    schedule()
    check(3,37)
    check(4,91)
