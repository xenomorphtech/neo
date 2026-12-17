"""Reproducible runner. Launch with nohup; default jobs use at most eight workers."""
import argparse
import hashlib
from concurrent.futures import ProcessPoolExecutor, as_completed
import json
import math
from pathlib import Path
import time
from fractions import Fraction
from statistics import NormalDist
import numpy as np
from arxw import ARX
from rx import SEED, SIGMAS, Counts, calibration, checkpoints, measure, rotate, state_batches

OUT = Path('results')


def save(name, data):
    OUT.mkdir(exist_ok=True)
    temp = OUT / (name + '.tmp')
    temp.write_text(json.dumps(data, indent=2) + '\n')
    temp.replace(OUT / (name + '.json'))


def defect_job(u, sigma, block_name, constants, n, exact=False):
    a = ARX(u)
    block = {'default': a.PAD, 'zero': [0] * 16,
             'random': np.random.default_rng(SEED + 2).integers(0, 1 << u, 16, dtype=np.uint32).tolist()}[block_name]
    rounds = list(range(1, 17)) + [20, 24, 32] if u == 32 else list(range(1, 9)) + [12, 16]
    if constants != 'real':
        rounds = [8]
    started = time.monotonic()
    data = measure(u, sigma, block, rounds, n, constants=constants, exhaustive=exact)
    result = dict(u=u, sigma=sigma, block_name=block_name, block=block, constants=constants,
                  seed=SEED, sampling='exhaustive' if exact else 'independent uniform with replacement',
                  elapsed_seconds=time.monotonic() - started, rounds=data,
                  first_no_zero_observed=next((r for r in rounds if data[str(r)]['zero_count'] == 0), None))
    name = f'defect_u{u}_s{sigma}_{block_name}_{constants}'
    save(name, result)
    return name


def relation_job(sigma, n):
    # The requested relation uses ONE output y=compress(S,B,R).
    # This is distinct from compress(rho S,B,R) xor rho compress(S,B,R).
    outputs = {r: [] for r in range(1, 5)}
    for s in state_batches(32, n, 65536):
        for r, y in checkpoints(s, ARX(32).PAD, list(outputs)):
            outputs[r].append(rotate(y, sigma, 32) ^ y)
    result = {}
    rank = 8 * (32 - math.gcd(32, sigma))
    for r, batches in outputs.items():
        v = np.concatenate(batches)
        unique, counts = np.unique(v, axis=0, return_counts=True)
        top = int(counts.max())
        modal = unique[np.argmax(counts)].tolist()
        stats = Counts(32)
        stats.update(v)
        result[str(r)] = dict(stats.result(), modal_value=modal, modal_count=top,
            modal_probability=top / n, number_of_tied_modes=int((counts == top).sum()),
            distinct_observed=len(unique), uniform_reference_probability=2. ** -rank,
            uniform_reference_rank=rank)
    name = f'relation_s{sigma}'
    save(name, dict(sigma=sigma, n=n, seed=SEED, definition='rotr(y,sigma) XOR y; y=compress(S,B,R)', rounds=result))
    return name


def extra_controls(n):
    controls = {}
    for constants, selectors, xor_add in (
        ('zero', 'xor', False), ('zero', 'real', True),
        ('real', 'xor', True), ('real', 'real', True)):
        name = f'constants_{constants}_selectors_{selectors}_xor_add_{xor_add}'
        controls[name] = measure(32, 1, ARX(32).PAD, [8], n,
            constants=constants, selectors=selectors, xor_add=xor_add)
    save('additional_controls', dict(n=n, seed=SEED, controls=controls))
    print('additional_controls', flush=True)


def summarize():
    files = sorted(OUT.glob('defect_*.json'))
    data = [(f, json.loads(f.read_text())) for f in files]
    wide = [x for _, x in data if x['u'] == 32 and x['constants'] == 'real']
    assert len(data) == 27 and len(wide) == 7
    assert all(v['n'] == 1 << 20 for _, x in data for v in x['rounds'].values())
    validation_path = OUT / 'validation.json'
    transcript = Path('selftest.log').read_text() if Path('selftest.log').exists() else json.loads(validation_path.read_text())['selftest_stdout']
    assert transcript.strip().endswith('OK')
    checked = 0
    for _, x in data:
        for v in x['rounds'].values():
            n = v['n']
            words = np.array(v['word_zero_counts'])
            bits = np.array(v['bit_one_counts'])
            assert words.shape == (8,) and bits.shape == (8, x['u'])
            assert 0 <= v['zero_count'] <= int(words.min())
            assert np.all((bits >= 0) & (bits <= n))
            assert np.all(words[:, None] <= n - bits)
            assert np.allclose(v['bit_p_zero'], 1 - bits / n, rtol=0, atol=1e-15)
            checked += 1
    save('validation', dict(selftest_stdout=transcript, scalar_compression_parity=True,
         measured_configuration_rounds_checked=checked, numpy_version=np.__version__,
         source_sha256={p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
                        for p in ('arxw.py', 'WIDTH.md', 'rx.py', 'run.py')},
         bit_bias_convention='P(defect bit = 0) - 0.5; negate for set-bit bias',
         bit_z_convention='2 sqrt(N) times bit_bias; negate for set-bit z'))
    # Exact one-round laws for the six copied-then-fed-forward words.
    analytic = []
    for _, x in data:
        u, sigma = x['u'], x['sigma']
        if x['constants'] != 'real' or x['block_name'] != 'default':
            continue
        length = u - sigma
        probabilities = [Fraction((1 << sigma) - 1, 1 << (sigma + 1 + j)) if j < length
            else Fraction((1 << length) - 1, 1 << (length + 1 + j - length)) for j in range(u)]
        word = Fraction(((1 << sigma) + 1) * ((1 << length) + 1), 1 << (u + 2))
        analytic.append(dict(u=u, sigma=sigma, round=1, words=[1, 2, 3, 5, 6, 7],
            bit_p_set_exact=[str(p) for p in probabilities], word_p_zero_exact=str(word)))
        for w in (1, 2, 3, 5, 6, 7):
            counts = x['rounds']['1']['bit_one_counts'][w]
            for j, probability in enumerate(probabilities):
                p = float(probability)
                assert abs(counts[j] - (1 << 20) * p) < 8 * math.sqrt((1 << 20) * p * (1-p)) + 10
    save('analytic_r1', dict(laws=analytic, empirical_checks_passed=True))
    threshold = NormalDist().inv_cdf(1 - .05 / (2 * 7 * 256))
    maxz = {r: max(abs(z) for x in wide for row in x['rounds'][str(r)]['bit_z'] for z in row)
            for r in range(1, 17)}
    mixing = next(r for r in range(1, 17) if all(maxz[k] <= threshold for k in range(r, 17)))
    save('status', dict(selftest='OK', small_width_exact_completed=False,
         small_width_method='2^20 uniform samples per configuration; exact enumeration not performed',
         bit_mixing_first_round=mixing, bit_mixing_threshold=threshold,
         family_size=7 * 256, family_error_rate=.05, max_abs_bit_z=maxz,
         warning='Marginal bit checks do not establish joint uniformity; no empirical zero is a proof of impossibility.'))
    lines = ['# Rotation-defect measurements', '',
        'The requested exhaustive u=4 and u=5 measurements are **not completed**: every small-width table below uses 2^20 independent uniform draws with replacement, as do the width-32 tables. The calibration anchors are false for the authoritative code. No simulated result is labelled exact.', '',
        'The supplied self-test printed `OK`; its optional external-reference check was skipped because that module is absent. The implementation passed scalar `ARX.compress` parity checks at widths 4, 5, and 32 and rounds 1, 4, 16, and 32. `compress_batch` actually returns rounds without feedforward, so these measurements use the scalar definition of compression.', '',
        'Word order is a,b,c,d,e,f,g,h; bit columns run from bit 0 (least significant) upward. JSON retains integer event counts, all zero probabilities, bias P(bit=0)-1/2, and z=2 sqrt(N) (P(bit=0)-1/2); the set-bit bias and z have the opposite sign. A displayed zero means no observations, not a zero population probability. Tables round probabilities to six decimals; integer JSON counts are authoritative.', '',
        'All configurations reuse the same state seed, so comparisons are paired and are not independent experiments. The padding block is `ARX(u).PAD`, with its top bit in word 0; WIDTH.md also describes a different block with the top bit in word 8, which is not the code default. Random blocks use seed 20261218; random constants use seed 20261217. Rotation scaling is `floor`.', '',
        '## Corrected calibrations', '',
        'For every bit permutation rho, rho(Ch(x,y,z))=Ch(rho(x),rho(y),rho(z)) and likewise for Maj, since AND, XOR, and complement act separately at each bit. Their rotation-defect probabilities are exactly zero, independently of sigma and Hamming weights; all 4096 triples of 4-bit words were checked for sigma=1,2,3.', '',
        'Modular addition does not commute with rotation: at width 4 and sigma=1, rotr(1+1)=1 but rotr(1)+rotr(1)=0 modulo 16. Thus removing constants and using XOR selectors cannot make the supplied compression equivariant.', '',
        'A direct counterexample to anchor (a) uses u=4, sigma=1, R=1, S=[8,8,2,0,14,15,6,9], B=ARX(4).PAD: with zero constants and XOR selectors the two outputs are [9,8,5,1,4,6,2,15] and [2,0,5,1,5,14,10,15], giving D=[11,8,0,0,1,8,8,0].', '',
        'In the corrected control, replace modular additions (including feedforward) with XOR and set constants to zero: compositions of rotations, XOR, bitwise selectors, and coordinate copies commute with rho, hence D=0 through R=16. This was checked on 2^16 uniform states for sigma=1 at u=4, at R=1,2,3,4,8,12,16. Beyond round 16 the schedule contains right shifts and modular additions, so this proof no longer applies without changing the schedule.', '',
        'With zero constants and the real selectors, anchor (b) also fails: selector defect is zero but compression defect is generally nonzero because of additions. [Calibration counts](results/calibration.json) include both failed anchors and the corrected control.', '',
        '## Exact partial one-round result', '',
        'For words b,c,d,f,g,h at R=1, compression is the sum of two independent uniform words. Put L=u-sigma. Their exact set-defect probabilities are (1-2^(-sigma)) 2^(-j-1) for 0<=j<L, and (1-2^(-L)) 2^(-(j-L)-1) for L<=j<u; their word-zero probability is (1+2^(-sigma))(1+2^(-L))/4. The two segments correspond to carry chains starting at the two rotation cuts. These are exact marginal laws, not a full joint enumeration.', '',
        'Every one of these bit probabilities is positive and strictly below 1/2: no bit in these six words is identically zero or exactly balanced. Some probabilities are below 1/N, explaining observed all-zero columns at width 32. The laws passed checks against the measured counts; exact rational values are in [analytic_r1.json](results/analytic_r1.json). No claim of structurally unreachable carry bits is inferred from samples.', '',
        '## All-word zero-defect probabilities', '',
        '| width | block | constants | sigma | R | observed P(D=0) | events / N |',
        '|---|---|---|---:|---:|---:|---:|']
    for _, x in data:
        for r, v in x['rounds'].items():
            lines.append(f"| {x['u']} | {x['block_name']} | {x['constants']} | {x['sigma']} | {r} | {v['p_zero']:.9g} | {v['zero_count']} / {v['n']} |")
    lines += ['', '## First measured R with no zero defect', '',
              '| width | block | constants | sigma | first R |', '|---|---|---|---:|---:|']
    for _, x in data:
        lines.append(f"| {x['u']} | {x['block_name']} | {x['constants']} | {x['sigma']} | {x['first_no_zero_observed']} |")
    lines += ['', 'Every width-32 configuration had zero events. With N=2^20, the one-sided 95% upper limit for any single zero-event configuration is 1-0.05^(1/N), about 2.857e-6; these are individual limits, without a simultaneous-coverage adjustment.', '',
        '## Bit mixing at width 32', '',
        f'The first R for which all 7 x 256 marginal z-scores pass a two-sided, per-round Bonferroni 5% check (threshold {threshold:.4f}), and continue to pass through R=16, is **{mixing}**. Later requested rounds were also checked below. This is a marginal diagnostic and does not establish full mixing of the 256-bit joint distribution. Normal z calibration is used near p=1/2; it is not an interval estimator for the rare-event columns.', '',
        '| R | maximum absolute bit z across seven rotations |', '|---:|---:|']
    for r in list(range(1, 17)) + [20, 24, 32]:
        z = max(abs(z) for x in wide for row in x['rounds'][str(r)]['bit_z'] for z in row)
        lines.append(f'| {r} | {z:.4f} |')
    lines += ['', '## Per-word and per-bit zero probabilities', '',
              'All small-width rounds, width-32 rounds 1..4, and constants controls at R=8 appear below. Full tables and z-scores for every measured round are in the linked JSON. Observed constant or balanced columns are recorded as such in JSON; they are not population identities.']
    for f, x in data:
        lines += ['', f"### u={x['u']}, sigma={x['sigma']}, block={x['block_name']}, constants={x['constants']}", '',
                  f'[Counts, all round tables, and z-scores]({f.as_posix()})', '']
        selected = [r for r in x['rounds'] if x['u'] != 32 or int(r) <= 4 or (x['sigma'] == 1 and int(r) == 8)]
        for r in selected:
            v = x['rounds'][r]
            lines += [f'<details><summary>R={r}: zero probabilities</summary>', '',
                '| word | P(word=0) | ' + ' | '.join(str(j) for j in range(x['u'])) + ' |',
                '|---|---:|' + '---:|' * x['u']]
            for w in range(8):
                lines.append('| ' + 'abcdefgh'[w] + f" | {v['word_p_zero'][w]:.6f} | " + ' | '.join(f'{p:.6f}' for p in v['bit_p_zero'][w]) + ' |')
            lines += ['', '</details>', '']
    lines += ['## Constants and selector controls', '',
        'At u=32, R=8, sigma=1, real, zero, and seeded random constants use the same states. Their statistics are in the tables above and JSON. Additional controls retain modular additions with XOR selectors, or replace additions with XOR, to separate the mechanisms. The fixed constant creates a local discrepancy K[t] XOR rotr(K[t],sigma) at the constant input; modular addition then propagates discrepancies through data-dependent carries. These causes are coupled and do not define additive, separately measurable parts of the final XOR defect. Ch and Maj cause no local rotation defect, but can propagate an existing discrepancy nonlinearly.', '',
        '| additions | constants | selectors | observed P(D=0) | max absolute bit z |', '|---|---|---|---:|---:|']
    controls = json.loads((OUT / 'additional_controls.json').read_text())['controls']
    for name, val in controls.items():
        v = val['8']
        z = max(abs(z) for row in v['bit_z'] for z in row)
        lines.append(f"| {'XOR' if name.endswith('True') else 'modular'} | {name.split('_')[1]} | {name.split('_')[3]} | {v['p_zero']:.9g} | {z:.4f} |")
    lines += ['', '[Additional control counts and tables](results/additional_controls.json). With XOR additions, zero constants, and the original selectors, D is always zero through round 8; with XOR selectors and real constants the defect is a deterministic affine offset. These controls isolate the constant asymmetry from carry effects. At R>16, the schedule right shifts and additions can additionally make schedule(rotated B) differ from rotated schedule(B).', '',
        '## Literal output rotation-XOR relation', '',
        'Here y=compress(S,B,R) with the same fixed, unrotated block. The requested output relation is literally rotr(y,sigma) XOR y, evaluated from one output; it is not a paired evaluation on S and rotr(S). Every input mask rotr(S,sigma) XOR S lies in a linear subspace of rank 8(32-gcd(32,sigma)); because S is uniform, that input mask is uniform on this subspace. If y were uniform, the output relation would have the same uniform distribution, with atom probability 2^(-rank), rather than 2^(-256). The empirical mode is not an estimate of the population mode in this sparse regime: all observed full relations are singletons.', '',
        '| sigma | R | empirical modal count / N | tied modes | uniform atom probability | representative empirical mode (eight hexadecimal words) |',
        '|---:|---:|---:|---:|---:|---|']
    for f in sorted(OUT.glob('relation_s*.json')):
        x = json.loads(f.read_text())
        for r, v in x['rounds'].items():
            mode = ' '.join(f'{w:08x}' for w in v['modal_value'])
            lines.append(f"| {x['sigma']} | {r} | {v['modal_count']} / {v['n']} | {v['number_of_tied_modes']} | {v['uniform_reference_probability']:.6g} | `{mode}` |")
    lines += ['', 'Representative modes use lexicographic tie-breaking. The lack of collisions at N=2^20 provides little evidence for or against uniformity on such a large subspace; the bit probabilities in relation JSON also expose early-round biases.', '',
        '## Reproduction and limits', '',
        'Use `/home/sdancer/neo/.venv/bin/python`. Launch commands with `nohup ... > log 2>&1 &` and retain the shell with `wait` when the execution environment cleans up detached descendants. Poll the log or command session. `run.py --mode calibrate` runs parity and calibration controls; `run.py --workers 6` generates all 2^20-state tables; `run.py --mode controls` generates the extra controls; `run.py --mode summarize` regenerates these documents. The self-test was run separately with `arxw.py --selftest`. The main run used six workers plus the self-test process; extra controls started after the main workers finished.', '',
        'The exhaustive runner is `run.py --mode exact --width 4 --workers 8` (or width 5); it enumerates states in batches and writes exact-labelled results only after each entire configuration completes. It has not been run and has no restart checkpoints. Exact mode would overwrite matching sampled JSON, so preserve sampled results before using it. The u=4 space is 4096 times the per-configuration sample size; u=5 is 1048576 times larger. Exhaustive small-width results remain an unmet deliverable, rather than a substituted claim of exactness. This matters especially when distinguishing rare carries from impossible defect bits.', '']
    Path('RESULTS.md').write_text('\n'.join(lines))
    report = (
        'Fixed constants break rotation equivariance because an unchanged K[t] differs from its rotated value, while modular additions in both the rounds and feedforward already break it even when all constants vanish.\n'
        'The selectors Ch and Maj commute exactly with simultaneous rotation, so their own rotation-defect probabilities are zero; they only propagate pre-existing discrepancies and influence carries.\n'
        'The supplied self-test printed OK, scalar compression parity passed, and neither proposed calibration anchor is valid for the authoritative compression map.\n'
        f'Across 2^20 states for each of seven width-32 rotations, zero full defects were observed from round 1 onward and marginal bit biases reached the stated sampling threshold at round {mixing}, although full joint mixing is not established.\n'
        'Small-width results are explicitly sampled rather than exhaustive, and the output rotation-XOR relation is constrained to a subspace whose uniform reference has atom probability 2^(-8(32-gcd(32,sigma))).\n')
    Path('REPORT.md').write_text(report)
    print('documents generated', flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mode', choices=['calibrate', 'sample', 'exact', 'controls', 'summarize'], default='sample')
    p.add_argument('--n', type=int, default=1 << 20)
    p.add_argument('--workers', type=int, default=4)
    p.add_argument('--width', type=int, choices=[4, 5])
    args = p.parse_args()
    if not 1 <= args.workers <= 8:
        p.error('workers must be 1..8')
    if args.mode == 'calibrate':
        save('calibration', calibration())
        print('calibration complete', flush=True)
        return
    if args.mode == 'controls':
        extra_controls(args.n)
        return
    if args.mode == 'summarize':
        summarize()
        return
    jobs = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        if args.mode == 'exact':
            if args.width is None:
                p.error('--width required for exact enumeration')
            for sigma in (1, 2, 3):
                for block in ('default', 'zero', 'random'):
                    jobs.append(pool.submit(defect_job, args.width, sigma, block, 'real', 1 << (8 * args.width), True))
        else:
            for u in (4, 5, 32):
                for sigma in (SIGMAS if u == 32 else (1, 2, 3)):
                    for block in (('default',) if u == 32 else ('default', 'zero', 'random')):
                        jobs.append(pool.submit(defect_job, u, sigma, block, 'real', args.n))
            for constants in ('zero', 'random'):
                jobs.append(pool.submit(defect_job, 32, 1, 'default', constants, args.n))
            for sigma in SIGMAS:
                jobs.append(pool.submit(relation_job, sigma, args.n))
        for job in as_completed(jobs):
            print(job.result(), flush=True)


if __name__ == '__main__':
    main()
