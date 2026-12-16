"""Tests for packed (n,32) uint8 arrays. Bit 0 is the low bit of byte 0."""
from math import comb

import numpy as np
from scipy.special import betainc, chdtrc, pdtrc

ALPHA = .01
LEVEL = ALPHA / 6
BYTE_PAIRS = ([(j, j + 1) for j in range(0, 32, 2)] +
              [(j, j + 16) for j in range(16)])
# Six low bits from each selected byte. Compare corresponding bytes plus
# the least significant byte of each output word against that of input word 0.
AFFINE = [(j, j) for j in range(32)] + [(j, 3) for j in range(7, 32, 4)]
MASKS = np.array([x for x in range(1, 64) if x.bit_count() <= 3])


def _tail(n, k):
    """Two-sided fair coin p-value, reflected at n/2."""
    m = np.minimum(k, n - k)
    return np.minimum(1., 2 * betainc(n - m, m + 1, .5))


def _adjust(p, tests):
    return min(1., float(p) * tests)


def _summary(stat, p, **details):
    return dict(stat=float(stat), p=float(p), reject=bool(p <= LEVEL), **details)


def _pack(y):
    """Transpose 8x8 bit tiles by swapping row and bit index digits."""
    n = len(y)
    if n % 8:
        y = np.pad(y, ((0, -n % 8), (0, 0)))
    x = np.ascontiguousarray(y).view(np.uint64).reshape(-1, 8, 4).copy()
    for step, mask in [(4, 0x0f), (2, 0x33), (1, 0x55)]:
        a, b = x.reshape(-1, 2, step, 4).transpose(1, 0, 2, 3)
        t = ((a >> step) ^ b) & (mask * 0x0101010101010101)
        b ^= t
        a ^= t << step
    return x.view(np.uint8).transpose(2, 1, 0).reshape(256, -1).copy(order='C')


def t1(y, packed=None):
    n = len(y)
    x = _pack(y) if packed is None else packed
    ones = np.bitwise_count(x).sum(axis=1, dtype=np.int64)
    chi = (2 * ones - n).astype(float)**2 / n
    p = _tail(n, ones)
    order = np.argsort(p)
    ranked = p[order] * 256 / np.arange(1, 257)
    discoveries = np.flatnonzero(ranked <= LEVEL)
    count = int(discoveries[-1] + 1) if len(discoveries) else 0
    return _summary(chi.max(), _adjust(p.min(), 256), bit=int(chi.argmax()),
                    chi_bonf=_adjust(chdtrc(1, chi.max()), 256),
                    bh_p=float(min(1., ranked.min())), bh_count=count,
                    bh_bits=order[:count].tolist(), ones=ones.tolist())


def _pearson(n, k, counts):
    """Pearson statistic and finite-null upper bound via fourth moment."""
    pairs = comb(n, 2)
    p = 1 / k
    pq = p * (1 - p)
    excess = (int(counts @ counts) - n) / 2 - pairs * p
    chi = k - 1 + (2 * k / n) * excess
    moment = (pairs * pq * (1 - 3 * pq)
              + 6 * comb(pairs, 2) * pq**2
              + 36 * comb(n, 3) * (1 - 2 * p) * p * pq
              + 72 * comb(n, 4) * p**2 * pq)
    bound = min(1., moment / excess**4) if excess > 0 else 1.
    return chi, bound


def t2(y):
    n = len(y)
    cols = np.ascontiguousarray(y.T)
    def group(k, bins):
        stats = [_pearson(n, k, np.bincount(x, minlength=k)) for x in bins]
        j = max(range(len(stats)), key=lambda i: stats[i][0])
        chi, p = stats[j]
        return dict(stat=chi, p=_adjust(p, len(stats)), index=j,
                    asymptotic=_adjust(chdtrc(k - 1, chi), len(stats)))
    single = group(256, cols)
    pair = group(65536, ((cols[a].astype(np.uint16) << 8) | cols[b]
                         for a, b in BYTE_PAIRS))
    pair['bytes'] = BYTE_PAIRS[pair['index']]
    winner = min((single, pair), key=lambda row: row['p'])
    return _summary(winner['stat'], _adjust(winner['p'], 2),
                    single=single, pair=pair)


def fwht(counts):
    """A length-two real FFT is exactly a Walsh butterfly."""
    a = counts.astype(float).reshape((2,) * 12)
    for axis in range(12):
        a = np.fft.fft(a, axis=axis).real
    return a.reshape(64, 64)


def t3(c, y):
    n = len(y)
    best = -1
    # Contiguous columns for repeated histogramming.
    inputs, outputs = np.ascontiguousarray(c.T), np.ascontiguousarray(y.T)
    for i, j in AFFINE:
        code = ((outputs[i].astype(np.uint16) & 63) << 6) | (inputs[j] & 63)
        w = fwht(np.bincount(code, minlength=4096))[np.ix_(MASKS, MASKS)]
        a, b = np.unravel_index(np.abs(w).argmax(), w.shape)
        score = int(w[a, b])
        if abs(score) > best:
            best = abs(score)
            witness = [i, int(MASKS[a]), j, int(MASKS[b]), score]
    tests = len(AFFINE) * len(MASKS)**2
    return _summary(best, _adjust(_tail(n, (n - best) // 2), tests),
                    bias=best / (2 * n), witness=witness)


def collision_p(n, collisions):
    """Tail bound, also usable at hypothetical sample sizes near 2^128."""
    if not collisions:
        return 1.
    size = 2**256
    mu = comb(n, 2) / size
    # At small sizes even a single collision is decisive.
    if mu <= LEVEL:
        return mu / collisions
    # Chen-Stein bound for pair indicators sharing either endpoint.
    error = 2 * min(1., mu) * (4*n - 7) / size
    return min(1., mu / collisions, float(pdtrc(collisions - 1, mu)) + error)


def t4(y):
    """Sort a short prefix, then disambiguate every tie on all 32 bytes."""
    n = len(y)
    prefix = np.ascontiguousarray(y).view(np.uint64)[:, 0]
    order = np.argsort(prefix)
    same = np.diff(prefix[order]) == 0
    tied = order[np.r_[same, False] | np.r_[False, same]]
    collisions, distinct = 0, n
    if len(tied):
        counts = np.unique(y[tied].view('V32'), return_counts=True)[1]
        collisions = int(counts @ (counts - 1)) // 2
        distinct -= len(tied) - len(counts)
    m = comb(n, 2)
    return _summary(collisions, collision_p(n, collisions), distinct=distinct,
                    inverse_collision=m / collisions if collisions else None,
                    occupancy=_support(n, distinct))


def _support(n, distinct):
    """Invert the uniform expected distinct count by bisection."""
    if distinct == n:
        return None
    if distinct == 1:
        return 1.
    low, high = float(distinct), float(n * n)
    for _ in range(60):
        mid = (low + high) / 2
        if -mid * np.expm1(n * np.log1p(-1 / mid)) < distinct:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def _changes(packed, n):
    # Low bit flags difference from previous byte's high bit. Set first
    # and padded positions to one so they cannot extend a run.
    edges = packed ^ (packed << 1)
    edges[:, 1:] ^= packed[:, :-1] >> 7
    edges[:, 0] |= 1
    if n % 8:
        edges[:, -1] |= 256 - (1 << (n % 8))
    return edges


def t5(y, packed=None, edges=None):
    """The two halves must contain different contexts at matched indices."""
    n = len(y)
    if n % 2:
        raise ValueError("two equal panels required")
    x = _pack(y) if packed is None else packed
    changes = _changes(x, n) if edges is None else edges
    serial = np.bitwise_count(changes).sum(axis=1, dtype=np.int64) - 1 - (-n % 8)
    if n % 16:
        paired = _pack(y[:n // 2] ^ y[n // 2:])
    else:
        a, b = np.split(x, 2, axis=1)
        paired = a ^ b
    matched = np.bitwise_count(paired).sum(axis=1, dtype=np.int64)
    def group(m, diffs):
        score = m - 2 * diffs
        bit = int(np.abs(score).argmax())
        p = _adjust(_tail(m, diffs[bit]), 256)
        return dict(stat=float(score[bit] / m), bit=bit, p=p)
    lag, cross = group(n - 1, serial), group(n // 2, matched)
    winner = min((lag, cross), key=lambda row: row['p'])
    return _summary(winner['stat'], _adjust(winner['p'], 2), lag=lag, cross=cross)


def _zero_tables():
    # Within a 16-bit word, lengths of initial, final and longest zero runs.
    grid = np.arange(65536, dtype='<u2')
    bits = np.unpackbits(grid.view(np.uint8).reshape(-1, 2), axis=1, bitorder='little')
    start = np.cumprod(1 - bits, axis=1, dtype=np.uint8).sum(1, dtype=np.uint8)
    end = np.zeros(len(bits), dtype=np.uint8)
    longest = end.copy()
    for b in bits.T:
        end = (end + 1) * (1 - b)
        longest = np.maximum(longest, end)
    return start, end, longest


_START, _END, _LONG = _zero_tables()


def _longest(edges):
    if edges.shape[1] % 2:
        edges = np.pad(edges, ((0, 0), (0, 1)), constant_values=255)
    words = np.ascontiguousarray(edges).view('<u2')
    longest = _LONG[words].max(axis=1).astype(np.int64)
    if words.shape[1] > 1:
        spans = _END[words[:, :-1]] + _START[words[:, 1:]]
        longest = np.maximum(longest, spans.max(axis=1))
        # A run spanning three or more words contains a whole zero word.
        zero = words == 0
        rows, starts = np.nonzero(zero[:, 1:] & ~zero[:, :-1])
        _, ends = np.nonzero(zero & ~np.pad(zero[:, 1:], ((0, 0), (0, 1))))
        # The first word cannot be zero (sentinel at bit zero).
        after = np.minimum(ends + 1, words.shape[1] - 1)
        lengths = (ends - starts) * 16 + _END[words[rows, starts]]
        lengths += _START[words[rows, after]] * (ends + 1 < words.shape[1])
        np.maximum.at(longest, rows, lengths)
    return longest + 1


def t6(y, edges=None):
    n = len(y)
    lengths = _longest(_changes(_pack(y), n) if edges is None else edges)
    r = int(lengths.max())
    # Union over the initial run and all subsequent run starts.
    p = _adjust(np.ldexp(float(n - r + 2), -r), 256)
    return _summary(r, p, bit=int(lengths.argmax()), constant=int((lengths == n).sum()),
                    lengths=lengths.tolist())


def suite(c, y):
    if (c.shape != y.shape or y.ndim != 2 or y.shape[1] != 32
            or c.dtype != np.uint8 or y.dtype != np.uint8
            or len(y) < 2 or len(y) % 2):
        raise ValueError("expected equal (even n >= 2, 32) uint8 panels")
    x = _pack(y)
    edges = _changes(x, len(y))
    return {'T1': t1(y, x), 'T2': t2(y), 'T3': t3(c, y), 'T4': t4(y),
            'T5': t5(y, x, edges), 'T6': t6(y, edges)}
