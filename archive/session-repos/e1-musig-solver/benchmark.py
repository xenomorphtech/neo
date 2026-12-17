"""Reproduce measured tables: python benchmark.py [--pilot|--full|--sweep].

Append-only JSONL records make long runs resumable. Timings exclude generation
and planting; both solvers are checked against the independent modular oracle.
"""
import argparse
import json
import platform
import sys
import time
from pathlib import Path

import numpy as np
from ksum import required_list_size, wagner
from oracle import random_lists, plant, check


def run_one(lam, k, factor, seed, bits, mode, lists, q):
    if mode == 'planted':
        idx = plant(lists, 0, q, 100_000 + seed)
        assert check(lists, 0, q, idx), 'oracle planting failed'
    started = time.perf_counter()
    idx = wagner(lists, 0, q, bits)
    elapsed = time.perf_counter() - started
    assert idx is None or check(lists, 0, q, idx), 'solver returned incorrect tuple'
    stats = wagner.last_stats
    return dict(lam=lam, k=k, factor=factor, seed=seed, bits=stats['filter_bits'],
                mode=mode, size=len(lists[0]), cap=stats['cap'], success=idx is not None,
                seconds=elapsed, peak_list_size=stats['peak_list_size'],
                peak_candidates=stats['peak_candidates'],
                peak_level_size=stats['peak_level_size'], levels=stats['levels'])


def render_report(path):
    """Validate the complete record set and write the requested measurement report."""
    from collections import defaultdict
    from statistics import mean
    from oracle import next_prime
    rows = [json.loads(line) for line in Path(path).read_text().splitlines()]
    grouped = defaultdict(list)
    seen = set()
    for r in rows:
        key = (r['lam'], r['k'], r['factor'], r['bits'], r['mode'])
        seed_key = key + (r['seed'],)
        if seed_key in seen:
            raise ValueError(f'duplicate measurement {seed_key}')
        seen.add(seed_key)
        grouped[key].append(r)
    settings = [(lam, k, f) for lam in (32, 48, 64)
                for k in (4, 8, 16) for f in (1, 2, 4)]
    settings += [(56, k, 2) for k in (4, 8, 16, 32)]

    def get(lam, k, factor, bits, mode):
        rs = grouped[(lam, k, factor, bits, mode)]
        if {r['seed'] for r in rs} != set(range(20)) or len(rs) != 20:
            raise ValueError(f'incomplete measurement: {(lam, k, factor, bits, mode)}')
        return rs

    def rate(rs):
        n = sum(r['success'] for r in rs)
        return f'{n}/20 ({5*n}%)'

    lines = [
        '# Measured results', '',
        'Measurements use seeds 0–19, target `t=0`, and the exact sizes from '
        '`required_list_size`. Each random instance is solved first, then planted '
        'in place with seed `100000 + seed` and solved again. Every planting and '
        'every returned tuple is checked independently with `oracle.check`.', '',
        f'Environment: Python {sys.version.split()[0]}, NumPy {np.__version__}, '
        f'`{platform.platform()}`. Runs are sequential in one process. '
        'Wall times use `time.perf_counter` around `wagner` only; generation, '
        'planting, and checking are excluded. Times below are rounded to six '
        'decimals; `measurements.jsonl` contains the full recorded precision.', '',
        '“Peak list” is the largest single retained list, including the inputs. '
        '“Peak level” is the largest sum of retained list lengths on one tree '
        'frontier, including the input frontier. Both columns are maxima over '
        'the 20 seeds. Persistent ancestors and temporary sorting arrays are '
        'additional memory; these columns measure rows, not process RSS.', '',
        '## Random instances', '',
        '| λ | k | Factor | Size per list | Success | Mean seconds | Max seconds | Peak list | Peak level |',
        '|---:|---:|---:|---:|:---|---:|---:|---:|---:|',
    ]
    for mode in ('random', 'planted'):
        if mode == 'planted':
            lines += ['', '## Planted instances', '',
                      '| λ | k | Factor | Size per list | Success | Mean seconds | Max seconds | Peak list | Peak level |',
                      '|---:|---:|---:|---:|:---|---:|---:|---:|---:|']
        for lam, k, factor in settings:
            bits = lam // k.bit_length()
            rs = get(lam, k, factor, bits, mode)
            lines.append(f'| {lam} | {k} | {factor} | {rs[0]["size"]} | {rate(rs)} | '
                         f'{mean(r["seconds"] for r in rs):.6f} | '
                         f'{max(r["seconds"] for r in rs):.6f} | '
                         f'{max(r["peak_list_size"] for r in rs)} | '
                         f'{max(r["peak_level_size"] for r in rs)} |')
    lines += ['', '## Required performance checks', '']
    for lam, threshold, limit in ((64, 18, 10), (56, 19, 5)):
        rs = get(lam, 16, 2, lam // 5, 'random')
        successes = sum(r['success'] for r in rs)
        maximum = max(r['seconds'] for r in rs)
        passed = successes >= threshold and maximum <= limit
        lines.append(f'- `(λ={lam}, k=16, factor=2)`: {rate(rs)}, '
                     f'maximum {maximum:.6f} s; '
                     f'{"PASS" if passed else "FAIL"} against '
                     f'{5*threshold}% and {limit} s per instance.')
    lower = []
    for lam, k, factor in settings:
        b = lam // k.bit_length()
        rand = get(lam, k, factor, b, 'random')
        planted = get(lam, k, factor, b, 'planted')
        if sum(r['success'] for r in planted) < sum(r['success'] for r in rand):
            lower.append((lam, k, factor))
    lines += ['', ('Planted success is at least random success in every grid row.'
                   if not lower else f'Planted success is lower in these rows: {lower}.'),
              'Planting guarantees an existing solution; it does not force the '
              'planted tuple through Wagner’s filters. A finite paired sample '
              'does not mathematically guarantee ordered empirical rates.', '',
              '## Filter-bit trade-off', '',
              '`λ=48, k=8, factor=2, s=8192`, the same seeds and target as above. '
              'The default is 12 bits. “Candidate peak” counts all matching '
              'pairs in the largest individual join before its output cap. '
              'The default cap is `8*s=65536`; each bit below the default '
              'doubles it, up to `128*s=1048576`. This bounded expansion '
              'lets the sweep show the workspace cost of looser filters.', '',
              '| Bits per merge | Random success | Planted success | Random mean s | Random max s | Peak list | Peak level | Candidate peak |',
              '|---:|:---|:---|---:|---:|---:|---:|---:|']
    for bits in (7, 9, 10, 11, 12, 13, 14, 15, 16):
        rs = get(48, 8, 2, bits, 'random')
        ps = get(48, 8, 2, bits, 'planted')
        lines.append(f'| {bits} | {rate(rs)} | {rate(ps)} | '
                     f'{mean(r["seconds"] for r in rs):.6f} | '
                     f'{max(r["seconds"] for r in rs):.6f} | '
                     f'{max(r["peak_list_size"] for r in rs)} | '
                     f'{max(r["peak_level_size"] for r in rs)} | '
                     f'{max(r["peak_candidates"] for r in rs)} |')
    lines += ['',
              'Earlier fixed-cap exploration used `8*s` even for loose filters. '
              'It measured random/planted success of 3/20 versus 2/20 at 7 bits '
              'and 17/20 versus 14/20 at 9 bits. Those superseded measurements '
              'are preserved in `fixed_cap_sweep.jsonl` (solver commit `ac45602`). '
              'The final deterministic cap rule expands workspace with filter '
              'slack; the seeds and planting procedure are unchanged.', '',
              'Too few bits create excessive pair counts and wider retained levels: '
              'without truncation, '
              'the usual uniform-residue estimate at 7 bits is `s²/2⁷ = 524288` '
              'rows per first-level list and `s⁴/2²¹ = 2147483648` rows per '
              'second-level list. These are analytical estimates, not allocated '
              'or measured lists. The cap prevents this explosion, at the cost '
              'of discarding potentially useful tuples. Too many bits shrink '
              'the lists until the final equality join usually has no solution.', '',
              '## Implementation and interpretation', '',
              'At each nonfinal level, adjacent centered-residue lists are '
              'joined on complementary low bits. For an accepted pair the '
              'exact integer quotient `(a+b)/2**b` is stored. Division is '
              'multiplication by the inverse of `2**b` modulo odd `q`; the '
              'target is shifted into the last leaf, so the final modular '
              'join targets zero. Thus the filters remove new bits at each '
              'level, without replacing the prime modulus by `2**λ` or '
              'incorrectly reducing before testing divisibility.', '',
              'All qualifying pairs are counted, but each internal list '
              'retains at most `8*ceil(mean(input sizes))` evenly spaced matches '
              'at the default filter width. Each bit below that width doubles '
              'the cap, bounded by `128*ceil(mean(input sizes))`. '
              'This explicit truncation is needed to meet the requested '
              'linear-memory bound when factors exceed one or filters are '
              'too loose. It makes Wagner heuristic. Keeping every qualifying '
              'pair and guaranteeing linear memory for arbitrary inputs are '
              'incompatible (for example, all-zero lists have `s²` matches). '
              'Index tuples are preserved through persistent binary '
              'backpointers and expanded to original indices for the result.', '',
              'Sorts, bounded vectorized joins and bounded bucket tables '
              'take `O(N log N)` per level and `O(N log k)` total storage, '
              'where `N` is total input length. Small `filter_bits` never '
              'cause unbounded pair materialization. These bounds count '
              'arithmetic operations; Python big-integer costs also depend '
              'on modulus size. A `None` result from Wagner does not prove '
              'that no solution exists. `mitm` is exhaustive for `k=2,4`.', '',
              'For `λ=64`, `q=18446744073709551629` exceeds uint64. '
              'The oracle uses exact 65-bit rejection sampling and promotes '
              'exceptional values to Python integers. The solver uses '
              'overflow-safe quotient arithmetic and exact integer fallbacks.', '',
              'Prime moduli used: ' + ', '.join(
                  f'`λ={lam}: q={next_prime(1 << lam)}`' for lam in (32, 48, 56, 64)) + '.', '',
              'The full-size benchmark validates planting and returned tuples '
              'on every instance. Exhaustive MITM oracle checks use small '
              'instances, including exhaustive grouped versions for k>4; '
              'the huge benchmark lists are not passed to the quadratic-memory '
              'reference. See `TESTS.md` for exact coverage and commands.', '']
    Path('RESULTS.md').write_text('\n'.join(lines))
    print(f'Wrote RESULTS.md from {len(rows)} recorded instances')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--pilot', action='store_true')
    p.add_argument('--full', action='store_true')
    p.add_argument('--sweep', action='store_true')
    p.add_argument('--output', default='measurements.jsonl')
    p.add_argument('--seeds', type=int, default=20)
    p.add_argument('--report', action='store_true')
    args = p.parse_args()
    if args.report:
        render_report(args.output)
        return
    if args.pilot:
        settings = [(lam, k, 2, None) for lam, k in ((64, 16), (56, 16), (48, 8), (32, 4))]
    elif args.sweep:
        settings = [(48, 8, 2, b) for b in (7, 9, 10, 11, 12, 13, 14, 15, 16)]
    else:
        settings = [(lam, k, f, None) for lam in (32, 48, 64)
                    for k in (4, 8, 16) for f in (1, 2, 4)]
        settings += [(56, k, 2, None) for k in (4, 8, 16, 32)]
    path = Path(args.output)
    old = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
    keys = {(r['lam'], r['k'], r['factor'], r['bits'], r['seed'], r['mode']) for r in old}
    print(f'Python {sys.version.split()[0]}, numpy {np.__version__}, {platform.platform()}', flush=True)
    with path.open('a', buffering=1) as out:
        for lam, k, factor, bits in settings:
            actual_bits = lam // (1 + (k.bit_length() - 1)) if bits is None else bits
            size = required_list_size(lam, k, factor)
            for seed in range(args.seeds):
                modes = [mode for mode in ('random', 'planted')
                         if (lam, k, factor, actual_bits, seed, mode) not in keys]
                if not modes:
                    continue
                lists, q = random_lists(lam, k, size, seed)
                for mode in modes:
                    row = run_one(lam, k, factor, seed, bits, mode, lists, q)
                    out.write(json.dumps(row, separators=(',', ':')) + '\n')
                    print(f'{lam=} {k=} f={factor} b={actual_bits} {seed=} {mode}: '
                          f'{int(row["success"])} {row["seconds"]:.4f}s '
                          f'peak={row["peak_list_size"]} candidates={row["peak_candidates"]}', flush=True)


if __name__ == '__main__':
    main()
