"""Reproducible, bounded-worker numerical experiment; run --help for commands."""
from pathlib import Path
import argparse
import concurrent.futures
import contextlib
import hashlib
import io
import json
import platform
import time
import numpy as np
from constructions import batch, derive, fixtures, self_tests, xor
from stats import statistics, pair_statistics, offset, word_offsets, offset_mode

ROOT = Path(__file__).resolve().parent
ROUNDS = (2, 3, 4, 5, 6, 7, 8, 10, 12, 16, 24, 32, 48, 64)
D_ROUNDS = tuple(sorted({max(1, round(r*24/64)) for r in ROUNDS}))
_, AUX, PUBLIC = fixtures()
METRICS = ('s1.bit_bias', 's2.byte_chi2', 's3.xor_bias', 's3.offset_bias',
           's3.xor_modal', 's3.and_balance', 's4.xor_bias', 's4.offset_bias',
           's4.xor_modal', 's4.and_balance')


def save(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False)+'\n')
    tmp.replace(path)


def secrets(n):
    return np.frombuffer(hashlib.shake_256(b'sample-secrets-v1').digest(n*32), dtype=np.uint8).reshape(n, 32)


def random_table(s, seed, p=None):
    prefix = f'null-table-v1-seed-{seed}:'.encode()
    if p is None:
        data = b''.join(hashlib.shake_256(prefix+bytes(sec)+bytes([i])).digest(32)
                        for sec in s for i in (0, 1))
        return np.frombuffer(data, dtype=np.uint8).reshape(len(s), 2, 32)
    sec, count = s
    data = b''.join(hashlib.shake_256(prefix+sec+j.to_bytes(8, 'big')+p[8:]+b'\0').digest(32)
                    for j in range(count))
    return np.frombuffer(data, dtype=np.uint8).reshape(count, 32)


def s4_stats(outputs, pairing):
    a, b = (outputs[:-1], outputs[1:]) if pairing == 'adjacent' else (outputs[::2], outputs[1::2])
    return pair_statistics(a, b, 's4')


def measure(job):
    kind, r, n, n4, pairing, directory = job
    started = time.monotonic()
    s = secrets(n)
    fixed = fixtures(99)[0]
    count4 = n4+1 if pairing == 'adjacent' else 2*n4
    if kind == 'null':
        values = random_table(s, r)
        seq = random_table((fixed, count4), r, PUBLIC) if pairing != 'disabled' else None
    else:
        values = batch(kind, r, s, AUX, PUBLIC)
        seq = batch(kind, r, np.frombuffer(fixed, dtype=np.uint8).reshape(1, 32),
                    AUX, PUBLIC, counters=count4) if pairing != 'disabled' else None
    result = statistics(values[:, 0], values[:, 1])
    if seq is not None:
        expected_count = n4+1 if pairing == 'adjacent' else 2*n4
        if len(seq) != expected_count:
            raise AssertionError('incorrect S4 counter coverage')
        sm, sd = s4_stats(seq, pairing)
        result['metrics'].update(sm)
        result['details']['s4'] = sd
        result['s4_configuration'] = {'fixed_secret_hex': fixed.hex(), 'index': 0,
            'counter_first': 0, 'counter_last': count4-1, 'output_count': count4,
            'pair_count': n4, 'counter_byte_order': 'big', 'varying_P_bytes': [0,7]}
    result.update({'construction': kind, 'rounds': r if kind != 'null' else None,
                   'common_rounds': round(r*64/24) if kind == 'D' else r if kind != 'null' else None,
                   'seed': r if kind == 'null' else None, 'n': n, 'n4': n4,
                   's4_pairing': pairing, 'elapsed_seconds': time.monotonic()-started})
    if kind == 'A' and r <= 6:
        a, b = values[:,0], values[:,1]
        wd = word_offsets(a,b)
        constraints = (bool(np.all(wd == 0)) if r <= 4 else
                       bool(np.all(wd == np.array([0xff000000,0,0,0,0xff000000,0,0,0], dtype=np.uint32))) if r == 5 else
                       bool(np.all(wd[:,(1,5)] == 0xff000000) and np.all(wd[:,(2,3,6,7)] == 0)))
        result['anchor_observations'] = {
            'equal_pairs': result['details']['s3']['equal_pairs'],
            'word_constraints_pass': constraints,
            'example_word_offsets': [int(x) for x in wd[0]],
            'word_offset_top1': offset_mode(a,b,wordwise=True),
            'uint256_offset_top1': offset_mode(a,b)}
        if not constraints:
            raise AssertionError(f'A anchor failure R={r}')
    name = f'null-{r}' if kind == 'null' else f'{kind}-{r:02d}'
    save(Path(directory)/(name+'.json'), result)
    return name, result['elapsed_seconds']


def stats_tests():
    checks = []
    rng = np.random.default_rng(193)
    a = rng.integers(0, 256, (100, 32), dtype=np.uint8)
    b = rng.integers(0, 256, (100, 32), dtype=np.uint8)
    got = offset(a, b)
    checks.append(('offset versus integer subtraction', all(
        int.from_bytes(bytes(d), 'big') == (int.from_bytes(bytes(x), 'big')-
        int.from_bytes(bytes(y), 'big')) % (1 << 256) for x, y, d in zip(a, b, got))))
    for x, y in [(bytes(32), bytes([255])*32), (bytes([255])*32, bytes(32)),
                 (bytes(32), bytes(31)+b'\1')]:
        d = offset(np.frombuffer(x,dtype=np.uint8)[None],np.frombuffer(y,dtype=np.uint8)[None])[0]
        checks.append(('offset carry boundary', int.from_bytes(bytes(d), 'big') ==
                       (int.from_bytes(x, 'big')-int.from_bytes(y, 'big')) % (1 << 256)))
    constant = np.zeros((256, 32), dtype=np.uint8)
    m = statistics(constant, constant)['metrics']
    checks.append(('constant table calibration', m['s1.bit_bias'] == 16 and
                   m['s2.byte_chi2'] == 256*255 and m['s3.xor_modal'] == 256))
    # Each output bit balanced; every byte takes each of its 256 values once.
    balanced = np.tile(np.arange(256, dtype=np.uint8)[:, None], (1, 32))
    m = statistics(balanced, balanced)['metrics']
    checks.append(('balanced marginal calibration', m['s1.bit_bias'] == 0 and m['s2.byte_chi2'] == 0))
    for name, ok in checks:
        print(f'{"PASS" if ok else "FAIL"} {name}', flush=True)
    return all(ok for _, ok in checks)


def test(directory, c_kind, strict):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        ok = self_tests(c_kind) and stats_tests()
        if strict:
            _, aux, p = fixtures()
            s = secrets(2**18)
            for r in (4,5,6):
                v = batch('A',r,s,aux,p)
                d = word_offsets(v[:,0],v[:,1])
                if r == 4:
                    passed = bool(np.all(d == 0))
                elif r == 5:
                    passed = bool(np.all(d == np.array([0xff000000,0,0,0,0xff000000,0,0,0],dtype=np.uint32)))
                else:
                    passed = bool(np.all(d[:,(1,5)] == 0xff000000) and np.all(d[:,(2,3,6,7)] == 0)
                                  and len(np.unique(d[:,0]))>1 and len(np.unique(d[:,4]))>1)
                print(f'{"PASS" if passed else "FAIL"} corrected A word-offset anchor R={r}')
                ok &= passed
    log = buffer.getvalue()
    print(log, end='', flush=True)
    save(Path(directory)/('self-tests.json' if strict else 'formula-self-tests.json'),
         {'pass': bool(ok), 'c_kind': c_kind, 'corrected_anchors': strict,
          'tests': log.splitlines()})
    return ok


def summarize(directory):
    directory = Path(directory)
    records = []
    for path in sorted(directory.glob('*.json')):
        record = json.loads(path.read_text())
        if 'metrics' in record:
            records.append(record)
    nulls = [x for x in records if x['construction'] == 'null']
    if len(nulls) != 8:
        raise ValueError('summary requires all eight null seeds')
    configurations = {(x['n'], x['n4'], x['s4_pairing']) for x in records}
    if len(configurations) != 1:
        raise ValueError('inconsistent measurement configurations')
    if sorted(x['seed'] for x in nulls) != list(range(8)):
        raise ValueError('expected distinct null seeds 0..7')
    reals = [x for x in records if x['construction'] != 'null']
    from calibration import calibrate
    rules, removed, null_grid = calibrate(reals, nulls, METRICS)
    primary = rules['family_wise']
    save(directory/'null-rounds.json', null_grid)
    result = {'n': nulls[0]['n'], 'n4': nulls[0]['n4'], 's4_pairing': nulls[0]['s4_pairing'],
              'threshold_method': 'q999: linear empirical q0.999 of eight seeds; family_wise: maximum over seed/round null entries; strict greater-than for both',
              'primary_rule': 'family_wise', 'rules': rules, 'removed_hits': removed,
              'null_round_reuse': True,
              'thresholds': primary['thresholds'], 'floors': primary['floors'],
              'classification': primary['classification'],
              'sha_round_grid': ROUNDS, 'sponge_round_grid': D_ROUNDS,
              'd_mapping': [{'requested_common': r, 'own': max(1, round(r*24/64)),
                             'actual_common': round(max(1, round(r*24/64))*64/24)} for r in ROUNDS]}
    save(directory/'summary.json', result)
    from reporting import write_reports
    write_reports(directory, result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('self-test', 'formula-tests', 'measure', 'summarize'))
    parser.add_argument('--c-kind', choices=('C', 'C-expand'), default='C')
    parser.add_argument('--constructions', nargs='+', choices=('A','B','C','C-expand','D','null'),
                        default=['A','B','C','D','null'])
    parser.add_argument('--n', type=int, default=2**18)
    parser.add_argument('--n4', type=int, default=2**14)
    parser.add_argument('--s4', choices=('adjacent', 'disjoint', 'disabled'), default='adjacent')
    parser.add_argument('--workers', type=int, choices=range(1, 9), default=8)
    parser.add_argument('--results', type=Path, default=ROOT/'results')
    args = parser.parse_args()
    if args.n < 1 or args.n4 < 1:
        parser.error('sample sizes must be positive')
    if not args.results.resolve().is_relative_to(ROOT):
        parser.error('results must be inside this repository')
    if args.action in ('self-test','formula-tests'):
        raise SystemExit(0 if test(args.results, args.c_kind, args.action == 'self-test') else 1)
    if args.action == 'summarize':
        summarize(args.results)
        return
    # Formula checks are distinct from the inconsistent original requirements.
    if not test(args.results, args.c_kind, False):
        raise SystemExit(1)
    args.results.mkdir(parents=True, exist_ok=True)
    save(args.results/'environment.json', {
        'python': platform.python_version(), 'numpy': np.__version__, 'workers': args.workers,
        'aux_hex': AUX.hex(), 'P_hex': PUBLIC.hex(), 'fixed_secret_hex': fixtures(99)[0].hex(),
        'secret_generation': "shake_256(b'sample-secrets-v1').digest(32*N), split into 32-byte rows",
        'byte_order': 'big-endian output integers and counter; bit arrays MSB first',
        'round_convention': 'first R rounds for both permutations',
        'null': 'prefix=null-table-v1-seed-{seed}:; S1-S3: prefix || sec || index; '
                'S4: prefix || fixed_sec || P(counter) || index(0)',
        's4_pairing': args.s4, 'n': args.n, 'n4': args.n4,
        'sha_round_grid': ROUNDS, 'sponge_round_grid': D_ROUNDS,
        'mapping': 'nearest integer, ties to even; deduplicate inverse-mapped sponge grid',
        'constructions': args.constructions})
    jobs = []
    for kind in args.constructions:
        grid = range(8) if kind == 'null' else D_ROUNDS if kind == 'D' else ROUNDS
        for r in grid:
            jobs.append((kind, r, args.n, args.n4, args.s4, str(args.results)))
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as executor:
        futures = [executor.submit(measure, job) for job in jobs]
        for future in concurrent.futures.as_completed(futures):
            name, elapsed = future.result()
            print(f'COMPLETE {name} ({elapsed:.2f}s)', flush=True)


if __name__ == '__main__':
    main()
