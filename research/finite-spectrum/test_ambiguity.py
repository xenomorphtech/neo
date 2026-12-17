"""Independent checks of the group structure using Smith normal forms."""
from math import gcd, prod
import unittest

from sympy import Matrix, ZZ, zeros
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form

from census import relations


def ambiguity_groups(parameters, through):
    """Enumerate signed relations directly on the combined cycle, including mixed ones."""
    blocks = []
    n = 1
    for q, p in parameters:
        m = sum((q + 1) ** i for i in range(p))
        if gcd(n, m) != 1:
            raise ValueError("Block lengths must be coprime")
        digits = [t * (q + 1) ** i % m for i in range(p) for t in range(1, q + 1)]
        blocks.append((m, digits))
        n *= m

    support = []
    for m, digits in blocks:
        axis = (n // m) * pow(n // m, -1, m)
        support.extend(axis * k % n for k in digits)
    assert len(set(support)) == len(support) and 0 not in support

    def coordinates(row):
        # Each block has a unit frequency first. A basis of its full relation
        # lattice is m e_0 and e_i - digit_i e_0 for each i > 0.
        start = 0
        for m, digits in blocks:
            part = row[start:start + len(digits)]
            weight = sum(a * b for a, b in zip(part, digits))
            assert weight % m == 0
            yield weight // m
            yield from part[1:]
            start += len(digits)

    rank = len(support)
    basis = zeros(rank, 0)
    for d in range(2, through + 1):
        rows = [list(coordinates(row)) for row in relations(n, support, d)]
        if rows:
            basis = hermite_normal_form(basis.row_join(Matrix(rows).T))
        if d >= 3:
            assert basis.cols == rank
            diagonal = smith_normal_form(basis, domain=ZZ).diagonal()
            factors = tuple(abs(int(x)) for x in diagonal if abs(x) > 1)
            assert prod(factors) == abs(basis.det())
            yield d, factors


class AmbiguityChecks(unittest.TestCase):
    def test_cyclic(self):
        for q in (2, 3, 4, 5):
            with self.subTest(q=q):
                self.assertEqual(dict(ambiguity_groups([(q, 4)], 4)), {3: (q,), 4: ()})

    def test_two_independent_signs(self):
        # 40 * 121 = 4840. Distinguish C2 x C2 from C4.
        self.assertEqual(dict(ambiguity_groups([(2, 4), (2, 5)], 5)),
                         {3: (2, 2), 4: (2,), 5: ()})

    def test_reject_overlapping_cycles(self):
        with self.assertRaises(ValueError):
            list(ambiguity_groups([(2, 4), (2, 4)], 3))


if __name__ == "__main__":
    unittest.main()
