"""Bounded incremental CNF search, with durable per-query checkpoints.

Cadical195 + an incremental totalizer. Each UNSAT weight query proves a
lower bound for this CNF only. A killed/unfinished query proves nothing.
"""
import argparse
import hashlib
import json
import multiprocessing as mp
from pathlib import Path
import resource
import time

from pysat.card import ITotalizer
from pysat.solvers import Solver
from encode import DifferenceModel


def save(path, obj):
    path = Path(path)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(obj, indent=2) + '\n')
    tmp.replace(path)


def key(R,b,layout,control=None):
    return f'R{R}_b{b}_{layout}' + (f'_{control}' if control else '')


def worker(path, R, b, layout, control=None):
    t = time.monotonic()
    rec = dict(R=R,b=b,layout=layout,control=control,status='running',lower_bound=0,
               witness=None,queries=[],model='independent_xor_differences')
    def checkpoint(phase):
        rec.update(phase=phase,wall_seconds=time.monotonic()-t,cpu_seconds=time.process_time())
        save(path,rec)
    m = DifferenceModel(R,b,layout,control)
    digest = hashlib.sha256(json.dumps(m.clauses,separators=(',',':')).encode()).hexdigest()
    if Path(path).exists():
        old = json.loads(Path(path).read_text())
        if old.get('cnf_sha256') == digest:
            for field in ('witness','lower_bound','queries'):
                if field in old: rec[field] = old[field]
            if old.get('status') in ('optimal','unsat'):
                rec.update(status=old['status'],cnf_sha256=digest)
                checkpoint('reused completed proof'); return
    rec['cnf_sha256'] = digest
    rec.update(variables=m.nv,clauses=len(m.clauses),weight_positions=len(m.weights))
    offset = m.weights.count(1)
    lits = [v for v in m.weights if abs(v) != 1]
    rec['lower_bound'] = max(rec['lower_bound'] or 0, offset)
    checkpoint('unbounded feasibility' if not rec['witness'] else 'resuming bounds')
    with Solver(name='cadical195', bootstrap_with=m.clauses) as solver:
        if not rec['witness']:
            ts = time.monotonic()
            sat = solver.solve()
            rec['queries'].append(dict(bound=None,sat=sat,seconds=time.monotonic()-ts))
            if not sat:
                rec.update(status='unsat',lower_bound=None)
                checkpoint('done'); return
            rec['witness'] = m.witness(solver.get_model())
            checkpoint('initial witness')
        if rec['witness']['weight'] == offset:
            rec.update(status='optimal'); checkpoint('done'); return
        # Start with small bounds to obtain useful lower bounds promptly.
        # Increase the totalizer only when a larger upper bound is queried.
        tot = None
        limit = 32 if rec['lower_bound'] < 33 else (rec['lower_bound']+rec['witness']['weight']-1)//2
        while rec['lower_bound'] < rec['witness']['weight']:
            lb, ub = rec['lower_bound'], rec['witness']['weight']
            bound = min(ub-1, max(lb, limit))
            relative = bound-offset
            if tot is None:
                tot = ITotalizer(lits=lits,ubound=relative,top_id=m.nv)
                solver.append_formula(tot.cnf.clauses)
            elif relative >= len(tot.rhs):
                tot.increase(ubound=relative)
                solver.append_formula(tot.cnf.clauses[-tot.nof_new:])
            checkpoint(f'weight <= {bound}')
            ts = time.monotonic()
            sat = solver.solve(assumptions=[-tot.rhs[relative]])
            rec['queries'].append(dict(bound=bound,sat=sat,seconds=time.monotonic()-ts))
            if sat:
                witness = m.witness(solver.get_model())
                assert witness['weight'] <= bound
                rec['witness'] = witness
                limit = (rec['lower_bound']+witness['weight']-1)//2
            else:
                rec['lower_bound'] = bound+1
                limit = max(2*bound,bound+1)
            checkpoint('query completed')
        if tot is not None: tot.delete()
        rec['status'] = 'optimal'
        checkpoint('done')


def run_cell(R,b,layout,seconds=1200,control=None,directory='cells'):
    directory = Path(directory)
    directory.mkdir(exist_ok=True)
    path = directory / (key(R,b,layout,control)+'.json')
    old = json.loads(path.read_text()) if path.exists() else {}
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    t = time.monotonic()
    p = mp.get_context('fork').Process(target=worker,args=(str(path),R,b,layout,control))
    p.start()
    p.join(seconds)
    timeout = p.is_alive()
    if timeout:
        p.terminate(); p.join(5)
        if p.is_alive(): p.kill(); p.join()
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    rec = json.loads(path.read_text()) if path.exists() else {}
    elapsed = time.monotonic()-t
    cpu = (after.ru_utime+after.ru_stime)-(before.ru_utime+before.ru_stime)
    rec.update(wall_seconds=elapsed+old.get('wall_seconds',0),
               cpu_seconds=cpu+old.get('cpu_seconds',0),
               budget_seconds=seconds+old.get('budget_seconds',0),exitcode=p.exitcode)
    if timeout: rec['status'] = 'timeout'
    elif p.exitcode: rec['status'] = 'error'
    save(path,rec)
    return rec


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--R',type=int,default=8)
    ap.add_argument('--b',type=int,default=0)
    ap.add_argument('--layout',choices=['V1','V2'],default='V1')
    ap.add_argument('--control',choices=['same_block','zero_input','last_word'])
    ap.add_argument('--seconds',type=float,default=1200)
    args=vars(ap.parse_args())
    rec=run_cell(**args)
    print(json.dumps({k:v for k,v in rec.items() if k not in ('witness','queries')},indent=2))
    if rec.get('witness'): print('witness weight',rec['witness']['weight'])
