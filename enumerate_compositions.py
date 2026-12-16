"""Exhaustive eight-symbol example. Run with python3 enumerate_compositions.py."""

from collections import Counter
from itertools import permutations
from math import factorial

symbols = tuple(range(8))
fixed_first = (2, 5, 0, 3, 1, 7, 4, 6)
independent = Counter()
coupled = Counter()
inverses = set()

for permutation in permutations(symbols):
    inverse = tuple(permutation.index(i) for i in symbols)
    inverses.add(inverse)
    coupled[tuple(inverse[i] for i in permutation)] += 1
    # Lean's unique_factor justifies holding the first permutation fixed.
    independent[tuple(permutation[i] for i in fixed_first)] += 1

total = factorial(len(symbols))
assert len(inverses) == total
assert coupled == {symbols: total}
assert len(independent) == total
assert all(count == 1 for count in independent.values())

for name, counts in [("Independent", independent), ("Coupled", coupled)]:
    pairs = Counter()
    for result, count in counts.items():
        pairs[result[:2]] += count
    if name == "Independent":
        assert len(pairs) == 56 and set(pairs.values()) == {720}
    print(f"{name}: {len(counts)} composites, {len(pairs)} ordered pairs, "
          f"{pairs[0, 1]}/{total} fix both 0 and 1")
