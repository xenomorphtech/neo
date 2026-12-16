"""Bit weights of the 64-word schedule. With no arguments, print the certificates."""

import argparse
from itertools import combinations

import arx


def feedback(x, y, z):
    sigma0 = arx.rotr(x, 7) ^ arx.rotr(x, 18) ^ (x >> 3)
    sigma1 = arx.rotr(z, 17) ^ arx.rotr(z, 19) ^ (z >> 10)
    return sigma0 ^ y ^ sigma1


def linear_schedule(block):
    words = list(block)
    for t in range(16, 64):
        words.append(words[t - 16] ^ feedback(words[t - 15], words[t - 7], words[t - 2]))
    return words


def offset(mask, base=None):
    if base is None:
        return linear_schedule(mask)
    paired = [a ^ b for a, b in zip(base, mask)]
    return [x ^ y for x, y in zip(arx.schedule(base), arx.schedule(paired))]


def generator():
    columns = []
    for i in range(512):
        block = [0] * 16
        block[i // 32] = 1 << (i % 32)
        columns.append(sum(w << (32 * j) for j, w in enumerate(linear_schedule(block))))
    return columns


def choose_basis(rows):
    """Select independent coordinates. Track their RHS through elimination."""
    pivots = {}
    remaining = []
    for row in rows:
        reduced = row
        rhs = 1 << len(pivots)
        while reduced:
            pivot = reduced.bit_length() - 1
            if pivot not in pivots:
                pivots[pivot] = reduced, rhs
                break
            other, expression = pivots[pivot]
            reduced ^= other
            rhs ^= expression
        if not reduced:
            remaining.append(row)
    return pivots, remaining


def systematic_generators(pivots, columns):
    """Codewords for singleton assignments on the selected information set."""
    variables = []
    result = [0] * len(columns)
    for i, column in enumerate(columns):
        row, rhs = pivots[i]
        lower = row ^ (1 << i)
        while lower:
            bit = lower & -lower
            rhs ^= variables[bit.bit_length() - 1]
            lower ^= bit
        variables.append(rhs)
        while rhs:
            bit = rhs & -rhs
            result[bit.bit_length() - 1] ^= column
            rhs ^= bit
    return result


def search_sparse(basis, order, best):
    weight, witness = best
    # Group by largest index so each inner loop performs a single XOR.
    for i, last in enumerate(basis):
        if last.bit_count() < weight:
            weight, witness = last.bit_count(), last
        for size in range(2, order + 1):
            for prefix in combinations(range(1, i), size - 2):
                start = last
                for j in prefix:
                    start ^= basis[j]
                for first in range(prefix[0] if prefix else i):
                    word = start ^ basis[first]
                    w = word.bit_count()
                    if w < weight:
                        weight, witness = w, word
    return weight, witness


def certificate(columns, order):
    rows = [0] * 2048
    for i, column in enumerate(columns):
        while column:
            bit = column & -column
            rows[bit.bit_length() - 1] |= 1 << i
            column ^= bit
    rows = [r for r in rows if r]
    best = 2049, 0
    count = 0
    while rows:
        pivots, rows = choose_basis(rows)
        if len(pivots) < len(columns):
            break
        basis = systematic_generators(pivots, columns)
        best = search_sparse(basis, order, best)
        count += 1
    upper, witness = best
    return count, min(upper, count * (order + 1)), upper, witness


def block_arg(value):
    try:
        raw = bytes.fromhex(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc
    if len(raw) != 64:
        raise argparse.ArgumentTypeError("supply 64 bytes of hex in message order")
    return [int.from_bytes(raw[i:i + 4], 'big') for i in range(0, 64, 4)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mask', type=block_arg, help='print the 64 expanded XOR words')
    parser.add_argument('--base', type=block_arg, help='use actual modular expansion at this base')
    args = parser.parse_args()
    if args.mask is not None:
        words = offset(args.mask, args.base)
        print(' '.join(f'{w:08x}' for w in words))
        print('weight', sum(w.bit_count() for w in words))
        return
    if args.base is not None:
        parser.error('--base requires --mask')

    columns = generator()
    print('word | byte-index weights | minimum single-bit weight')
    byte_weights = []
    for i in range(16):
        group = columns[32 * i:32 * (i + 1)]
        weights = [group[k].bit_count() for k in (24, 16, 8, 0)]
        byte_weights.extend(weights)
        print(i, weights, min(x.bit_count() for x in group))
    minimum = min(byte_weights)
    positions = [p for p, w in enumerate(byte_weights) if w == minimum]
    print('index-byte minimum', minimum, 'at positions', positions)
    print('layout | sets | lower | upper | nonzero input words of upper witness (index, hex)')
    half_witness = None
    word_intervals = []
    layouts = [('first 8', columns[:256], 3), ('all 16', columns, 3)]
    layouts.extend((str(i), columns[32*i:32*i+32], 4) for i in range(16))
    for label, group, order in layouts:
        count, lower, upper, witness = certificate(group, order)
        if label == "first 8":
            half_witness = upper, witness
        if label == "all 16":
            upper, witness = min((upper, witness), half_witness)
        if len(group) == 32:
            word_intervals.append((lower, upper))
        block = [(witness >> (32 * j)) & arx.MASK for j in range(16)]
        assert sum(w.bit_count() for w in linear_schedule(block)) == upper
        print(label, count, lower, upper, [(j, hex(w)) for j, w in enumerate(block) if w], flush=True)

    for length in (8, 16):
        lower, upper = zip(*word_intervals[:length])
        print(f'one nonzero word among the first {length}: [{min(lower)}, {min(upper)}]')


if __name__ == '__main__':
    main()
