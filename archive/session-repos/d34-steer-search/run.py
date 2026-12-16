"""Reproduce checks, budgeted searches, Monte Carlo and reports, inside this repo.

Use the Python interpreter specified in REPORT.md. No downloads are performed.
Searches resume completed CNF bounds by their SHA-256 formula identity.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import time

from encode import audit_record, check_local
import mc
from search import key, run_cell, save


def tasks():
    # Caps are wall seconds; CPU usage of each single-threaded cell is no larger.
    # R=8 V2 is equivalent by projection and needs no second optimization.
    for R in range(8,17):
        for b in (0,31):
            for layout in ('V1','V2'):
                if R==8 and layout=='V2': continue
                yield R,b,layout,None,1200 if R==8 else (480 if R<=10 else 180)
    for R in range(8,17):
        for b in (0,31): yield R,b,'V1','same_block',60
        yield R,0,'V1','zero_input',10
    yield 8,0,'V1','last_word',600
    yield 8,31,'V1','last_word',10


def invoke(args): return run_cell(**args)


def derive_r8(directory):
    for b in (0,31):
        source=directory/(key(8,b,'V1')+'.json')
        if not source.exists(): continue
        r=deepcopy(json.loads(source.read_text()))
        r['layout']='V2'
        r['derived_from']=source.name
        r['derivation']='For R=8, words 8 and 15 are unused. V2 constraints on those words are satisfiable independently. Projection onto every round and objective literal equals V1.'
        r.pop('cnf_sha256',None)
        r['source_cpu_seconds']=r.get('cpu_seconds',0)
        r['source_wall_seconds']=r.get('wall_seconds',0)
        r['cpu_seconds']=r['wall_seconds']=0
        r['budget_seconds']=0
        if r.get('witness'):
            r['witness']['delta_w'][8]='80800000'
            r['witness']['delta_w'][15]='00000008'
        save(directory/(key(8,b,'V2')+'.json'),r)


def fmt(x): return f'{x:.6g}'


def bounds(r):
    if r['status']=='unsat': return 'UNSAT'
    w=r.get('witness')
    if r['status']=='optimal': return f"{w['weight']} (proved)"
    return f"[{r.get('lower_bound',0)}, {w['weight'] if w else 'unknown'}]"


def reports(output,records,measurements,checks,elapsed):
    main=sorted((r for r in records if not r.get('control')),key=lambda r:(r['R'],r['b'],r['layout']))
    controls=sorted((r for r in records if r.get('control')),key=lambda r:(r['control'],r['R'],r['b']))
    actual_cpu=sum(r.get('cpu_seconds',0) for r in records if not r.get('derived_from'))+measurements.get('cpu_seconds',0)+checks.get('cpu_seconds',0)
    result=dict(schema=1,model='independent_xor_differences',seed=mc.SEED,
                checks=checks,cells=main,controls=controls,monte_carlo=measurements,
                accounted_cpu_seconds=actual_cpu,driver_elapsed_seconds=elapsed,
                scope='CNF optima and bounds are for the requested local XOR model, not for the modular-input agreement probability P_R.')
    save(output/'results.json',result)
    lines=['# Results','',
           'All weights and bounds below concern the local independent XOR-difference CNF. They are **not** bounds on P_R. `[L, U]` means a proved CNF lower bound and a checked witness of weight U; `unknown` means no witness was found. UNSAT refers only to this CNF. Time is cumulative wall time; CPU times and query histories are in `results.json`.','',
           '| R | b | Layout | Optimum or [lower, witness] | Seconds | Status |',
           '|---:|---:|:---|:---|---:|:---|']
    for r in main:
        secs=f"derived ({r.get('source_wall_seconds',0):.2f} source)" if r.get('derived_from') else f"{r.get('wall_seconds',0):.2f}"
        lines.append(f"| {r['R']} | {r['b']} | {r['layout']} | {bounds(r)} | {secs} | {r['status']} |")
    lines+=['','## Witnesses','',
            'Each listed `index:hex` is a nonzero 32-bit XOR block difference; every omitted word among 0..15 is `00000000`. Active counts include input r=0 and every state through r=R. Complete 16-word patterns, state words, addition differences, per-round weights and oracle audits are in `results.json` and `cells/`.','',
            '| R | b | Layout | Weight | Nonzero delta-w words | Active state bits, r=0..R |',
            '|---:|---:|:---|---:|:---|:---|']
    for r in main:
        w=r.get('witness')
        if not w: continue
        pattern=' '.join(f'{i}:{x}' for i,x in enumerate(w['delta_w']) if int(x,16)) or 'none'
        active=', '.join(map(str,w['active_state_bits']))
        lines.append(f"| {r['R']} | {r['b']} | {r['layout']} | {w['weight']} | `{pattern}` | {active} |")
    lines+=['','## Controls','',
            'Same-block controls are solved without adding an artificial nonzero-block clause. `zero_input` permits B′=B and uses V1; it is not a zero-weight claim about differing-length blocks. The two `last_word` rows restrict all block differences except word 7 to zero. R=8 with all first eight differences free is in the main table.','',
            '| Control | R | b | CNF optimum or bounds | Seconds | Status |',
            '|:---|---:|---:|:---|---:|:---|']
    for r in controls:
        lines.append(f"| {r['control']} | {r['R']} | {r['b']} | {bounds(r)} | {r.get('wall_seconds',0):.2f} | {r['status']} |")
    lines+=['','## Monte Carlo','',
            'All experiments use S′ = S + ΔS modulo 2^32. Intervals for a fixed pair are two-sided Clopper–Pearson 95% binomial intervals. The random-pair zero-hit interval is a conservative bound on the average conditional rate for the sampled pairs. It does not bound the supremum over pairs.','',
            '| Experiment | N | Agreements | Measured probability | 95% interval | 2^-W |',
            '|:---|---:|---:|---:|:---|---:|']
    for m in measurements.get('measurements',[]):
        ci=m.get('interval95')
        cis=f"[{fmt(ci[0])}, {fmt(ci[1])}]" if ci else 'not reported'
        pred=fmt(m['model_probability']) if 'model_probability' in m else 'n/a'
        lines.append(f"| {m['tag']} | {m['N']} | {m['count']} | {fmt(m['probability'])} | {cis} | {pred} |")
    for R in (9,10):
        candidates=[r for r in main if r['R']==R and r['b']==0 and r.get('witness')]
        if not candidates:
            lines+=['',f'R={R}: no b=0 witness available for Monte Carlo.']
        elif min(r['witness']['weight'] for r in candidates)>20:
            lines+=['',f"R={R}: best b=0 witness weight {min(r['witness']['weight'] for r in candidates)} exceeds 20; the requested conditional Monte Carlo run is skipped."]
    lines+=['',f"Stored agreements: {measurements.get('agreements',0)}. All stored instances were checked using scalar `arxref.compress`; `instances.json` contains the complete list.",
            '',f'Accounted CPU time: {actual_cpu:.2f} s ({actual_cpu/3600:.4f} CPU-hours). See REPORT.md for scope, budget, and reproduction.','']
    (output/'RESULTS.md').write_text('\n'.join(lines))

    report=['# Interpretation and reproduction','',
            'The reference self-test passed. The supplied addition verifier initially raised UnboundLocalError because three counters were uninitialized; only those initializations were changed. The supplied default run exhausts n=1..5 and samples n=6,7. This run additionally exhausts all 262,144 triples at n=6 and all 2,097,152 at n=7, with zero mismatches. The CNF addition encoding was independently checked on every triple at n=1..4. Ch and Maj differential distributions were checked against all value and difference triples.','',
            '## What is exact','',
            'The scalar map and constants come unchanged from arxref.py. Each local addition relation and weight agrees exactly with lm_weight for independent uniform operands. Rotations, XOR relations, and the local Ch/Maj identities are exact. Ch uses independent fresh bits e and f xor g; Maj uses independent fresh bits a xor c and b xor c, preserving the algebraic relation among its three pairwise XORs. A nonlinear weight is one exactly when its output bit has a balanced dependence on these fresh value bits. No weight or condition is imposed on a carry leaving the top bit. All eight feed-forward additions are encoded and every witness addition is audited against lm_weight. An optimal CNF result has a satisfying weight-W witness and an UNSAT query below W, or a structural lower bound equal to W. Bounds come only from completed queries. A timeout supplies no UNSAT inference.','',
            'SAT UNSAT answers are solver results, not independently checked proof certificates. Full formulas can be recreated deterministically by encode.py. Variables representing shifted words are shared aliases. Costs are exact integer sums, including repeated literals and constant cost literals. Cadical195 is used through python-sat with an incremental totalizer; its default deterministic settings are retained.','',
            '## What is approximate or unresolved','',
            'This is the requested local independence model, not an exact two-copy execution model. Values used by Ch/Maj are fresh at every bit and round. Additions reuse no actual operand values or carry values across operations; the relation for +K treats a zero-difference operand as uniform even though the actual constant is fixed. State shifts and shared differences do not restore these missing value correlations. Locally feasible trails may therefore have no globally realizing executions, and multiplying local probabilities need not give a characteristic probability. A minimum characteristic weight would not by itself equal the aggregate output-agreement probability even in a more faithful model.','',
            'The prescribed input is modular in the agreement event but fixed XOR in the requested CNF. For b=0, x xor (x+1) has a run of trailing one bits rather than always 1: it equals 1 with probability 1/2 per changed word. Thus the two specified state words have the fixed XOR difference only on one quarter of uniform states. No unproved factor-of-four correction is applied. For b=31, modular addition and XOR by alpha coincide. Feed-forward uses the requested XOR-alpha operand differences, so the same issue applies there for b=0.','',
            'Bijectivity of rounds does not prove injectivity of rounds(S)+S. For example, a permutation F(S)=-S has constant feed-forward output. This is a logical counterexample to the proposed inference, not a claim that this reference map has that behavior. The same-block control is tested directly; any SAT local-model witness is not an observed same-block agreement. The reference self-test checks finitely many same-block samples and is not an impossibility proof.','',
            'Monte Carlo fixes one padded block pair per selected difference. A zero count cannot validate probabilities far below 1/N, and its upper confidence bound is not a bound on P_R. All observed agreements, if any, are stored and scalar-verified. No claim of a compression collision is based on a differential witness alone.','',
            '## Layout scope','',
            'V1 is the explicitly requested word-0..7 model with both lengths 32; words 8..15 match. The prose also mentions longer same-length payloads with more free words, which conflicts with the explicit input constraints and the shared-words-8..15 description. Those longer payloads are not optimized here. V2 is length 32 versus lengths 33, 34 or 35. These are the lengths satisfying the stated word-8 padding substitution while words 9..14 remain zero. Padding and length differences are linked by a one-of-three constraint; word 15 is not treated as an arbitrary 32-bit difference. Reversing the copies gives the same XOR-layout set. The Monte Carlo uses the short block as copy 0. At R=8, V1 and V2 have identical projections onto used words and cost literals, so their CNF optimum and witnesses transfer exactly.','',
            '## Weight growth and sparse words','']
    exact=[r for r in main if r['status']=='optimal']
    for b in (0,31):
        for layout in ('V1','V2'):
            seq=[r for r in main if r['b']==b and r['layout']==layout and r.get('witness')]
            proved=[(r['R'],r['witness']['weight']) for r in seq if r['status']=='optimal']
            report.append(f"b={b}, {layout}: proved optima {proved or 'none'}. Other table entries are bounds, so differences between their witness weights do not prove growth of the optimum.")
            peaks=[]
            for r in seq:
                weights=r['witness']['round_weights']
                peak=max(weights)
                peaks.append(f"R={r['R']}: round(s) {','.join(str(i) for i,x in enumerate(weights) if x==peak)} cost {peak}")
            if peaks: report.append('Largest round contributions in the retained witnesses (round indices start at 0): '+ '; '.join(peaks)+'.')
            report.append('')
    available=[r for r in main if r.get('witness')]
    if available:
        fewest=min(sum(bool(int(x,16)) for x in r['witness']['delta_w']) for r in available)
        sparse=[f"R={r['R']}, b={r['b']}, {r['layout']}" for r in available if sum(bool(int(x,16)) for x in r['witness']['delta_w'])==fewest]
        report.append(f"Sparsest retained block patterns use {fewest} nonzero words: {', '.join(sparse)}. This is a description of the minimum-weight-search witnesses, not a proof of minimum word sparsity. RESULTS.md lists their hexadecimal words and per-round active-bit counts.")
    report+=['','## Budget and reproduction','',
             f'Accounted solver/check/Monte Carlo CPU time is {actual_cpu:.2f} seconds. The full schedule caps each R=8 V1 cell at 1,200 wall seconds, R=9,10 cells at 480, and R=11..16 cells at 180. The same-block controls get 60 seconds each, zero-input controls 10, and the b=0 last-word control 600. Completed cells stop immediately. R=8 V2 uses the exact projection equivalence. These per-cell caps sum to less than four CPU-hours even if every cell exhausts its cap; up to four single-threaded cells run concurrently. Existing cell wall time is subtracted on resume. A cell receiving less than 20 minutes is explicitly an allocation under the overall budget, not a claim that its full allowed per-cell budget was consumed. Preliminary runs are included in each cell\'s cumulative CPU/wall time.',
             '', 'Run from the repository root:', '',
             '```sh',
             '/home/sdancer/neo/.venv/bin/python run.py',
             '```','',
             'The driver reruns reference and local checks, exhausts the addition rule through width 7, resumes searches keyed by exact CNF identity, regenerates Monte Carlo with deterministic streams and rewrites all deliverables. Remove `cells/` first for searches from scratch; timings and timeout witnesses may vary with machine load. Use `--skip-search` to retain the recorded solver bounds, or `--skip-search --skip-mc` to regenerate just checks and reports. `--scale 0.01 --output smoke` provides a small, separate smoke run. No package installation, web access, external files, products or protocols are used. Python dependencies are numpy, scipy and python-sat.','']
    (output/'REPORT.md').write_text('\n'.join(report))
    return result


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--jobs',type=int,default=4)
    ap.add_argument('--scale',type=float,default=1)
    ap.add_argument('--output',default='.')
    ap.add_argument('--skip-search',action='store_true')
    ap.add_argument('--skip-mc',action='store_true')
    ap.add_argument('--exclude',action='append',default=[])
    args=ap.parse_args()
    assert 1 <= args.jobs <= 4 and 0 < args.scale <= 1
    output=Path(args.output); output.mkdir(exist_ok=True)
    directory=output/'cells'; directory.mkdir(exist_ok=True)
    t=time.monotonic(); cpu=time.process_time()
    ref=subprocess.run([sys.executable,'arxref.py'],check=True,capture_output=True,text=True)
    rule=subprocess.run([sys.executable,'lmrule.py'],check=True,capture_output=True,text=True)
    full=subprocess.run([sys.executable,'-c','from lmrule import brute; assert brute(6)==0; assert brute(7)==0'],check=True,capture_output=True,text=True)
    checks=dict(reference=ref.stdout.strip(),rule=rule.stdout.strip(),full_rule=full.stdout.strip(),cnf=check_local())
    (output/'rule_full.log').write_text(full.stdout)
    checks['cpu_seconds']=time.process_time()-cpu+sum(x.get('cpu_seconds',0) for x in [])
    # Account subprocess checks using elapsed time (a conservative CPU upper bound).
    checks['cpu_seconds']=max(checks['cpu_seconds'],time.monotonic()-t)
    if not args.skip_search:
        pending=[]
        for R,b,layout,control,cap in tasks():
            name=key(R,b,layout,control)
            if name in args.exclude: continue
            path=directory/(name+'.json')
            old=json.loads(path.read_text()) if path.exists() else {}
            if old.get('status') in ('optimal','unsat'): continue
            seconds=cap*args.scale-old.get('wall_seconds',0)
            if seconds<=0: continue
            pending.append(dict(R=R,b=b,layout=layout,control=control,seconds=seconds,directory=str(directory)))
        print(f'{len(pending)} search jobs; allocated {sum(x["seconds"] for x in pending):.1f} CPU-second upper bound',flush=True)
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            futures={pool.submit(invoke,x):x for x in pending}
            for f in as_completed(futures):
                rec=f.result()
                print(key(rec['R'],rec['b'],rec['layout'],rec.get('control')),rec['status'],bounds(rec),f"{rec['wall_seconds']:.2f}s",flush=True)
    derive_r8(directory)
    records=[json.loads(p.read_text()) for p in directory.glob('*.json')]
    checks['witness_audits']=[dict(cell=key(r['R'],r['b'],r['layout'],r.get('control')),weight=audit_record(r)) for r in records if r.get('witness')]
    if args.skip_mc:
        measurements=json.loads((output/'mc_results.json').read_text())
    else:
        kwargs=dict(N=1<<12,baseline_N=1<<12,pairs=64,states_per_pair=32) if args.scale<1 else {}
        measurements=mc.run(records,output=output,**kwargs)
    result=reports(output,records,measurements,checks,time.monotonic()-t)
    print('Results written; accounted CPU seconds',result['accounted_cpu_seconds'],flush=True)


if __name__=='__main__': main()
