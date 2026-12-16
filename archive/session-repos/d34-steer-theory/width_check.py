"""Finite checks for REPORT.md. Run with Python normally (assertions enabled)."""

from collections import Counter
from itertools import product

import numpy as np

import arxref as ref
from lmrule import brute

TOP = (2, 13, 22)
BOTTOM = (6, 11, 25)


def sigma(x, offsets, n):
    value = 0
    for k in offsets:
        k %= n
        value ^= (x >> k) | ((x << (n - k)) & ((1 << n) - 1))
    return value


def step(state, word, r, n):
    """Scalar or int64 array words. Inputs are already reduced to n bits."""
    mask = (1 << n) - 1
    a, b, c, d, e, f, g, h = state
    t1 = (h + sigma(e, BOTTOM, n) + ((e & f) ^ (~e & g))
          + ref.K[r] + word) & mask
    t2 = (sigma(a, TOP, n) + ((a & b) ^ (a & c) ^ (b & c))) & mask
    return (t1 + t2) & mask, a, b, c, (d + t1) & mask, e, f, g


def difference(left, right, mask):
    return tuple((y - x) & mask for x, y in zip(left, right))


def check_step(n):
    """All (h,w) with the other seven state words derived from them."""
    size = 1 << n
    mask = size - 1
    h, w = np.indices((size, size), dtype=np.int64)
    state = (h ^ w, w, (h + w) & mask, mask - h, h, h & w, h | w, h)
    first = step(state, w, 7, n)
    for i in range(n):
        alpha = 1 << i
        base = first
        other = step(state, (w + alpha) & mask, 7, n)
        for r in range(8, 12):
            diff = difference(base, other, mask)
            for j in range(r - 8, 4):
                expected = alpha if j == r - 8 else 0
                assert np.all(diff[j] == expected) and np.all(diff[j + 4] == expected)
            if r < 11:
                other = step(other, w, r, n)
                base = step(base, w, r, n)


def check_terminal(n):
    """Given equal shifted words, exhaust the three remaining input differences."""
    size = 1 << n
    mask = size - 1
    d, h, w = np.ogrid[:size, :size, :size]
    zero = (0,) * 8
    other = (0, 0, 0, d, 0, 0, 0, h)
    da, _, _, _, de, _, _, _ = difference(step(zero, 0, 7, n), step(other, w, 7, n), mask)
    assert np.all(da == ((h + w) & mask))
    assert np.all(de == ((d + da) & mask))
    for i in range(n):
        target = (-1 << i) & mask
        assert np.array_equal((da == target) & (de == target),
                              (d == 0) & (((h + w) & mask) == target))


def check_support():
    """All eight-bit equality patterns, allowing arbitrary round-word changes.

    When the three inputs to T2 match, the two new head differences differ
    by the old d difference. Otherwise allow all four head patterns.
    """
    patterns = set(product((0, 1), repeat=8))
    start = (1, 0, 0, 0, 1, 0, 0, 0)
    possible = {start}
    counts = []
    for r in range(1, 9):
        terminal = any(not any(pattern[:7]) for pattern in possible)
        assert terminal == (r == 8)
        after = set()
        for a, b, c, d, e, f, g, h in possible:
            for x, y in product((0, 1), repeat=2):
                if not (a or b or c):
                    if (not d and x != y) or (d and not x and not y):
                        continue
                after.add((x, a, b, c, y, e, f, g))
        possible = after
        assert possible <= patterns
        counts.append(len(possible))
    print('Q3 relaxed support counts R=1..8', counts, 'first allowed terminal input at R=8')


def check_carries():
    for x, y, u, v, c, cp in product((0, 1), repeat=6):
        out = (x + y + c) >> 1
        changed = ((x ^ u) + (y ^ v) + cp) >> 1
        if u == v:
            expected = ((c ^ cp) or (x == y)) if u else ((c ^ cp) and (x ^ y))
            assert (out ^ changed) == expected
        else:
            opposite = ((1-x) + (1-y) + c) >> 1
            opposite_changed = (((1-x) ^ u) + ((1-y) ^ v) + cp) >> 1
            assert (out ^ changed) + (opposite ^ opposite_changed) == 1
        assert ((x & y) ^ ((x ^ u) & (y ^ v))) == ((u & y) ^ (v & x) ^ (u & v))


def check_masks(n):
    mask = (1 << n) - 1
    for i in range(n):
        alpha = 1 << i
        runs = Counter(x ^ ((x + alpha) & mask) for x in range(mask + 1))
        expected = {((1 << k) - 1) << i: (mask + 1) >> min(k, n - i - 1)
                    for k in range(1, n - i + 1)}
        assert runs == expected
    assert {((w ^ 1) - w) & mask for w in range(mask + 1)} == {1, mask}
    assert (-2 & mask) not in {1, mask}


def marginal(n, alpha, upper):
    """Counts for T2 or the Sigma1 + Ch term by two independent methods."""
    size = 1 << n
    mask = size - 1
    offsets = TOP if upper else BOTTOM
    data = np.arange(size, dtype=np.int64)
    y, z = data[:, None], data[None, :]
    actual = np.zeros(size, dtype=np.int64)
    predicted = np.zeros_like(actual)
    for x in range(size):
        xp = (x + alpha) & mask
        s = sigma(xp, offsets, n) - sigma(x, offsets, n)
        # Direct, over all (x,y,z).
        if upper:
            old = (x & y) ^ (x & z) ^ (y & z)
            new = (xp & y) ^ (xp & z) ^ (y & z)
        else:
            old = (x & y) ^ (~x & z)
            new = (xp & y) ^ (~xp & z)
        actual += np.bincount(((s + new - old) & mask).ravel(), minlength=size)
        # Conditional signed subsets in the proof, with multiplicities.
        m = x ^ xp
        subsets = data[(data & m) == data]
        if upper:
            delta = (subsets & xp) - (subsets & x)
        else:
            delta = np.subtract.outer(subsets, subsets).ravel()
        hist = np.bincount((s + delta) & mask, minlength=size)
        predicted += hist * (size**2 // delta.size)
    assert np.array_equal(predicted, actual) and actual.sum() == size**3
    return np.count_nonzero(actual)


def check_reference():
    """Three fixed inputs witness variation. Compare every prefix in three ways."""
    states = [[0] * 8, [ref.M32] * 8, ref.IV]
    blocks = [ref.payload_block(bytes(32))]
    for b in range(32):
        block = blocks[0].copy()
        block[7] = 1 << b
        blocks.append(block)
    schedules = [ref.schedule(block) for block in blocks]
    sn = np.array(states, dtype=np.uint32)[:, None, :]
    bn = np.array(blocks, dtype=np.uint32)
    sn = np.broadcast_to(sn, (len(states), len(blocks), 8))
    current = [[tuple(s) for _ in blocks] for s in states]
    for r in range(1, 65):
        out = ref.compress_np(sn, bn, r)
        for i, state in enumerate(states):
            for j, block in enumerate(blocks):
                local = step(current[i][j], schedules[j][r - 1], r - 1, 32)
                current[i][j] = local
                fed = [(x + y) & ref.M32 for x, y in zip(local, state)]
                assert fed == ref.compress(state, block, r) == out[i, j].tolist()
        diffs = out[:, 1:] - out[:, :1]
        if r < 8:
            assert not np.any(diffs)
            continue
        for j in range(8):
            if j % 4 < r - 8:
                assert np.all(np.any(diffs[:, :, j] != diffs[:1, :, j], axis=0))
            else:
                expected = [1 << i if j % 4 == r - 8 else 0 for i in range(32)]
                assert np.all(diffs[:, :, j] == expected)
    print('n=32 local/scalar/vector prefixes agree:', 3 * 33 * 64, 'state/block/prefix triples')
    print('R=12..64 nonconstant coordinates witnessed:', 53 * 8 * 32, 'of', 53 * 8 * 32)


def check_second_entry():
    """Random 32-bit trials, using independent signed bit contributions."""
    rng = np.random.default_rng(145)
    mask = ref.M32
    for bit in range(32):
        alpha = 1 << bit
        for _ in range(8):
            state = rng.integers(0, 1 << 32, 8).tolist()
            block = ref.payload_block(rng.bytes(40))
            twin = block.copy()
            twin[7] = (block[7] + alpha) & mask
            twin[8] ^= int(rng.integers(0, 1 << 32))
            a, b, c, _, e, f, g, _ = ref.rounds(state, block, 8)
            ap, ep = (a + alpha) & mask, (e + alpha) & mask
            p = sigma(ap, TOP, 32) - sigma(a, TOP, 32)
            q = sigma(ep, BOTTOM, 32) - sigma(e, BOTTOM, 32)
            for j in range(32):
                u = 1 << j
                if (b ^ c) & u:
                    p += (ap & u) - (a & u)
                if (e ^ ep) & u:
                    q += ((f & u) - (g & u)) * (-1 if e & u else 1)
            low = (q + twin[8] - block[8]) & mask
            high = (low + p) & mask
            for r in (9, 10):
                diff = difference(ref.compress(state, block, r), ref.compress(state, twin, r), mask)
                k = r - 9
                assert diff[k:4] == (high, alpha, 0, 0)[:4-k]
                assert diff[4+k:] == (low, alpha, 0, 0)[:4-k]
    print('n=32 sampled word-8 changes: 256 block pairs at R=9 and R=10 passed')


def check_high_bits():
    # Only bits i..31 can flip. Enumerate every possible length of the run.
    for i in range(25, 32):
        for length in range(1, 33-i):
            run = ((1 << length) - 1) << i
            for offsets, lowest in ((TOP, i-22), (BOTTOM, i-25)):
                val = sigma(run, offsets, 32)
                assert val & -val == 1 << lowest
    print('n=32 all 28 high-bit run masks passed for both rotation sums')


def check_top_distribution():
    """Exhaust the bits relevant to each of the two terms for i = 31."""
    top = 1 << 31
    supports = []
    for upper, offsets in ((True, TOP), (False, BOTTOM)):
        places = [31 - k for k in offsets]
        relevant = sorted({(j + k) % 32 for j in places for k in offsets})
        assert len(relevant) == 7
        observed = Counter()
        for values in product((0, 1), repeat=len(relevant)):
            x = sum(v << j for j, v in zip(relevant, values))
            for y, z in product((0, top), repeat=2):
                def term(word):
                    if upper:
                        boolean = (word & y) ^ (word & z) ^ (y & z)
                    else:
                        boolean = (word & y) ^ (~word & z)
                    return sigma(word, offsets, 32) + boolean

                observed[(term(x ^ top) - term(x)) & ref.M32] += 1
        expected = {(sum(s << j for s, j in zip(signs, places)) + t) & ref.M32
                    for signs in product((-1, 1), repeat=3) for t in (0, top)}
        assert set(observed) == expected and set(observed.values()) == {32}
        supports.append(expected)
    assert len({((u + v) & ref.M32, v) for u in supports[0] for v in supports[1]}) == 256
    print('n=32 top bit: 512 relevant assignments per marginal, 256 equal-mass pairs')


def check_padding():
    for length in range(56):
        payload = bytes(range(length))
        block = ref.payload_block(payload)
        assert block[14:] == [0, 8 * (128 + length)]
        expected = 0 if length < 52 else int.from_bytes(
            payload[52:] + b'\x80' + bytes(55 - length), 'big')
        assert block[13] == expected
        if length >= 52:
            assert ref.words_to_bytes(block[:13]) == payload[:52]
        if length in (32, 33):
            assert block[8] == (0x80000000 if length == 32 else 0x20800000)
    print('Padding: all 56 lengths passed for payloads bytes(range(length))')


def main():
    if not __debug__:
        raise RuntimeError('Run without -O to enable checks')
    check_support()
    check_carries()
    print('Local carry and AND identities: all 64 bit tuples passed')
    for n in range(4, 9):
        check_step(n)
        check_terminal(n)
        check_masks(n)
        print(f'n={n} shift slice={n * 4**n}, terminal triples={8**n}, input masks={n * 2**n} passed')
        counts = [tuple(int(marginal(n, 1 << i, upper)) for upper in (True, False))
                  for i in range(n)]
        print(f'n={n} two marginal tables, each {n * 8**n} triples, support sizes by bit {counts}')
        stride = 1 if n <= 5 else (1 << (n - 5)) + 1
        assert brute(n, stride, stride) == 0
    check_reference()
    check_second_entry()
    check_high_bits()
    check_top_distribution()
    check_padding()
    print('All assertions passed')


if __name__ == '__main__':
    main()
