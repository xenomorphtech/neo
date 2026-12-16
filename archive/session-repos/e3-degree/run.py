"""Run the exhaustive checks, degree models, and cube parity experiments."""

import argparse
import json
from random import Random

import numpy as np

import arx
from division import (BitWords, CoarseWords, ScalarWords, TrailSAT, arx_map,
                      bit_positions, flatten, parity_cap, trail_bounds)


def mobius(table):
    """In-place GF(2) Möbius transform of packed or individual outputs."""
    for j in range(len(table).bit_length() - 1):
        half = 1 << j
        blocks = table.reshape(-1, half * 2)
        blocks[:, half:] ^= blocks[:, :half]


def extract_words(rows, width, count=8):
    return tuple((rows >> (width * i)) & ((1 << width) - 1) for i in range(count))


def packed_outputs(width, words):
    packed = np.zeros_like(words[0], dtype=np.uint32)
    for i, word in enumerate(words):
        packed |= np.asarray(word, dtype=np.uint32) << (i * width)
    return packed


def actual_outputs(width, rounds, rows):
    return packed_outputs(width, arx_map(ScalarWords(width), extract_words(rows, width), rounds))


def verify_products(circuit, outputs, values, subsets):
    checks = 0
    degree = 0
    for chosen in subsets:
        indices = tuple(bit_positions(chosen))
        table = np.ones_like(values[0], dtype=np.uint8)
        for idx in indices:
            table &= values[idx]
        mobius(table)
        actual = set(np.flatnonzero(table).tolist())
        predicted = circuit.predict(outputs[i] for i in indices)
        if not actual <= predicted:
            raise AssertionError(('missed ANF support', chosen, actual - predicted))
        degree = max(degree, max((mask.bit_count() for mask in actual), default=0))
        checks += 1
    return dict(exact_products=checks, exact_maximum_degree=degree)


def primitive_degrees(circuit, outputs, values):
    actual = []
    predicted = []
    for wire, table in zip(outputs, values):
        coefficients = table.copy()
        mobius(coefficients)
        actual.append(max((mask.bit_count() for mask in np.flatnonzero(coefficients).tolist()),
                          default=0))
        predicted.append(max((mask.bit_count() for mask in circuit.predict((wire,))), default=0))
    return dict(exact=actual, certified_bound=predicted)


def bit_tables(rows, n):
    return tuple(((rows >> bit) & 1).astype(np.uint8) for bit in range(n))


def validate():
    ops = BitWords(4)
    circ = ops.circuit
    a, b, c, d, *_ = ops.inputs
    report = {}

    rows = np.arange(1 << 8, dtype=np.uint32)
    x, y = extract_words(rows, 4, 2)
    sums, carries = ops.add_with_carries(a, b)
    carry_values = tuple((((x & ((1 << j) - 1)) + (y & ((1 << j) - 1))) >> j)
                         .astype(np.uint8) for j in range(1, 5))
    sum_tables = bit_tables((x + y) & 15, 4)
    report['addition_with_carries'] = verify_products(
        circ, sums + carries, sum_tables + carry_values, range(1 << 8))
    report['sum_bit_degrees'] = primitive_degrees(circ, sums, sum_tables)
    report['carry_bit_degrees'] = primitive_degrees(circ, carries, carry_values)
    const_checks = 0
    for offset in range(16):
        sums_const, carry_const = ops.add_with_carries(a, ops.constant(offset))
        first = np.arange(16, dtype=np.uint32)
        carry_tables = tuple((((first & ((1 << j) - 1)) + (offset & ((1 << j) - 1))) >> j)
                             .astype(np.uint8) for j in range(1, 5))
        checked = verify_products(circ, sums_const + carry_const,
                                  bit_tables((first + offset) & 15, 4) + carry_tables,
                                  range(1 << 8))
        const_checks += checked['exact_products']
    report['constant_addition'] = dict(exact_products=const_checks)

    rows = np.arange(1 << 16, dtype=np.uint32)
    x, y, z, w = extract_words(rows, 4, 4)
    sums2 = ops.add(c, d)
    chained = ops.add(sums, sums2)
    expected = ((x + y) & 15, (z + w) & 15, (x + y + z + w) & 15)
    result = circ.evaluate(bit_tables(rows, 16) + (0,) * 16, sums + sums2 + chained)
    tables = tuple(table for word in expected for table in bit_tables(word, 4))
    if any(not np.array_equal(actual, wanted) for actual, wanted in zip(result, tables)):
        raise AssertionError('packed pair truth table differs from the scalar sum')
    report['packed_pairs'] = verify_products(circ, sums + sums2 + chained, tables,
                                              (*range(1, 1 << 8), 0x888, 0xFFF))
    report['packed_pairs']['exact_rows'] = len(rows)

    rows = np.arange(1 << 12, dtype=np.uint32)
    x, y, z = extract_words(rows, 4, 3)
    ternary = [
        ('choose', ops.ch(a, b, c), bit_tables((x & y) | ((15 ^ x) & z), 4)),
        ('majority', ops.maj(a, b, c), bit_tables((x & y) | (x & z) | (y & z), 4)),
        ('xor', ops.xor(a, b, c), bit_tables(x ^ y ^ z, 4)),
    ]
    report['choose_majority_xor'] = verify_products(circ, flatten([o for _, o, _ in ternary]),
                                                   flatten([t for _, _, t in ternary]),
                                                   range(1 << 12))
    for name, outputs, tables in ternary:
        report[name + '_bit_degrees'] = primitive_degrees(circ, outputs, tables)

    rows = np.arange(16, dtype=np.uint32)

    def rotation(n):
        n %= 4
        return ((rows << (4 - n)) | (rows >> n)) & 15

    linear = []
    for i, j, k, shift in ((6, 11, 25, False), (2, 13, 22, False),
                            (7, 18, 3, True), (17, 19, 10, True)):
        third = ops.shr(a, k) if shift else ops.rotr(a, k)
        expected = (rows >> k) if shift else rotation(k)
        outputs = ops.xor(ops.rotr(a, i), ops.rotr(a, j), third)
        tables = bit_tables(rotation(i) ^ rotation(j) ^ expected, 4)
        checked = verify_products(circ, outputs, tables, range(16))
        linear.append(checked | primitive_degrees(circ, outputs, tables))
    report['linear'] = linear

    from pysat.solvers import Solver

    sat = TrailSAT(circ, sums)
    with Solver(name='cadical195', bootstrap_with=sat.clauses) as solver:
        for bit, wire in enumerate(sums):
            predicted = circ.predict((wire,))
            for mask in range(1 << 8):
                assumptions = [sat.roots[bit]] + [w if mask >> (w - 2) & 1 else -w
                                                   for w in sat.leaves]
                if solver.solve(assumptions=assumptions) != (mask in predicted):
                    raise AssertionError(('SAT trail mismatch', bit, mask))
    report['sat_exact_masks_checked'] = 4 * (1 << 8)

    rng = Random(340)
    count = 0
    for width, rounds_list in ((3, (1, 2, 3)), (4, (1, 2, 3, 4)),
                               (32, (1, 2, 4, 8, 9, 16, 17, 32, 64))):
        for rounds in rounds_list:
            circuit_ops = BitWords(width)
            outputs = flatten(arx_map(circuit_ops, circuit_ops.inputs, rounds))
            for _ in range(8):
                x = [rng.getrandbits(width) for _ in range(8)]
                actual = list(arx_map(ScalarWords(width), x, rounds))
                if width == 32 and actual != arx.F(x, rounds):
                    raise AssertionError(('reference mismatch', rounds, x))
                bits = circuit_ops.circuit.evaluate(flatten(
                    tuple(tuple(word >> j & 1 for j in range(width)) for word in x)), outputs)
                if tuple(bits) != flatten(tuple(tuple(word >> j & 1 for j in range(width))
                                               for word in actual)):
                    raise AssertionError(('bit circuit mismatch', width, rounds, x))
                count += 1
    report['exact_reference_cases'] = count
    return report


def full_truth(width, rounds, active_only=False, block_size=1 << 18):
    if width not in (1, 2, 3, 4):
        raise ValueError('packed truth tables require at most 32 output bits')
    # Before the ninth round the first block reads only input words 0..R-1.
    # Remaining words cannot affect either compression.
    input_bits = width * (min(rounds, 8) if active_only else 8)
    if input_bits > 24:
        raise ValueError('truth enumeration is limited to 2^24 rows')
    size = 1 << input_bits
    truth = np.empty(size, dtype=np.uint32)
    for start in range(0, size, block_size):
        stop = min(start + block_size, size)
        rows = np.arange(start, stop, dtype=np.uint32)
        truth[start:stop] = actual_outputs(width, rounds, rows)
    return truth


def exact_degrees(width, rounds, active_only=False):
    truth = full_truth(width, rounds, active_only=active_only)
    mobius(truth)
    union = np.zeros(8 * width + 1, dtype=np.uint32)
    for start in range(0, len(truth), 1 << 20):
        block = truth[start:start + (1 << 20)]
        weights = np.bitwise_count(np.arange(start, start + len(block), dtype=np.uint32))
        np.bitwise_or.at(union, weights, block)
    degrees = [0] * (8 * width)
    for degree, coefficients in enumerate(union):
        for coord in bit_positions(int(coefficients)):
            degrees[coord] = degree
    return degrees


def coarse(width, rounds):
    ops = CoarseWords(width)
    words = arx_map(ops, ops.inputs, rounds)
    return [min(degree, parity_cap(width, rounds, bit))
            for word in words for bit, degree in enumerate(word.bits)]


def bits(width, rounds, conflicts, seconds):
    ops = BitWords(width)
    outputs = flatten(arx_map(ops, ops.inputs, rounds))
    circuit = ops.circuit
    if conflicts:
        records = trail_bounds(circuit, outputs, conflicts=conflicts, seconds=seconds)
    else:
        records = [dict(envelope=circuit.bounds[w], bound=circuit.bounds[w]) for w in outputs]
    for i, row in enumerate(records):
        row['bound'] = min(row['bound'], parity_cap(width, rounds, i % width))
        row['support'] = circuit.support[outputs[i]].bit_count()
    return records


def check_top(width, rounds):
    """Check absence of a full-input trail for all coordinates in one query."""
    from pysat.solvers import Solver

    ops = BitWords(width)
    outputs = flatten(arx_map(ops, ops.inputs, rounds))
    model = TrailSAT(ops.circuit, outputs, count=False)
    if len(model.leaves) < width * 8:
        return {'certified_global_bound': len(model.leaves), 'method': 'input support'}
    with Solver(name='glucose42', bootstrap_with=model.clauses) as solver:
        if not solver.solve(assumptions=model.leaves):
            return {'certified_global_bound': width * 8 - 1, 'method': 'independent solver UNSAT'}
        positives = set(solver.get_model())
        coordinate = next(i for i, root in enumerate(model.roots) if root in positives)
    return {'exact_full_weight_trail_coordinate': divmod(coordinate, width),
            'method': 'independent solver SAT'}


def cube_parity(width, rounds, base, axes, block_size=1 << 18):
    """XOR the outputs on a coordinate cube with the stated fixed bits."""
    if len(axes) > 24:
        raise ValueError('cube enumeration is limited to dimension 24')
    if len(set(axes)) != len(axes):
        raise ValueError('cube axes must be distinct')
    size = 1 << len(axes)
    dtype = np.uint64 if width > 16 else np.uint32
    ops = ScalarWords(width)
    parity = [0] * 8
    for start in range(0, size, block_size):
        rows = np.arange(start, min(start + block_size, size), dtype=dtype)
        inputs = [np.full_like(rows, word & ops.mask) for word in base]
        for j, (word, bit) in enumerate(axes):
            mask = 1 << bit
            inputs[word] &= ops.mask ^ mask
            inputs[word] |= ((rows >> j) & 1) << bit
        for i, values in enumerate(arx_map(ops, inputs, rounds)):
            parity[i] ^= int(np.bitwise_xor.reduce(values))
    return parity


def integrals():
    exact = []
    rng = Random(340)
    for rounds, word, bit in ((1, 1, 2), (2, 3, 15)):
        bound = bits(32, rounds, 4000, None)[32 * word + bit]['bound']
        axes = [(0, j) for j in range(bound + 1)]
        bases = [[rng.getrandbits(32) for _ in range(8)] for _ in range(16)]
        parities = {}
        for r in (rounds, rounds + 1):
            parities[r] = [(cube_parity(32, r, base, axes)[word] >> bit) & 1
                           for base in bases]
        if any(parities[rounds]) or not any(parities[rounds + 1]):
            raise AssertionError('failed to verify the bound and find a later witness')
        witness = bases[parities[rounds + 1].index(1)]
        exact.append(dict(width=32, coordinate=(word, bit), certified_bound=bound,
                          exact_dimension=len(axes), axes=axes, exact_trials=len(bases),
                          exact_nonzero={r: sum(results) for r, results in parities.items()},
                          exact_witness_base=[f'{v:08x}' for v in witness]))

    axes = [(word, bit) for word in range(8) for bit in range(3)]
    base = [0] * 8
    for rounds in (8, 9, 10, 11, 12, 13, 16):
        parity = cube_parity(3, rounds, base, axes)
        exact.append(dict(width=3, rounds=rounds, exact_dimension=len(axes), exact_xor=parity))
    return exact


def verify_toys(conflicts, seconds):
    for width, limit in ((3, 3), (4, 4)):
        for rounds in range(1, limit + 1):
            measured = exact_degrees(width, rounds, active_only=(width == 4))
            word_bounds = coarse(width, rounds)
            bit_bounds = [row['bound'] for row in bits(width, rounds, conflicts, seconds)]
            for coordinate, (exact, word, bit) in enumerate(zip(measured, word_bounds, bit_bounds)):
                if exact > min(word, bit):
                    raise AssertionError((width, rounds, coordinate, exact, word, bit))
            input_bits = width * (8 if width == 3 else rounds)
            yield dict(width=width, rounds=rounds, exact_rows=1 << input_bits,
                       exact_degrees=measured, certified_coarse_bounds=word_bounds,
                       certified_bit_bounds=bit_bounds)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('validate', 'truth', 'coarse', 'bits', 'check-top',
                                         'integrals', 'verify-toys'))
    parser.add_argument('--width', type=int, default=32)
    parser.add_argument('--rounds', type=int, nargs='+', default=[1])
    parser.add_argument('--conflicts', type=int, default=4000,
                        help='SAT conflict limit per query, or 0 for propagation only')
    parser.add_argument('--seconds', type=float, help='optional SAT time limit per round count')
    parser.add_argument('--active-only', action='store_true',
                        help='omit provably unused input words in truth mode')
    args = parser.parse_args()
    if args.mode == 'validate':
        print(json.dumps(validate(), sort_keys=True))
        return
    if args.mode == 'integrals':
        for result in integrals():
            print(json.dumps(result), flush=True)
        return
    if args.mode == 'verify-toys':
        for result in verify_toys(args.conflicts, args.seconds):
            print(json.dumps(result), flush=True)
        return
    if not 1 <= args.width <= 32 or any(not 1 <= r <= len(arx.K) for r in args.rounds):
        parser.error('width must be in 1..32 and rounds must be in 1..64')
    for rounds in args.rounds:
        if args.mode == 'truth':
            result = {'exact_degrees': exact_degrees(args.width, rounds, args.active_only)}
        elif args.mode == 'coarse':
            result = {'certified_bounds': coarse(args.width, rounds)}
        elif args.mode == 'check-top':
            result = check_top(args.width, rounds)
        else:
            result = {'coordinates': bits(args.width, rounds, args.conflicts, args.seconds)}
        print(json.dumps(dict(width=args.width, rounds=rounds, **result)), flush=True)


if __name__ == '__main__':
    main()
