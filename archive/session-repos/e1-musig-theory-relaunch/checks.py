"""Exhaustive finite examples for REPORT.md. Uses only the standard library."""

from collections import Counter
from itertools import combinations, product
from math import prod


def check_slopes(q):
    field = range(q)
    lines = [{(t, b * t % q) for t in field} for b in field]
    for first, second in combinations(lines, 2):
        assert first & second == {(0, 0)}
    for shift in (0, 1):
        scaled = set()
        for b in field:
            if (b + shift) % q:
                t = pow(b + shift, -1, q)
                assert (t, t * b % q) in lines[b]
                scaled.add((t, t * b % q))
        assert len(scaled) == q - 1


def check_exclusions(q):
    for n in range(1, 5):
        histogram = Counter(row.count(q - 1) for row in product(range(q), repeat=n))
        assert histogram[0] == (q - 1) ** n
        assert q ** n - histogram[0] <= n * q ** (n - 1)
        assert sum(k * count for k, count in histogram.items()) == n * q ** (n - 1)


def check_translations(q):
    """Enumerate every coefficient, observation and assignment in tiny fields."""
    field = range(q)
    for n in (1, 2):
        vectors = list(product(field, repeat=n))
        for d in vectors:
            by_x = Counter()
            by_u = Counter()
            for u, x in product(vectors, field):
                y = tuple((v + c * x) % q for v, c in zip(u, d))
                by_x[y, x] += 1
                by_u[y, u] += 1
            assert len(by_x) == q ** (n + 1) and set(by_x.values()) == {1}
            assert set(by_u.values()) == ({1} if any(d) else {q})
    # All possible generators of the additive group of the prime field.
    for g in range(1, q):
        assert {t * g % q for t in field} == set(field)


def count_scalar_solutions(q):
    """Count all pairs and triples for fixed data by an exhaustive factored sum."""
    field = range(q)
    rows = ((7, 23), (13, 47))
    pairs = triples = 0
    for x in field:
        # At fixed x the admissible pairs of masks form a Cartesian product.
        # Multiplying cardinalities counts all triples without a cubic loop.
        sizes = [sum((u + d * x) % q == y for u in field) for d, y in rows]
        assert sizes == [1, 1]
        pairs += sizes[0]
        triples += prod(sizes)
    assert pairs == triples == q
    print(f"q={q}  one equation: {pairs} pairs  two equations: {triples} triples")


def check_rank(q):
    """Check all 2 by 2 and 2 by 3 matrices, including singular cases."""
    for n in (2, 3):
        vectors = list(product(range(q), repeat=n))
        evaluations = {
            row: [sum(a * b for a, b in zip(row, v)) % q for v in vectors]
            for row in vectors
        }
        for r, s in product(vectors, repeat=2):
            has_minor = any((r[i] * s[j] - r[j] * s[i]) % q
                            for i, j in combinations(range(n), 2))
            rank = 2 if has_minor else int(any(r) or any(s))
            counts = Counter(zip(evaluations[r], evaluations[s]))
            assert len(counts) == q ** rank
            assert set(counts.values()) == {q ** (n - rank)}
    # Lemma 5 counterexample. Both rows constrain only the first coordinate.
    solutions = [(u, v, x) for u, v, x in product(range(q), repeat=3) if u == 0]
    assert len(solutions) == q * q
    assert sum(u == v for u, v, x in solutions) == q


def check_ideal_experiment():
    """All functions from four blocks to two base-four words, all ordered queries."""
    answers = list(product(range(4), repeat=2))
    blocks = range(4)
    # A table of ordered differences in (Z/4)^2.
    delta = [[((a - c) % 4, (b - d) % 4) for c, d in answers]
             for a, b in answers]
    for b, d in product(blocks, repeat=2):
        counts = Counter(delta[f[b]][f[b ^ d]]
                         for f in product(range(len(answers)), repeat=4))
        if d:
            assert counts == {z: len(answers) ** 3 for z in answers}
        else:
            assert counts == {(0, 0): len(answers) ** 4}
    assert (2 ** 32) ** 8 == 2 ** 256


def check_masks():
    bits = {1 << (8 * j + i) for j in range(64) for i in range(8)}
    assert len(bits) == 512 and all(x.bit_count() == 1 for x in bits)
    masks = [int.from_bytes(bytes([x]) * 64, "little") for x in (0x36, 0x5C)]
    differences = {x ^ y for x, y in product(masks, repeat=2) if x != y}
    assert differences == {int.from_bytes(bytes([0x6A]) * 64, "little")}
    value, = differences
    assert value.bit_count() == 256 and value not in bits
    assert {j for j in range(512) if value & (1 << j)} == {
        8 * j + i for j in range(64) for i in (1, 3, 5, 6)
    }


def check_eight_cases():
    # All eight pairs of representatives in Lemma 10 at the actual word size.
    w = 2 ** 32
    h = w // 2
    changes = set()
    for first in product((0, h), repeat=3):
        second = tuple(h - word for word in first)
        assert all((a - b) % w == h for a, b in zip(first, second))
        x, y = (sum(t * w ** i for i, t in enumerate(words))
                for words in (first, second))
        assert 0 <= x < w ** 3 and 0 <= y < w ** 3
        changes.add(y - x)
    assert len(changes) == 8 and max(changes) - min(changes) < 2 ** 255

    # Four base-four words. Enumerate every pair of outputs independently
    # and condition on the offset, including all values of the upper word.
    pairs = []
    for x, y in product(range(256), repeat=2):
        if x // 64 == y // 64 and all(
            ((x // place) % 4 - (y // place) % 4) % 4 == 2
            for place in (1, 4, 16)
        ):
            pairs.append((x, y))
    assert len(pairs) == 256
    for q in range(129, 256):
        exact = Counter(y % q - x % q for x, y in pairs)
        residues = Counter((y - x) % q for x, y in pairs)
        assert len(residues) == 8 and set(residues.values()) == {32}
        assert max(exact.values()) <= 32
        assert sum(count for _, count in exact.most_common(4)) <= 128


def check_waiting_times():
    # Count each prefix in the event N > n, then compare its contribution
    # to the finite geometric sum using exact rational arithmetic.
    from fractions import Fraction

    for alphabet in range(2, 6):
        for good in range(1, alphabet + 1):
            p = Fraction(good, alphabet)
            partial = 0
            for n in range(7):
                failures = sum(all(v >= good for v in prefix)
                               for prefix in product(range(alphabet), repeat=n))
                assert failures == (alphabet - good) ** n
                partial += Fraction(failures, alphabet ** n)
                assert partial == (1 - (1 - p) ** (n + 1)) / p


def check_growth_inequality():
    for t, bits in product(range(1, 257), repeat=2):
        difference = (t * t + bits) ** 2 - 4 * t * t * bits
        assert difference == (t * t - bits) ** 2 >= 0


def main():
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    for q in (2, 3, 5, 7):
        check_slopes(q)
        check_exclusions(q)
        check_translations(q)
        check_rank(q)
    for q in (101, 1009):
        count_scalar_solutions(q)
    # B2 counterexample at zero secret with unit denominator.
    assert (0 - 1 - 1) % 5 == 3 != 0
    check_ideal_experiment()
    check_masks()
    check_eight_cases()
    check_waiting_times()
    check_growth_inequality()
    print("All checks passed.")


if __name__ == "__main__":
    main()
