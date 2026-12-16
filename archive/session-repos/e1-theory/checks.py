"""Exact truth tables and full-domain small-width counts for REPORT.md."""

import argparse
from collections import Counter
from itertools import product

import numpy as np

import arx
from schedule_weight import certificate, linear_schedule, offset


def rotate(x, r, n):
    r %= n
    return ((x >> r) | (x << (n - r))) & ((1 << n) - 1)


def sigma(x, rotations, n):
    i, j, k = rotations
    return rotate(x, i, n) ^ rotate(x, j, n) ^ rotate(x, k, n)


def ch(e, f, g):
    return g ^ (e & (f ^ g))


def maj(a, b, c):
    return (a & b) ^ (a & c) ^ (b & c)


def step(state, word, t, n):
    a, b, c, d, e, f, g, h = state
    mask = (1 << n) - 1
    t1 = (h + sigma(e, (6, 11, 25), n) + ch(e, f, g) + arx.K[t] + word) & mask
    t2 = sigma(a, (2, 13, 22), n) + maj(a, b, c)
    return (t1 + t2) & mask, a, b, c, (d + t1) & mask, e, f, g


def layout():
    seen = set()
    for a, present, m, e in product((0, 32), (0, 1), (0, 3, 67), range(128)):
        if m and not present:
            continue
        def encode(index, fill):
            prefix = bytes(32) + bytes([33]) + bytes(33) + bytes([a]) + bytes(a)
            message = bytes([present])
            if present:
                message += m.to_bytes(8, 'big') + bytes([fill]) * m
            payload = prefix + message + e.to_bytes(4, 'big') + bytes([fill]) * e + bytes([index])
            length = len(payload)
            padded = payload + b'\x80' + bytes((55 - length) % 64)
            return length, padded + (8 * (64 + length)).to_bytes(8, 'big')
        length, left = encode(0, 0)
        _, right = encode(1, 0)
        _, changed = encode(0, 255)
        assert length == 73 + a + present * (8 + m) + e
        q, r = divmod(length, 64)
        j, p = divmod(length - 1, 64)
        assert (j, p) == (q - (r == 0), (r - 1) % 64)
        assert len(left) // 64 == j + 1 + (r == 0 or r >= 56)
        assert [i for i, (v, w) in enumerate(zip(left, right)) if v != w] == [64*j + p]
        d = 68 + a + 8*present
        for k in range(16):
            start = 64*j + 4*k
            def word(data):
                return int.from_bytes(data[start:start+4], 'big')
            free = sum(255 << (8*(3-v%4)) for v in range(start, start+4)
                       if d <= v < d+m or d+m+4 <= v < length-1)
            assert word(left) ^ word(changed) == free
            assert word(left) ^ word(right) == ((1 << (8*(3-p%4))) if k == p//4 else 0)
        seen.add(r)
    assert len(seen) == 64
    assert (0x36 ^ 0x5c).bit_count() == 4


def addition(n):
    """Count every x,y for every alpha,beta, comparing the entire gamma histogram."""
    q = 1 << n
    mask = q - 1
    words = np.arange(q, dtype=np.int32)
    x, y = words[:, None], words[None, :]
    base = (x + y) & mask
    pop = np.array([i.bit_count() for i in range(q)])
    for a, b in product(range(q), repeat=2):
        diff = base ^ (((x ^ a) + (y ^ b)) & mask)
        counts = np.bincount(diff.ravel(), minlength=q)
        carry = a ^ b ^ words
        equal = ~((a ^ b) | (a ^ carry)) & mask
        bad = (carry & 1) | ((carry ^ (a << 1)) & (equal << 1) & mask)
        cost = pop[(~equal) & (mask >> 1)]
        predicted = np.where(bad, 0, (q*q) >> cost)
        assert np.array_equal(predicted, counts)
    print(f'width {n} addition: all {q**4:,} operand/mask assignments')


def selectors():
    n = 3
    q = 1 << n
    triples = np.array(list(product(range(q), repeat=3))).T
    x, y, z = triples
    for a, b, c in product(range(q), repeat=3):
        for gate, active, fixed in ((ch, a | (b ^ c), c), (maj, (a ^ b) | (a ^ c), a)):
            diff = gate(x, y, z) ^ gate(x ^ a, y ^ b, z ^ c)
            counts = np.bincount(diff, minlength=q)
            predicted = [0 if (g ^ fixed) & ~active else q**3 >> active.bit_count()
                         for g in range(q)]
            assert np.array_equal(counts, predicted)


def modular_selector_count(gate, offsets, target, n):
    # Four carries, for the three input additions and the output addition.
    states = Counter({(0, 0, 0, 0): 1})
    for i in range(n):
        bits = [(v >> i) & 1 for v in offsets]
        output_bit = (target >> i) & 1
        after = Counter()
        for (cx, cy, cz, co), count in states.items():
            for x, y, z in product(range(2), repeat=3):
                a, b, c = x+bits[0]+cx, y+bits[1]+cy, z+bits[2]+cz
                out = gate(x, y, z) + output_bit + co
                if gate(a & 1, b & 1, c & 1) == (out & 1):
                    after[(a//2, b//2, c//2, out//2)] += count
        states = after
    return sum(states.values())


def modular_selectors():
    n = 3
    q = 1 << n
    x, y, z = np.array(list(product(range(q), repeat=3))).T
    for offsets in product(range(q), repeat=3):
        a, b, c = offsets
        for gate in (ch, maj):
            diff = (gate((x+a) % q, (y+b) % q, (z+c) % q) - gate(x, y, z)) % q
            counts = np.bincount(diff, minlength=q)
            for i, count in enumerate(counts):
                assert modular_selector_count(gate, offsets, i, n) == count


def block_domains():
    """Enumerate the whole width-three window by its four active coordinates."""
    n = 3
    q = 1 << n
    mask = q - 1
    count = 0
    differences = Counter()
    for old, x, y, z in product(range(q), repeat=4):
        s0 = rotate(x, 7, n) ^ rotate(x, 18, n) ^ (x >> 3)
        s1 = rotate(z, 17, n) ^ rotate(z, 19, n) ^ (z >> 10)
        nxt = (old + s0 + y + s1) & mask
        assert (nxt - s0 - y - s1) & mask == old
        assert (old ^ s0 ^ y ^ s1) ^ s0 ^ y ^ s1 == old
        paired = ((old ^ 1) + s0 + y + s1) & mask
        differences[nxt ^ paired] += q**12
        count += q**12  # All assignments of the other twelve window words.
    assert count == 1 << 48
    assert differences == {1: count//2, 3: count//4, 7: count//4}
    print(f'width 3 block window: {q**4:,} fibers cover {count:,} blocks at each shift')


def second_histogram(n, diff):
    """Every first-round state once, using the two independent selector triples."""
    q = 1 << n
    mask = q - 1
    choose, majority = Counter(), Counter()
    for x, y, z in product(range(q), repeat=3):
        xp = (x - diff) & mask
        t1 = sigma(x, (6, 11, 25), n) + ch(x, y, z)
        t1p = sigma(xp, (6, 11, 25), n) + ch(xp, y, z)
        choose[(t1 - t1p) & mask] += 1
        t2 = sigma(x, (2, 13, 22), n) + maj(x, y, z)
        t2p = sigma(xp, (2, 13, 22), n) + maj(xp, y, z)
        majority[(t2 - t2p) & mask] += 1
    counts = Counter()
    for e, left_count in choose.items():
        for v, right_count in majority.items():
            a = (e + v) & mask
            counts[(a, diff, 0, 0, e, diff, 0, 0)] += q*q * left_count * right_count
    assert sum(counts.values()) == q**8
    return counts


def direct_states(n, first=0, stop=None):
    """Literal enumeration of two reference rounds, with first block words 0 vs 1."""
    q = 1 << n
    mask = q - 1
    result = Counter()
    if stop is None:
        stop = q**8
    for start in range(first, stop, 1 << 18):
        ids = np.arange(start, min(stop, start + (1 << 18)), dtype=np.uint64)
        state = tuple(((ids >> (i*n)) & mask).astype(np.int64) for i in range(8))
        left, right = step(state, 0, 0, n), step(state, 1, 0, n)
        for i in range(8):
            assert np.all(((left[i]-right[i]) & mask) == (mask if i in (0, 4) else 0))
        left, right = step(left, 0, 1, n), step(right, 0, 1, n)
        delta = [((l+s) - (r+s)) & mask for l, r, s in zip(left, right, state)]
        for i in (1, 2, 3, 5, 6, 7):
            assert np.all(delta[i] == (mask if i in (1, 5) else 0))
        joint = np.bincount(q*delta[0]+delta[4], minlength=q*q)
        for code in np.flatnonzero(joint):
            a, e = divmod(int(code), q)
            result[(a, mask, 0, 0, e, mask, 0, 0)] += int(joint[code])
    return result


def all_four_bit_states():
    """One histogram entry per original (a,b,c,d,e,f,g,h), in reusable batches."""
    n = 4
    e, f, g, h = np.indices((16,)*4, dtype=np.int16).reshape(4, -1)
    d = np.arange(16, dtype=np.int16)[:, None]
    # First message word 0 vs 1. K[0] can be reduced before array addition.
    t = (h + sigma(e, (6, 11, 25), n) + ch(e, f, g) + (arx.K[0] & 15)) & 15
    ep = (d + t) & 15
    eq = (ep + 1) & 15
    change_e = ((sigma(ep, (6, 11, 25), n) + ch(ep, e, f)
                 - sigma(eq, (6, 11, 25), n) - ch(eq, e, f)) & 15).astype(np.uint8)
    # Encode the pair (A,E) by 16*A+E. Starting with (E,E) allows the
    # majority-branch displacement to be added to the high nibble in each lane.
    common = change_e * np.uint8(17)
    counts = np.zeros(256, dtype=np.int64)
    for a, b, c in product(range(16), repeat=3):
        ap = (t + sigma(a, (2, 13, 22), n) + maj(a, b, c)) & 15
        aq = (ap + 1) & 15
        v = (sigma(ap, (2, 13, 22), n) + maj(ap, a, b)
             - sigma(aq, (2, 13, 22), n) - maj(aq, a, b))
        codes = common + ((v & 15) << 4).astype(np.uint8)
        counts += np.bincount(codes.ravel(), minlength=256)
    return Counter({(i//16, 15, 0, 0, i%16, 15, 0, 0): int(v)
                    for i, v in enumerate(counts) if v})


def direct_blocks(first, stop):
    """Literal, shardable expansion of width-three blocks. Check both inverses."""
    n = 3
    for start in range(first, stop, 1 << 15):
        ids = np.arange(start, min(stop, start + (1 << 15)), dtype=np.uint64)
        original = [((ids >> (3*j)) & 7).astype(np.int16) for j in range(16)]
        for linear in (False, True):
            words = original.copy()
            for t in range(16, 64):
                x, y, z = words[t-15], words[t-7], words[t-2]
                s0 = rotate(x, 7, n) ^ rotate(x, 18, n) ^ (x >> 3)
                s1 = rotate(z, 17, n) ^ rotate(z, 19, n) ^ (z >> 10)
                if linear:
                    nxt = words[t-16] ^ s0 ^ y ^ s1
                    old = nxt ^ s0 ^ y ^ s1
                else:
                    nxt = (words[t-16] + s0 + y + s1) & 7
                    old = (nxt - s0 - y - s1) & 7
                assert np.array_equal(old, words[t-16])
                words.append(nxt)


def small_certificate():
    # Exhaust the small codes independently of the information-set search.
    rng = np.random.default_rng(327)
    for k in range(2, 10):
        columns = [int(rng.integers(1 << 30)) << k | (1 << i) for i in range(k)]
        words = [0]
        for column in columns:
            words += [word ^ column for word in words]
        distance = min(word.bit_count() for word in words[1:])
        for order in (1, 2, 3, 4):
            _, lower, upper, word = certificate(columns, order)
            assert lower <= distance <= upper == word.bit_count()
            assert word in words


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--literal', choices=('states', 'blocks'), help='visit individual inputs')
    parser.add_argument('--start', type=int, default=0)
    parser.add_argument('--stop', type=int, help='exclusive index for a literal shard')
    args = parser.parse_args()
    if args.literal:
        total = 1 << (32 if args.literal == 'states' else 48)
        stop = total if args.stop is None else args.stop
        if not 0 <= args.start <= stop <= total:
            parser.error('literal shard outside the input domain')
        if args.literal == 'states':
            counts = direct_states(4, args.start, stop)
            assert sum(counts.values()) == stop - args.start
            if args.start == 0 and stop == total:
                assert counts == second_histogram(4, 15)
        else:
            direct_blocks(args.start, stop)
        print(f'checked individual {args.literal} in [{args.start}, {stop})')
        return
    layout()
    selectors()
    modular_selectors()
    for n in range(4, 8):
        addition(n)
    block_domains()
    direct_blocks(0, 1024)
    direct_blocks((1 << 48)-1024, 1 << 48)
    assert direct_states(2) == second_histogram(2, 3)
    for d in range(16):
        counts = second_histogram(4, d)
        # lambda_4(d) = numerator / 16**2, with no rounding.
        numerator = sum(16 >> (x ^ ((x-d) & 15)).bit_count() for x in range(16))
        assert max(counts.values()) <= 16**4 * numerator**2
        if d in (1, 2, 4, 8):
            b = 4 - (d.bit_length() - 1)
            assert 3 * 4**b * numerator == 16**2 * (4**b + 2)
        assert (len({x[0] for x in counts}) > 1) == bool(d)
        assert (len({x[4] for x in counts}) > 1) == bool(d)
    assert all_four_bit_states() == second_histogram(4, 15)
    print(f'width 4 state: all {16**8:,} states counted for each first-word displacement')
    small_certificate()
    block = [0]*16
    mask = [1] + [0]*15
    assert offset(mask, block)[16] == 1
    block[9] = 1
    assert offset(mask, block)[16] == 3
    assert linear_schedule(mask)[16] == 1
    for base in (arx.IV, arx.S1):
        pair = block.copy()
        pair[15] ^= 1
        for rounds in range(17):
            a, b = arx.compress(base, block, rounds), arx.compress(base, pair, rounds)
            delta = [(l-r) & arx.MASK for l, r in zip(a, b)]
            assert delta == [arx.MASK if rounds == 16 and i in (0, 4) else 0 for i in range(8)]
    print('all checks passed')


if __name__ == '__main__':
    main()
