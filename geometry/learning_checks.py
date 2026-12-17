"""Independent enumeration of one-bit learning experiments on four input bits."""

from collections import Counter
from functools import lru_cache, reduce
from itertools import combinations
from operator import xor

if __package__:
    from .crosscheck import require
else:
    from crosscheck import require


WORDS = range(16)
AXES = (1, 2, 4, 8)
U = (3, 5, 9)
V = (12, 10, 6)
ORDER = (0,) + AXES + U[:2] + V[:2] + (U[2], V[2])
MASK = (1 << 16) - 1


def subset(indices):
    return sum(1 << i for i in indices)


def bit(table, x):
    return table >> x & 1


def coefficient(table, edge):
    """XOR over the four vertices spanned by an edge's two coordinate axes."""
    return reduce(xor, (bit(table, x) for x in WORDS if x & edge == x))


def optimal_tables():
    # Select optima using every nonempty parity task, independent of the polynomial test.
    targets = [subset(x for x in WORDS if (x & a).bit_count() % 2) for a in range(1, 16)]
    optimal = {t for t in range(1 << 16)
               if all(abs(8 - (t ^ goal).bit_count()) >= 2 for goal in targets)}
    masks = [subset(x for x in WORDS if x & edge == edge) for edge in U + V]
    constants = [0, MASK]
    quadratics, valid = set(), set()
    for h in range(64):
        pure = reduce(xor, (m for i, m in enumerate(masks) if h >> i & 1), 0)
        good = (h & (h >> 3)).bit_count() % 2
        for c in constants:
            for linear in [0] + targets:
                t = c ^ linear ^ pure
                quadratics.add(t)
                if good:
                    valid.add(t)
    checks = [MASK] + [subset(x for x in WORDS if not x & a) for a in AXES]
    passed = {t for t in range(1 << 16) if all(not (t & m).bit_count() % 2 for m in checks)}
    require(optimal == valid and len(valid) == 896, "quadratic classification")
    require(passed == quadratics and len(passed) == 2048, "five checks")
    overlaps = Counter(sum((t ^ d) in optimal for t in optimal) for d in quadratics)
    require(overlaps == {384: 2016, 896: 32}, ("partners", overlaps))
    print("Quadratic tables", len(passed), "optimal", len(optimal), "partner counts", dict(overlaps))
    return optimal, quadratics


def plans(optimal):
    records = {}
    for t in optimal:
        # Only the two measured interactions enter the choice of subsequent queries.
        first = (0,) + AXES + U[:2]
        i, j = (coefficient(t, edge) for edge in U[:2])
        if i:
            last = (U[2], V[1], V[2])
        elif j:
            last = (U[2], V[0], V[2])
        else:
            last = V[:2]
        record = tuple(bit(t, x) for x in first + last)
        require(record not in records, ("adaptive collision", record))
        records[record] = t
    counts = Counter(map(len, records))
    require(counts == {9: 128, 10: 768}, counts)
    require(all(r[:9] not in records for r in records if len(r) == 10), "early stopping collision")
    require(sum(map(len, records)) == 8832, "total lengths")
    print("Adaptive record lengths", dict(counts), "total", sum(map(len, records)))


def fixed(optimal):
    planes = [subset(t) for t in combinations(WORDS, 4) if reduce(xor, t) == 0]
    require(len(planes) == 140, "plane count")
    hist = Counter()
    for mask in range(1 << 16):
        k = mask.bit_count()
        size = len({t & mask for t in optimal})
        hist[k, size] += 1
        if k >= 11:
            bad = sum(not (mask & p) for p in planes)
            require(bad <= 1 and (size == 896) == (bad == 0), ("omitted plane", mask))
        else:
            require(size < 896, ("short set", mask))
    require(hist[10, 416] == 840 and hist[10, 704] == 7168, "ten locations")
    require(hist[11, 704] == 1680 and hist[11, 896] == 2688, "eleven locations")
    for k in range(17):
        best = max(size for budget, size in hist if budget == k)
        wanted = 2**k if k < 10 else (704 if k == 10 else 896)
        got = len({t & subset(ORDER[:k]) for t in optimal})
        require(best == got == wanted, ("fixed curve", k, best, got))
    print("All fixed sets", sum(hist.values()), "ten- and eleven-location record counts",
          sorted((k, size, n) for (k, size), n in hist.items() if k in (10, 11)))


def repair(quadratics):
    # A missing bit is never used in its opposite half-cube. If the
    # inferred error is at the erased input, all visible bits are correct.
    faces = {s: [subset(x for x in WORDS if (x ^ s) & i) for i in AXES] for s in WORDS}
    count = 0
    for s in WORDS:
        for table in quadratics:
            for err in [0] + [1 << x for x in WORDS]:
                seen = (table ^ err) & ~(1 << s)
                syndrome = sum(i for i, face in zip(AXES, faces[s]) if (seen & face).bit_count() % 2)
                location = s ^ syndrome
                visible = seen ^ ((1 << location) if location != s else 0)
                restored = visible | ((visible.bit_count() % 2) << s)
                require(restored == table, ("repair", s, err, table))
                count += 1
    print("One error or none, plus one erased input", count)


def noisy_search(optimal):
    # Cross-check the lower bound with a decision tree search. The first
    # three distinct clean queries can be moved to 0,1,2 by an affine
    # bijection. We test this particular prefix with its three zero answers.
    # The Lean lower bound needs neither this reduction nor this search.
    tables = sorted(optimal)
    all_tables = (1 << len(tables)) - 1
    ones = [subset(i for i, t in enumerate(tables) if bit(t, x)) for x in WORDS]

    def split(available, clean, spent, x):
        # Clean candidates can still return one wrong label. Spent
        # candidates must agree with every future observation.
        for compatible in (ones[x], all_tables ^ ones[x]):
            yield (available ^ (1 << x), clean & compatible,
                   (spent & compatible) | (clean & ~compatible))

    def mass(available, clean, spent):
        # With k distinct reads left each clean candidate requires k+1
        # leaves. Early leaves can be padded with further unused locations.
        k = available.bit_count() - 2
        return (k+1) * clean.bit_count() + spent.bit_count()

    @lru_cache(maxsize=None)
    def works(available, clean, spent):
        k = available.bit_count() - 2
        if mass(available, clean, spent) > 2**k:
            return False
        if (clean | spent).bit_count() <= 1:
            return True
        require(k > 0, "nonpositive query budget")
        choices = []
        for x in WORDS:
            if bit(available, x):
                a, b = sorted(split(available, clean, spent, x),
                              key=lambda child: mass(*child), reverse=True)
                if mass(*a) <= 2**(k-1):
                    choices.append((mass(*a), x, a, b))
        return any(works(*a) and works(*b) for _, _, a, b in sorted(choices))

    node = (MASK, all_tables, 0)
    for x in (0, 1, 2):
        node = tuple(split(*node, x))[1]
    require(not works(*node), "fourteen adaptive probes after zero prefix")
    print("No depth-11 continuation after three clean zeros, states", works.cache_info().currsize)


if __name__ == "__main__":
    tables, all_quadratics = optimal_tables()
    plans(tables)
    fixed(tables)
    repair(all_quadratics)
    noisy_search(tables)
