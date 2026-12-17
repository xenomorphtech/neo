"""Signed laws for an isolated schedule injection and exhaustive reference checks."""
import os
for _var in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[_var] = '1'

from collections import Counter
from multiprocessing import Pool
from pathlib import Path
import time

import numpy as np
from arxw import ARX, compress_batch

SCALES = ('floor', 'round')
RESULTS = Path(__file__).parent / 'results'


def base_block(A):
    return [0] * 8 + [A.top] + [0] * 6 + [(32 * A.u) & A.mask]


def _batch4(task):
    """Run both paths from every injection state in a contiguous range.

    compress_batch returns the raw round state. To reuse it one step at a
    time, transfer the constant difference to the first schedule word.
    """
    scale, start, stop = task
    A = ARX(4, scale)
    block = base_block(A)
    hist = np.zeros((3, 65536), dtype=np.int64)
    for first in range(start, stop, 1 << 16):
        idx = np.arange(first, first + (1 << 16), dtype=np.uint64).astype(np.uint32)
        left = right = np.stack([(idx >> (4*k)) & 15 for k in range(8)], axis=1)
        for t in range(3):
            x = [(block[t] + A.K[t] - A.K[0]) & 15] + [0]*15
            left = compress_batch(left, x, 1, 4, scale)
            if t == 0:
                x[0] ^= 8
            right = compress_batch(right, x, 1, 4, scale)
            delta = (left - right) & 15
            # The remaining four columns are fixed for each round.
            for k in (2, 3, 6, 7):
                fixed = 8 if t == 2 and k in (2, 6) else 0
                assert np.all(delta[:, k] == fixed)
            code = delta[:,0] | (delta[:,1] << 4) | (delta[:,4] << 8) | (delta[:,5] << 12)
            hist[t] += np.bincount(code, minlength=65536)
    return hist


def exhaustive4(path, workers=5):
    start = time.monotonic()
    out = {}
    step = 1 << 25
    with Pool(workers) as pool:
        for scale in SCALES:
            hist = np.zeros((3, 65536), dtype=np.int64)
            tasks = [(scale, i, i + step) for i in range(0, 1 << 32, step)]
            for i, partial in enumerate(pool.imap_unordered(_batch4, tasks), 1):
                hist += partial
                if i % 8 == 0:
                    print(scale, i, '/', len(tasks), round(time.monotonic()-start, 1), 's', flush=True)
            assert np.all(hist.sum(axis=1) == 1 << 32)
            out[scale] = hist
            np.savez(path, **out)


def read4(path, scale, r):
    with np.load(path) as data:
        hist = data[scale][r-1]
    fixed = 8 if r == 3 else 0
    return Counter({(i & 15, (i >> 4) & 15, fixed, 0, (i >> 8) & 15,
                     i >> 12, fixed, 0): int(n) for i, n in enumerate(hist) if n})


def units(mask):
    """Yield the nonzero powers of two in a bit mask."""
    while mask:
        yield mask & -mask
        mask &= mask - 1


def sigma(A, which, x):
    r, s, t = A.s1r if which else A.s0r
    return A.rotr(x, r) ^ A.rotr(x, s) ^ A.rotr(x, t)


def eliminate(columns):
    """Column elimination over GF(2), retaining input witnesses."""
    pivots, kernel = {}, []
    for j, x in enumerate(columns):
        v = 1 << j
        while x:
            p = x.bit_length()-1
            if p not in pivots:
                pivots[p] = x, v
                break
            y, w = pivots[p]
            x, v = x ^ y, v ^ w
        if not x:
            kernel.append(v)
    return pivots, kernel


def span(basis):
    vals = [0]
    for x in basis:
        vals += [v ^ x for v in vals]
    return vals


def low_weight_inputs(A, which):
    """All multi-bit inputs whose true XOR image has weight one or two."""
    from itertools import combinations

    cols = [sigma(A, which, 1 << j) for j in range(A.u)]
    piv, kernel = eliminate(cols)
    out = {}
    for weight in (1, 2):
        values = []
        for target in combinations(units(A.mask), weight):
            x, v = sum(target), 0
            while x and x.bit_length()-1 in piv:
                y, w = piv[x.bit_length()-1]
                x, v = x ^ y, v ^ w
            if not x:
                values += [v ^ z for z in span(kernel) if (v ^ z).bit_count() >= 2]
        assert len(values) == len(set(values))
        assert all(sigma(A, which, v).bit_count() == weight for v in values)
        if A.u <= 8:
            assert sorted(values) == [v for v in range(A.mask+1)
                                      if v.bit_count() >= 2 and sigma(A, which, v).bit_count() == weight]
        out[str(weight)] = sorted(values)
    return dict(rank=len(piv), single_bit_images=cols, multi_bit_inputs_by_image_weight=out)


def signs(A, which, change):
    """Pairs (signed difference, constrained bits of sigma on the primed input).

    The top sign is retained here even though it cannot affect the difference.
    """
    mask = sigma(A, which, change)
    piv, _ = eliminate(sigma(A, which, x) & mask for x in units(A.mask))
    for bits in span(y for y, _ in piv.values()):
        yield (mask - 2 * bits) & A.mask, bits


def rotation_summary(A, which, change):
    """Rank formula without enumerating a potentially large image."""
    from fractions import Fraction

    low = sigma(A, which, change) & (A.top-1)
    piv, _ = eliminate(sigma(A, which, x) & low for x in units(A.mask))
    n = 1 << len(piv)
    return dict(support=n, modal_mass=str(Fraction(1, n)), P2=str(Fraction(1, n)))


def check_rotations(A):
    for which in (1, 0):
        values = [sigma(A, which, x) for x in range(A.mask+1)]
        for d in range(A.mask+1):
            ref = Counter((values[x^d]-v) & A.mask for x, v in enumerate(values))
            assert summary(ref) == rotation_summary(A, which, d)
            assert set(ref) == {v for v, _ in signs(A, which, d)}


def law1(A, injection=None):
    d = A.top if injection is None else injection & A.mask
    return Counter({(d, 0, 0, 0, d, 0, 0, 0): 1})


def conditions(A):
    """Yield the two tags, then the sigma1 and sigma0 sign patterns."""
    T = A.top
    for de, se in signs(A, 1, T):
        for da, sa in signs(A, 0, T):
            for ch in (0, T):
                for maj in (0, T):
                    e = (de + ch) & A.mask
                    a = (e + da + maj) & A.mask
                    yield a, e, se, sa


def law2(A):
    return Counter((a, A.top, 0, 0, e, A.top, 0, 0) for a, e, _, _ in conditions(A))


def reference12(A, r):
    """Class counts on uniform primed inputs to the last evaluated round."""
    if r == 1:
        right = np.zeros((1, 8), dtype=np.uint32)
        left = right
    else:
        i = np.arange(1 << (2*A.u + 4), dtype=np.uint32)
        right = np.zeros((len(i), 8), dtype=np.uint32)
        right[:, 0], right[:, 4] = i & A.mask, (i >> A.u) & A.mask
        for j, col in enumerate((1, 2, 5, 6)):
            right[:, col] = ((i >> (2*A.u+j)) & 1) * A.top
        left = right.copy()
        left[:, (0, 4)] ^= A.top
    x = base_block(A)
    y = x.copy()
    if r == 1:
        y[0] ^= A.top
    d = (compress_batch(left, x, 1, A.u, A.scale)
         - compress_batch(right, y, 1, A.u, A.scale)) & A.mask
    rows = Counter(map(tuple, d.tolist()))
    multiplicity = (1 << (8*A.u)) // len(right)
    return Counter({k: v*multiplicity for k, v in rows.items()})


def check_counts(counts, reference, u):
    n = 1 << (8*u)
    total = sum(counts.values())
    assert sum(reference.values()) == n and counts.keys() == reference.keys()
    assert all(v*n == reference[k]*total for k, v in counts.items())


def summary(counts):
    from fractions import Fraction

    n = sum(counts.values())
    return dict(support=len(counts), modal_mass=str(Fraction(max(counts.values()), n)),
                P2=str(Fraction(sum(x*x for x in counts.values()), n*n)))


def fixture_checks(A, counts):
    import json
    from scipy.stats import poisson

    fixture = json.loads(Path(__file__).with_name('fixtures.json').read_text())
    n = sum(counts.values())
    assert n == len(counts) == 256
    result = []
    for key in ('rows_e1search', 'rows_coordinator_probe'):
        data = fixture[key]
        size = data['sample_size']
        fixed = 'beam_selected_offset_hex' in data
        if fixed:
            offset = tuple(int(x, 16) for x in data['beam_selected_offset_hex'])
            assert counts[offset] == 1
        mean, remainder = divmod(size, n)
        assert not remainder
        lo, hi = map(int, poisson.interval(.95, mean))
        for row in data['rows']:
            j, R = row['injection_word'], row['R']
            x = [0]*8 + [A.top] + [0]*6 + [256]
            y = x.copy()
            y[j] ^= A.top
            assert j == R-2
            assert [i for i, (a, b) in enumerate(zip(A.schedule(x), A.schedule(y)))
                    if i < R and a != b] == [j]
            observed = row['observed_count' if fixed else 'top1_count']
            record = dict(R=R, injection_word=j, sample_size=size, source=key,
                          statistic='fixed cell' if fixed else 'maximum cell',
                          observed_count=observed, exact_fixed_cell_mean=mean,
                          poisson_fixed_cell_95=[lo, hi], inside=lo <= observed <= hi)
            if fixed:
                assert row['expected_under_law'] == mean
                record['offset'] = offset
            else:
                assert row['support'] == len(counts)
                record['observed_support'] = row['support']
                record['poisson_bonferroni_95'] = list(map(int, poisson.interval(1-.05/n, mean)))
            result.append(record)
    word_info = fixture['rows_coordinator_probe']['word_structure']
    structure = dict(a_distinct=len({k[0] for k in counts}), e_distinct=len({k[4] for k in counts}),
                     t1_distinct=len({k[4] for k in counts}),
                     t2_distinct=len({(k[0]-k[4]) & A.mask for k in counts}),
                     Sigma1_distinct=len({d for d, _ in signs(A, 1, A.top)}),
                     Sigma0_distinct=len({d for d, _ in signs(A, 0, A.top)}),
                     Ch_offsets=[0, A.top], Maj_offsets=[0, A.top])
    assert structure == word_info
    return result, structure


def build_report(cache):
    import json
    from fractions import Fraction

    A = ARX()
    rows = {}
    for r, law in enumerate((law1, law2), 1):
        counts = law(A)
        total = sum(counts.values())
        rows[str(r)] = dict(**summary(counts), distribution=[
            dict(offset=k, probability=str(Fraction(n, total))) for k, n in sorted(counts.items())])
    checks, structure = fixture_checks(A, law2(A))
    small, projections = [], []
    for u in (4, 5, 6, 7, 8, 32):
        for scale in SCALES:
            A = ARX(u, scale)
            projections.append(dict(u=u, scale=scale, Sigma1=low_weight_inputs(A, 1),
                                    Sigma0=low_weight_inputs(A, 0)))
            if u <= 8:
                check_rotations(A)
            if u <= 5:
                for r, law in enumerate((law1, law2), 1):
                    counts = law(A)
                    check_counts(counts, reference12(A, r), u)
                    if u == 4:
                        check_counts(counts, read4(cache, scale, r), u)
                    small.append(dict(u=u, r=r, scale=scale, states=1 << (8*u),
                                      verification='classes and all states' if u == 4 else 'classes',
                                      **summary(counts)))
    RESULTS.mkdir(exist_ok=True)
    report = dict(exact_width32=rows, exact_width32_structure=structure, exact_small_checks=small,
                  sampled_fixture_checks=checks, exact_projections=projections)
    (RESULTS / 'law2_width32.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, default=Path('.all4.npz'))
    parser.add_argument('--enumerate4', action='store_true', help='regenerate the shared exhaustive check')
    args = parser.parse_args()
    if args.enumerate4 or not args.cache.exists():
        exhaustive4(args.cache)
    build_report(args.cache)
