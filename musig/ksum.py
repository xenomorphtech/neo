"""Bounded-memory Wagner tree and exhaustive two/four-list reference.

Intermediate rows represent complete index tuples using persistent binary
backpointers. Low bits are removed by exact integer division; this is modular
multiplication by 2**(-b) mod q, NOT arithmetic modulo a power of two.
"""
from __future__ import annotations

import math
import operator
import time
from dataclasses import dataclass
from itertools import product
import numpy as np


def _depth(k):
    k = operator.index(k)
    if k < 1 or k & (k - 1):
        raise ValueError('k must be a positive power of two')
    return k.bit_length() - 1


def required_list_size(lam, k, factor=2.0) -> int:
    d = _depth(k)
    if not math.isfinite(lam) or lam < 0 or not math.isfinite(factor) or factor <= 0:
        raise ValueError('require finite lam >= 0 and factor > 0')
    return math.ceil(factor * 2 ** (lam / (1 + d)))


def _validate(lists, q):
    d = _depth(len(lists))
    q = operator.index(q)
    if q < 2 or (q != 2 and q % 2 == 0):
        raise ValueError('q must be prime (q=2 or an odd integer)')
    return d, q


def mitm(lists, t: int, q: int) -> list[int] | None:
    """Exhaustive dictionary reference, k=2 or k=4; O(s**(k/2)) memory."""
    _validate(lists, q)
    if len(lists) not in (2, 4):
        raise ValueError('mitm supports k = 2 or 4')
    half = len(lists) // 2
    table = {}
    for idx in product(*(range(len(a)) for a in lists[:half])):
        value = sum(int(a[i]) for a, i in zip(lists[:half], idx)) % q
        table.setdefault(value, idx)
    for idx in product(*(range(len(a)) for a in lists[half:])):
        value = sum(int(a[i]) for a, i in zip(lists[half:], idx)) % q
        hit = table.get((int(t) - value) % q)
        if hit is not None:
            return list(hit + idx)
    return None


@dataclass
class _Node:
    values: np.ndarray
    left: '_Node | None' = None
    right: '_Node | None' = None
    left_idx: np.ndarray | None = None
    right_idx: np.ndarray | None = None

    def indices(self, row):
        if self.left is None:
            return [int(row)]
        return (self.left.indices(int(self.left_idx[row])) +
                self.right.indices(int(self.right_idx[row])))


def _center(a, q, shift=0):
    """Exact centered residues, with a fast path for the 32/48/64-bit grids."""
    # NumPy can infer float64 for a Python list spanning signed/unsigned
    # integer ranges. Preserve Python integers before any dtype inference.
    a = a if isinstance(a, np.ndarray) else np.asarray(a, dtype=object)
    half = q // 2
    if (a.dtype == np.uint64 and not shift and q <= (1 << 64) + 4096
            and q < (1 << 63) and int(a.max(initial=0)) < q):
        out = a.astype(np.int64)
        mask = a > half
        out[mask] -= q
        return out
    if (a.dtype == np.uint64 and not shift
            and (1 << 64) < q <= (1 << 64) + 4096):
        delta = q - (1 << 64)
        # Values immediately around 2**63 need Python integers.
        danger = (a >= (1 << 63)) & (a <= (1 << 63) + delta)
        if not np.any(danger):
            out = a.astype(np.int64)
            out[a > half] -= delta
            return out
    values = [((operator.index(x) - shift + half) % q) - half for x in a]
    if not values or (min(values) >= -(1 << 63) and max(values) < (1 << 63)):
        return np.asarray(values, dtype=np.int64)
    return np.asarray(values, dtype=object)


def _merge(left, right, bits, cap, q):
    """Sort equijoin on complementary low bits, bounded output and scratch."""
    a, b = left.values, right.values
    mask = (1 << bits) - 1
    # Object arithmetic also supports filters wider than a machine word.
    if bits > 62:
        a, b = a.astype(object), b.astype(object)
        ra = np.array([(-int(x)) & mask for x in a], dtype=object)
        rb = np.array([int(x) & mask for x in b], dtype=object)
    else:
        ra = np.asarray((-a) & mask, dtype=np.int64)
        rb = np.asarray(b & mask, dtype=np.int64)
    order = np.argsort(rb, kind='stable')
    sorted_r = rb[order]
    if bits <= 22 and (1 << bits) <= 8 * (len(a) + len(b)):
        counts = np.bincount(rb, minlength=1 << bits)
        ends = np.cumsum(counts)
        starts = ends - counts
        lo = starts[ra]
        num = counts[ra]
    else:
        lo = np.searchsorted(sorted_r, ra, side='left')
        num = np.searchsorted(sorted_r, ra, side='right') - lo
    cumulative = np.cumsum(num, dtype=np.int64)
    candidates = int(cumulative[-1]) if len(cumulative) else 0
    count = min(cap, candidates)
    iv = np.empty(count, dtype=np.uint32 if len(a) <= 2**32 else np.uint64)
    jv = np.empty(count, dtype=np.uint32 if len(b) <= 2**32 else np.uint64)
    dtype = object if a.dtype == object or b.dtype == object or bits == 0 else np.int64
    values = np.empty(count, dtype=dtype)
    for start in range(0, count, 1 << 18):
        end = min(count, start + (1 << 18))
        ranks = np.arange(start, end, dtype=np.int64)
        if candidates > cap:
            # Evenly spaced ranks sample across the entire Cartesian join.
            # Integer arithmetic keeps selection deterministic and exact.
            ranks = ranks * (candidates // count) + (ranks * (candidates % count) + candidates // 2) // count
        ii = np.searchsorted(cumulative, ranks, side='right')
        previous = np.where(ii == 0, 0, cumulative[np.maximum(ii - 1, 0)])
        jj = order[lo[ii] + ranks - previous]
        if bits:
            v = (a[ii] >> bits) + (b[jj] >> bits) + ((a[ii] & mask) != 0)
        else:
            v = np.array([((int(x) + int(y) + q // 2) % q) - q // 2 for x, y in zip(a[ii], b[jj])], dtype=object)
        values[start:end] = v
        iv[start:end], jv[start:end] = ii, jj
    return _Node(values, left, right, iv, jv), candidates


def _final(left, right, q):
    """Exact modular equality join, with a signed-int fast path when safe."""
    a, b = left.values, right.values
    if not len(a) or not len(b):
        return None
    fast = (a.dtype != object and b.dtype != object and
            int(a.min()) + int(b.min()) > -q and
            int(a.max()) + int(b.max()) < q and
            int(a.min()) > -(1 << 63))
    if fast:
        order = np.argsort(b, kind='stable')
        sb = b[order]
        for start in range(0, len(a), 1 << 18):
            wanted = -a[start:start + (1 << 18)]
            pos = np.searchsorted(sb, wanted)
            valid = pos < len(sb)
            hits = np.flatnonzero(valid & (sb[np.minimum(pos, len(sb) - 1)] == wanted))
            if len(hits):
                ii = start + int(hits[0])
                jj = int(order[pos[hits[0]]])
                return left.indices(ii) + right.indices(jj)
        return None
    # Sorted object integers support arbitrary q and nondefault b=0.
    aa = np.array([int(x) % q for x in a], dtype=object)
    bb = np.array([(-int(x)) % q for x in b], dtype=object)
    order = np.argsort(bb, kind='stable')
    sb = bb[order]
    pos = np.searchsorted(sb, aa)
    valid = pos < len(sb)
    hits = np.flatnonzero(valid & (sb[np.minimum(pos, len(sb) - 1)] == aa))
    if len(hits):
        ii = int(hits[0])
        return left.indices(ii) + right.indices(int(order[pos[ii]]))
    return None


def wagner(lists, t: int, q: int, filter_bits=None) -> list[int] | None:
    """Return an index tuple or None using an adjacent-pair Wagner tree.

    Shift t into the last leaf. Each nonfinal level filters b low bits of
    the *current* sum, then divides by 2**b. Thus b NEW bits are filtered at
    each level. All returned tuples satisfy the original odd-modulus sum.

    To bound memory, each internal list retains at most 8*ceil(mean(input sizes))
    evenly spaced matches at the default filter width. Each bit removed
    from that width doubles the cap, up to 128*ceil(mean(input sizes)).
    This is a heuristic: failure does not prove absence.
    Statistics are available as wagner.last_stats after each call.
    No RNG is used; callers control randomness through their input generator.
    """
    depth, q = _validate(lists, q)
    lam = q.bit_length() - 1  # floor(log2(q)); q=next_prime(2**lam)
    default_bits = lam // (depth + 1)
    bits = default_bits if filter_bits is None else operator.index(filter_bits)
    if bits < 0:
        raise ValueError('filter_bits must be nonnegative')
    if q == 2 and bits and depth > 1:
        raise ValueError('q=2 requires filter_bits=0')
    initial = max(map(len, lists))
    total_size = sum(map(len, lists))
    cap_factor = 8 << min(4, max(0, default_bits - bits))
    cap = cap_factor * ((total_size + len(lists) - 1) // len(lists))
    stats = {'filter_bits': bits, 'cap': cap, 'levels': [],
             'peak_list_size': initial, 'peak_candidates': 0,
             'peak_level_size': total_size}
    wagner.last_stats = stats
    if any(len(a) == 0 for a in lists):
        return None
    if depth == 0:
        return next(([i] for i, value in enumerate(lists[0])
                     if operator.index(value) % q == int(t) % q), None)
    nodes = [_Node(_center(a, q, int(t) % q if j == len(lists) - 1 else 0))
             for j, a in enumerate(lists)]
    for level in range(depth - 1):
        next_nodes = []
        retained, candidates = [], []
        for j in range(0, len(nodes), 2):
            node, count = _merge(nodes[j], nodes[j + 1], bits, stats['cap'], q)
            next_nodes.append(node)
            retained.append(len(node.values))
            candidates.append(count)
        stats['levels'].append({'retained': retained, 'candidates': candidates})
        stats['peak_list_size'] = max(stats['peak_list_size'], *retained)
        stats['peak_level_size'] = max(stats['peak_level_size'], sum(retained))
        stats['peak_candidates'] = max(stats['peak_candidates'], *candidates)
        if any(n == 0 for n in retained):
            return None
        nodes = next_nodes
    return _final(nodes[0], nodes[1], q)


wagner.last_stats = {}


def solve(lists, t: int, q: int) -> list[int] | None:
    """Exhaustive for k=2 and small k=4 inputs; otherwise bounded Wagner."""
    _validate(lists, q)
    if len(lists) == 1:
        return wagner(lists, t, q)
    if len(lists) == 2 or (len(lists) == 4 and len(lists[0]) * len(lists[1]) <= 1_000_000):
        return mitm(lists, t, q)
    return wagner(lists, t, q)


def _self_test():
    """Fast deterministic correctness checks; full success rates live in benchmark.py."""
    import random
    from ksum_oracle import random_lists, plant, check, next_prime
    started = time.perf_counter()
    q64 = next_prime(1 << 64)
    assert q64 == 18446744073709551629
    py_state, np_state = random.getstate(), np.random.get_state()
    settings = [(lam, k) for lam in (32, 48, 64) for k in (4, 8, 16)]
    settings += [(56, k) for k in (4, 8, 16, 32)]
    # Exhaustive grouped reference: every possible original tuple is represented.
    # Small lists allow even the k=32 planted oracle to be checked exhaustively.
    planted_trials = 0
    for lam, k in settings:
        for seed in range(5):
            lists, q = random_lists(lam, k, 2, 1000 + seed)
            target = q // 3
            planted = plant(lists, target, q, seed)
            assert check(lists, target, q, planted)
            width = k // 4
            tuples = list(product(range(2), repeat=width))
            grouped = [[sum(int(lists[start + j][row[j]]) for j in range(width)) % q
                        for row in tuples] for start in range(0, k, width)]
            hit = mitm(grouped, target, q)
            assert check(grouped, target, q, hit)
            expanded = [i for h in hit for i in tuples[h]]
            assert check(lists, target, q, expanded)
            got = wagner(lists, target, q)
            assert got is None or check(lists, target, q, got)
            planted_trials += 1
    # Exact agreement at lam=24: b=0 removes the heuristic filters, and
    # size <= 8 means every k=4 half pair fits the 8*s retention bound.
    agreement, default_success, reference_success = 0, 0, 0
    for k in (2, 4):
        for seed in range(20):
            lists, q = random_lists(24, k, 8, seed)
            target = q // 5
            if seed % 2:
                assert check(lists, target, q, plant(lists, target, q, seed))
            reference = mitm(lists, target, q)
            got = wagner(lists, target, q, filter_bits=0)
            assert (reference is None) == (got is None)
            assert got is None or check(lists, target, q, got)
            default = wagner(lists, target, q)
            assert default is None or (reference is not None and check(lists, target, q, default))
            assert (solve(lists, target, q) is None) == (reference is None)
            reference_success += reference is not None
            default_success += default is not None
            agreement += 1
    # Default-filter agreement at the intended list size, k=2 and k=4.
    default_agreement = 0
    for k in (2, 4):
        for seed in range(20):
            lists, q = random_lists(24, k, required_list_size(24, k), seed)
            target = q // 5
            if seed % 2:
                assert check(lists, target, q, plant(lists, target, q, seed))
            reference = mitm(lists, target, q)
            got = wagner(lists, target, q)
            assert (reference is None) == (got is None), (k, seed)
            assert got is None or check(lists, target, q, got)
            default_agreement += 1
    # Dense default-Wagner inputs exercise multiple merge levels successfully.
    dense = 0
    for lam, k in settings:
        if k == 4 and lam >= 48:
            continue  # Large required sizes are exercised by the full benchmark.
        lists, q = random_lists(lam, k, required_list_size(lam, k), 0)
        target = q // 7
        assert check(lists, target, q, plant(lists, target, q, 0))
        got = wagner(lists, target, q)
        assert check(lists, target, q, got), (lam, k)
        dense += 1
    # Centering boundaries, including values outside signed and unsigned 64 bits.
    for q in (17, next_prime(1 << 32), next_prime(1 << 48), (1 << 63) + 29, q64):
        vals = [0, 1, q // 2, q // 2 + 1, q - 1]
        arr = np.array(vals, dtype=object if q > (1 << 64) else np.uint64)
        for target in (0, 1, q // 2, q - 1):
            expected = [((x - target + q // 2) % q) - q // 2 for x in vals]
            assert list(_center(arr, q, target)) == expected
        for target in vals:
            lists = [vals, vals]
            assert (mitm(lists, target, q) is None) == (wagner(lists, target, q) is None)
    # Overflow-safe planting must promote storage rather than wrap q-1.
    lists = [np.array([0], dtype=np.uint64), np.array([0], dtype=np.uint64)]
    hit = plant(lists, q64 - 1, q64, 0)
    assert lists[-1].dtype == object and check(lists, q64 - 1, q64, hit)
    assert check(lists, q64 - 1, q64, wagner(lists, q64 - 1, q64))
    # Random small exhaustive comparisons include duplicates and unsatisfiable cases.
    comparisons = 0
    for seed in range(20):
        lists, q = random_lists(4, 4, 4, seed)
        for target in range(q):
            ref = mitm(lists, target, q)
            got = wagner(lists, target, q, 0)
            assert (ref is None) == (got is None)
            assert got is None or check(lists, target, q, got)
            comparisons += 1
    assert not check([[1], [2]], 3, 17, [-1, 0])
    assert not check([[1], [2]], 3, 17, [0])
    assert not check([[1], [2]], 3, 17, [0.0, 0])
    assert wagner([[], [1]], 0, 17) is None
    assert wagner([[0, 18]], 1, 17) == [1]
    assert solve([[0]], 1, 17) is None
    assert required_list_size(8, 1, 1) == 256
    uneven = [[0] * 400] + [[0, 0] for _ in range(15)]
    assert check(uneven, 0, 17, wagner(uneven, 0, 17, 0))
    cap = wagner.last_stats['cap']
    assert all(n <= cap for lev in wagner.last_stats['levels'] for n in lev['retained'])
    assert any(n > cap for lev in wagner.last_stats['levels'] for n in lev['candidates'])
    big_q = (1 << 127) - 1
    big_lists = [[0, big_q - 1], [0, 1], [0, big_q - 1], [0, 1]]
    for bits in (None, 0, 80):
        assert check(big_lists, 0, big_q, wagner(big_lists, 0, big_q, bits))
    x, y = (1 << 100) + 3, (1 << 100) - 3
    big_lists = [[x], [y], [(-x) % big_q], [(-y) % big_q]]
    assert check(big_lists, 0, big_q, wagner(big_lists, 0, big_q, 80))
    noncanonical = np.array([(1 << 64) - 1], dtype=np.uint64)
    assert list(_center(noncanonical, 17)) == [0]
    assert check([[1], [1], [1], [0]], 1, 2, wagner([[1], [1], [1], [0]], 1, 2))
    for bad_k in (0, 3, 6):
        try:
            required_list_size(24, bad_k)
        except ValueError:
            pass
        else:
            raise AssertionError('accepted invalid k')
    first, q = random_lists(32, 4, 16, 9)
    second, _ = random_lists(32, 4, 16, 9)
    assert all(np.array_equal(a, b) for a, b in zip(first, second))
    saved = [a.copy() for a in first]
    result = wagner(first, 13, q)
    assert result == wagner(first, 13, q)
    assert all(np.array_equal(a, b) for a, b in zip(first, saved))
    assert random.getstate() == py_state
    current = np.random.get_state()
    assert current[0] == np_state[0] and np.array_equal(current[1], np_state[1])
    assert current[2:] == np_state[2:]
    print(f'PASS: {planted_trials} planted oracle trials across {len(settings)} settings; '
          f'{default_agreement} default + {agreement} unfiltered lam=24 agreements; '
          f'{comparisons} small exact comparisons; '
          f'{dense} dense planted solves; boundaries/determinism/validation; '
          f'{time.perf_counter() - started:.3f}s')
    print(f'lam=24 default-filter successes: {default_success}/{agreement}; '
          f'exhaustive reference: {reference_success}/{agreement} '
          '(heuristic false negatives are expected with tiny lists)')


if __name__ == '__main__':
    _self_test()
