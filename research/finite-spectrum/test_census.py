"""Cross-check the enumeration and the stored output."""
import csv
import unittest
from itertools import combinations, product
from pathlib import Path

from census import census, classify, relations


class CensusChecks(unittest.TestCase):
    def test_signed_vectors(self):
        for n in range(3, 9):
            for size in range(1, min(n, 4)):
                for support in combinations(range(1, n), size):
                    for degree in range(2, 6):
                        wanted = set()
                        for r in product(range(-degree, degree + 1), repeat=size):
                            if sum(map(abs, r)) != degree:
                                continue
                            if sum(x * y for x, y in zip(r, support)) % n == 0:
                                wanted.add(max(r, tuple(-x for x in r)))
                        actual = list(map(tuple, relations(n, support, degree)))
                        self.assertEqual(sorted(wanted), sorted(actual))

    def test_L12_examples(self):
        self.assertEqual(classify(12, (1, 3)), (4, 1, 4))
        self.assertEqual(classify(12, (1, 11)), (12, 1, 12))

    def test_ternary_gap(self):
        for p in (4, 5, 6):
            n = (3**p - 1) // 2
            support = tuple(3**i for i in range(p))
            with self.subTest(n=n):
                self.assertEqual(classify(n, support), (4, 1 if p == 4 else 2, p))

    def test_snapshot(self):
        with Path(__file__).with_name("census.csv").open() as stream:
            reader = csv.reader(stream)
            next(reader)
            saved = list(reader)
        self.assertEqual(len(saved), 4082)
        self.assertEqual(saved, [list(map(str, row)) for row in census()])


if __name__ == "__main__":
    unittest.main()
