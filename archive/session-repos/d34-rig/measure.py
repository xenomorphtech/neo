"""Deterministic measurements and Markdown rendering; no network or external data."""
import hashlib
import itertools
import json
import math
import time
from pathlib import Path

import numpy as np
import arxref as ref
import rig

SEED = 0xD34A2026
N1, N2, N3, NT = 1 << 16, 1 << 18, 1 << 18, 1 << 14
P = (1 << 256) - 189


def rng_for(*keys):
    return np.random.default_rng(np.random.SeedSequence([SEED, *keys]))


def stamp():
    return time.perf_counter(), time.process_time()


def elapsed(start):
    return dict(zip(('wall_seconds', 'cpu_seconds'), (x - y for x, y in zip(stamp(), start))))


def log(message):
    print(message, flush=True)


def word_structure(delta, bit):
    alpha = np.uint32(1 << bit)
    neg = np.uint32((-(1 << bit)) & rig.MASK)
    zero, plus, minus = delta == 0, delta == alpha, delta == neg
    counts = np.stack((zero.sum(0), plus.sum(0), minus.sum(0), (~(zero | plus | minus)).sum(0)), axis=1)
    return {'counts': counts.tolist(), 'fractions': (counts / len(delta)).tolist(),
            'all_zero': int(np.all(zero, axis=1).sum()),
            'sample_constant_words': np.all(delta == delta[0], axis=0).tolist()}


def task1(omegas):
    rows = []
    for variant in range(4):
        for r in range(8, 15):
            for bit in (0, 31):
                start = stamp()
                blocks = rig.random_blocks(rng_for(1, variant, r, bit), N1)
                omega = None if variant == 0 else omegas[variant - 1]
                s0, s1 = rig.first_pair(blocks, r, bit, omega)
                row = {'variant': variant, 'R': r, 'b': bit, 'N': N1,
                       **word_structure(s1 - s0, bit), **elapsed(start)}
                rows.append(row)
        log(f'Task 1: variant {variant} complete')
    return rows


def comparator(r, bit, omega, shifted=False):
    """Literal requested XOR comparator; a heuristic, not a modular-difference law."""
    a = 1 << bit
    c, cp = rig.sigma1(a) ^ rig.sigma0(a), rig.sigma1(a)
    base = [0, a, 0, 0, 0, a, 0, 0]
    perturbation = [omega[0] ^ c, 0, 0, 0, omega[0] ^ cp, 0, 0, 0]
    out = np.array([x ^ y for x, y in zip(base, perturbation)], dtype=np.uint32)
    if shifted:
        return np.roll(out[:4], r - 9).tolist() + np.roll(out[4:], r - 9).tolist()
    return out.tolist()


def task2(omegas):
    rows = []
    for draw, omega in enumerate(omegas):
        for r in (9, 10, 11):
            for bit in (0, 31):
                start = stamp()
                block = rig.random_blocks(rng_for(2, draw, r, bit), N2)
                s0, s1 = rig.first_pair(block, r, bit, omega)
                values, counts = np.unique(s1 - s0, axis=0, return_counts=True)
                # Stable ties: np.unique is lexicographic; preserve that ordering.
                order = np.argsort(-counts, kind='stable')[:8]
                top = values[order[0]].tolist()
                cmp = comparator(r, bit, omega)
                rows.append({'draw': draw + 1, 'R': r, 'b': bit, 'N': N2,
                             'observed_support': len(values), 'top_count': int(counts[order[0]]),
                             'top_mass': float(counts[order[0]] / N2),
                             'top8_count': int(counts[order].sum()), 'top8_mass': float(counts[order].sum() / N2),
                             'top_vector': top, 'comparator': cmp,
                             'word_hamming_distance': sum(x != y for x, y in zip(top, cmp)),
                             'top8': [{'vector': values[i].tolist(), 'count': int(counts[i])} for i in order],
                             **elapsed(start)})
        log(f'Task 2: omega draw {draw + 1} complete')
    return rows


def uniform_nonzero(rng):
    while True:
        x = int.from_bytes(rng.bytes(32), 'big')
        if 1 <= x < P:
            return x


def plant(outputs, bit, rng):
    """Check every agreeing row. Reject e1=e0 so the specified inverse exists."""
    digest = hashlib.sha256()
    count, rejected = 0, 0
    for row in outputs:
        x = int.from_bytes(ref.words_to_bytes(row), 'big')
        e0, e1, z = (uniform_nonzero(rng) for _ in range(3))
        while e1 == e0:
            rejected += 1
            e1 = uniform_nonzero(rng)
        u0 = (x + e0 * z) % P
        u1 = (x + e1 * (z + (1 << bit))) % P
        recovered = ((u1 - u0 - e1 * (1 << bit)) * pow((e1 - e0) % P, -1, P)) % P
        assert recovered == z
        digest.update(x.to_bytes(32, 'big') + recovered.to_bytes(32, 'big'))
        count += 1
    return {'checked': count, 'equality_rejections': rejected, 'sha256': digest.hexdigest()}


def count_agreements(s0, s1, b0, b1, r, lin, rng):
    out0 = rig.compress_np(s0, b0, r, lin)
    out1 = rig.compress_np(s1, b1, r, lin)
    mask = np.all(out0 == out1, axis=1)
    count = int(mask.sum())
    # Equality of the full outputs, not a word statistic or a difference proxy.
    result = {'N': len(s0), 'agreements': count,
              'upper95_if_zero': 3 / len(s0) if count == 0 else None,
              'exact_upper95_if_zero': -math.expm1(math.log(.05) / len(s0)) if count == 0 else None,
              'planted': plant(out0[mask], 0, rng)}
    return result


def greedy(r, lin):
    start = stamp()
    vals = rig.candidates()
    pattern = np.zeros(8, dtype=np.uint32)
    training = []
    for pass_id in range(2):
        for t in range(8):
            # Fresh independent batch for each coordinate comparison. All candidates
            # see this same batch, so the comparison is paired and order independent.
            rng = rng_for(30, int(lin), r, pass_id, t)
            s0, s1 = rig.first_pair(rig.random_blocks(rng, NT), r, linearised=lin)
            b0 = rig.payloads(rng, NT)
            out0 = rig.compress_np(s0, b0, r, lin)
            scores = []
            for offset in range(0, len(vals), 8):
                chunk = vals[offset:offset + 8]
                patterns = np.broadcast_to(pattern, (len(chunk), 8)).copy()
                patterns[:, t] = chunk
                b1 = np.broadcast_to(b0, (len(chunk), NT, 16)).copy()
                b1[:, :, :8] += patterns[:, None, :]
                states = np.broadcast_to(s1, (len(chunk), NT, 8)).reshape(-1, 8)
                out1 = rig.compress_np(states, b1.reshape(-1, 16), r, lin).reshape(len(chunk), NT, 8)
                scores.extend(np.all(out1 == out0[None, :, :], axis=2).sum(1).tolist())
            winner = int(np.argmax(scores))  # Candidate-list order breaks ties (zero first).
            pattern[t] = vals[winner]
            training.append({'pass': pass_id + 1, 'word': t, 'N': NT, 'scores': scores,
                             'chosen': int(pattern[t]), 'best_count': scores[winner]})
        log(f'Task 3: R={r}, linearised={lin}, greedy pass {pass_id + 1} complete')
    return {'pattern': pattern.tolist(), 'training': training, 'candidates': vals, **elapsed(start)}


def task3():
    rows = []
    for lin in (False, True):
        for r in range(8, 13):
            start = stamp()
            fit = greedy(r, lin)
            strategies = {}
            for strategy_id, name in enumerate(('same', 'independent', 'greedy')):
                cell_start = stamp()
                rng = rng_for(3, int(lin), r, strategy_id)
                s0, s1 = rig.first_pair(rig.random_blocks(rng, N3), r, linearised=lin)
                assert np.all(np.any(s0 != s1, axis=1)), (r, lin, 'zero block-1 difference')
                assert np.array_equal(s0 + (s1 - s0), s1)
                b0 = rig.payloads(rng, N3)
                if name == 'same':
                    b1 = b0
                elif name == 'independent':
                    b1 = rig.payloads(rng, N3)
                else:
                    b1 = b0.copy()
                    b1[:, :8] += np.asarray(fit['pattern'], dtype=np.uint32)
                assert np.array_equal(b0[:, 8:], b1[:, 8:])
                strategies[name] = {**count_agreements(s0, s1, b0, b1, r, lin, rng), **elapsed(cell_start)}
            # An explicit positive instrumentation check at every R, separate from
            # the requested nonzero state perturbations and the Ch/Maj control.
            positive = count_agreements(s0[:NT], s0[:NT], b0[:NT], b0[:NT], r, lin, rng)
            assert positive['agreements'] == NT
            rows.append({'R': r, 'b': 0, 'linearised': lin, 'greedy_fit': fit,
                         'strategies': strategies, 'duplicate_input_check': positive, **elapsed(start)})
    return rows


def task4():
    start = stamp()
    rows = []
    for lin, bit in itertools.product((False, True), (0, 31)):
        rng = rng_for(4, int(lin), bit)
        b1 = rig.random_blocks(rng, NT)
        s0, s1 = rig.first_pair(b1, 7, bit, linearised=lin)
        assert np.array_equal(s0, s1)
        # Spread the batch across all 56 legal lengths, including endpoints.
        payload = np.zeros((NT, 16), dtype=np.uint32)
        for i in range(NT):
            payload[i] = ref.payload_block(rng.bytes(i % 56))
        out0 = rig.compress_np(s0, payload, 7, lin)
        out1 = rig.compress_np(s1, payload, 7, lin)
        assert np.array_equal(out0, out1)
        rows.append({'R': 7, 'b': bit, 'linearised': lin, 'N': NT, 'agreements': NT,
                     'planted': plant(out0, bit, rng)})
    return {'rows': rows, **elapsed(start)}


def signed_toggle(value, mask):
    return ((value ^ mask) - value) & rig.MASK


def family_checks(omegas):
    """Verify the exact R=9 formula, including Ch/Maj and modular carries."""
    start = stamp()
    records = []
    for bit in (0, 31):
        for draw, omega in enumerate(omegas):
            rng = rng_for(5, bit, draw)
            block = rig.random_blocks(rng, NT)
            state = np.broadcast_to(np.asarray(ref.IV, dtype=np.uint32), (NT, 8))
            # Remove feed-forward to recover the state just after round 7.
            q = ref.compress_np(state, block, 8) - state
            a, b, c, d, e, f, g, h = q.T
            alpha = np.uint32(1 << bit)
            ap, ep = a + alpha, e + alpha
            s0 = lambda x: ref._rotr(x, 2) ^ ref._rotr(x, 13) ^ ref._rotr(x, 22)
            s1 = lambda x: ref._rotr(x, 6) ^ ref._rotr(x, 11) ^ ref._rotr(x, 25)
            ch = lambda x: (x & f) ^ (~x & g)
            maj = lambda x: (x & b) ^ (x & c) ^ (b & c)
            dt1 = s1(ep) - s1(e) + ch(ep) - ch(e) + (block[:, 8] ^ np.uint32(omega[0])) - block[:, 8]
            dt2 = s0(ap) - s0(a) + maj(ap) - maj(a)
            expected = np.zeros((NT, 8), dtype=np.uint32)
            expected[:, 0], expected[:, 4] = dt1 + dt2, dt1
            expected[:, 1] = expected[:, 5] = alpha
            o0, o1 = rig.first_pair(block, 9, bit, omega)
            assert np.array_equal(o1 - o0, expected), (bit, draw)
            records.append({'b': bit, 'draw': draw + 1, 'N': NT, 'formula_matches': NT})
    return {'rows': records, **elapsed(start)}


def subset_sum_support(multiplicities, bits):
    """Exact count of attainable residues of a multiset of powers of two.

    A deterministic automaton tracks the SET of possible carries for each
    output prefix. Prefixes with the same carry set can be counted together.
    Discard the final carry: the sum is modulo 2**bits.
    """
    prefixes = {frozenset((0,)): 1}
    for multiplicity in multiplicities[:bits]:
        next_prefixes = {}
        for carries, count in prefixes.items():
            for digit in (0, 1):
                reachable = frozenset((c + k) // 2 for c in carries
                                      for k in range(multiplicity + 1) if (c + k) % 2 == digit)
                if reachable:
                    next_prefixes[reachable] = next_prefixes.get(reachable, 0) + count
        prefixes = next_prefixes
    return sum(prefixes.values())


def family_cardinality(omegas):
    """Exact R=9 support: the round-8 working state is uniformly reachable."""
    start = stamp()
    # Verify the automaton against explicit sets for every small multiplicity
    # string. This tests overlap/carry handling rather than restating the DP.
    cases = 0
    for bits in range(1, 8):
        for multiplicities in itertools.product(range(3), repeat=bits):
            residues = {0}
            for j, m in enumerate(multiplicities):
                residues = {(x + k * (1 << j)) % (1 << bits)
                            for x in residues for k in range(m + 1)}
            assert subset_sum_support(multiplicities, bits) == len(residues)
            cases += 1
    records = []
    for draw, omega in enumerate(omegas):
        # dt1 = omega + sigma1(alpha) - 2*(T+Z) + q*alpha,
        # T subset omega, Z subset sigma1(alpha). Counting residues after the
        # factor 2 amounts to a 31-bit subset-sum problem, with q at bit 30.
        sigma = rig.sigma1(1 << 31)
        multiplicities = [((omega[0] >> j) & 1) + ((sigma >> j) & 1) + (j == 30)
                          for j in range(31)]
        dt1_count = subset_sum_support(multiplicities, 31)
        records.append({'draw': draw + 1, 'b': 31, 'omega_low31_popcount': (omega[0] & 0x7fffffff).bit_count(),
                        'dt1_algebraic_support': dt1_count, 'dt2_algebraic_support': 16,
                        'vector_support': dt1_count * 16,
                        'scope': 'exact population support for fixed-IV block-1 family at R=9'})
    # Construct every kind of b=0 R=9 vector by using full-carry branches
    # A=E=0xffffffff, for which P=1-(B XOR C), Q=1+G-F+deltaW.
    construction_rows = []
    for draw, omega in enumerate(omegas):
        rng = rng_for(6, draw)
        target = rng.integers(0, 1 << 32, size=(NT, 8), dtype=np.uint32)
        target[:, 0] = target[:, 4] = np.uint32(rig.MASK)
        p = rng.integers(0, 1 << 32, size=NT, dtype=np.uint32)
        q = rng.integers(0, 1 << 32, size=NT, dtype=np.uint32)
        w = rng.integers(0, 1 << 32, size=NT, dtype=np.uint32)
        dw = (w ^ np.uint32(omega[0])) - w
        target[:, 1] = target[:, 2] ^ (np.uint32(1) - p)
        target[:, 6] = q - np.uint32(1) + target[:, 5] - dw
        block = rig.block_for_round8_state(target)
        block[:, 8] = w
        s0, s1 = rig.first_pair(block, 9, 0, omega)
        delta = s1 - s0
        assert np.array_equal(delta[:, 4], q)
        assert np.array_equal(delta[:, 0], q + p)
        construction_rows.append({'draw': draw + 1, 'N': NT, 'constructed_matches': NT})
    return {'rows': records, 'b0_exact_population_support': 1 << 64,
            'b0_construction_checks': construction_rows,
            'round8_inverse_checks_per_variant': NT,
            'exhaustive_small_cases': cases, **elapsed(start)}


def hexwords(words):
    return ' '.join(f'{v:08x}' for v in words)


def write_results(data, path='RESULTS.md'):
    lines = ['# Measurement results', '',
             f"Seed: `{SEED:#x}`. Fixed S1: `IV`. All word arithmetic is modulo 2^32.", '',
             '## Verification and timing', '',
             'The reference self-test passed. Both variants match scalar calculations on three rows at every R=7..14; normal rows also match the reference scalar path.', '',
             '| Stage | Wall seconds | CPU seconds |', '|---|---:|---:|']
    for name, timing in data['timings'].items():
        lines.append(f"| {name} | {timing['wall_seconds']:.3f} | {timing['cpu_seconds']:.3f} |")
    lines.extend(['', '## Public omega patterns', '', '| Draw | Words 8..15 (hex) |', '|---|---|'])
    for i, omega in enumerate(data['omegas']):
        lines.append(f'| {i + 1} | `{hexwords(omega)}` |')
    lines.extend(['', '## Task 1', '',
                  f'Each cell uses N={N1}. Variant 0 means omega=0; variants 1..3 use the patterns above. Tuples are ordered (zero, +alpha, -alpha, other). Counts are exact; displayed fractions are rounded to six decimals. For b=31, +alpha=-alpha; the two columns deliberately overlap, and “other” excludes their union.', '',
                  f'For each sampled zero count, the per-cell rule-of-three bound is p <= 3/{N1} = {3/N1:.10g}; where the report proves an exact zero, that identity is stronger. “Constant” marks a word constant across the entire sample. Exact deterministic facts and their scope are discussed in REPORT.md; a sampled fraction 1 does not by itself prove an identity.', '',
                  '| Variant | R | b | Word | Counts (0,+,-,other) | Fractions (0,+,-,other) | Constant |',
                  '|---:|---:|---:|---:|---|---|---|'])
    for row in data['task1']:
        for w, (cnt, frac) in enumerate(zip(row['counts'], row['fractions'])):
            lines.append(f"| {row['variant']} | {row['R']} | {row['b']} | {w} | {','.join(map(str,cnt))} | {','.join(f'{x:.6f}' for x in frac)} | {'yes' if row['sample_constant_words'][w] else 'no'} |")
    lines.extend(['', '| Variant | R | b | All-zero count / N |', '|---:|---:|---:|---:|'])
    for row in data['task1']:
        lines.append(f"| {row['variant']} | {row['R']} | {row['b']} | {row['all_zero']}/{N1} = {row['all_zero']/N1:.6f} |")
    lines.extend(['', '## Task 2', '',
                  f'N={N2} per row. Support is observed support, not the population support. Top ties are broken lexicographically. The comparator is the literal R=9 vector specified in the task, including for R=10,11; it is not an exact modular-difference law.', '',
                  '| Draw | R | b | Support | Top count (mass) | Top 8 count (mass) | Distance | Seconds |', '|---:|---:|---:|---:|---:|---:|---:|---:|'])
    for row in data['task2']:
        lines.append(f"| {row['draw']} | {row['R']} | {row['b']} | {row['observed_support']} | {row['top_count']} ({row['top_mass']:.8f}) | {row['top8_count']} ({row['top8_mass']:.8f}) | {row['word_hamming_distance']} | {row['wall_seconds']:.3f} |")
    lines.extend(['', '| Draw | R | b | Top vector (hex) | Comparator (hex) |', '|---:|---:|---:|---|---|'])
    for row in data['task2']:
        lines.append(f"| {row['draw']} | {row['R']} | {row['b']} | `{hexwords(row['top_vector'])}` | `{hexwords(row['comparator'])}` |")
    lines.extend(['', 'Exact population support at R=9: b=0 has 2^64 vectors for every omega. For b=31 the counts below follow from the bijection between words 0..7 and the working state just after round 7; see REPORT.md. These are population supports, distinct from the sampled support above.', '',
                  '| Draw | Low-31 omega8 weight | dt1 support | dt2 support | Vector support |', '|---:|---:|---:|---:|---:|'])
    for row in data['family_cardinality']['rows']:
        lines.append(f"| {row['draw']} | {row['omega_low31_popcount']} | {row['dt1_algebraic_support']} | {row['dt2_algebraic_support']} | {row['vector_support']} |")
    lines.extend(['', '## Task 3', '',
                  f'N={N3} per held-out cell. Each greedy coordinate uses a fresh N={NT} batch, shared among its 70 candidates; two complete passes. Ties choose the first candidate (zero first). Independent streams are used for training and every held-out strategy. Ch/Maj control uses the modified step in both blocks.', '',
                  f'For every zero count the requested rule-of-three bound is p <= 3/N = {3/N3:.10g}; this is an approximate one-sided binomial 95% upper bound. The exact bound 1-0.05^(1/N) is { -math.expm1(math.log(.05)/N3):.10g}. These are per-cell bounds, not simultaneous bounds.', '',
                  '| Step | R | Strategy | Agreements / N | Upper bound when zero | Test seconds |', '|---|---:|---|---:|---|---:|'])
    for row in data['task3']:
        for name, cell in row['strategies'].items():
            bound = f"p <= 3/{cell['N']} = {cell['upper95_if_zero']:.10g}" if cell['agreements'] == 0 else '—'
            lines.append(f"| {'XOR Ch/Maj' if row['linearised'] else 'Original'} | {row['R']} | {name} | {cell['agreements']}/{cell['N']} | {bound} | {cell['wall_seconds']:.3f} |")
    lines.extend(['', '| Step | R | Greedy pattern (hex, words 0..7) | Best training count range / 16384 | Fit seconds |', '|---|---:|---|---:|---:|'])
    for row in data['task3']:
        fit = row['greedy_fit']
        scores = [t['best_count'] for t in fit['training']]
        lines.append(f"| {'XOR Ch/Maj' if row['linearised'] else 'Original'} | {row['R']} | `{hexwords(fit['pattern'])}` | {min(scores)}..{max(scores)} | {fit['wall_seconds']:.3f} |")
    lines.extend(['', 'Training candidate scores and per-cell CPU timings are retained in results.json. Zero training counts have p <= 3/16384 = 0.00018310546875 for each fixed candidate under the sampling model; selection does not make this a simultaneous bound.', '',
                  '## Positive checks and Task 4', '',
                  'Duplicate-input instrumentation: 16384/16384 agreements at each R=8..12 in each step variant. These are explicit zero-perturbation checks, separate from the requested strategies. Every output was passed to the planted consistency check.', '',
                  '| R | Step | b | Agreements / N | Planted checks passed |', '|---:|---|---:|---:|---:|'])
    for row in data['task4']['rows']:
        lines.append(f"| 7 | {'XOR Ch/Maj' if row['linearised'] else 'Original'} | {row['b']} | {row['agreements']}/{row['N']} | {row['planted']['checked']} |")
    actual = sum(c['planted']['checked'] for r in data['task3'] for c in r['strategies'].values())
    lines.extend(['', f'Planted checks on requested R=8..12 strategies: {actual}. Equal e values are rejected before taking an inverse. R=7 covers every legal payload length 0..55. See REPORT.md for the exact algebra and the limitations of the proposed control.', ''])
    Path(path).write_text('\n'.join(lines))


def execute():
    result = {'schema_version': 1, 'seed': SEED, 'S1': ref.IV, 'numpy_version': np.__version__,
              'sample_sizes': {'task1': N1, 'task2': N2, 'task3': N3, 'training': NT},
              'timings': {}, 'prime': str(P)}
    total_start = stamp()
    omegas = rig.random_blocks(rng_for(0), 1 << 14)[:3, :8].tolist()
    result['omegas'] = omegas
    for bit in (0, 31):
        a = 1 << bit
        result.setdefault('sigma_constants', []).append({'b': bit, 'sigma0': rig.sigma0(a),
                    'sigma1': rig.sigma1(a), 'c': rig.sigma0(a) ^ rig.sigma1(a), 'c_prime': rig.sigma1(a)})
    stages = [('verification', rig.verify), ('family_checks', lambda: family_checks(omegas)),
              ('family_cardinality', lambda: family_cardinality(omegas)),
              ('task1', lambda: task1(omegas)), ('task2', lambda: task2(omegas)),
              ('task3', task3), ('task4', task4)]
    for name, fn in stages:
        start = stamp()
        result[name] = fn()
        result['timings'][name] = elapsed(start)
        Path('results.partial.json').write_text(json.dumps(result, indent=2) + '\n')
        log(f'{name} complete: {result["timings"][name]}')
    result['timings']['total'] = elapsed(total_start)
    Path('results.json').write_text(json.dumps(result, indent=2) + '\n')
    write_results(result)
    Path('results.partial.json').unlink()
    return result
