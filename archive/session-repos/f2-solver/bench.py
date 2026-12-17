"""Reproducible planted experiments. Run with the requested interpreter.

Stages write raw trial records before summaries. Resource exclusions are
explicit records, never zero successes or invented runtimes. The default
three workers stay below the six-CPU budget when thread counts are set to one.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import math
from pathlib import Path
import statistics
import time

import numpy as np

import bounded
import ros
from ksum import mitm, wagner

OUT = Path(__file__).resolve().parent / 'results'
S_VALUES = (0, 4, 8, 12, 16, 24)


def write(name, data):
    OUT.mkdir(exist_ok=True)
    path = OUT / (name + '.json')
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(data, indent=2) + '\n')
    temp.replace(path)


def read(name):
    return json.loads((OUT / (name + '.json')).read_text())


def raw_ksum(n, size, seed, s=0):
    rng = np.random.default_rng(seed)
    lists = [rng.integers(ros.P, size=size, dtype=np.int64) for _ in range(n)]
    indices = [int(rng.integers(size)) for _ in range(n)]
    target = int(rng.integers(ros.P))
    others = sum(int(lists[i][indices[i]]) for i in range(n - 1))
    lists[-1][indices[-1]] = (target - others) % ros.P
    return lists, target, indices


def trial(job):
    solver, n, ell, s, seed = (job[k] for k in ('solver', 'n', 'ell', 's', 'seed'))
    size = 1 << ell
    row = dict(job, size=size, p=ros.P, status='measured')
    if solver == 'ksum_tree':
        lists, target, planted = raw_ksum(n, size, seed)
        start = time.perf_counter()
        hit = wagner(lists, target, ros.P)
        elapsed = time.perf_counter() - start
        good = hit is not None and sum(int(a[j]) for a, j in zip(lists, hit)) % ros.P == target
        assert hit is None or good
        row.update(success=good, planted_z_correct=good,
                   planted_witness_correct=good and hit == planted,
                   residual=0 if good else None,
                   tree_stats=wagner.last_stats)
    else:
        signs = job.get('signs')
        instance = ros.plant(n, size, seed, s=s, signs=signs)
        start = time.perf_counter()
        if solver in ('ros_tree', 'plain'):
            hit = bounded.plain(instance)
            stats = wagner.last_stats
        elif solver == 'enumeration':
            hit = bounded.enumerate_errors(instance, max_calls=job.get('max_calls'))
            stats = dict(bounded.enumerate_errors.last_stats)
        elif solver in ('fixed_lattice', 'fixed_bounded_lattice', 'pattern_lattice'):
            patterns = ros.sign_patterns(n) if solver == 'pattern_lattice' else None
            hit = ros.lattice(instance, bounded='bounded' in solver, patterns=patterns)
            stats = ros.lattice.last_stats
        elif solver in ('general_lattice', 'general_bounded_lattice'):
            hit = ros.general_lattice(instance, bounded='bounded' in solver)
            stats = ros.general_lattice.last_stats
        else:
            raise ValueError(solver)
        elapsed = time.perf_counter() - start
        good = ros.verify(instance, hit)
        assert hit is None or good
        row.update(success=good, planted_z_correct=ros.same_planted_z(instance, hit),
                   planted_witness_correct=ros.same_planted_witness(instance, hit),
                   planted_error=instance.planted_error,
                   residual=ros.residual(instance, hit) if hit else None,
                   solver_stats=stats)
    row['wall_seconds'] = elapsed
    return row


def summarize(rows, **extra):
    measured = [r for r in rows if r['status'] == 'measured']
    if not measured:
        return dict(extra, trials=0, status='not_measured')
    first = measured[0]
    result = {k: first[k] for k in ('solver', 'n', 'ell', 'size', 's')}
    result.update(trials=len(measured), successes=sum(r['success'] for r in measured),
                  planted_z_correct=sum(r['planted_z_correct'] for r in measured),
                  planted_witness_correct=sum(r['planted_witness_correct'] for r in measured),
                  mean_wall_seconds=statistics.mean(r['wall_seconds'] for r in measured),
                  median_wall_seconds=statistics.median(r['wall_seconds'] for r in measured),
                  total_wall_seconds=sum(r['wall_seconds'] for r in measured))
    result['success_rate'] = result['successes'] / result['trials']
    # Wilson 95% interval, useful for ten-trial threshold estimates.
    N, f, z = result['trials'], result['success_rate'], 1.959963984540054
    center = (f + z*z/(2*N)) / (1 + z*z/N)
    radius = z * math.sqrt(f*(1-f)/N + z*z/(4*N*N)) / (1 + z*z/N)
    result['wilson_95'] = [center-radius, center+radius]
    result.update(extra)
    return result


class Runner:
    def __init__(self, workers):
        self.pool = ProcessPoolExecutor(max_workers=workers)

    def batch(self, solver, n, ell, s=0, trials=10, seed=10000, **extra):
        jobs = [dict(solver=solver, n=n, ell=ell, s=s, seed=seed+i, **extra)
                for i in range(trials)]
        rows = list(self.pool.map(trial, jobs))
        summary = summarize(rows)
        print(json.dumps(summary), flush=True)
        return rows, summary

    def close(self):
        self.pool.shutdown()


def validate(runner):
    # Independent strict verifier checks, and exhaustive small references.
    assert ros.P == 144115188075855859 and ros.is_prime(ros.P)
    assert all(not ros.is_prime(x) for x in range(ros.P + 2, 1 << 57, 2))
    checks = []
    for n in (2, 4):
        for seed in range(20):
            lists, t, planted = raw_ksum(n, 4, seed)
            hit = mitm(lists, t, ros.P)
            assert hit is not None and sum(int(a[j]) for a, j in zip(lists, hit)) % ros.P == t
            unfiltered = wagner(lists, t, ros.P, filter_bits=0)
            assert unfiltered is not None
            assert sum(int(a[j]) for a, j in zip(lists, unfiltered)) % ros.P == t
            checks.append(dict(n=n, seed=seed, reference_success=True, tree_success=True))
    for seed in range(20):
        signs = [1, -1, 0, 1]
        x = ros.plant(4, 4, seed, signs=signs, s=4)
        assert ros.verify(x, x.planted)
        assert not ros.verify(x, ros.Witness([0]*4, [0]*4))
        assert not ros.verify(x, ros.Witness(signs, [-1]*4))
        assert not ros.verify(x, ros.Witness(signs, [0.0]*4))
        assert not ros.verify(x, ros.Witness([2, 0, 0, 0], [0]*4))
        assert not ros.verify(x, ros.Witness(signs, [0]))
    # Basis determinant and actual planted vector membership for both embeddings.
    from sympy import Matrix
    determinants = []
    for general in (False, True):
        for s in (0, 4):
            x = ros.plant(2, 2, 17, s=s)
            bounded_flag = s > 0
            data = (ros.general_embedding(x, bounded_flag) if general else
                    ros.embedding(x, [1, 1], bounded_flag))
            basis, meta = data[0], data[-1]
            det = abs(int(Matrix(basis).det()))
            assert det == int(meta['determinant'])
            # Independently check LLL transformation preserves lattice volume.
            reduced = ros.exact_lll(basis)
            assert abs(int(Matrix(reduced).det())) == det
            determinants.append(dict(general=general, s=s, **meta, measured_determinant=str(det)))
    rows, summaries = [], []
    # Dense reliability gates at the smallest n supported by each construction.
    settings = [('ksum_tree',4,20,0), ('ros_tree',4,20,0),
                ('plain',4,20,4), ('enumeration',8,16,4),
                ('fixed_lattice',2,0,0), ('general_lattice',2,0,0),
                ('fixed_lattice',2,1,0), ('general_lattice',2,1,0),
                ('fixed_bounded_lattice',2,1,24), ('general_bounded_lattice',2,1,24),
                ('pattern_lattice',2,1,0)]
    for solver, n, ell, s in settings:
        extra={'signs':[1,-1]} if solver=='pattern_lattice' else {}
        rr, ss = runner.batch(solver,n,ell,s,trials=20,seed=1000,**extra)
        ss.update(extra)
        ss['gate_pass'] = ss['successes'] >= 19
        rows += rr
        summaries.append(ss)
        write('validation', dict(p=ros.P, exhaustive_checks=checks, determinant_checks=determinants,
              summaries=summaries, trials=rows, complete=False))
    data = dict(p=ros.P, exhaustive_checks=checks, determinant_checks=determinants,
                summaries=summaries, trials=rows, complete=True,
                all_gates_pass=all(r['gate_pass'] for r in summaries))
    write('validation', data)
    return data


def calibrate_small(runner):
    """Add new smallest-size gates without repeating completed large gates."""
    data=read('validation')
    for solver,ell in (('fixed_lattice',0),('general_lattice',0),('pattern_lattice',1)):
        if any(r['solver']==solver and r['n']==2 and r['ell']==ell for r in data['summaries']):
            continue
        extra={'signs':[1,-1]} if solver=='pattern_lattice' else {}
        rr,ss=runner.batch(solver,2,ell,trials=20,seed=1000,**extra)
        ss.update(extra)
        ss['gate_pass']=ss['successes']>=19
        data['trials']+=rr
        data['summaries'].append(ss)
    data['all_gates_pass']=all(r['gate_pass'] for r in data['summaries'])
    write('validation',data)


def trees(runner):
    gate = read('validation')
    assert gate['complete'] and gate['all_gates_pass'], 'planted gates must pass first'
    rows, summaries, thresholds = [], [], []
    for solver in ('ksum_tree', 'ros_tree'):
        for n in (4,8,16):
            formula = ros.P ** (1/(1+math.log2(n)))
            for ell in range(max(1, math.floor(math.log2(formula))-2),
                             math.ceil(math.log2(formula))+4):
                rr, ss = runner.batch(solver,n,ell,seed=20000)
                rows += rr
                summaries.append(ss)
                write('trees', dict(p=ros.P, summaries=summaries, thresholds=thresholds, trials=rows))
                if ss['successes'] >= 5:
                    thresholds.append(dict(solver=solver,n=n,ell=ell,size=1<<ell,
                        formula_size=formula,constant_factor=(1<<ell)/formula,
                        successes=ss['successes'],trials=ss['trials'],
                        grid='powers of two; first passing point in tested grid'))
                    break
            else:
                raise RuntimeError('threshold not bracketed')
    write('trees', dict(p=ros.P,summaries=summaries,thresholds=thresholds,trials=rows))


def signed_trees(runner):
    validation=read('validation')
    signs=[1,-1,1,-1]
    rr,ss=runner.batch('ros_tree',4,20,trials=20,seed=80000,signs=signs)
    ss.update(signs=signs,gate_pass=ss['successes']>=19)
    validation['trials']+=rr
    validation['summaries'].append(ss)
    validation['all_gates_pass']=all(r['gate_pass'] for r in validation['summaries'])
    write('validation',validation)
    assert ss['gate_pass']
    rows,summaries,thresholds=[],[],[]
    for n in (4,8,16):
        signs=[1 if i%2==0 else -1 for i in range(n)]
        formula=ros.P**(1/(1+math.log2(n)))
        for ell in range(math.floor(math.log2(formula))-2,math.ceil(math.log2(formula))+4):
            rr,ss=runner.batch('ros_tree',n,ell,seed=81000,signs=signs)
            ss['signs']=signs
            rows+=rr
            summaries.append(ss)
            if ss['successes']>=5:
                thresholds.append(dict(solver='ros_tree_signed_plant',n=n,ell=ell,size=1<<ell,
                    formula_size=formula,constant_factor=(1<<ell)/formula,
                    successes=ss['successes'],trials=ss['trials']))
                break
        else:
            raise RuntimeError('signed threshold not bracketed')
        write('signed_trees',dict(p=ros.P,summaries=summaries,thresholds=thresholds,trials=rows))


def lattices(runner):
    rows, summaries = [], []
    for solver in ('fixed_lattice','general_lattice'):
        for n in (2,4,8,16):
            for ell in ((0,1,2,3) if n==2 else (1,2,3)):
                D = n*((1<<ell)-1) if solver=='fixed_lattice' else n*(1<<ell)+n*(n-1)//2
                if D+2 > 66:
                    summaries.append(dict(solver=solver,n=n,ell=ell,s=0,status='dimension_cap',
                        dimension=D+2,trials=0))
                    continue
                rr, ss = runner.batch(solver,n,ell,seed=30000)
                rows += rr
                ss.update(rr[0]['solver_stats']['bases'][0])
                summaries.append(ss)
                write('lattice',dict(p=ros.P,dimension_cap=66,summaries=summaries,trials=rows))
    # Sparse/mixed support audit; pattern enumeration is included in wall time.
    for solver in ('pattern_lattice','general_lattice'):
        for signs in ([1,-1], [1,0,-1,1]):
            rr,ss=runner.batch(solver,len(signs),1,seed=31000,signs=signs,trials=20)
            ss['signs']=signs
            rows+=rr
            summaries.append(ss)
            write('lattice',dict(p=ros.P,dimension_cap=66,summaries=summaries,trials=rows))


def bounded_runs(runner):
    thresholds = {r['n']:r['ell'] for r in read('trees')['thresholds'] if r['solver']=='ros_tree'}
    rows, summaries, curves = [], [], []
    for n, base in thresholds.items():
        for s in S_VALUES:
            # Same seeds across s: lists, H before planting, T and indices paired.
            # Search two lower powers and upwards; exact-T success may be flat.
            found = None
            for ell in range(max(1,base-2),base+3):
                rr,ss=runner.batch('plain',n,ell,s,seed=40000)
                rows+=rr
                summaries.append(ss)
                if ss['successes']>=5:
                    found=ell
                    break
            curves.append(dict(solver='plain',n=n,s=s,threshold_ell=found,base_task2_ell=base))
            # Ensure every requested Task-2 size is measured even if lower passes.
            if not any(r['solver']=='plain' and r['n']==n and r['ell']==base and r['s']==s
                       for r in summaries):
                rr,ss=runner.batch('plain',n,base,s,seed=40000)
                rows+=rr
                summaries.append(ss)
            if s<=8:
                rr,ss=runner.batch('enumeration',n,base,s,seed=40000,
                                  max_calls=(1<<(s+1))-1)
                rows+=rr
                ss['mean_calls']=statistics.mean(r['solver_stats']['calls'] for r in rr)
                summaries.append(ss)
                enum_base_summary=ss
                enum_found=None
                lower=max(1,base-(3 if s==8 else 2))
                for ell in range(lower,base+2):
                    if ell==base:
                        ss=enum_base_summary
                    else:
                        rr,ss=runner.batch('enumeration',n,ell,s,seed=40000,
                                          max_calls=(1<<(s+1))-1)
                        rows+=rr
                        ss['mean_calls']=statistics.mean(r['solver_stats']['calls'] for r in rr)
                        summaries.append(ss)
                    if ss['successes']>=5:
                        enum_found=ell
                        break
                    write('bounded',dict(p=ros.P,summaries=summaries,curves=curves,trials=rows))
                curves.append(dict(solver='enumeration',n=n,s=s,threshold_ell=enum_found,
                                   lower_tested_ell=lower))
            else:
                summaries.append(dict(solver='enumeration',n=n,ell=base,s=s,trials=0,
                    status='not_run_large_error_set',total_errors=(1<<(s+1))-1))
                curves.append(dict(solver='enumeration',n=n,s=s,threshold_ell=None,
                                   status='not_run_large_error_set'))
            for solver in ('fixed_bounded_lattice','general_bounded_lattice'):
                D=n*((1<<base)-1) if solver.startswith('fixed') else n*(1<<base)+n*(n-1)//2
                summaries.append(dict(solver=solver,n=n,ell=base,s=s,trials=0,
                    status='dimension_cap',dimension=D+3))
            write('bounded',dict(p=ros.P,summaries=summaries,curves=curves,trials=rows))
    # Measurable lattice curves at small sizes, separate from tree-sized exclusions.
    for solver in ('fixed_bounded_lattice','general_bounded_lattice'):
        for n in (2,4,8,16):
            for s in S_VALUES:
                D=n if solver.startswith('fixed') else 2*n+n*(n-1)//2
                if D+3>66:
                    summaries.append(dict(solver=solver,n=n,ell=1,s=s,trials=0,
                        status='dimension_cap',dimension=D+3))
                    curves.append(dict(solver=solver,n=n,s=s,threshold_ell=None,
                                       status='dimension_cap'))
                    continue
                rr,ss=runner.batch(solver,n,1,s,seed=50000)
                rows+=rr
                ss.update(rr[0]['solver_stats']['bases'][0])
                summaries.append(ss)
                curves.append(dict(solver=solver,n=n,s=s,threshold_ell=1 if ss['successes']>=5 else None,
                                   lower_grid_boundary=True))
                write('bounded',dict(p=ros.P,summaries=summaries,curves=curves,trials=rows))
    for curve in curves:
        baseline=next((c['threshold_ell'] for c in curves
                       if c['solver']==curve['solver'] and c['n']==curve['n'] and c['s']==0),None)
        curve['extra_list_bits']=None if baseline is None or curve['threshold_ell'] is None else curve['threshold_ell']-baseline
    write('bounded',dict(p=ros.P,summaries=summaries,curves=curves,trials=rows))


def threshold_check():
    rows=[]
    # Complete target-domain scans at small primes; each iteration is the same
    # equality predicate. These measure domain enumeration, not solver timings.
    for bits in (8,12,16,20):
        p=(1<<bits)-1
        while not ros.is_prime(p):
            p-=2
        s=math.ceil(math.log2(math.sqrt(p)))
        for seed in range(5):
            target=(17*seed+11)%p
            for kind,domain in [('bounded_errors',range(-(1<<s)+1,1<<s)),('all_residues',range(p))]:
                start=time.perf_counter()
                hits=sum((target+e)%p==target for e in domain)
                elapsed=time.perf_counter()-start
                rows.append(dict(bits=bits,p=p,s=s,kind=kind,seed=seed,iterations=len(domain),
                                 hits=hits,wall_seconds=elapsed))
    diagnostics=[]
    cases=[('small_nonzero_error',[[0],[0],[0],[1]],0,1,[0,0,0,0]),
           ('zero_error_filtered',[[1],[0],[ros.P-1],[0]],0,0,[0,0,0,0]),
           ('large_error_with_exact_alternative',[[0],[0],[0],[0,(1<<24)-1]],0,24,[0,0,0,1])]
    for name,lists,T,s,idx in cases:
        x=ros.Instance(ros.P,[np.array(a,dtype=np.int64) for a in lists],
                       np.zeros((4,4),dtype=np.int64),T,s,
                       ros.Witness([1]*4,idx))
        x.planted_error=ros.residual(x,x.planted)
        assert ros.verify(x,x.planted)
        start=time.perf_counter()
        hit=bounded.plain(x)
        elapsed=time.perf_counter()-start
        diagnostics.append(dict(case=name,n=4,s=s,lists=lists,planted_error=x.planted_error,
            success=ros.verify(x,hit),planted_witness_correct=ros.same_planted_witness(x,hit),
            returned_residual=ros.residual(x,hit) if hit else None,wall_seconds=elapsed,trials=1))
    write('threshold',dict(p=ros.P,trials=rows,diagnostics=diagnostics,
        interpretation='Equal-cost predicates only; does not define a universal brute-force solver.',
        exact_tree_contract='Every returned tuple equals its specified target exactly modulo p.',
        sqrt_boundary_s=math.ceil(math.log2(math.sqrt(ros.P))),
        large_p_full_scans_measured=False))


def large_bound(runner):
    rows,summaries=[],[]
    s=math.ceil(math.log2(math.sqrt(ros.P)))
    for t in read('trees')['thresholds']:
        if t['solver']!='ros_tree':
            continue
        for solver in ('plain','enumeration'):
            rr,ss=runner.batch(solver,t['n'],t['ell'],s,seed=60000,
                              max_calls=(1<<(s+1))-1)
            rows+=rr
            if solver=='enumeration':
                ss['mean_calls']=statistics.mean(x['solver_stats']['calls'] for x in rr)
            summaries.append(ss)
            write('large_bound',dict(p=ros.P,s=s,summaries=summaries,trials=rows))


def certify_lll(rows):
    """Independent exact Gram--Schmidt certificate of the LLL inequalities."""
    from fractions import Fraction as F
    orth,norms,mu=[],[],[]
    for row in rows:
        v=[F(x) for x in row]
        coefficients=[]
        for previous,norm in zip(orth,norms):
            c=sum(x*y for x,y in zip(row,previous))/norm
            coefficients.append(c)
            v=[x-c*y for x,y in zip(v,previous)]
        assert all(abs(c)<=F(1,2) for c in coefficients)
        norm=sum(x*x for x in v)
        if norms:
            assert norm >= (F(3,4)-coefficients[-1]**2)*norms[-1]
        orth.append(v)
        norms.append(norm)
        mu.append(coefficients)
    return True


def algebra_checks():
    from sympy import Matrix
    cases=[]
    for general in (False,True):
        for n,signs in ((2,[1,-1]),(4,[1,0,-1,1])):
            for s in (0,4,24):
                started=time.perf_counter()
                x=ros.plant(n,2,70000+n,s=s,signs=signs)
                if general:
                    basis,slots,pairs,meta=ros.general_embedding(x,bounded=True)
                    coefficients=[signs[i] if x.planted.indices[i]==j else 0 for i,j in slots]
                    coefficients += [signs[i]*signs[j] for i,j in pairs]
                else:
                    basis,slots,meta=ros.embedding(x,signs,bounded=True)
                    coefficients=[int(x.planted.indices[i]==j) for i,j in slots]
                coefficients += [x.planted_error,0,1]
                residue=sum(c*row[-2] for c,row in zip(coefficients,basis))
                assert residue % (meta['C']*x.p)==0
                coefficients[-2]=-residue//(meta['C']*x.p)
                v=[sum(c*row[j] for c,row in zip(coefficients,basis)) for j in range(meta['dimension'])]
                assert v[-2]==0 and v[-1]==meta['W'] and abs(v[-3])<meta['W']
                determinant=abs(int(Matrix(basis).det()))
                assert determinant==int(meta['determinant'])
                reduced=ros.exact_lll(basis)
                assert abs(int(Matrix(reduced).det()))==determinant
                assert certify_lll(reduced)
                cases.append(dict(general=general,n=n,s=s,**meta,
                    planted_vector_in_lattice=True,volume_preserved=True,lll_certificate=True,
                    wall_seconds=time.perf_counter()-started))
    boundaries=[]
    for s in (0,4,24):
        R=1<<s
        for E in (-R,-R+1,0,R-1,R):
            H=np.array([[0,E%ros.P],[E%ros.P,0]],dtype=np.int64)
            x=ros.Instance(ros.P,[np.array([0]),np.array([0])],H,0,s)
            got=ros.verify(x,ros.Witness([1,1],[0,0]))
            assert got==(abs(E)<R)
            boundaries.append(dict(s=s,error=E,accepted=got,correct=True))
    write('algebra',dict(p=ros.P,basis_trials=cases,boundary_trials=boundaries,passed=True))


def audit():
    """Recompute summaries from raw records and check the reported grid minima."""
    started=time.perf_counter()
    counts=[]

    def key(r):
        return (r['solver'],r['n'],r['ell'],r['s'],tuple(r.get('signs',[])))

    for name in ('validation','trees','signed_trees','lattice','bounded','large_bound'):
        data=read(name)
        grouped={}
        for r in data['trials']:
            assert r['status']=='measured' and r['wall_seconds']>=0
            assert not r['planted_witness_correct'] or (r['success'] and r['planted_z_correct'])
            if r['success']:
                assert r['residual'] is not None and abs(r['residual'])<(1<<r['s'])
            grouped.setdefault(key(r),[]).append(r)
        summary_count=0
        for ss in data['summaries']:
            if not ss['trials']:
                assert key(ss) not in grouped
                continue
            rr=grouped.pop(key(ss))
            assert len(rr)==ss['trials']
            assert len({r['seed'] for r in rr})==len(rr)
            for field in ('success','planted_z_correct','planted_witness_correct'):
                target='successes' if field=='success' else field
                assert sum(r[field] for r in rr)==ss[target]
            mean=statistics.mean(r['wall_seconds'] for r in rr)
            assert math.isclose(mean,ss['mean_wall_seconds'],rel_tol=1e-12,abs_tol=1e-12)
            summary_count+=1
        assert not grouped
        if 'thresholds' in data:
            for t in data['thresholds']:
                rows=[r for r in data['summaries'] if r['n']==t['n'] and
                      (name=='signed_trees' or r['solver']==t['solver'])]
                assert t['ell']==min(r['ell'] for r in rows if r['successes']*2>=r['trials'])
        counts.append(dict(dataset=name,raw_trials=len(data['trials']),checked_summaries=summary_count))
    gates=read('validation')['summaries']
    assert all(r['trials']==20 and r['successes']>=19 and r['gate_pass'] for r in gates)
    bound=read('bounded')
    for c in bound['curves']:
        if c.get('status') in ('dimension_cap','not_run_large_error_set'):
            assert c['threshold_ell'] is None and c['extra_list_bits'] is None
            continue
        points=[r for r in bound['summaries'] if r['solver']==c['solver'] and r['n']==c['n']
                and r['s']==c['s'] and r['trials'] and r['successes']*2>=r['trials']]
        assert c['threshold_ell']==min((r['ell'] for r in points),default=None)
        baseline=next(r['threshold_ell'] for r in bound['curves']
                      if r['solver']==c['solver'] and r['n']==c['n'] and r['s']==0)
        extra=None if baseline is None or c['threshold_ell'] is None else c['threshold_ell']-baseline
        assert c['extra_list_bits']==extra
    write('audit',dict(passed=True,datasets=counts,gate_count=len(gates),
                      wall_seconds=time.perf_counter()-started))


def report():
    validation,tree_data,lat,bound,threshold = [read(name) for name in
        ('validation','trees','lattice','bounded','threshold')]
    signed=read('signed_trees')
    lines=[
        '# Planted sum measurements', '',
        f'Computed largest 57-bit prime: **{ros.P}**. Deterministic primality tests also reject every larger odd integer below 2^57.', '',
        'These experiments do **not** confirm the two proposed bounded-target threshold claims. '
        'The supplied tree returns exact modular equality. Its low-bit filters do not provide an output-error tolerance. '
        'An interval target admits every exact-T solution, so valid-solution success and planted-witness recovery are different measurements. '
        'The enumeration/brute-force comparison also needs a specified cost per candidate; equal-cost enumeration of a square-root-sized set is cheaper than enumeration of the whole field.', '',
        '## Method and limits', '',
        '* Lists are independent uniform residues stored as signed 64-bit arrays. Ordinary sum planting changes one selected list entry. Off-set planting chooses list entries first, then fixes one symmetric off-diagonal matrix entry. '
        'The diagonal is zero. Default planted signs are all +1; an additional tree audit plants alternating signs while the solver still searches all +1. '
        'Seeds, individual outcomes, residuals, tree statistics, and lattice basis parameters are in the JSON files.',
        '* The fixed-pattern tree computes Q(z) and solves sum z_i*f_i = T-Q(z). This exactly accounts for every quadratic term for that pattern; no pair term is dropped. '
        'It searches a valid subset of the off-set problem. It is not an exhaustive reduction covering all unknown signs. '
        'For variable signs, merging arbitrary independent quadratic contributions would require enforcing their shared signs.',
        '* The general lattice includes signed list-choice coordinates x_ij and product coordinates y_ih. '
        'Decoding requires at most one nonzero x per list, z_i=sum_j x_ij, and y_ih=z_i*z_h. '
        'These nonlinear constraints are checked after reduction. The fixed lattice instead fixes the public signs and uses differences from entry zero. '
        'The pattern lattice enumerates sign/support patterns and charges every reduction to its runtime.',
        '* Every returned result passes an independent modular verifier. Solvers receive no planted choices. '
        '“z correct” counts exact equality with the planted sign vector; “witness” additionally requires all active list indices. '
        'For ordinary sums, the sign vector is fixed by definition. Finding another valid witness is a success.',
        '* Each threshold row uses 10 trials. A passing threshold means at least 5/10 on the tested powers-of-two grid; '
        'it is not a certified population median or a minimum over arbitrary integer sizes. JSON summaries include Wilson 95% intervals. '
        'The 20-trial dense reliability gates are distinct from these deliberately lower-success threshold experiments.',
        '* Times are measured solver wall seconds, including LLL import/fallback and candidate decoding, excluding instance generation. '
        'They are means with three worker processes per stage and numerical library threads set to one; overlapping stages used at most six workers. '
        'LLL uses the installed exact-domain implementation, with an exact rational implementation after its internal assertion fails. '
        'A chosen dimension cap of 66 bounds this experiment; excluded jobs have no measured success or time.',
        '* “Not run” and “dimension cap” are missing measurements, never failures. The full requested lattice curves at the tree list sizes are **not measured**: '
        'these explicit embeddings have tens of thousands to millions of coordinates. No scalable lattice result is inferred from the small-list measurements.', '',
        '## Reliability gates', '',
        '| Solver | n | ℓ | s | Success | Mean seconds | z correct | Witness | Gate |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---|']
    for r in validation['summaries']:
        N=r['trials']
        label=r['solver']+(' (mixed planting)' if 'signs' in r else '')
        lines.append(f"| {label} | {r['n']} | {r['ell']} | {r['s']} | {r['successes']}/{N} | {r['mean_wall_seconds']:.6f} | {r['planted_z_correct']}/{N} | {r['planted_witness_correct']}/{N} | {'pass' if r['gate_pass'] else 'FAIL'} |")
    checked=read('audit')
    raw_count=sum(r['raw_trials'] for r in checked['datasets'])
    summary_count=sum(r['checked_summaries'] for r in checked['datasets'])
    lines += ['', f"Independent exhaustive agreement: {len(validation['exhaustive_checks'])}/{len(validation['exhaustive_checks'])} planted cases with two or four lists, size four; "
              f"{len(validation['determinant_checks'])} exact determinant/volume checks. Strict verifier rejection cases are exercised in `bench.py validate`. "
              f"The data audit recomputed {summary_count} summaries from {raw_count} raw solver trial records and checked the reported grid minima.", '',
              '## Tree thresholds', '',
              'The formula and constant factors below are **derived comparisons**, not measured timings: N₀ = p^(1/(1+log₂ n)); factor = measured passing grid size / N₀.', '',
              '| Solver | n | ℓ | Size | Success | Formula N₀ | Factor |',
              '|---|---:|---:|---:|---:|---:|---:|']
    for r in tree_data['thresholds']+signed['thresholds']:
        lines.append(f"| {r['solver']} | {r['n']} | {r['ell']} | {r['size']} | {r['successes']}/{r['trials']} | {r['formula_size']:.3f} | {r['constant_factor']:.4f} |")
    all_summaries=tree_data['summaries']+signed['summaries']+lat['summaries']+bound['summaries']
    solver_names=['ksum_tree','ros_tree','fixed_lattice','general_lattice','pattern_lattice',
                  'plain','enumeration','fixed_bounded_lattice','general_bounded_lattice']
    for solver in solver_names:
        lines += ['', f'## Solver: {solver}', '',
                  '| n | ℓ | s | Success | Mean seconds | z correct | Witness | Notes |',
                  '|---:|---:|---:|---:|---:|---:|---:|---|']
        for r in all_summaries:
            if r['solver']!=solver:
                continue
            if not r['trials']:
                note=r['status']
                if 'dimension' in r: note+=f"; d={r['dimension']}"
                lines.append(f"| {r['n']} | {r['ell']} | {r['s']} | unmeasured (0 trials) | — | — | — | {note} |")
                continue
            N=r['trials']
            notes=[]
            if 'dimension' in r: notes.append(f"d={r['dimension']}")
            if 'signs' in r: notes.append(f"planted signs {r['signs']}")
            if 'mean_calls' in r: notes.append(f"mean calls {r['mean_calls']:.2f} ({N} trials)")
            lines.append(f"| {r['n']} | {r['ell']} | {r['s']} | {r['successes']}/{N} | {r['mean_wall_seconds']:.6f} | {r['planted_z_correct']}/{N} | {r['planted_witness_correct']}/{N} | {'; '.join(notes)} |")
    lines += ['', '## Lattice basis and recovery', '',
        'For the fixed-pattern basis, D = Σ(|L_i|−1) over active lists. For the general basis, D = Σ|L_i| + n(n−1)/2. '
        'The unbounded square basis has dimension D+2 and absolute determinant pC. '
        'For the bounded basis, W=2^s, C=8(D+3)W, dimension D+3, and absolute determinant p·C·W^(D+1). '
        'The item/product coordinates and target-embedding coordinate have weight W; the error coordinate has weight 1, giving relative weight 1/2^s. '
        'Item rows contain W on the diagonal and C times the modular coefficient in the residue column. '
        'The modulus row has Cp in that column, the target row has −Ct and final coordinate W, and the optional error row has coordinate 1 and residue −C. '
        'The determinant follows by expansion along the diagonal and embedding columns. Exact integers for every measured basis are in the JSON records.', '']
    for solver in ('fixed_lattice','general_lattice'):
        passed=[r for r in lat['summaries'] if r['solver']==solver and r.get('trials') and
                'signs' not in r and r['successes']*2>=r['trials']]
        if passed:
            r=min(passed,key=lambda r:(r['n'],r['ell']))
            lines.append(f"* {solver}: minimum tested planted setting n={r['n']}, size={r['size']} (ℓ={r['ell']}), "
                         f"{r['successes']}/{r['trials']}, mean {r['mean_wall_seconds']:.6f} s, dimension {r['dimension']}, determinant {r['determinant']}.")
    algebra=read('algebra')
    lines += ['', f"Independent algebra checks: {len(algebra['basis_trials'])}/{len(algebra['basis_trials'])} bases preserve volume, satisfy exact LLL inequalities, and contain the planted vector; "
              f"{len(algebra['boundary_trials'])}/{len(algebra['boundary_trials'])} strict-error boundary cases pass.", '',
              'Size one is a degenerate planted case: fixing H makes the only list selection solve the public full-support pattern. '
              'The first nontrivial list size is two; its measurements are listed separately. '
              'No claim about a hard arbitrary-sign distribution follows from all-positive planting. Mixed-sign/sparse-support audits appear in the solver tables.', '',
              '## Bounded-target list-size curve', '',
              'Extra list bits are differences between observed passing powers of two and the same solver/n baseline at s=0. Measured points use 10 trials; exclusions use zero. '
              'A lattice point at ℓ=1 is the lower tested grid boundary, not an optimized list-size threshold. '
              'Enumeration was measured at the Task-2 sizes for s≤8, with the entire signed error set allowed, and stops on any verified solution. '
              'Enumeration thresholds for s≤8 use a grid extending two or three powers below the Task-2 size. For larger s their curve is unmeasured. '
              'Lattice curves below use small lists; the requested tree-sized lattice curves remain resource exclusions.', '',
              '| Solver | n | s | Passing ℓ | Extra list bits vs s=0 | Trials at each tested size |',
              '|---|---:|---:|---:|---:|---:|']
    for c in bound['curves']:
        N=0 if c.get('status') in ('dimension_cap','not_run_large_error_set') else 10
        point=c['threshold_ell'] if c['threshold_ell'] is not None else ('unmeasured' if not N else 'no passing measured point')
        lines.append(f"| {c['solver']} | {c['n']} | {c['s']} | {point} | {c['extra_list_bits'] if c['extra_list_bits'] is not None else 'unmeasured'} | {N} |")
    lines += ['', '## Threshold checks', '',
              'Direct measured counterexamples at the 57-bit prime use the unchanged exact tree:', '',
              '| Case | s | Planted E | Valid solution | Planted witness | Seconds | Trials |',
              '|---|---:|---:|---:|---:|---:|---:|']
    for r in threshold['diagnostics']:
        lines.append(f"| {r['case']} | {r['s']} | {r['planted_error']} | {int(r['success'])}/1 | {int(r['planted_witness_correct'])}/1 | {r['wall_seconds']:.6f} | 1 |")
    lines += ['', 'A nonzero error of one can fail despite being far below p^(1/3); even an exact planted sum can be removed by intermediate filters. '
              'Conversely a large-error planted instance can yield another exact-T witness. These are executable counterexamples, not estimates from random success rates. '
              'The formula p^(1/(1+log₂ n)) is a list-size scale for this family of trees, not a resolution in the target residue.', '',
              'The following complete scans use the same equality predicate per candidate. They measure enumeration-domain cost on smaller primes, '
              'not a universal comparison between unspecified solvers. Every row has five timing trials:', '',
              '| p | s=ceil(log₂ sqrt(p)) | Error candidates | Whole-field candidates | Mean error-scan seconds | Mean field-scan seconds | Trials each |',
              '|---:|---:|---:|---:|---:|---:|---:|']
    for p in sorted({r['p'] for r in threshold['trials']}):
        a=[r for r in threshold['trials'] if r['p']==p and r['kind']=='bounded_errors']
        b=[r for r in threshold['trials'] if r['p']==p and r['kind']=='all_residues']
        lines.append(f"| {p} | {a[0]['s']} | {a[0]['iterations']} | {b[0]['iterations']} | {statistics.mean(r['wall_seconds'] for r in a):.6f} | {statistics.mean(r['wall_seconds'] for r in b):.6f} | {len(a)} |")
    s=threshold['sqrt_boundary_s']
    lines += ['', f'At the 57-bit prime the first integer s with 2^s≥sqrt(p) is {s}. '
              f'The strict signed interval then has {(1<<(s+1))-1} residues, compared with p={ros.P}. '
              'These are derived exact counts, not timed full-size scans. '
              'Enumeration takes (2^(s+1)−1) times the per-target solving cost in the worst case. '
              'A crossover with a brute-force method of cost B(p) requires that per-target cost and B(p); it cannot be deduced from 2^s≥sqrt(p) alone. '
              'The supplied assertion is therefore not a valid general threshold.', '',
              'Measured early-exit searches at the actual 57-bit prime and s=29 (10 trials each):', '',
              '| Solver | n | ℓ | s | Success | Mean seconds | z correct | Witness | Mean target calls |',
              '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for r in read('large_bound')['summaries']:
        N=r['trials']
        lines.append(f"| {r['solver']} | {r['n']} | {r['ell']} | {r['s']} | {r['successes']}/{N} | {r['mean_wall_seconds']:.6f} | {r['planted_z_correct']}/{N} | {r['planted_witness_correct']}/{N} | {r.get('mean_calls',1):.2f} |")
    lines += ['', 'These searches stop at any valid interval solution. A large error set does not force exhaustive enumeration when exact-target solutions already exist. '
              'They do not measure full-field brute force or recovery of a particular large-error planted witness.', '',
              '## Reproduce', '', 'Use the requested interpreter from the repository root:', '', '```sh',
              'OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /home/sdancer/neo/.venv/bin/python bench.py all --workers 3',
              '```', '',
              'Stages can also be run separately: `validate`, `algebra`, `trees`, `signed-trees`, `lattice`, `bounded`, `threshold`, `large-bound`, `audit`, `report`. '
              'The report reads the recorded JSON and does not rerun experiments. All measurements are toy planted-instance results.']
    (Path(__file__).resolve().parent/'RESULTS.md').write_text('\n'.join(lines)+'\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['validate','calibrate-small','algebra','trees','signed-trees','lattice','bounded','threshold','large-bound','audit','report','all'])
    parser.add_argument('--workers',type=int,default=3)
    args=parser.parse_args()
    if not 1<=args.workers<=6:
        parser.error('workers must be between one and six')
    runner=Runner(args.workers)
    try:
        if args.stage in ('validate','all'): validate(runner)
        if args.stage=='calibrate-small': calibrate_small(runner)
        if args.stage in ('algebra','all'): algebra_checks()
        if args.stage in ('trees','all'): trees(runner)
        if args.stage in ('signed-trees','all'): signed_trees(runner)
        if args.stage in ('lattice','all'): lattices(runner)
        if args.stage in ('bounded','all'): bounded_runs(runner)
        if args.stage in ('threshold','all'): threshold_check()
        if args.stage in ('large-bound','all'): large_bound(runner)
        if args.stage in ('audit','all'): audit()
        if args.stage in ('report','all'): report()
    finally:
        runner.close()


if __name__=='__main__':
    main()
