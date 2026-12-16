"""Exact finite counts. Run with the requested Python interpreter and NumPy."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb, prod

import numpy as np


def falling(n, k):
    return prod(range(n - k + 1, n + 1)) if k <= n else 0


def tv(counts, size):
    total = sum(counts)
    return sum(abs(F(c, total) - F(1, size)) for c in counts) / 2


def check_scalar(N):
    for n in range(1, N, 2):
        s, b = divmod(N, n)
        c = [s + int(x < b) for x in range(n)]
        assert c == [sum(v % n == x for v in range(N)) for x in range(n)]
        fair = Counter()
        raw = Counter()
        det = Counter()
        for v in range(N):
            j = v % n
            for bit in (0, 1):
                k = (-j if bit else j) % n
                fair[k, bit] += 1
                raw[j, bit] += 1
                assert (-k if bit else k) % n == j
                if bit == j % 2:
                    det[k, bit] += 1

        C = [sum(c[bit::2]) for bit in (0, 1)]
        assert C[0] - C[1] == s + b % 2
        fair_law, det_law = [], []
        for x in range(n):
            mirror = (-x) % n
            assert {j for j in range(n) if x in (j, (-j) % n)} == {x, mirror}
            assert raw[x, 0] == raw[x, 1] == c[x]
            assert (fair[x, 0], fair[x, 1]) == (c[x], c[mirror])
            det0 = c[x] if x % 2 == 0 else 0
            det1 = c[mirror] if x and x % 2 == 0 else 0
            assert (det[x, 0], det[x, 1]) == (det0, det1)
            if n > 1:
                empirical = abs(F(det[x, 0], sum(det[z, 0] for z in range(n)))
                                - F(det[x, 1], sum(det[z, 1] for z in range(n))))
                assert empirical == abs(F(det0, C[0]) - F(det1, C[1]))
            fair_law.append(fair[x, 0] + fair[x, 1])
            det_law.append(det[x, 0] + det[x, 1])
        assert all(fair[x, 0] == fair[x, 1] for x in range(n)) == (b in (0, 1))
        assert tv(fair_law, n) == sum(
            abs(int(x < b) + int((-x) % n < b) - F(2*b, n)) for x in range(n)
        ) / (4*N)
        assert tv(det_law, n) == F(n-1, 2*n)


def table_batches(N):
    width = N.bit_length() - 1
    shifts = np.arange(N, dtype=np.uint32) * width
    for start in range(0, N**N, 1 << 17):
        codes = np.arange(start, min(start + (1 << 17), N**N), dtype=np.uint32)
        yield ((codes[:, None] >> shifts) & (N-1)).astype(np.uint8)


def enumerate_tables(N):
    """Count projections, nonce fibres and output multiplicity moments on every table."""
    prefix = np.zeros(N**4, dtype=np.int64)
    zero_query = np.zeros((N, N), dtype=np.int64)
    adaptive = np.zeros((2, N, N), dtype=np.int64)
    predictions = [0, 0]
    moments = Counter()
    for H in table_batches(N):
        rows = np.arange(len(H))
        code = np.zeros(len(H), dtype=np.int32)
        for col in range(4):
            code = N * code + H[:, col]
        prefix += np.bincount(code, minlength=N**4)
        u = H[:, 0]
        second = H[rows, u]
        # Two concrete adaptive strategies, including repeated queries and fresh choices.
        for index, (aux, guess) in enumerate(((u, u), (second ^ 1, second))):
            inner = H[rows, aux]
            for d in range(N):
                y = H[rows, d ^ inner]
                adaptive[index, d] += np.bincount(y, minlength=N)
                predictions[index] += int(np.count_nonzero(y == guess))
        for d in range(N):
            zero_query[d] += np.bincount(H[rows, d ^ u], minlength=N)

        # Read all cells, choose an auxiliary from the transcript and predict
        # the most frequent output. Check the conditional count on each table.
        multiplicities = np.column_stack([(H == j).sum(axis=1) for j in range(N)])
        mode = multiplicities.argmax(axis=1)
        inner = H[rows, second]
        hits = sum(H[rows, d ^ inner] == mode for d in range(N))
        assert np.array_equal(hits, multiplicities[rows, mode])

        # For iid uniform inputs and fixed H, output counts are products of
        # multiplicities. Output relabelling covers all tuples of the same type.
        m, l, k = multiplicities[:, :3].T
        for shape, weight in [((1,), m), ((2,), m*m), ((1, 1), m*l),
                              ((3,), m**3), ((2, 1), m*m*l), ((1, 1, 1), m*l*k)]:
            moments[shape] += int(weight.sum())
    assert np.all(prefix == N**(N-4))
    for d, y in product(range(N), repeat=2):
        assert int(zero_query[d, y]) * N**2 == N**N * (N-1 + N*int(y == d))
        for index, q in enumerate((1, 2)):
            assert abs(N*int(adaptive[index, d, y]) - N**N) <= (q+1)*N**N
    for count, q in zip(predictions, (1, 2)):
        assert F(count, N**(N+1)) <= F(1, N) + F((N-1)*q, N**2)
    return prefix.reshape((N,)*4), moments


def exhaustive_strategies(N, split, q):
    """Enumerate response trees by their score polynomials, including impossible histories."""
    tables = next(table_batches(N))  # called only at width 2 (one batch)
    if split:
        I = np.repeat(tables, len(tables), axis=0)
        O = np.tile(tables, (len(tables), 1))
        data = np.column_stack((I, O))
    else:
        I = O = data = tables
    L = data.shape[1]
    total_tables = len(I)
    unit = N**(L-q-2)  # each joint score fixes at most q+2 cells per summand
    tree_counts = [N*N]  # choose both auxiliary and guess at every leaf
    for _ in range(q):
        tree_counts.append(L * tree_counts[-1]**N)
    # Each base digit counts strategies giving a particular integer score.
    # Multiplication convolves scores across independently chosen answer branches.
    bits = tree_counts[q].bit_length() + 1
    base = 1 << bits
    objectives = 1 + N*N  # prediction, then each (d,y) joint event

    @lru_cache(None)
    def visit(cells, depth):
        mask = np.ones(total_tables, dtype=bool)
        for z, v in cells:
            mask &= data[:, z] == v
        rows = np.flatnonzero(mask)
        assert len(rows) == N**(L-len(cells))
        observed = dict(cells)
        if depth:
            sums = [0] * objectives
            for z in range(L):
                polys = [1] * objectives
                for v in range(N):
                    if z in observed and observed[z] != v:
                        child = [tree_counts[depth-1]] * objectives
                    else:
                        updated = tuple(sorted({**observed, z: v}.items()))
                        child = visit(updated, depth-1)
                    polys = [a*b for a, b in zip(polys, child)]
                sums = [a+b for a, b in zip(sums, polys)]
            return sums

        sums = [0] * objectives
        for a in range(N):
            outputs = O[rows[:, None], I[rows, a, None] ^ np.arange(N)]
            counts = np.array([np.bincount(col, minlength=N) for col in outputs.T])
            pred = counts.sum(axis=0)
            outer = [v for z, v in cells if not split or z >= N]
            for g in range(N):
                assert int(pred[g])*N == len(rows)*(N*outer.count(g) + N-len(outer))
                assert int(pred[g]) % unit == 0
                sums[0] += 1 << (bits * (int(pred[g]) // unit))
            for j, count in enumerate(counts.flat, 1):
                assert int(count) % unit == 0
                sums[j] += N << (bits * (int(count) // unit))  # all guesses
        return sums

    for obj, poly in enumerate(visit((), q)):
        assert poly % (base-1) == tree_counts[q]
        lo = ((poly & -poly).bit_length()-1) // bits
        hi = (poly.bit_length()-1) // bits
        pmin, pmax = [F(i*unit, total_tables*N) for i in (lo, hi)]
        if obj == 0:
            assert pmax <= F(1, N) + F((N-1)*q, N**2)
        else:
            deviation = max(abs(p-F(1, N*N)) for p in (pmin, pmax))
            assert deviation <= F(q + int(not split), N*N)
    visit.cache_clear()
    print(f"  {'separate' if split else 'shared'} tables, q={q}: "
          f"{tree_counts[q]:,} deterministic trees", flush=True)


def projection_counts(prefix):
    return [prefix.sum(axis=tuple(range(k, 4))) for k in range(5)]


def adaptive_extrema(N, projections, split, q):
    """Width 3: optimize each score on the full decision tree using exact fibre sizes."""
    L = 2*N if split else N
    tag = N if split else 0

    def fibre(cells):
        # Map the specified distinct coordinates in each table to a prefix.
        # Counts for that prefix were tallied from all N**N tables.
        if split:
            iv = tuple(v for z, v in cells.items() if z < N)
            ov = tuple(v for z, v in cells.items() if z >= N)
            return int(projections[len(iv)][iv]) * int(projections[len(ov)][ov])
        vals = tuple(cells.values())
        return int(projections[len(vals)][vals])

    def extend(cells, z, v):
        if z in cells:
            return cells if cells[z] == v else None
        return {**cells, z: v}

    @lru_cache(None)
    def visit(assignments, depth):
        cells = dict(assignments)
        if depth:
            actions = []
            for z in range(L):
                totals = [0, 0, 0]
                for v in range(N):
                    child = extend(cells, z, v)
                    if child is not None:
                        scores = visit(tuple(sorted(child.items())), depth-1)
                        totals = [a+b for a, b in zip(totals, scores)]
                actions.append(totals)
            return min(t[0] for t in actions), max(t[1] for t in actions), max(t[2] for t in actions)

        joint = []
        for a in range(N):
            count = 0
            for u in range(N):
                inner = extend(cells, a, u)
                if inner is not None:
                    outer = extend(inner, tag+u, 0)  # d=y=0
                    if outer is not None:
                        count += fibre(outer)
            joint.append(count)
        guesses = []
        for g in range(N):
            count = 0
            for z in range(N):
                outer = extend(cells, tag+z, g)
                if outer is not None:
                    count += fibre(outer)
            guesses.append(count)
        return min(joint), max(joint), max(guesses)

    lo, hi, guess = visit((), q)
    total = N**(L+1)
    assert max(abs(F(i, total) - F(1, N*N)) for i in (lo, hi)) <= F(q + int(not split), N*N)
    assert F(guess, total) <= F(1, N) + F((N-1)*q, N*N)
    visit.cache_clear()


def partition(x):
    labels = {}
    return tuple(labels.setdefault(v, len(labels)) for v in x)


def check_slices(N, projections, moments):
    for r in (1, 2, 3):
        words = list(product(range(N), repeat=r))
        types = Counter(partition(x) for x in words)
        distinct = tuple(range(r))
        assert types[distinct] == falling(N, r)
        assert N**r - types.get(distinct, 0) <= comb(r, 2)*N**(r-1)
        cases = [types] + [Counter({p: 1}) for p in types]
        if r > 1:
            # Two copies of some input types give nonuniform mixtures.
            cases.append(Counter({p: i+1 for i, p in enumerate(types)}))
            for p in types:
                if p != distinct:
                    cases.append(Counter({distinct: N-comb(r, 2), p: comb(r, 2)}))

        completions = {}
        for p in types:
            k = len(set(p))
            assert types[p] == falling(N, k)
            counts = Counter()
            # One representative for every input pattern by domain relabelling.
            for v in product(range(N), repeat=k):
                counts[tuple(v[j] for j in p)] += int(projections[k][v])
            completions[p] = counts
        for weights in cases:
            total = sum(weights.values())
            empirical = [sum(weight*completions[p][y] for p, weight in weights.items())
                         for y in words]
            assert sum(empirical) == total*N**N
            pmf = {}
            for sigma in types:
                pmf[sigma] = sum(
                    F(weight, total*N**len(set(p))) for p, weight in weights.items()
                    if all(p[i] != p[j] or sigma[i] == sigma[j]
                           for i in range(r) for j in range(i))
                )
            for y, c in zip(words, empirical):
                assert F(c, total*N**N) == pmf[partition(y)]
                if weights == types:
                    shape = tuple(sorted(Counter(y).values(), reverse=True))
                    assert c == moments[shape]
            distance = tv(empirical, N**r)
            grouped = sum(types[s]*abs(mass - F(1, N**r)) for s, mass in pmf.items()) / 2
            upper = sum(F(weight, total)*(1 - F(N**len(set(p)), N**r))
                        for p, weight in weights.items())
            collision = 1 - F(weights[distinct], total)
            assert distance == grouped <= upper <= collision
            if weights == types:
                assert collision <= F(comb(r, 2), N)
            if len(set(weights) - {distinct}) <= 1:
                assert distance == upper
            if r == 2:
                assert distance == collision*(1 - F(1, N))


def main():
    for N in (4, 8):
        print(f"Width {N.bit_length()-1}: enumerating all {N**N:,} tables", flush=True)
        prefix, moments = enumerate_tables(N)
        projections = projection_counts(prefix)
        check_scalar(N)
        check_slices(N, projections, moments)
        for split in (False, True):
            for q in (0, 1, 2):
                if N == 4:
                    exhaustive_strategies(N, split, q)
                else:
                    adaptive_extrema(N, projections, split, q)
        print("  Scalar, slice and adaptive counts passed.", flush=True)


if __name__ == "__main__":
    main()
