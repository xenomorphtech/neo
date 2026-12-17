"""Reproducible, resumable driver. Run with nohup and inspect progress.log."""
import argparse
import json
import os
import pathlib
import time
import math
import hashlib
import subprocess
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '8'
if hasattr(os,'sched_getaffinity'):
    os.sched_setaffinity(0,sorted(os.sched_getaffinity(0))[:8])
import funcgraph as fg

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / 'results'

def save(name, data):
    OUT.mkdir(exist_ok=True)
    path = OUT / (name+'.json')
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, indent=2)+'\n')
    tmp.replace(path)

def job(mode,u,R,block='padding',constants='default',seed=20261216,starts=4096,cap=10000000):
    name = f'{mode}-u{u}-r{R}-{block}-{constants}-s{seed}-n{starts}'
    if (OUT/(name+'.json')).exists() and json.loads((OUT/(name+'.json')).read_text()).get('schema_version') == 3:
        print('cached', name, flush=True)
        return
    print(time.strftime('%H:%M:%S'), 'start',name,flush=True)
    data = fg.measure(mode,u,R,block,constants,seed,starts,cap)
    save(name,data)
    print(time.strftime('%H:%M:%S'),'done',name,round(data['seconds'],2),flush=True)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('phase',choices=['all','u3','u4','u5','benchmark','validate','laws','report','audit'])
    args = p.parse_args()
    os.environ['OMP_NUM_THREADS'] = '8'
    OUT.mkdir(exist_ok=True)
    if args.phase == 'all':
        test=subprocess.run([os.sys.executable,str(ROOT/'arxw.py'),'--selftest'],text=True,capture_output=True,check=True)
        (ROOT/'selftest.log').write_text(test.stdout+test.stderr)
        assert test.stdout.rstrip().endswith('OK')
    if args.phase in ('all','validate'):
        save('validation',fg.validate())
    if args.phase in ('all','u3'):
        for block in ('padding','zero','random'):
            job('table',3,1,block)
        for block in ('padding','zero','random'):
            for R in (8,16,24,32,48,64):
                job('table',3,R,block)
            for constants in ('zero','random'):
                job('table',3,64,block,constants)
        for seed in (101,202,303):
            job('random-table',3,0,seed=seed)
    if args.phase in ('all','benchmark'):
        job('walk',5,64,starts=8)
    if args.phase in ('all','u4'):
        for block in ('padding','zero','random'):
            for R in (16,32,64):
                job('walk',4,R,block)
        for seed in (101,202,303):
            job('random-walk',4,0,seed=seed)
    if args.phase in ('all','u5'):
        for block in ('padding','zero','random'):
            job('walk',5,64,block,starts=1024)
    if args.phase == 'laws':
        laws()
    if args.phase == 'audit':
        audit()
    if args.phase == 'report':
        report()
    if args.phase == 'all':
        laws()
        audit()
        report()

def laws():
    data={str(u):fg.mapping_law(1<<(8*u),u==3) for u in (3,4,5)}
    data['indegree_u3']=fg.indegree_law(1<<24)
    save('laws',data)

def load_measurements():
    return [(p,json.loads(p.read_text())) for p in sorted(OUT.glob('*.json'))
            if p.name.startswith(('table-','random-table-','walk-','random-walk-'))]

def audit():
    rows=load_measurements()
    count=0
    accounting_checks=0
    for path,d in rows:
        if d['mode'] in ('walk','random-walk'):
            for s in d['samples']:
                if s['cycle_length']:
                    detection=(1 << (max(s['tail']+1,s['cycle_length'])-1).bit_length())-1+s['cycle_length']
                    assert s['evaluations']==detection+2*s['tail']+2*s['cycle_length']
                    assert s['rho']==s['tail']+s['cycle_length']
                    assert s['exceeded_cap']==int(s['rho']>d['cap_distinct_orbit_states'])
                    accounting_checks+=1
        if d['mode'] not in ('table','random-table'):
            continue
        N=d['N']
        assert sum(d['indegree_histogram'])==N
        assert sum(k*v for k,v in enumerate(d['indegree_histogram']))==N
        assert sum(c[1] for c in d['cycles'])==d['cyclic_nodes']
        assert sum(c[2] for c in d['cycles'])==N
        assert len(d['cycles'])==d['connected_components']==d['number_cycles']
        assert d['longest_cycle']==max(c[1] for c in d['cycles'])
        assert d['mean_tail']==d['tail_sum']/N
        if d['mode']=='table':
            a,b,*_=fg.parameters(d['u'],d['block'],d['constants'])
            x,y,z=d['collision_witness']
            def F(x):
                return sum(v<<(j*a.u) for j,v in enumerate(a.compress([(x>>(j*a.u))&a.mask for j in range(8)],b,d['R'])))
            assert x!=y and F(x)==F(y)==z
            count+=1
    checked=0
    for R in (1,8,16,64):
        path,d=next((p,d) for p,d in rows if d['mode']=='table' and d['R']==R and d['block']=='padding' and d['constants']=='default')
        sampled=fg.measure('walk',3,R,starts=128)
        for actual,expected in zip(sampled['samples'],d['samples']):
            for key in ('start','tail','cycle_length','cycle_id','rho'):
                assert actual[key]==expected[key],(R,key,actual,expected)
            checked+=1
        save(f'audit-brent-u3-r{R}',sampled)
    # Independently enumerate all small maps to check the tail-moment derivation.
    import itertools
    small=[]
    for N in range(1,6):
        means=[];cycle_means=[];cyclic=[];numbers=[];longest=[]
        for f in itertools.product(range(N),repeat=N):
            ts=[];ls=[];cycles=set()
            for start in range(N):
                path=[];seen={};v=start
                while v not in seen:
                    seen[v]=len(path);path.append(v);v=f[v]
                t=seen[v];c=path[t:];ts.append(t);ls.append(len(c));cycles.add(tuple(sorted(c)))
            means.append(sum(ts)/N);cycle_means.append(sum(ls)/N)
            cyclic.append(sum(map(len,cycles)));numbers.append(len(cycles));longest.append(max(map(len,cycles)))
        law=fg.mapping_law(N,True)
        import numpy as np
        for key,values in [('mean_tail',means),('mean_reached_cycle',cycle_means),('cyclic_nodes',cyclic),('number_cycles',numbers),('longest_cycle',longest)]:
            assert abs(np.mean(values)-law[key]['expectation'])<1e-10,(N,key)
            assert abs(np.std(values)-law[key]['sd'])<1e-10,(N,key,np.std(values),law[key])
        small.append({'N':N,'maps':N**N,'status':'OK'})
    save('audit',{'table_invariants':'OK','scalar_collision_witnesses_checked':count,
                  'resolved_walk_evaluation_counts_checked':accounting_checks,
                  'brent_starts_matched_to_exhaustive_graph':checked,'small_mapping_moment_checks':small})

def report():
    from collections import Counter
    laws_data=json.loads((OUT/'laws.json').read_text())
    rows=load_measurements()
    records=[d for _,d in rows]
    for block in ('padding','zero','random'):
        for R in (8,16,24,32,48,64):
            assert any(d['mode']=='table' and d['R']==R and d['block']==block and d['constants']=='default' for d in records)
        for control in ('zero','random'):
            assert any(d['mode']=='table' and d['R']==64 and d['block']==block and d['constants']==control for d in records)
        for R in (16,32,64):
            assert any(d['mode']=='walk' and d['u']==4 and d['R']==R and d['block']==block and len(d['samples'])==4096 for d in records)
        assert any(d['mode']=='walk' and d['u']==5 and d['R']==64 and d['block']==block and len(d['samples'])==1024 for d in records)
    for seed in (101,202,303):
        assert any(d['mode']=='random-table' and d['seed']==seed and d['sample_seed']==seed^0x91e10da5c79e7b1d for d in records)
        assert any(d['mode']=='random-walk' and d['u']==4 and d['seed']==seed and len(d['samples'])==4096 for d in records)
    summary={}
    table=[]
    walks=[]
    for path,d in rows:
        law=laws_data[str(d['u'])]
        entry={'file':path.name,'u':d['u'],'R':d['R'],'block':d['block'],
               'constants':d['constants'],'mode':d['mode'],'seed':d['seed']}
        if d['mode'] in ('table','random-table'):
            entry['statistics']={}
            for k in ('cyclic_nodes','number_cycles','longest_cycle','mean_tail','connected_components'):
                mean,sd=law[k]['expectation'],law[k]['sd']
                entry['statistics'][k]={'observed':d[k],'expectation':mean,'sd':sd,'z':(d[k]-mean)/sd}
            hist=d['indegree_histogram']
            entry['indegree']=[dict(v,observed=hist[v['degree']] if v['degree']<len(hist) else 0,
                                   z=((hist[v['degree']] if v['degree']<len(hist) else 0)-v['expectation'])/v['sd'])
                               for v in laws_data['indegree_u3']]
            table.append((path,d,entry))
        entry['sampling']=fg.summarize_samples(d,law)
        if d['mode'] in ('walk','random-walk'):
            walks.append((path,d,entry))
        summary[path.name]=entry
    save('summary',summary)
    validation=json.loads((OUT/'validation.json').read_text())
    if (ROOT/'selftest.log').exists():
        validation['reference_selftest_stdout']=(ROOT/'selftest.log').read_text()
    assert 'reference_selftest_stdout' in validation, 'Run the reference self-test first'
    validation['reference_selftest_status']='OK' if validation['reference_selftest_stdout'].rstrip().endswith('OK') else 'FAILED'
    assert validation['reference_selftest_status']=='OK'
    save('validation',validation)
    save('provenance',{'parameters_source':'arxw.py','scale':'floor','block_seed':20261216,
          'random_constant_seed':20261217,'start_seed':20261216,'reference_seeds':[101,202,303],
          'table_reference_start_seed_rule':'map seed XOR 0x91e10da5c79e7b1d',
          'lazy_reference_output_seed_rule':'map seed XOR 0x7adf3219',
          'cpu_affinity':sorted(os.sched_getaffinity(0)),
          'source_sha256':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ('arxw.py','WIDTH.md','funcgraph.py','run.py')},
          'compiler_version':subprocess.check_output(['g++','-dumpfullversion'],text=True).strip(),
          'recorded_measurement_seconds':sum(d['seconds'] for _,d in rows)})
    def fmt(x):
        return f'{x:,.3f}' if isinstance(x,float) else f'{x:,}'
    def zcell(entry,key):
        v=entry['statistics'][key]
        return f'{fmt(v["observed"])} ({v["z"]:+.2f})'
    lines=[
      '# Functional-graph measurements', '',
      'The reference self-test printed `OK`; its absent optional width-32 comparison was skipped. '
      'All requested width-three enumerations, width-four samples, width-five samples, and constant controls are complete. '
      'Raw files contain seeds, blocks, constants, timing, and every sampled start; `results/summary.json` contains all comparisons.','',
      'The native implementation adds feedforward explicitly and is checked against `ARX.compress`; '
      'the supplied `compress_batch` returns the round state.','',
      'Packing is little-word order: state integer `x = sum(S[j] << (u*j), j=0..7)`. '
      'The default block is exactly `ARX(u).PAD`, with its top bit in word zero; the last word is reduced modulo the word modulus. '
      'Random blocks use seed 20261216, replacement constants use seed 20261217, and starts use seed 20261216. '
      'Every width-four parameter combination uses 4,096 starts; width five uses 1,024 starts per block for all three blocks.','',
      'Uniform reference maps use seeds 101, 202, and 303. '
      'Their width-three start streams use map seed XOR `0x91e10da5c79e7b1d`, independently of table generation. '
      'For the width-four lazy references, starts use the map seed and output assignment uses map seed XOR `0x7adf3219`.','',
      '## Reference law and derivation','',
      'Let T=ze^T be the exponential generating function of rooted labelled trees. '
      'The mapping decomposition gives F(z)=exp(sum(T^j/j,j>=1))=1/(1-T). '
      'Marking cyclic vertices gives F(z,v)=1/(1-vT). '
      'Applying Lagrange inversion gives q_m=(N)_m/N^m, p_m=P(M=m)=m q_m/N=q_m-q_(m+1). '
      'Here M is the number of cyclic vertices, and conditional on M=m the cyclic restriction is a uniform permutation on m vertices. '
      'These are the starting formulas of [Flajolet–Odlyzko, Random Mapping Statistics](https://www-users.cse.umn.edu/~odlyzko/doc/arch/random.mappings.pdf).','',
      'Consequently E[M]=sum(m p_m)=sum(q_m), E[M^2]=sum(m^2 p_m); '
      'E[C]=sum(p_m H_m) and E[C^2]=sum(p_m (H_m^2+H_m-H_m^(2))). '
      'C is also exactly the number of weakly connected components. '
      'Thus E[M]~sqrt(pi N/2), Var(M)~(2-pi/2)N, '
      'and E[C]~(log(2N)+gamma)/2.','',
      'For a permutation on m vertices, define a_n(k)=[z^n]exp(sum(z^j/j,j=1..k)). '
      'Then P(L_max<=k | M=m)=a_m(k); a_0..a_k=1 and '
      'a_n(k)=a_(n-1)(k)-a_(n-k-1)(k)/n for n>k. '
      'The exact mapping moments are E[L_max]=sum(k>=0)(1-sum(p_m a_m(k))) and '
      'E[L_max^2]=sum(k>=0)(2k+1)(1-sum(p_m a_m(k))). '
      'The width-three values below evaluate these finite-N formulas, truncating M at 12 sqrt(N); '
      'the discarded mass is below exp(-71), with ordinary floating-point rounding remaining.','',
      'For the asymptotic constants put E1(x)=integral(x..infinity) exp(-t)/t dt and '
      'g_r=(1/r!) integral(0..infinity) x^(r-1) exp(-x-E1(x)) dx. '
      'The [Shepp–Lloyd permutation moments](https://faculty.wharton.upenn.edu/wp-content/uploads/2012/04/Ordered-cycle-lengths-in-a-random-permutation.pdf) '
      'give E[L_perm^r]~g_r N^r. '
      'Mixing with M/sqrt(N) tending to a Rayleigh variable gives '
      'E[L_max]~g_1 sqrt(pi N/2)=0.78248160099 sqrt(N) and E[L_max^2]~2 g_2 N.','',
      'A random-start orbit has rho=mu+lambda with P(rho=m)=p_m and '
      'mu uniform on {0,...,m-1} conditional on rho=m. '
      'Thus E[mu]=(E[M]-1)/2, E[lambda]=(E[M]+1)/2, '
      'E[mu^2]=(2E[M^2]-3E[M]+1)/6, and '
      'E[lambda^2]=(2E[M^2]+3E[M]+1)/6. '
      'Both means are asymptotic to sqrt(pi N/8); sqrt(N) is their scale, rather than their mean.','',
      'The limiting individual-point CDF for either mu/sqrt(N) or lambda/sqrt(N) is '
      'G(x)=1-exp(-x^2/2)+x sqrt(pi/2) erfc(x/sqrt(2)), x>=0. '
      'The summary JSON reports each empirical distribution’s maximum distance from this CDF, '
      'as a descriptive quantity without an independence-based significance test.','',
      'To obtain the variance of a graph-wide mean, mark the sum D of all tail lengths. '
      'A depth-marked rooted tree satisfies T(z,v)=z exp(T(zv,v)). '
      'Differentiation at v=1 gives generating functions '
      'F_D=T^2/(1-T)^4 and F_D(D-1)=(7T^3-T^4+T^5)/(1-T)^7. '
      'For Q, the sum of reached cycle lengths over all starts, the corresponding functions are '
      'F_Q=T/(1-T)^4 and F_Q(Q-1)=(9T^2-T^3+T^4)/(1-T)^7. '
      'For any G(T)=sum a_m T^m with zero constant, Lagrange inversion yields '
      '(N!/N^N)[z^N]G(T)=sum a_m p_m. '
      'We evaluate those coefficient sums, add the first factorial moment to the second, and divide by N^2. '
      'In particular Var(D/N)~(7/15-pi/8)N and Var(Q/N)~(3/5-pi/8)N.','',
      'For k independent uniform starts on one random map, '
      'Var(sample mean)=Var(graph mean)+(Var(point statistic)-Var(graph mean))/k. '
      'This ensemble variance is used for the sampled-mean z-scores. '
      'It retains variation between maps; repeated starts do not provide independent random-map replications. '
      'All z-scores are descriptive standardized differences, with no normality or multiple-comparison claim.','',
      'For in-degree counts D_j, p_j=binom(N,j) N^(-j)(1-1/N)^(N-j) and '
      'p_jj=(N)_(2j)/(j!^2 N^(2j)) (1-2/N)^(N-2j). '
      'E[D_j]=N p_j and Var(D_j)=N p_j(1-p_j)+N(N-1)(p_jj-p_j^2). '
      'These are the exact occupancy formulas: vertex degrees are independent Poisson(1) variables '
      'conditioned on their sum being N, with individual marginal Binomial(N,1/N).','',
      '| u | Statistic | Expectation | Standard deviation |','|---:|---|---:|---:|']
    for u in (3,4,5):
        law=laws_data[str(u)]
        for key in ('cyclic_nodes','number_cycles','longest_cycle','mean_tail','mean_reached_cycle','point_tail','point_cycle'):
            v=law[key]
            label=key+(' (asymptotic)' if key=='longest_cycle' and u>3 else '')
            lines.append(f'| {u} | {label} | {fmt(v["expectation"])} | {fmt(v["sd"])} |')
    lines += ['', '## Exhaustive width three','',
      'Each cell below is `observed (z)`, with the expectations and standard deviations above. '
      'All rows have N=16,777,216; cycles equal connected components. '
      'Cycle and histogram data are complete in the linked raw files.','',
      '| u | R | Block | Constants / reference seed | Cyclic nodes | Cycles = components | Longest cycle | Mean tail |',
      '|---:|---:|---|---|---:|---:|---:|---:|']
    table.sort(key=lambda x:(x[1]['mode'],x[1]['block'],x[1]['constants'],x[1]['R'],x[1]['seed']))
    for path,d,e in table:
        control=str(d['seed']) if d['mode']=='random-table' else d['constants']
        block='uniform reference' if d['mode']=='random-table' else d['block']
        lines.append(f'| 3 | {d["R"] if d["mode"]=="table" else "—"} | [{block}](results/{path.name}) | {control} | '+
                     ' | '.join(zcell(e,k) for k in ('cyclic_nodes','number_cycles','longest_cycle','mean_tail'))+' |')
    lines += ['', 'In-degree reference values:','', '| Degree | Expected count | Standard deviation |', '|---:|---:|---:|']
    for v in laws_data['indegree_u3'][:12]:
        lines.append(f'| {v["degree"]} | {fmt(v["expectation"])} | {fmt(v["sd"])} |')
    lines += ['', 'The histogram columns are counts for degrees 0,1,2,3,4,5, and at least 6; '
              'the last column is the degree-zero z-score. '
              '`results/summary.json` supplies the observed count, exact expectation, standard deviation, and z-score for every individual degree through 16.','',
              '| R | Block | Constants / seed | In-degree histogram (0,1,2,3,4,5,>=6) | z(D_0) |',
              '|---:|---|---|---|---:|']
    for path,d,e in table:
        hist=d['indegree_histogram']+[0]*7
        hist=hist[:6]+[sum(hist[6:])]
        block='reference' if d['mode']=='random-table' else d['block']
        control=str(d['seed']) if d['mode']=='random-table' else d['constants']
        lines.append(f'| {d["R"] if d["mode"]=="table" else "—"} | {block} | {control} | '+', '.join(map(str,hist))+f' | {e["indegree"][0]["z"]:+.2f} |')
    lines += ['', '## State bijection and the conditional permutation comparison','',
      'Each round without feedforward is invertible: the shifted words recover old a,b,c,e,f,g, '
      'then t2 is known, t1=new_a-t2, old_d=new_e-t1, and '
      'old_h=t1-Sigma1(old_e)-Ch(old_e,old_f,old_g)-K-w. '
      'For compress, R=0 already gives 2S and has 2^8 preimages per reachable output. '
      'The first positive round count, R=1, is also nonbijective, as the exhaustive witnesses below show. '
      'The assertion of a permutation regime through 16 rounds is therefore false for the specified object.','',
      '| u | R | Block | First input | Second input | Common output |','|---:|---:|---|---:|---:|---:|']
    for path,d,e in table:
        if d['mode']=='table' and d['R']==1:
            lines.append(f'| 3 | 1 | {d["block"]} | '+' | '.join(map(str,d['collision_witness']))+' |')
    lines += ['', 'All requested R=8,16,64 maps have positive counts of missing outputs and outputs with in-degree at least two. '
      'Their cycle-length distributions follow below; their vertices also include trees. '
      'The conditional request to compare permutation maps does not apply. '
      'For a uniform permutation the exact formulas would be E[C]=H_N, '
      'Var(C)=H_N-H_N^(2), E[number of length-j cycles]=1/j, cyclic nodes=N, and tail lengths=0. '
      'The exact longest-cycle CDF is a_N(k) above, with E[L_max]~g_1 N and '
      'Var(L_max)~(g_2-g_1^2)N^2; here '
      f'g_1={laws_data["3"]["permutation_longest_constants"][0]:.12f} and '
      f'g_2={laws_data["3"]["permutation_longest_constants"][1]:.12f}.','',
      '| R | Block | Cycle lengths, with multiplicity |','|---:|---|---|']
    for path,d,e in table:
        if d['mode']=='table' and d['constants']=='default' and d['R'] in (8,16,64):
            freqs=Counter(c[1] for c in d['cycles'])
            lines.append(f'| {d["R"]} | {d["block"]} | '+', '.join(f'{length}×{count}' for length,count in sorted(freqs.items()))+' |')
    lines += ['', '## Iterated widths four and five','',
      'Every start is processed by Brent detection, followed by recovery of the exact tail and cycle length. '
      'The minimum packed state on a cycle is its identifier, so distinct cycles of equal length remain distinct. '
      'The reference at width four is a lazy uniform mapping: a previously unevaluated state receives an independent '
      'uniform output from a seeded generator, and every later lookup reuses it. '
      'Three reference maps use seeds 101, 202, and 303 and exactly the same start count and algorithm; '
      'they can be compared to every R because the reference law has no round parameter.','',
      'The sum of lengths of distinct observed cycles is a rigorous lower bound on cyclic nodes. '
      'No distribution-free upper bound below N follows from repeats: unvisited basins may contain arbitrary cycles. '
      'The additional estimate assumes the random-mapping model. '
      'For a specified l-cycle the exact basin-size probability is '
      'P(S=s)=binom(N-l,s-l) l s^(s-l-1) (N-s)^(N-s) / N^(N-l), '
      's=l,...,N, with 0^0=1; this counts the rooted forest and the remaining mapping. '
      'Stirling expansion gives the limiting basin law used here. '
      'For a cycle of length l let a=l/sqrt(N); the limiting basin fraction conditional on that cycle is '
      'X=a^2/(a^2+Z^2), where Z is half-normal. '
      'We integrate pi_l=E[1-(1-X)^k] and use sum(observed distinct cycles l/pi_l), '
      'a Horvitz–Thompson estimate using asymptotic inclusion probabilities. '
      'Observed repeat frequencies identify distinct discoveries and give the Good–Turing unseen-basin-mass diagnostic f1/k. '
      'The estimate and its z-score are model dependent, lack a calibrated confidence interval, and are not an exact total. '
      'That z-score uses the ensemble standard deviation of total cyclic nodes and omits additional estimation uncertainty. '
      'Width-three reference maps additionally calibrate this estimator against known exhaustive cyclic-node totals in the summary JSON.','',
      '| u | R | Block / reference | Starts | Distinct cycles | Cyclic-node lower bound | Model estimate (model z) | Mean tail (ensemble z) | Mean reached cycle (ensemble z) | Above cap |',
      '|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|']
    walks.sort(key=lambda x:(x[1]['u'],x[1]['mode'],x[1]['block'],x[1]['R'],x[1]['seed'],len(x[1]['samples'])))
    for path,d,e in walks:
        s=e['sampling']
        if s['starts']==8:
            continue
        label=f'reference {d["seed"]}' if d['mode']=='random-walk' else d['block']
        lines.append(f'| {d["u"]} | {d["R"] if d["mode"]=="walk" else "—"} | [{label}](results/{path.name}) | {s["starts"]} | {s["distinct_cycles"]} | {s["observed_cyclic_nodes_lower_bound"]:,} | '
          f'{s["cyclic_nodes_model_estimate"]:,.2f} ({s["cyclic_nodes_model_z"]:+.2f}) | '
          f'{s["tail"]["mean"]:,.2f} ({s["tail"]["ensemble_z"]:+.2f}) | '
          f'{s["cycle"]["mean"]:,.2f} ({s["cycle"]["ensemble_z"]:+.2f}) | {s["exceeded_cap"]}/{s["starts"]} |')
    lines += ['', 'Calibration of the cyclic-node estimator on the three exhaustive width-three references, each using 4,096 independent starts:','',
              '| Reference seed | Exact cyclic nodes | Observed lower bound | Model estimate | Estimate minus exact |',
              '|---:|---:|---:|---:|---:|']
    for path,d,e in table:
        if d['mode']=='random-table':
            s=e['sampling']
            estimate=s['cyclic_nodes_model_estimate']
            lines.append(f'| {d["seed"]} | {d["cyclic_nodes"]:,} | {s["observed_cyclic_nodes_lower_bound"]:,} | {estimate:,.2f} | {estimate-d["cyclic_nodes"]:+,.2f} |')
    lines += ['', 'The following cycle-length distributions weight each cycle by its number of sampled starts. '
              'The raw cycle IDs and per-cycle hit counts distinguish equal-length cycles. '
              'Tail quantiles are minimum, 10%, 25%, median, 75%, 90%, maximum.','',
              '| u | R | Block / reference | Cycle length : start count | Tail quantiles |',
              '|---:|---:|---|---|---|']
    for path,d,e in walks:
        s=e['sampling']
        if s['starts']==8:
            continue
        label=f'reference {d["seed"]}' if d['mode']=='random-walk' else d['block']
        dist=Counter(v['cycle_length'] for v in d['samples'] if v['cycle_length'])
        lines.append(f'| {d["u"]} | {d["R"] if d["mode"]=="walk" else "—"} | {label} | '+
                     ', '.join(f'{k}: {v}' for k,v in sorted(dist.items()))+' | '+
                     ', '.join(f'{x:,.1f}' for x in s['tail']['quantiles'])+' |')
    u5=[(d,e) for _,d,e in walks if d['u']==5 and len(d['samples'])==1024]
    assert {d['block'] for d,e in u5}=={'padding','zero','random'}
    cap_details='; '.join(f'{d["block"]}: {e["sampling"]["exceeded_cap"]}/1024 ({e["sampling"]["fraction_exceeded_cap"]:.6%})' for d,e in u5)
    unresolved=sum(e['sampling']['unresolved_starts'] for d,e in u5)
    evaluation_details='; '.join(f'{d["block"]}: {e["sampling"]["all_evaluations_exceeded_cap"]}/1024' for d,e in u5)
    detection_details='; '.join(f'{d["block"]}: {e["sampling"]["brent_detection_evaluations_exceeded_cap"]}/1024' for d,e in u5)
    lines += ['', f'For width five the fractions exceeding 10,000,000 distinct orbit steps '
      f'(rho=tail+cycle length) are {cap_details}; {unresolved} starts were unresolved. '
      'The cap is on the first-repeat orbit length. '
      'Detection allows up to four times that many evaluations so that Brent overhead does not censor an orbit shorter than the cap; '
      'tail recovery and canonical cycle identification add further evaluations. '
      f'For Brent detection alone, counts above ten million evaluations are {detection_details}. '
      f'Counting detection, tail recovery, and cycle identification together gives {evaluation_details} above ten million. '
      'Resolved above-cap orbits retain their measured lengths; unresolved records have zero lengths and are excluded from moment summaries.','',
      '## Constant controls and interpretation','',
      'Replacing constants changes the realized graph; the exhaustive control rows quantify the movement for each block. '
      'A single graph under each control cannot establish an ensemble shift. '
      'Round-eight degree-zero deviations should be assessed directly against the exact occupancy standard deviation, '
      'while large-cycle and tail measurements have much broader random-map variation. '
      'The padding and zero blocks have identical width-three graph statistics at R=8 and R=16; '
      'those repeated rows are dependent observations.','',
      '| Block | Constant control | Change in cyclic nodes | Change in cycles | Change in longest cycle | Change in mean tail |',
      '|---|---|---:|---:|---:|---:|']
    for block in ('padding','zero','random'):
        base=next(d for _,d,_ in table if d['mode']=='table' and d['R']==64 and d['block']==block and d['constants']=='default')
        for control in ('zero','random'):
            changed=next(d for _,d,_ in table if d['mode']=='table' and d['R']==64 and d['block']==block and d['constants']==control)
            lines.append(f'| {block} | {control} | '+ ' | '.join(f'{changed[k]-base[k]:+,.3f}' if k=='mean_tail' else f'{changed[k]-base[k]:+,d}' for k in ('cyclic_nodes','number_cycles','longest_cycle','mean_tail'))+' |')
    lines += ['',
      '## Reproduction and checks','',
      'Use `/home/sdancer/neo/.venv/bin/python`; the engine compiles its embedded C++ source locally with `g++ -O3 -fopenmp`. '
      'Run long commands detached and poll their logs:','',
      '```sh',
      'nohup setsid /home/sdancer/neo/.venv/bin/python run.py all > progress.log 2>&1 < /dev/null &',
      '```','',
      '`run.py all` includes the self-test, parity checks, measurements, law calculations, audits, and both reports. '
      'For selective resumption the available phases include `u3`, `u4`, `u5`, `laws`, `audit`, and `report`; '
      'run the last three phases in that order after new measurements. '
      'The driver resumes completed jobs and restricts work to eight CPUs. '
      'Exhaustive analysis stores four uint32 arrays (256 MiB at width three), plus small cycle records. '
      'Width-four and width-five map walks use constant memory per start; the lazy random reference stores only revealed outputs. '
      'No width-four or width-five full table is allocated.','',
      'Validation includes 4,320 native/reference comparisons, scalar verification of every exhaustive collision witness, '
      'in-degree and basin conservation, 512 Brent walks matched against exhaustive results, and '
      'independent enumeration of all maps on one through five vertices to check the finite-size means and variances. '
      '`results/audit.json` records those checks, `results/validation.json` records the self-test, and '
      '`results/provenance.json` records source hashes, seeds, CPU affinity, and compiler version.','']
    (ROOT/'RESULTS.md').write_text('\n'.join(lines))
    ordinary=[(d,e) for _,d,e in table if d['mode']=='table' and d['constants']=='default' and d['R']>=8]
    worst=max(ordinary,key=lambda x:abs(x[1]['indegree'][0]['z']))
    d,e=worst
    report_lines=[
      'The reference self-test printed `OK`, and exhaustive width-three analysis completed all 18 requested round/block combinations plus six constant controls, with 4,320 native/reference comparisons and independent graph audits passing.',
      'The proposed state-permutation regime is false: feedforward is already nonbijective at zero rounds, the first positive round has an exhaustively verified collision, and every tested round/block map has missing outputs.',
      f'Among the requested ordinary width-three maps, the largest absolute degree-zero deviation is {e["indegree"][0]["z"]:+.2f} standard deviations at R={d["R"]} for the {d["block"]} block, while the complete cycle, tail, and occupancy comparisons use finite-size expectations and variances in [RESULTS.md](RESULTS.md).',
      'Width-four runs used 4,096 starts for each of nine round/block combinations and three lazy uniform reference maps, reporting cycle identities, repeats, rigorous cyclic-node lower bounds, and explicitly model-dependent total estimates.',
      f'At width five, each block used 1,024 starts and the counts exceeding ten million distinct orbit steps were '+
      ', '.join(f'{d["block"]} {e["sampling"]["exceeded_cap"]}/1024' for d,e in u5)+
      '; changing constants moved the width-three graph statistics, with single realizations insufficient to establish an ensemble effect.'
    ]
    (ROOT/'REPORT.md').write_text('\n'.join(report_lines)+'\n')

if __name__ == '__main__':
    main()
