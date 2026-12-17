"""Exhaustive finite-field counts. Run with the specified interpreter, no flags.

Bit i of a subset mask denotes i. The normalizations below cover every
coefficient choice and transcript, without iterating over duplicate systems.
No linear system solver or lattice routine is required.
"""

from itertools import combinations_with_replacement, product


def require(equal, *case):
    if not equal:
        raise AssertionError(case)


def check_free(p, sizes):
    """All single-row shifts, then the Cartesian products of their fibres."""
    field = range(p)
    # For fixed x and offset, everything except A*k is a translation.
    # Count how often each output occurs for every possible translation.
    for a in range(1, p):
        for shift in field:
            counts = [0] * p
            for k in field:
                counts[(a * k + shift) % p] += 1
            require(counts == [1] * p, p, a, shift)
    for n in range(4):
        # Group offset tuples by the set of values actually used.
        hist = [0] * len(sizes)
        for ds in product(field, repeat=n):
            mask = 0
            for d in ds:
                mask |= 1 << d
            hist[mask] += 1
        subset_sums(hist)
        for mask, q in enumerate(sizes):
            require(hist[mask] == q**n, p, n, mask)
            require(sum(hist[mask] for _ in field) == p * q**n, p, n, mask)

        # w_j = lambda_j A_j ranges bijectively over F^n. Test on all
        # coordinate vectors. The surviving zero vector kills C and B too.
        units = [tuple(int(i == j) for i in range(n)) for j in range(n)]
        survivors = [w for w in product(field, repeat=n)
                     if all(sum(a*b for a, b in zip(w, e)) % p == 0 for e in units)]
        require(survivors == [(0,) * n], p, n, survivors)
        residual = [0] * p
        for mask, q in enumerate(sizes):
            # Count by T, given the original transcript. All choices of B
            # give the same residual because the only survivor is zero.
            residual[0] = p * hist[mask] * len(survivors)
            require(residual == [p * q**n] + [0] * (p - 1), p, n, mask)
            require(sum(count > 0 for count in residual) == int(n == 0 or q > 0),
                    p, n, mask)


def subset_sums(hist):
    """Replace each entry by the sum over its submasks (subset zeta transform)."""
    stride = 1
    while stride < len(hist):
        for start in range(stride, len(hist), 2 * stride):
            for i in range(start, start + stride):
                hist[i] += hist[i - stride]
        stride *= 2


def representatives(p, n):
    """Affine maps d -> v*d+u, up to row order and common output relabeling."""
    # For constants alone, only the multiplicities of equal outputs matter.
    for parts in {1: [(0,)], 2: [(0, 0), (0, 1)],
                  3: [(0, 0, 0), (0, 0, 1), (0, 1, 2)]}[n]:
        yield tuple((0, u) for u in parts)

    # Invert a nonconstant row on every output, making it the identity.
    # Keep the lexicographically least choice of anchor, leaving S unchanged.
    maps = list(product(range(p), repeat=2))
    for rest in combinations_with_replacement(maps, n - 1):
        rows = ((1, 0),) + rest
        for i, (a, b) in enumerate(rows[1:], 1):
            if a:
                inv = pow(a, -1, p)
                other = tuple(sorted((v * inv % p, (u - b) * inv % p)
                                     for v, u in rows[:i] + rows[i+1:]))
                if other < rest:
                    break
        else:
            yield rows


def brute_distinct(p, rows):
    """Directly count injective outputs for every offset tuple and every S."""
    hist = [0] * (1 << p)
    choices = [[(1 << d, (v * d + u) % p) for d in range(p)] for v, u in rows]
    for assignment in product(*choices):
        if len({y for _, y in assignment}) == len(rows):
            mask = 0
            for bit, _ in assignment:
                mask |= bit
            hist[mask] += 1
    subset_sums(hist)
    return hist


def check_distinct(p, sizes):
    # At fixed x, k_j = (s_j-C_j*x)/A_j - (B_j/A_j)*d_j. These are
    # arbitrary affine maps. Each image value has weight q for a constant
    # row and weight one otherwise. Store all images as subset masks.
    images = {}
    ones = [1] * len(sizes)
    weights = {}
    for v, u in product(range(p), repeat=2):
        bits = [1 << ((v * d + u) % p) for d in range(p)]
        table = [0] * len(sizes)
        for mask in range(1, len(sizes)):
            low = mask & -mask
            table[mask] = table[mask ^ low] | bits[low.bit_length() - 1]
        images[v, u] = table
        weights[v, u] = sizes if v == 0 else ones

    counts = []
    for n in range(1, 4):
        count = 0
        for rows in representatives(p, n):
            count += 1
            direct = brute_distinct(p, rows)
            columns = [images[r] for r in rows] + [weights[r] for r in rows]
            cases = zip(sizes, direct, *columns)
            if n == 1:
                for q, actual, a, wa in cases:
                    require(actual == a.bit_count() * wa, p, rows, q, a)
            elif n == 2:
                for q, actual, a, b, wa, wb in cases:
                    predicted = q*q - (a & b).bit_count() * wa * wb
                    require(actual == predicted, p, rows, q, a, b)
            else:
                for mask, (q, actual, a, b, c, wa, wb, wc) in enumerate(cases):
                    pairs = ((a & b).bit_count() * wa * wb
                             + (a & c).bit_count() * wa * wc
                             + (b & c).bit_count() * wb * wc)
                    triple = (a & b & c).bit_count() * wa * wb * wc
                    predicted = q**3 - q * pairs + 2 * triple
                    if actual != predicted:
                        raise AssertionError((p, rows, mask, actual, predicted))
        counts.append(count)
    return counts


def check_reuse(p, sizes):
    # Divide each row by A, subtract the first row and eliminate k.
    # The remaining equations a*x+b*d=c can be rescaled independently.
    # Include even differences that may be impossible with C nonzero.
    field = range(p)
    equations = [(1, b, c) for b in field for c in field]
    equations += [(0, 1, c) for c in field] + [(0, 0, 1), (0, 0, 0)]
    unique = [set() for _ in range(3)]
    for count in range(3):  # m = 1, 2, 3
        for rows in combinations_with_replacement(equations, count):
            # Direct enumeration. Each (x,d) fixes k uniquely in row one.
            by_d = tuple(sum(1 << x for x in field
                             if all((a*x + b*d - c) % p == 0 for a, b, c in rows))
                         for d in field)
            # Independent rank prediction using cross-products of rows.
            pivot = next((r for r in rows if r[0]), None)
            multiplicity = 1 if pivot else p
            if pivot:
                _, b0, c0 = pivot
                tests = [(b - a*b0, c - a*c0) for a, b, c in rows]
            else:
                tests = [(b, c) for _, b, c in rows]
            good = sum(1 << d for d in field
                       if all((b*d - c) % p == 0 for b, c in tests))
            expected = tuple(multiplicity if (good >> d) & 1 else 0 for d in field)
            require(tuple(map(int.bit_count, by_d)) == expected, p, rows)
            # All systems with identical solution sets give identical
            # subset restrictions. Check each such set for every S.
            if by_d in unique[count]:
                continue
            unique[count].add(by_d)
            for mask in range(len(sizes)):
                total = xs = 0
                for d, bits in enumerate(by_d):
                    if mask & (1 << d):
                        total += bits.bit_count()
                        xs |= bits
                h = (good & mask).bit_count()
                if not h:
                    num_x = 0
                elif not pivot:
                    num_x = p
                else:
                    num_x = h if pivot[1] else 1
                require(total == h * multiplicity and xs.bit_count() == num_x,
                        p, rows, mask, total, xs)
    return list(map(len, unique))


def check_examples():
    # Distinct values can identify x even with B=0.
    xs = [x for x in range(7)
          if len({(s-c*x) % 7 for c, s in enumerate((0, 1, 3, 2), 1)}) == 4]
    require(xs == [0], xs)
    # In a separate, unrestricted sumset, different tuples can coincide.
    for n in (2, 3):
        sums = {sum(ds) % 7 for ds in product((0, 1), repeat=n)}
        require(sums == set(range(n+1)), n, sums)


def main():
    check_examples()
    for p in (7, 11, 13):
        sizes = [mask.bit_count() for mask in range(1 << p)]
        check_free(p, sizes)
        reuse = check_reuse(p, sizes)
        distinct = check_distinct(p, sizes)
        print(f"p={p} subsets={len(sizes)} free+sum n=0..3 OK, "
              f"reuse solution sets m=1..3 {reuse}, "
              f"distinct representatives n=1..3 {distinct} OK", flush=True)


if __name__ == "__main__":
    main()
