"""Small cyclic signal supports. Run with SymPy 1.14.0. Output is deterministic."""
import csv
from itertools import combinations, combinations_with_replacement
from math import gcd
from pathlib import Path

from sympy import Matrix, zeros
from sympy.matrices.normalforms import hermite_normal_form


def relations(n, support, degree):
    """Enumerate signed products after cancelling repeated conjugate pairs."""
    size = len(support)
    for indices in combinations_with_replacement(range(2 * size), degree):
        if indices[0] >= size:  # only keep one of r, -r
            continue
        pos = [i for i in indices if i < size]
        neg = [i - size for i in indices if i >= size]
        if neg and min(neg) <= min(pos):
            continue
        if set(pos).intersection(neg):
            continue
        if (sum(support[i] for i in pos) - sum(support[i] for i in neg)) % n:
            continue
        yield [pos.count(i) - neg.count(i) for i in range(size)]


def classify(n, support):
    """Return first full rank, residual phase classes there, and first separation."""
    size = len(support)
    orbit = n // gcd(n, *support)
    basis = zeros(size, 0)
    first = None
    for d in range(2, n + 1):
        rows = list(relations(n, support, d))
        if rows:
            basis = hermite_normal_form(basis.row_join(Matrix(rows).T))
        if basis.cols == size:
            index = abs(int(basis.det()))
            assert index % orbit == 0
            if first is None:
                first = (d, index // orbit)
            if index == orbit:
                return (*first, d)
    raise AssertionError((n, support))


def census():
    for n in range(3, 13):
        for size in range(1, n):
            for support in combinations(range(1, n), size):
                rank, multiplicity, cutoff = classify(n, support)
                if support == tuple(range(1, size + 1)):
                    assert cutoff == max(3, (n + size - 1) // size)
                if size == 1:
                    assert cutoff == n // gcd(n, support[0])
                yield n, " ".join(map(str, support)), size, rank, multiplicity, cutoff


if __name__ == "__main__":
    rows = list(census())
    assert len(rows) == sum(2 ** (n - 1) - 1 for n in range(3, 13))
    with Path(__file__).with_name("census.csv").open("w", newline="") as stream:
        out = csv.writer(stream, lineterminator="\n")
        out.writerow(["N", "frequencies", "size", "full_rank_degree",
                      "classes_at_full_rank", "separating_degree"])
        out.writerows(rows)
    print(len(rows), "supports,", sum(r[3] < r[5] for r in rows), "finite ambiguities")
