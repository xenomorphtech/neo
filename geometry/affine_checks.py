"""Small affine erasure experiments using integer masks and direct counting."""

from collections import Counter
from functools import lru_cache
from itertools import combinations
from math import comb

if __package__:
    from .crosscheck import require
    from .learning_checks import subset
else:
    from crosscheck import require
    from learning_checks import subset


def linear_spaces(dim, rank):
    """Generate subspaces by closure under adjoining a point, removing duplicates."""
    subspaces = {frozenset([0])}
    for _ in range(rank):
        subspaces = {h.union(x ^ a for x in h)
                     for h in subspaces for a in range(1 << dim) if a not in h}
    return subspaces


def parity_words(n):
    return [subset(x for x in range(n) if (x & s).bit_count() % 2) for s in range(n)]


def is_flat(table, targets, q):
    return all(abs(len(targets) - 2 * (table ^ mask).bit_count()) == q for mask in targets)


def build_family(d):
    """One optimal table per linear space, then all toggles on its translates."""
    q = 1 << d
    n = q * q
    targets = parity_words(n)
    witnesses = {}
    for h in linear_spaces(2*d, d):
        # Restrictions to the subspace determine the distinct mask classes.
        hm = subset(h)
        mask_class = {t & hm: t for t in targets}
        pieces = {subset(x ^ a for x in h) for a in range(n)}
        require(len(pieces) == len(mask_class) == q, ("cosets", d, h))
        e = sum(p & t for p, t in zip(sorted(pieces), sorted(mask_class.values())))
        require(is_flat(e, targets, q), ("coset rule", h))
        for p in pieces:
            require(p not in witnesses and p.bit_count() == q and is_flat(e ^ p, targets, q),
                    ("realization", p))
            witnesses[p] = e
    return witnesses


def gaussian(n, k):
    # Count by splitting on containment in a fixed coordinate hyperplane.
    row = [1] + [0] * k
    for i in range(1, n + 1):
        for j in range(min(i, k), 0, -1):
            row[j] += (1 << (i-j)) * row[j-1]
    return row[k]


def pieces(n, rank):
    return (1 << (n-rank)) * gaussian(n, rank)


@lru_cache(maxsize=None)
def spanning(rank, u):
    return comb(1 << rank, u) - sum(pieces(rank, i) * spanning(i, u) for i in range(rank))


def small_spans(d, u):
    if u == 0:
        return 1
    return sum(pieces(2*d, r) * spanning(r, u) for r in range(d+1))


def nearest(planes):
    targets = parity_words(16)
    optimal = {t for t in range(1 << 16) if is_flat(t, targets, 4)}
    require(len(optimal) == 896, "four-bit optimum count")
    pairs = Counter(a ^ b for a, b in combinations(optimal, 2) if (a ^ b).bit_count() == 4)
    require(set(pairs) == planes and set(pairs.values()) == {192}, "support of minimum edits")
    neighbors = Counter()
    for t in optimal:
        through = Counter()
        for p in planes:
            affine = any((t & p) == (goal & p) or (t & p) == (~goal & p) for goal in targets)
            require(affine == ((t ^ p) in optimal), ("affine restriction", t, p))
            neighbors[t] += affine
            if affine:
                through.update(combinations([x for x in range(16) if p >> x & 1], 2))
        require(len(through) == 120 and set(through.values()) == {3}, ("pair counts", t))
    require(set(neighbors.values()) == {60}, "nearest neighbors")
    print("Minimum-edit planes", len(pairs), "pairs per plane", 192, "neighbors per optimum", 60)
    successes = 0
    for points in combinations(range(16), 4):
        lost = subset(points)
        records = Counter(t & ~lost for t in optimal)
        counts = Counter(records.values())
        wanted = {1: 512, 2: 192} if lost in planes else {1: 896}
        require(counts == wanted, ("record multiplicities", points, counts))
        successes += len(records)
    require(182 * successes == 179 * comb(16, 4) * len(optimal), "uniform Bayes score")
    print("Four random erasures, correct table decisions", successes, "of", 1820 * len(optimal))


def mixed(d, witnesses):
    # At 2t + u = q, every u-subset of an affine q-set hides a pair.
    q = 1 << d
    n = q*q
    results = []
    for errors in range(q//2+1):
        u = q - 2 * errors
        erased = set()
        for p, e in witnesses.items():
            locations = [x for x in range(n) if p >> x & 1]
            for indices in combinations(locations, u):
                lost = subset(indices)
                visible = p ^ lost
                a = 0
                for _ in range(errors):
                    a |= (visible ^ a) & -(visible ^ a)
                b = visible ^ a
                require(a.bit_count() == b.bit_count() == errors and
                        ((e ^ a) ^ ((e ^ p) ^ b)) == lost, ("mixture", p, errors))
                erased.add(lost)
        results.append(len(erased))
        require(len(erased) == small_spans(d, u), ("span recurrence", d, u))
        if u > q//2:
            require(len(erased) == len(witnesses) * comb(q, u), ("unique flat", d, u))
        if u <= d+1:
            require(len(erased) == comb(n, u), ("all covered", d, u))
    require(results == {1: [6, 1], 2: [140, 120, 1],
                        3: [11160, 312480, 635376, 2016, 1]}[d], ("boundary", results))
    print("States", n, "ambiguous erasure patterns by error count", results)


if __name__ == "__main__":
    for dimension in (1, 2, 3):
        realized = build_family(dimension)
        require(len(realized) == (1 << dimension) * gaussian(2*dimension, dimension),
                ("number of affine sets", dimension))
        if dimension == 2:
            nearest(set(realized))
        mixed(dimension, realized)
    require(16 * gaussian(8, 4) == 3212592, "eight-bit count")
    print("Eight-bit count by subspace recurrence", 16 * gaussian(8, 4))
