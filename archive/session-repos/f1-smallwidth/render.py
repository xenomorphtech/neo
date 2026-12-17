"""Render the requested statistics tables and five-sentence width report."""
import json
import math
from pathlib import Path
from tables import ROOT


def main():
    out = ROOT/'results'
    data = {u:json.loads((out/f'tables_u{u}.json').read_text()) for u in range(3,9)}
    fits = json.loads((out/'width_fits.json').read_text())
    fit_index = {(v['scale'],v['r'],v['b']):v for v in fits['fits']}
    projection = json.loads((out/'projection.json').read_text())
    base = json.loads((out/'base_dependence.json').read_text())
    reference = json.loads((out/'reference.json').read_text())
    validation = json.loads((out/'validation.json').read_text())
    lines = ['# Offset-distribution measurements','',
        'Offsets are compress(S,B,R) minus compress(S,B′,R), wordwise modulo 2^u, '
        'at injection word j=8 and R=j+r. The common prefix is a bijection, so counting starts '
        'immediately after injection, with a uniform state and paired a,e shifted by '
        'q=((B[j] XOR 2^b)-B[j]) mod 2^u. The feedforward cancels. '
        'The base block is the final convention in WIDTH.md. Bits b are absolute word positions, starting at zero.','',
        '**Labels:** E means exact; S means sampled. Every probability-derived statistic below carries '
        'its source label; r and b are fixed parameter indices. The c column is a fitted coefficient '
        'derived from the identified E/S observations, not an exact population exponent. '
        'All deterministic r=1 laws are labelled E, including in otherwise sampled widths.','',
        'Exact enumeration covers every one of 2^24 states at u=3 and every one of 2^32 states at u=4, '
        'using at most eight native workers and batches no larger than 2^24 states. '
        'At u=4, r=5 was omitted under the continuation cutoff: the dispersed-state r=5 pilot '
        'used 2^20 states in 0.823604 seconds, projecting about 449.8 minutes for all eight cells '
        '(even one full cell projects about 56.2 minutes), exceeding 40 minutes. '
        'Thus u=4 covers r=1..4; all other widths cover r=1..5.','',
        'For u=5, a general exact class counter through five rounds was not implemented: '
        'the exhaustive domain has 2^40 states, and the two-round selector reduction does not preserve '
        'the joint state correlations needed for later rounds. The permitted fallback uses 2^26 '
        'pseudorandom states per bit and scaling. Widths 6, 7, and 8 use 2^24. '
        'The native sampler uses a reproducible 64-bit counter mixer with seed 20261216; '
        'its low 8u bits supply each state, and the same states are reused across bits, scalings, and r. '
        'The reported standard errors assume independent uniform samples; the generator supplies a '
        'pseudorandom numerical approximation, not a proof of independence.','',
        'For sampled rows, support is the number of observed atoms, entropy is the downward-biased '
        'empirical plug-in entropy, and P2 is the empirical sum of squared frequencies. '
        'The JSON also stores the unbiased collision estimator (sum count²-n)/(n(n-1)). '
        'The binomial standard error sqrt(p_max(1-p_max)/n) is evaluated at the selected empirical mode '
        'and excludes mode-selection bias; sparse later-round modes can be severely sample-limited.','',
        'The JSON stores each maximum offset and count, sample size, standard error, and '
        'case wall time. Exact rows through r=3 contain the complete sorted (eight-word offset,count) '
        'distribution. Ties in the maximum are resolved lexicographically.','',
        '| u | enumeration/sample plan | measured sum of case wall times (seconds) |',
        '|---:|---|---:|']
    for u,d in data.items():
        wall = sum(next(v['case_wall_seconds'] for v in d['rows']
                        if v['scale']==s and v['b']==b and v['r']==2)
                   for s in ('floor','round') for b in range(u))
        plan = 'exact' if u<=4 else 'sampled'
        lines.append(f'| {u} | {plan} | {wall:.3f} measured |')
    lines += ['', 'The timing sums include native enumeration, histogram reduction/sorting, and native '
        'file output, but exclude Python distribution expansion; driver wall_seconds may reflect a '
        'resumed invocation. Exact per-cell enumeration_seconds are also retained.','']
    for u,d in data.items():
        lines += [f'## u = {u}','',
            '| scaling | r | b | −log2 p_max | support | −log2 P2 | entropy (bits) | c | p_max standard error |',
            '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
        for row in d['rows']:
            label = 'E' if row['method']=='exact' else 'S'
            f = fit_index[row['scale'],row['r'],row['b']]
            sources = '+'.join(sorted({'E' if x['method']=='exact' else 'S' for x in f['observations']}))
            c = 'unavailable (one width)' if f['c'] is None else f"{f['c']:.6f} fit({sources})"
            lines.append(f"| {row['scale']} | {row['r']} | {row['b']} | {-math.log2(row['p_max']):.6f} {label} | {row['support']} {label} | {-math.log2(row['P2']):.6f} {label} | {row['entropy']:.6f} {label} | {c} | {row['p_max_se']:.6g} {label} |")
        lines.append('')
    lines += ['## Width fits','',
        '[FITS.md](FITS.md) lists every (scaling,r,b) coefficient, residual, available width set, '
        'and every observed failure of strict decrease. [results/width_fits.json](results/width_fits.json) '
        'retains the exact/sampled observations used by each fit. '
        'Fitting uses unweighted least squares on log2(p_max)=-c*u+k. '
        'Only bits 0..2 exist throughout u=3..8, and r=5 additionally lacks u=4; '
        'higher bits are fitted only over available widths, with no extrapolated observations.','',
        f"There are {len(fits['non_decrease_events'])} observed non-decrease transitions, including exact equalities, "
        f"and {len(fits['fully_nondecreasing_series'])} series nondecreasing at every available transition. "
        'These are descriptive sample comparisons, not significance tests.','',
        '## Projection-set formula','',
        '[PROJECTION.md](PROJECTION.md) tabulates P1, P0, their total size and overlap, '
        'and p_max against 2^(-(|P1|+|P0|+1)) for every measured r=2 case. '
        'Exact selector class counting supplies the comparison even where the main table is sampled. '
        'The two independent marginal laws D1 and D2 map bijectively to output (a,e)=(D1+D2,D1), '
        'so projection overlap alone does not cause joint collisions. '
        'The reduction is independently calibrated against every exact u=3 and u=4 r=2 table.','',
        f"The formula fails in {sum(not x['formula_holds'] for x in projection['rows'])} of "
        f"{len(projection['rows'])} exact class comparisons; every failing case and its reason appear "
        'in PROJECTION.md and [results/projection.json](results/projection.json). '
        'Lower-bit injection produces carry-dependent XOR differences; duplicate rotations cancel '
        'in the actual XOR although ARX.projection deduplicates them; top-position signs coincide '
        'modulo 2^u; and projected sign bits can have deficient rank.','',
        '## Base-block dependence','',
        '[BASE_BLOCK.md](BASE_BLOCK.md) gives all pairwise total variation distances at u=4,r=3 '
        'for both scalings and every injection bit. [results/base_dependence.json](results/base_dependence.json) '
        'contains all three actual blocks and the state-bijection proof. '
        'The default and zero-except-word-j blocks coincide at this width. '
        'Changing later words preserves the law by a translation of uniform entering h; '
        'changing the sign of q reflects the law. '
        'This gives exact distances from the stored enumeration, with an additional pointwise '
        'verification on 4096 states per bit and scaling.','',
        '## Validation','',
        'The background arxw.py --selftest printed OK; arx.py is absent, so its optional external parity '
        'branch was skipped. [results/validation.json](results/validation.json) records independent '
        'native/vectorized summaries at every width and both scalings, scalar ARX.rounds parity '
        'after inverting injection, and validation of the salvaged u=3 distributions.','',
        f"The seeded width-32 sample has {validation['width32']['support']} observed atoms (S) in "
        f"{validation['width32']['n']:,} states (S). Every atom count was compared against the "
        f"Poisson pointwise 95% interval {validation['width32']['poisson_95_interval']}, computed "
        'from fixtures.json in code. '
        f"{len(validation['width32']['outside_pointwise_95'])} atom counts lie outside that interval (S), "
        'as is expected when testing 256 pointwise intervals. All counts lie inside the '
        'Bonferroni simultaneous 95% intervals (S); individual counts, offsets, and failed indices '
        'are stored in the JSON.','',
        '[REFERENCE.md](REFERENCE.md) and [results/reference.json](results/reference.json) give the '
        'seeded random-table check using the same summary function: T(S)-T(S) is always zero, '
        'while the separately keyed table offsets are compared with the uniform ensemble using '
        'collision counts and eight word-marginal checks. A fixed finite random table pair does '
        'not have exactly equal empirical atom counts.','',
        '## Reproduction','',
        'Use /home/sdancer/neo/.venv/bin/python. All long commands must be detached with '
        '`nohup … > .work/<name>.log 2>&1 < /dev/null &`, followed by a brief launch delay '
        'and short polls. Start with `arxw.py --selftest`, then `checks.py`; '
        'run `run.py --widths 4 --max-r 4 --threads 8` and '
        '`run.py --widths 5 6 7 8 --threads 8`. '
        'The exact u=3 table is reproducible with `run.py --widths 3 --threads 8`. '
        'Per-cell done JSON files support resumption; final JSON output is written atomically. '
        'After all widths, run `analyze.py fits`, `analyze.py projection`, `analyze.py base`, '
        '`analyze.py reference`, then `render.py`.']
    (ROOT/'RESULTS.md').write_text('\n'.join(lines)+'\n')
    common = [f for f in fits['fits'] if f['r']>1 and f['b']<3 and f['c'] is not None]
    lo,hi = min(f['c'] for f in common),max(f['c'] for f in common)
    report = [
        'At one active round, p_max is exactly one for every measured width, bit, and scaling, giving width exponent c=0.',
        f'For r=2..5 and absolute bits b=0..2, unweighted fits to the exact and sampled tables over available widths give c from {lo:.3f} to {hi:.3f}, with every coefficient and log-probability residual listed in FITS.md.',
        'The exact two-round selector classes show that projection collisions, cancelled rotations, and modular carries prevent a universal exponential width law, and top-bit results need not strictly decrease as width grows.',
        f"Across all available bit series there are {len(fits['non_decrease_events'])} observed failures of strict decrease, including exact equalities, while higher absolute bits have fewer widths and b=7 has no identifiable fitted slope.",
        'The u=4 five-round point is omitted under the measured runtime cutoff, and sampled five-round modes can be limited by rare counts, so their fitted decay rates describe the measurements rather than establish population scaling.'
    ]
    (ROOT/'REPORT.md').write_text(' '.join(report)+'\n')
    print('OK reports',flush=True)


if __name__=='__main__':
    main()
