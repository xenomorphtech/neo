"""Run all paired experiments and render the measured tables from JSON lines."""
import argparse
import json
from pathlib import Path
import time

import numpy as np

import detect
import planted

SIZES = (4096, 65536, 1048576)
SEEDS = range(20)
NAMES = ('G0', 'G1', 'G2-R1', 'G2-R2', 'G2-R3', 'G2-R4', 'G2b')
TESTS = ('T1', 'T2', 'T3', 'T4', 'T5', 'T6')
RECORDS = Path('measurements.jsonl')


def generators(c, seed):
    baseline = planted.g0(c)
    yield 'G0', baseline
    yield 'G1', planted.g1(c, seed, baseline)
    del baseline
    for r in range(1, 5):
        yield f'G2-R{r}', planted.g2(c, r)
    yield 'G2b', planted.g2(c, 64, altered=True)


def experiment(seed):
    c = planted.contexts(max(SIZES), seed)
    for name, y in generators(c, seed):
        for n in SIZES:
            def panels(x):
                if n == len(x):
                    return x
                return np.vstack([panel[:n // 2] for panel in np.split(x, 2)])
            scores = detect.suite(panels(c), panels(y))
            yield dict(generator=name, n=n, seed=seed, scores=scores)


def render():
    rows = {}
    for line in RECORDS.read_text().splitlines():
        item = json.loads(line)
        key = (item['generator'], item['n'], item['seed'])
        scores = item['scores']
        if key in rows or tuple(scores) != TESTS:
            raise ValueError(f'duplicate or malformed record {key}')
        for s in scores.values():
            if not 0 <= s['p'] <= 1 or s['reject'] != (s['p'] <= detect.LEVEL):
                raise ValueError(f'inconsistent decision {key}')
        rows[key] = scores
    if set(rows) != {(g, n, s) for g in NAMES for n in SIZES for s in SEEDS}:
        raise ValueError('incomplete or unexpected records')

    lines = ['# Measured detection rates', '',
             'Each entry is the percentage of 20 seeds that rejected. One hit adds '
             '5 percentage points. T3 used every row at all three sizes. '
             'The family is the six tests for one generator, size and seed. '
             'Each gets 0.01/6. The last column counts seeds with any rejection.', '']
    def table(columns, flags, sizes):
        lines.extend(['| Generator | N | ' + ' | '.join(columns) + ' |',
                      '|:---|---:|' + '---:|' * len(columns)])
        for n in sizes:
            for name in NAMES:
                data = [flags(rows[name, n, seed]) for seed in SEEDS]
                rates = [f'{100 * sum(col) / len(data):.0f}%' for col in zip(*data)]
                lines.append(f'| {name} | {n:,} | ' + ' | '.join(rates) + ' |')
        lines.append('')

    def primary(s):
        hits = [s[test]['reject'] for test in TESTS]
        return hits + [any(hits)]

    for n in SIZES:
        lines.extend([f'## N = {n:,}', ''])
        table((*TESTS, 'Any'), primary, [n])

    lines.extend(['## Component and alternative decisions', '',
                  'T1 χ² uses the asymptotic Bonferroni rule. BH counts seeds with '
                  'at least one discovery. Both use 0.01/6 and are diagnostics. '
                  'T2 and T5 each split their budget equally across the two shown '
                  'components. The last column counts seeds with any constant bit.', ''])

    def components(s):
        a = detect.LEVEL
        return [s['T1']['chi_bonf'] <= a, s['T1']['bh_count'] > 0,
                s['T2']['single']['p'] <= a / 2, s['T2']['pair']['p'] <= a / 2,
                s['T5']['lag']['p'] <= a / 2, s['T5']['cross']['p'] <= a / 2,
                s['T6']['constant'] > 0]

    table(('T1 χ²', 'T1 BH', 'T2 byte', 'T2 pair', 'T5 lag', 'T5 matched',
           'T6 constant'), components, SIZES)
    lines.extend(['## Collision counts for G2-R1', '',
                  '| N | Minimum | Mean | Maximum | Seeds with collisions |',
                  '|---:|---:|---:|---:|---:|'])
    for n in SIZES:
        counts = [int(rows['G2-R1', n, seed]['T4']['stat']) for seed in SEEDS]
        lines.append(f'| {n:,} | {min(counts)} | {np.mean(counts):.2f} | '
                     f'{max(counts)} | {np.count_nonzero(counts)} |')
    lines.extend(['', 'The [per-seed data](measurements.jsonl) contain '
                  '420 records and 2,520 primary decisions. See [the report](REPORT.md) '
                  'for the statistics, calibration and interpretation.', ''])
    Path('RESULTS.md').write_text('\n'.join(lines))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--render', action='store_true', help='only rebuild tables')
    if parser.parse_args().render:
        render()
        return
    start = time.perf_counter()
    tmp = RECORDS.with_suffix('.tmp')
    with tmp.open('w') as output:
        for seed in SEEDS:
            for item in experiment(seed):
                print(json.dumps(item, separators=(',', ':'), allow_nan=False), file=output)
            output.flush()
            print(f'{seed + 1}/{len(SEEDS)} seeds, {time.perf_counter()-start:.2f} s', flush=True)
    tmp.replace(RECORDS)
    render()
    print(f'Experiment and rendering took {time.perf_counter()-start:.2f} s')


if __name__ == '__main__':
    main()
