"""Exhaustive finite cross-check of Neo.Canonical using integer mass units."""
from collections import Counter
from itertools import product


def partitions(n, prefix=()):
    """Restricted growth strings enumerate each unlabeled partition once."""
    if len(prefix) == n:
        yield prefix
        return
    for i in range(max(prefix, default=-1) + 2):
        yield from partitions(n, prefix + (i,))


def grouped_tv(p, q, labels):
    # Inputs use equal denominators. Return twice TV times that denominator.
    a, b = Counter(), Counter()
    for i, label in enumerate(labels):
        a[label] += p[i]
        b[label] += q[i]
    return sum(abs(a[label] - b[label]) for label in set(labels))


def check():
    n, units = 4, 4
    laws = [p for p in product(range(units+1), repeat=n) if sum(p) == units]
    cases = strict = 0
    for f in partitions(n):
        preserves_all = True
        for p, q in product(laws, repeat=2):
            d = [x-y for x,y in zip(p,q)]
            initial = sum(map(abs,d))
            grouped = grouped_tv(p,q,f)
            cancellation = 0
            mixed = False
            for label in set(f):
                fiber = [v for v,b in zip(d,f) if b == label]
                mixed |= min(fiber) < 0 < max(fiber)
                cancellation += min(sum(max(v,0) for v in fiber),
                                    sum(max(-v,0) for v in fiber))
            assert initial-grouped == 2*cancellation
            assert (initial > grouped) == mixed
            refined = [(b,v>0) for b,v in zip(f,d)]
            assert grouped_tv(p,q,refined) == initial
            preserves_all &= initial == grouped
            strict += mixed
            cases += 1
        assert preserves_all == (len(set(f)) == n)
    assert cases == 15*35**2
    return cases, strict


if __name__ == '__main__':
    cases, strict = check()
    print(f'{cases} comparisons passed, {strict} strict, {cases-strict} equal')
