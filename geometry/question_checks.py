"""Exhaustive checks for choosing the question after encoding. No Lean dependencies."""

from collections import Counter
from itertools import combinations, permutations, product
from math import comb
from fractions import Fraction

if __package__:
    from .crosscheck import optimal_scores, require
else:
    from crosscheck import optimal_scores, require


def parities(n):
    """Each bit of an integer represents the answer at one vertex."""
    words = range(1 << n)
    return [sum(1 << x for x in words if (s & x).bit_count() % 2) for s in words]


def allocation():
    # All assignments into up to four destinations with three possible labels.
    checked = 0
    for m in range(5):
        for n in range(m + 1):
            maps = list(permutations(range(m), n))
            for g in product(range(3), repeat=m):
                guesses = [tuple(g[y] for y in e) for e in maps]
                for f in product(range(3), repeat=n):
                    best = max(sum(x == y for x, y in zip(f, z)) for z in guesses)
                    overlap = sum(min(f.count(b), g.count(b)) for b in range(3))
                    excess = sum(max(0, f.count(b) - g.count(b)) for b in range(3))
                    require(best == overlap == n - excess, ("allocation", f, g, best))
                    checked += 1
    # Each of three decoders chooses among both constants and both signs of each bit.
    words = range(8)
    targets = [(x & 1, x >> 1 & 1, (x ^ (x >> 1)) & 1) for x in words]
    for i, j in combinations(range(3), 2):
        require(set(Counter((t[i], t[j]) for t in targets).values()) == {2}, ("pair", i, j))
    choices = [(0,) * 8, (1,) * 8] + [tuple(((x >> i) & 1) ^ b for x in words)
                                      for i in range(3) for b in range(2)]
    joint = Counter()
    for columns in product(choices, repeat=3):
        histogram = Counter(zip(*columns))
        joint[sum((Counter(targets) & histogram).values())] += 1
    require(max(joint) == 4 and sum(joint.values()) == 512, ("triple", joint))
    wide = [row + (x >> 2,) for x, row in enumerate(targets)]
    require(len(set(wide)) == 8, "one extra bit")
    print("Allocation cases", checked, "three-question decoder tuples", dict(sorted(joint.items())))


def certificate_cost(table, y, n):
    """Smallest number of bits fixing the label at y over the entire subcube."""
    words = range(1 << n)
    changes = [x ^ y for x in words if (table >> x ^ table >> y) & 1]
    return min(mask.bit_count() for mask in words if all(mask & diff for diff in changes))


def layouts():
    n = 3
    words = range(8)
    # Cache the complete optimization on each possible stored truth table.
    curves = {f: optimal_scores([(f >> y) & 1 for y in words], n) for f in range(256)}
    certificates = {f: [certificate_cost(f, y, n) for y in words] for f in range(256)}
    profiles = Counter()
    gaps = Counter()
    for p in permutations(words):
        tables = [sum(1 << p[x] for x in words if (x & s).bit_count() % 2) for s in words]
        scores = [curves[t] for t in tables]
        for k, row in enumerate(zip(*scores)):
            dim = sum(comb(n, i) for i in range(k + 1))
            require(sum((2 * h - 8)**2 for h in row) <= 64 * dim, ("power", p, k))
            require(row.count(8) <= dim, ("exact", p, k))
        profile = tuple(sorted(row[1] for row in scores))
        profiles[profile] += 1
        affine = all(p[x ^ y] == p[x] ^ p[y] ^ p[0] for x in words for y in words)
        costs = [sum(c) for c in zip(*(certificates[t] for t in tables))]
        require(all(c >= 12 and (c == 12) == affine for c in costs), ("pointwise", p, costs))
        gaps[min(costs) - 12] += 1
        if p == (0, 1, 2, 3, 4, 6, 7, 5):
            require(profile == (6,) * 6 + (8, 8), "three-cycle")
        if p == (0, 1, 2, 3, 4, 5, 7, 6):
            require(profile == (4,) + (6,) * 4 + (8,) * 3, "twist")
    expected = {
        (4, 4, 4, 4, 8, 8, 8, 8): 1344,
        (4, 4, 4, 6, 6, 6, 6, 8): 1344,
        (4, 4, 6, 6, 6, 6, 8, 8): 4032,
        (4, 6, 6, 6, 6, 6, 6, 8): 10752,
        (4, 6, 6, 6, 6, 8, 8, 8): 4032,
        (6, 6, 6, 6, 6, 6, 6, 8): 10752,
        (6, 6, 6, 6, 6, 6, 8, 8): 8064,
    }
    require(profiles == expected, ("profiles", profiles))
    print("Three-bit layouts", sum(profiles.values()), "minimum certificate gaps", dict(sorted(gaps.items())))
    for row in sorted(profiles):
        print("Correct counts", row, "layouts", profiles[row])


def compressions():
    # All maps from three input bits to two stored bits, including unused words.
    masks = parities(3)
    checked = 0
    best = [0, 0, 0]
    for e in product(range(4), repeat=8):
        groups = [0] * 4
        for x, z in enumerate(e):
            groups[z] |= 1 << x
        columns = [groups[1] | groups[3], groups[2] | groups[3]]
        rows = []
        for target in masks:
            by_read = [abs(8 - 2 * (c ^ target).bit_count()) for c in [0] + columns]
            full = sum(abs(g.bit_count() - 2 * (g & target).bit_count()) for g in groups)
            rows.append((by_read[0], max(by_read), full))
        for k, row in enumerate(zip(*rows)):
            bound = min((1, 3, 4)[k], sum(g != 0 for g in groups))
            require(sum(q*q for q in row) <= 64 * bound, ("lossy power", e, k))
            best[k] = max(best[k], row.count(8))
        checked += 1
    require(best == [1, 3, 4], ("lossy capacity", best))
    print("Three-to-two bit encodings", checked, "best exact counts", best)


def single_bit():
    for n in range(1, 5):
        count = 1 << n
        words = range(count)
        targets = parities(n)[1:]
        # For each offset, list every undirected pair exactly once.
        pairs = [[(x, x ^ a) for x in words if x < (x ^ a)] for a in range(1, count)]
        scores = Counter()
        balanced = Counter()
        halves = set()
        margins = {}
        for e in range(1 << count):
            # Constants and both signs of the stored bit are all possible decoders.
            hits = [max(count // 2, k, count - k) for k in ((e ^ t).bit_count() for t in targets)]
            key = (min(hits), sum(hits))
            scores[key] += 1
            if 2 * e.bit_count() == count:
                balanced[key[0]] += 1
            if n % 2:
                continue
            margins[e] = (key[0] * 2 - count, 2 * key[1] - count * (count - 1))
            flips = [2 * sum(((e >> x) ^ (e >> z)) & 1 for x, z in group) for group in pairs]
            # The four-probe statistic can be counted without listing pairs of pairs.
            scatter = sum((count - 2 * v)**2 for v in flips)
            agreements = sum(v**2 + (count - v)**2 for v in flips)
            require(2 * agreements == (count - 1) * count**2 + scatter, ("probe", e))
            energies = [(2 * h - count)**2 for h in hits] + [(count - 2 * e.bit_count())**2]
            require(sum((v - count)**2 for v in energies) == count * scatter, ("scatter", e))
            half = all(2 * v == count for v in flips)
            goal = (count + (1 << (n // 2))) // 2
            require((key[0] == goal) == half == (key[1] == goal * (count - 1)),
                    ("mean, minimum, shifts", n, e, key))
            require(key[0] <= goal and key[1] <= goal * (count - 1), ("optimum", n, e))
            if half:
                halves.add(e)
                require((2 * e.bit_count() - count)**2 == count, ("imbalance", n, e))
            # Test the entire interval theorem at the smallest admissible nonnegative deficit.
            delta = max(0, count - (2 * key[0] - count)**2)
            require(all(-delta - 2 <= count - 2 * v <= delta for v in flips),
                    ("shift interval", n, e, delta))
        if n % 2 == 0:
            require(len(halves) == {2: 8, 4: 896}[n], ("optimal count", n))
            require(set(balanced) == {count // 2}, ("balanced obstruction", n))
            if n == 4:
                geometry(halves, margins, pairs)
        print("One-bit summaries from", n, "bits", sum(scores.values()), "best minimum",
              max(k[0] for k in scores), "best total", max(k[1] for k in scores),
              "half-change summaries", len(halves), "balanced summaries", sum(balanced.values()))

    # Independently implement the encoder and all its decoders, including in higher dimensions.
    for d in range(1, 6):
        q = 1 << d
        words = range(q*q)
        summary = [((x >> d) & x).bit_count() % 2 for x in words]
        for s in words:
            correct = sum((summary[x] ^ summary[s]) == ((x & s).bit_count() % 2) for x in words)
            require(2 * correct == q*q + q, ("paired decoder", d, s, correct))
        print("Pairs", d, "correct per nonempty question", (q*q + q) // 2, "out of", q*q)


def geometry(halves, margins, pairs):
    # All pairs of distinct optimum tables and all of their one-entry and exchange neighbors.
    require(Counter(e.bit_count() for e in halves) == {6: 448, 10: 448}, "cardinalities")
    distances = Counter((a ^ b).bit_count() for a, b in combinations(halves, 2))
    require(min(distances) == 4, ("minimum distance", distances))
    defects = Counter()
    swaps = 0
    for e in halves:
        for x in range(16):
            g = e ^ (1 << x)
            worst, total = margins[g]
            defects[60 - total] += 1
            require(worst == 2 and 60 - total == 4 + abs(16 - 2 * g.bit_count()),
                    ("single change", e, x))
            for group in pairs:
                changes = 2 * sum(((g >> a) ^ (g >> b)) & 1 for a, b in group)
                require(changes in (6, 10), ("defect geometry", g))
                require(changes**2 + (16 - changes)**2 == 136, ("probe agreement", g))
            for y in range(x):
                if ((e >> x) ^ (e >> y)) & 1:
                    swapped = g ^ (1 << y)
                    require(swapped.bit_count() == e.bit_count() and margins[swapped][0] == 0,
                            ("invisible swap", e, x, y))
                    swaps += 1
    family = set()
    for p in permutations(range(4)):
        for h in range(16):
            e = sum(((((p[x] & y).bit_count() ^ (h >> x)) & 1) << (4*x + y))
                    for x in range(4) for y in range(4))
            family.add(e)
    require(len(family) == 384 and family <= halves, ("row family", len(family)))
    print("Distances between optimal tables", dict(sorted(distances.items())))
    print("Single changes by aggregate margin loss", dict(defects), "opposite-label exchanges", swaps)


def weights():
    # Three stored symbols, including missing cells. Compare optimal decisions, not sampled ones.
    checked = 0
    for w in product(range(3), repeat=4):
        for e in product(range(3), repeat=4):
            no_read = 0
            full = 0
            for target in parities(2):
                diff = [0] * 3
                for x, z in enumerate(e):
                    diff[z] += w[x] * (1 - 2 * ((target >> x) & 1))
                no_read += sum(diff)**2
                full += sum(abs(v) for v in diff)**2
            prior = 4 * sum(v*v for v in w)
            require(no_read == prior and prior <= full <= len(set(e)) * prior, ("weights", w, e))
            checked += 1
    print("Weighted two-bit source and label assignments", checked)


def crossing(success, target=Fraction(3, 4)):
    """First k for a monotone success curve. A test may ignore any extra record."""
    lo, hi = 0, 1
    while success(hi) < target:
        lo, hi = hi, hi * 2
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if success(mid) >= target:
            hi = mid
        else:
            lo = mid
    return hi


def trials():
    # A fixed edit persists across the sample. Directly count the resulting
    # histograms, then mix the likelihoods of whole records over all locations.
    e = [((x >> 2) & x).bit_count() % 2 for x in range(16)]
    edits = [[bit ^ (x == z) for x, bit in enumerate(e)] for z in range(16)]

    def mixture(ones):
        r = ones(e)
        hist = Counter(map(ones, edits))

        def success(n):
            overlap = 0
            for j in range(n + 1):
                original = 16 * r**j * (16-r)**(n-j)
                changed = sum(m * a**j * (16-a)**(n-j) for a, m in hist.items())
                overlap += comb(n, j) * min(original, changed)
            return 1 - Fraction(overlap, 2 * 16**(n+1))

        return success

    def changes(table, a):
        return sum(table[x] ^ table[x ^ a] for x in range(16))

    for a in range(1, 16):
        hist = Counter(changes(table, a) for table in edits)
        require(changes(e, a) == 8 and hist == {6: 8, 10: 8}, ("change mixture", a, hist))

    # Use simplified exact probabilities 16/32 and 17/32 for the agreement bit.
    def agreement(n):
        overlap = sum(comb(n, j) * min(16**n, 17**j * 15**(n-j)) for j in range(n + 1))
        return 1 - Fraction(overlap, 2 * 32**n)

    def chosen(n):
        return Fraction(16 + min(16, n), 32)

    def passive(n):
        return 1 - Fraction(15**n, 2 * 16**n)

    for name, goal, success in (
        ("Chosen labels", 8, chosen),
        ("Random labeled samples", 11, passive),
        ("Changes across one fixed direction", 52, mixture(lambda table: changes(table, 1))),
        ("Outputs", 192, mixture(sum)),
        ("Complemented outputs", 192, mixture(lambda table: 16 - sum(table))),
        ("Agreement flags", 465, agreement),
    ):
        k = crossing(success)
        require(k == goal and success(k-1) < Fraction(3, 4) <= success(k), (name, k))
        print(name, k, "success before and at threshold",
              f"{float(success(k-1)):.9f}", f"{float(success(k)):.9f}")

    require(16**2 + 16 <= 32 * 52 and 52 <= 16**2, "pair bounds")
    require(16**4 + 256 <= 512 * 465 and 465 <= 16**4 // 16, "agreement bounds")
    require(crossing(lambda n: 2 * passive(n) - 1, Fraction(19, 20)) == 47, "95% detection")


if __name__ == "__main__":
    allocation()
    layouts()
    compressions()
    weights()
    single_bit()
    trials()
