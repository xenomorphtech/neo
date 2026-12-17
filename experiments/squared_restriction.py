"""Exact averaging over unequal kernel sizes, including missing partners."""
from fractions import Fraction as F


def subspaces(v):
    seen = {frozenset([0])}
    for x in range(1, v):
        seen |= {D.union(x ^ y for y in D) for D in seen}
    return sorted(seen, key=lambda d: (len(d), sorted(d)))


def check(n):
    v = 2**n
    U = range(v)
    kernels = subspaces(v)
    dual = [[x for x in U if all((x & y).bit_count() % 2 == 0 for y in D)]
            for D in kernels]
    assert all(len(B)*len(D) == v for D, B in zip(kernels, dual))
    signs = [[(-1)**((x & y).bit_count()) for y in U] for x in U]
    tests = [[int(x in B) for x in U] for B in dual]
    tests += [[(x*x+3*x+1) % 7 for x in U]]
    count = 0
    for weights in ([1]*len(kernels), [1+i % 5 for i in range(len(kernels))],
                    [int(len(D) == 2) for D in kernels]):
        probs = [F(i, sum(weights)) for i in weights]
        c = [sum(p for p, D in zip(probs, kernels) if y in D) for y in U]
        for raw in ([1]*v, [int(x % 3 != 0) for x in U], [x % 4 for x in U]):
            law = [F(i, sum(raw)) for i in raw]
            cap = v*max(law)
            charge = sum(law[y]*max([c[y^z] for z in U if y != z and law[z]]+[0])
                         for y in U)
            w = [v*sum(law[y]*law[y^z] for y in U) for z in U]
            assert all(c[z]*w[z] <= cap*charge for z in range(1, v))
            for f in tests:
                hats = [F(sum(a*b for a, b in zip(f, row)), v) for row in signs]
                lhs = 0
                for prob, D, B in zip(probs, kernels, dual):
                    mean = F(sum(f[x] for x in B), len(B))
                    assert mean <= sum(w[y]*hats[y] for y in D)
                    lhs += prob*len(B)*max(0, mean-cap*hats[0])**2
                # A single untrimmed input allows the sharper constant cap^2.
                assert lhs <= cap**2*charge*sum(a*a for a in f)
                count += 1
    return count


if __name__ == '__main__':
    total = sum(check(n) for n in range(2, 5))
    print(total, 'exact size-weighted restriction tests')
