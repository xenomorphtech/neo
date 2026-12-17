"""Independent finite checks for the geometry notes. Only the standard library is needed."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations, permutations, product
from math import factorial


def require(claim, case):
    if not claim:
        raise AssertionError(case)


def cube():
    # Lexicographic coordinates represented by bits 2, 1, 0 of a small integer.
    vertices = range(8)
    edges = [(x, y) for x, y in combinations(vertices, 2) if (x ^ y).bit_count() == 1]

    def twist(x):
        return x ^ int(x & 6 == 6)

    def exchange(x):
        return (x & 2) | (x & 1) << 2 | x >> 2

    def bent(x):
        return twist(exchange(twist(x)))

    def histogram(f):
        return Counter((f(x) ^ f(y)).bit_count() for x, y in edges)

    def affine(p):
        return all(p[x ^ y] == p[x] ^ p[y] ^ p[0] for x in vertices for y in vertices)

    require(histogram(twist) == {1: 8, 2: 4}, "twist edges")
    require(histogram(bent) == {1: 7, 2: 4, 3: 1}, "conjugate edges")
    for x in vertices:
        require(twist(twist(x)) == x, "involution")
        require(twist(bent(twist(x))) == exchange(x), "conjugation")
    counts = Counter()
    for p in permutations(vertices):
        inv = {y: x for x, y in enumerate(p)}
        target = tuple(p[twist(inv[y])] for y in vertices)
        require(not affine(target), ("affine relabeling", p))
        if all((p[x] ^ p[y]).bit_count() == 1 for x, y in edges):
            counts["isometries"] += 1
            require(affine(p), ("nonaffine edge preserver", p))
        counts["permutations"] += 1
    require(counts["isometries"] == 8 * factorial(3), counts)
    print("Cube permutations", counts["permutations"], "isometries", counts["isometries"])
    for f, threshold in [(twist, 8), (bent, 6)]:
        agreement = Fraction(histogram(f)[1], len(edges))
        k = 0
        while agreement**k > Fraction(1, 20):
            k += 1
        require(k == threshold, ("sampling", f, k))
        print(f.__name__, "samples for 95% detection", k, "exact miss risk", agreement**k)


def optimal_scores(labels, dimension):
    """Maximize correct count over adaptive trees by splitting each remaining subcube."""
    all_inputs = (1 << (1 << dimension)) - 1
    ones = sum(v << i for i, v in enumerate(labels))
    positive = [sum(1 << x for x in range(1 << dimension) if x & (1 << j))
                for j in range(dimension)]

    @cache
    def best(mask, k):
        count = mask.bit_count()
        yes = (mask & ones).bit_count()
        if not k or yes in (0, count):
            return max(yes, count - yes)
        # A repeated read cannot improve a hard-budget optimum.
        return max(best(mask & bit, k - 1) + best(mask & ~bit, k - 1)
                   for bit in positive if mask & bit not in (0, mask))

    return [best(all_inputs, k) for k in range(dimension + 1)]


def prediction():
    for n in range(7):
        dimension = n + 2
        inputs = range(1 << dimension)
        target = [((x >> 2).bit_count() % 2) ^ int(x & 3 == 3) for x in inputs]
        curve = optimal_scores(target, dimension)
        expected = [2 << n] * n + [3 << n, 3 << n, 4 << n]
        require(curve == expected, ("budget", n, curve))
        for pivot in range(2, dimension):
            encoded = [x ^ ((target[x] ^ ((x >> pivot) & 1)) << pivot) for x in inputs]
            require(all(encoded[encoded[x]] == x for x in inputs), ("reversibility", n))
            require(all((encoded[x] >> pivot) & 1 == target[x] for x in inputs), ("read", n))
            distortion = max(abs((encoded[x] ^ encoded[y]).bit_count() - (x ^ y).bit_count())
                             for x, y in combinations(inputs, 2))
            require(distortion == 1, ("additive distance error", n, pivot))
        print("Ordinary bits", n, "raw correct counts", curve, "out of", len(target))

    for n in range(1, 5):
        m = 1 << n
        # Each edge pairs inputs indistinguishable when its direction is hidden.
        edges = [[(x, x ^ (1 << i)) for x in range(m) if not x & (1 << i)]
                 for i in range(n)]
        parity = tuple(x.bit_count() % 2 for x in range(m))
        winners = []
        for f in product((0, 1), repeat=m):
            advantage = [sum(f[x] == f[y] for x, y in group) for group in edges]
            diff = sum(a != b for a, b in zip(f, parity))
            near = min(diff, m - diff)
            require(max(advantage) <= near <= sum(advantage), ("stability", f))
            require(2 * diff * (m - diff) <= m * sum(advantage), ("quadratic", f))
            if not any(advantage):
                winners.append(f)
        require(set(winners) == {parity, tuple(1 - p for p in parity)}, ("classification", n))
    print("Parity classification and stability verified for all 1 to 4 bit Boolean functions")


def sparse():
    for n in range(1, 11):
        count = 1 << (n + 1)
        controls = count // 2 - 1
        outputs = [x ^ int(x >> 1 == controls) for x in range(count)]
        require(sum(x != y for x, y in enumerate(outputs)) == 2, ("moved", n))
        require(all(outputs[y] == x for x, y in enumerate(outputs)), ("involution", n))
        require(all(outputs[-1] & 1 != outputs[(count - 1) ^ (1 << i)] & 1
                    for i in range(n + 1)), ("sensitivity", n))
        # First k with a miss rate of at most one half. Compare integer powers.
        lo, hi = 0, 1 << n
        while lo + 1 < hi:
            k = (lo + hi) // 2
            if 2 * (count - 2)**k <= count**k:
                hi = k
            else:
                lo = k
        require(2 * (count - 2)**lo > count**lo and 2 * (count - 2)**hi <= count**hi,
                ("exact crossing", n))
        require(1 << (n - 1) <= hi <= 1 << n, ("sampling bounds", n))
        if n == 10:
            require(hi == 710, ("ten controls", hi))
            print("Sparse change with 10 controls, samples for 50% detection", hi)


def losses():
    # Each positive row is an original label's weight. Merging sends it to one of two bins.
    checked = 0
    worst = Fraction()
    for weights in product(range(4), repeat=5):
        for merged in product(range(2), repeat=5):
            bins = defaultdict(list)
            for label, group in enumerate(merged):
                bins[group].append(label)
            loss = sum(weights) - sum(max(weights[i] for i in row) for row in bins.values())
            largest = 0
            for question in range(1 << 5):
                err = 0
                for row in bins.values():
                    totals = [0, 0]
                    for i in row:
                        totals[question >> i & 1] += weights[i]
                    err += min(totals)
                largest = max(largest, err)
            require(largest <= loss <= 2 * largest, (weights, merged, loss, largest))
            if largest:
                worst = max(worst, Fraction(loss, largest))
            checked += 1
    require(worst == 2, ("factor", worst))
    print("Weighted coarsenings", checked, "largest reconstruction/binary loss ratio", worst)


if __name__ == "__main__":
    cube()
    prediction()
    sparse()
    losses()
