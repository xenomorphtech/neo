"""Small exact arithmetic and exhaustive checks for REPORT.md."""

from collections import Counter
from fractions import Fraction
from itertools import product
from math import gcd, prod


def log_bounds(x, terms=32):
    """Rational lower and upper bounds on ln(x) for x >= 1."""
    z = (x - 1) / (x + 1)
    assert isinstance(z, Fraction) and 0 <= z < 1
    lower = 2 * sum(z ** j / j for j in range(1, 2 * terms, 2))
    tail = 2 * z ** (2 * terms + 1) / ((2 * terms + 1) * (1 - z * z))
    return lower, lower + tail


def reduction():
    for size in range(1, 33):
        for modulus in range(1, 34):
            counts = Counter(y % modulus for y in range(size))
            rem = size % modulus
            assert sum(abs(modulus * counts[i] - size) for i in range(modulus)) == (
                2 * rem * (modulus - rem)
            )

    size = 2**256
    rem = 2**129 + 2**32 + 977
    modulus = size - rem
    assert divmod(size, modulus) == (1, rem)
    assert gcd(modulus, 7) == 7
    num = rem * (modulus - rem)
    den = size * modulus
    for label, value in [
        ("n", modulus), ("denominator", den), ("TV numerator", num),
        ("high numerator", modulus - rem), ("low numerator", -rem),
    ]:
        print(label, value)
    distance = Fraction(num, den)
    assert Fraction("5.87747175411143753984e-39") < distance < Fraction("5.87747175411143753985e-39")
    low, high = log_bounds(distance * 2**127)
    ln2_low, ln2_high = log_bounds(Fraction(2))
    assert (Fraction("9.10468778992215103468e-30") < low / ln2_high
            < high / ln2_low < Fraction("9.10468778992215103469e-30"))
    print("TV and logarithm intervals verified")


def table_examples():
    """Enumerate all relevant cells at width one, including two messages."""
    n = 2
    words = range(n)
    tables = list(product(words, repeat=n))
    pairs, single, feedback = Counter(), Counter(), Counter()
    for f, g, other, d in product(tables, tables, tables, words):
        first, second = (g[d ^ pad] for pad in f)
        pairs[first, second] += 1
        a = 0 if g[f[0]] == 0 else 1
        single[d, g[d ^ f[a]]] += 1
        use_rule = first == 0 and g[f[0]] == 0
        a = 0 if use_rule and other[f[0]] == 0 else 1
        feedback[first, other[d ^ f[a]]] += 1

    total = sum(pairs.values())
    base = Fraction(1, n)
    assert Fraction(sum(pairs[i, i] for i in words), total) == 2 * base - base**2
    assert Fraction(single[0, 0], total // n) == base + (n - 1)**2 * base**3
    assert Fraction(single[1, 0], total // n) == base - (n - 1) * base**3
    assert Fraction(feedback[0, 0], total // n) == base + (n - 1)**3 * base**5
    assert Fraction(feedback[1, 0], total // n) == base

    plain = 0
    for row0, row1, d in product(tables, tables, words):
        a = 0 if row0[0] == 0 else 1
        plain += (row0, row1)[d][a] == 0
    assert Fraction(plain, n * len(tables)**2) == base + (n - 1) * base**3
    print("Paired, selected, feedback and plain laws verified at width one")


def guessing(n):
    """Enumerate all table pairs and all possible predictors in Theorem 19."""
    words = range(n)
    tables = list(product(words, repeat=n))
    counts = Counter(tuple(g[i] for i in f) for f, g in product(tables, repeat=2))
    total = sum(counts.values())
    no_match = sum(prod(n - g.count(i) for i in words) for g in tables)
    rho = 1 - Fraction(no_match, total)
    best = max(sum(count for values, count in counts.items()
                   if any(v == w for v, w in zip(values, guess)))
               for guess in tables)
    assert Fraction(best, total) == rho

    for favour_zero in (False, True):
        mass = Counter()
        success = Fraction(0)
        for values, count in counts.items():
            matches = [i for i in words if values[i] == i]
            choices = matches or words
            if favour_zero and (not matches or 0 in matches):
                choices = [0]
            for i in choices:
                weight = Fraction(count, total * len(choices))
                mass[i] += weight
                if values[i] == i:
                    success += weight
        expected = Fraction(1, n) + (1 - rho if favour_zero else 0)
        assert max(mass.values()) == mass[0] == expected
        assert success == rho
    print("Optimal matching probability for N =", n, "is", rho)


def congruence_counts():
    for n in range(2, 16):
        for a in range(n):
            counts = Counter(a * i % n for i in range(n))
            g = gcd(a, n)
            for b in range(n):
                assert counts[b] == (g if b % g == 0 else 0)
    print("Congruence counts verified for moduli 2 through 15")


if __name__ == "__main__":
    reduction()
    table_examples()
    guessing(2)
    guessing(4)
    congruence_counts()
