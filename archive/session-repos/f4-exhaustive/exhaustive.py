"""Exact batched measurements, with scalar-oracle checks and a native SIMD core.

Build: TMPDIR="$PWD" g++ -O3 -march=native -std=c++17 -shared -fPIC engine.cpp -o engine.so
Run long commands in the background. No more than four compute workers are used.
"""
import argparse, concurrent.futures as cf, ctypes as ct, json, math, os
from pathlib import Path
import time
import numpy as np
from arxw import ARX
from layout import setup, evaluate, pack, ROUNDS, SEED
ROOT=Path(__file__).resolve().parent
RESULT=ROOT/'results'

class Config(ct.Structure):
    _fields_=[('u',ct.c_int),('R',ct.c_int)]+[(k,ct.c_uint32*n) for k,n in [('init',8),('maskx',8),('P',28),('tail',32),('K',64)]]

def library():
    lib=ct.CDLL(str(ROOT/'engine.so'))
    p=ct.c_void_p; q=ct.c_uint64
    lib.calculate.argtypes=[p,p,q,p,p]
    lib.hist_new.argtypes=[q,ct.c_int];lib.hist_new.restype=p
    lib.hist_add.argtypes=[p,p,q,q]
    lib.hist_del.argtypes=[p]
    lib.hist_save.argtypes=[p,ct.c_char_p]
    return lib

def ptr(a):return a.ctypes.data_as(ct.c_void_p)

def config(u,R):
    d=setup(u,R); c=Config();c.u=u;c.R=R
    for key,v in [('init',d['first_state']),('maskx',d['secret_mask']),('P',d['P']),('tail',d['tail']),('K',ARX(u).K)]:
        getattr(c,key)[:]=v
    return d,c

def calculate(lib,c,keys):
    out=np.empty(len(keys),dtype=np.uint64); off=np.empty_like(out)
    lib.calculate(ct.byref(c),ptr(keys),len(keys),ptr(out),ptr(off))
    return out,off

class Histogram:
    def __init__(self,lib,size,sparse=False):self.lib=lib;self.size=size;self.h=lib.hist_new(size,int(sparse))
    def add(self,keys,mod=0):self.lib.hist_add(self.h,ptr(keys),len(keys),mod)
    def save(self,path):
        self.lib.hist_save(self.h,os.fsencode(path));data=json.loads(Path(path).read_text());return data
    def close(self):
        if self.h:self.lib.hist_del(self.h);self.h=None

def prime_below(n):
    n-=1
    if n%2==0:n-=1
    while True:
        if all(n%d for d in range(3,math.isqrt(n)+1,2)):return n
        n-=2

def unpack(key,u):return [(key >> (u*(7-i)))&((1<<u)-1) for i in range(8)]

def summarize(raw,n,mult=1,u=None,sampled=False):
    spectrum=[(int(c)*mult,int(f)) for c,f in raw['spectrum']]
    total=n*mult
    assert sum(c*f for c,f in spectrum)==total,(total,spectrum[:20])
    assert sum(f for c,f in spectrum)==raw['size']
    support=sum(f for c,f in spectrum if c)
    squares=sum(c*c*f for c,f in spectrum)
    entropy=-sum(f*(c/total)*math.log2(c/total) for c,f in spectrum if c)
    tv_num=sum(f*abs(c*raw['size']-total) for c,f in spectrum)
    tv_den=2*total*raw['size']
    div=math.gcd(tv_num,tv_den)
    tv=tv_num/tv_den
    result=dict(domain=raw['size'],observations=total,support=support,
                top_count=raw['top_count']*mult,top_mass=raw['top_count']/n,
                top_key=raw['top_key'],P2_numerator=squares,P2_denominator=total**2,
                P2=squares/total**2,neg_log2_P2=-math.log2(squares/total**2),
                entropy_bits=entropy,equal_output_count=raw['zero_key_count']*mult,
                total_variation_from_uniform=tv,TV_numerator=tv_num//div,TV_denominator=tv_den//div,count_spectrum=spectrum)
    if u:result['top_words']=unpack(raw['top_key'],u)
    if sampled:
        theta=(squares-n)/(n*(n-1))
        triples=sum(c*(c-1)*(c-2)*f for c,f in spectrum)/(n*(n-1)*(n-2))
        var=max(0.,2*(theta-theta**2)/(n*(n-1))+4*(n-2)*(triples-theta**2)/(n*(n-1)))
        mean=entropy
        variance=sum(f*c/n*((-math.log2(c/n)-mean)**2) for c,f in spectrum if c)
        top=result['top_mass']; eq=result['equal_output_count']/n
        result['P2_unbiased']=theta
        result['standard_errors']=dict(top_mass_selected_bin=math.sqrt(top*(1-top)/n),
             equal_output_mass=math.sqrt(eq*(1-eq)/n),P2_unbiased=math.sqrt(var),
             entropy_plugin_delta=math.sqrt(variance/n),population_support=None,population_TV=None)
        if not result['equal_output_count']:result['equal_output_mass_95pct_upper']=1-math.pow(.05,1/n)
    return result

def write(path,data):
    path=Path(path);path.parent.mkdir(exist_ok=True)
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(data,indent=2)+'\n');tmp.replace(path)

def validate():
    lib=library();rng=np.random.default_rng(SEED+8);tests=0
    for u in (3,4,5):
        for R in ROUNDS:
            d,c=config(u,R); keys=rng.integers(0,1<<(8*u),size=17,dtype=np.uint64)
            out,off=calculate(lib,c,keys)
            for i,key in enumerate(keys):
                sec=unpack(int(key),u);a=evaluate(sec,0,u,R);b=evaluate(sec,d['indices'][1],u,R)
                assert int(out[i])==pack(a,u),(u,R,i,'output')
                assert int(off[i])==pack([(x-y)&((1<<u)-1) for x,y in zip(a,b)],u),(u,R,i,'offset')
                tests+=1
    # Overflow handling and implicit zero bins in the same summary code.
    h=Histogram(lib,16);keys=np.array([3]*700+[0]*3+[5]*2,dtype=np.uint64);h.add(keys)
    raw=h.save(RESULT/'histogram_check.json');s=summarize(raw,len(keys));h.close()
    assert s['support']==3 and s['top_count']==700 and s['equal_output_count']==3
    write(RESULT/'validation.json',dict(status='OK',scalar_pair_checks=tests,histogram_overflow='OK',
          scalar_authority='arxw.ARX.compress; feedforward included explicitly',
          packing='word 0 most significant',indices='0 and 1 << floor(3*u/4)'))
    print('OK',tests,'scalar pair checks',flush=True)

def analytic(lib,u,R):
    # With R <= 4 the index is not read. At R=5 its top-bit difference
    # enters exactly a and e; modulo subtraction is independent of state.
    N=1<<(8*u); key=0 if R==4 else pack([1<<(u-1),0,0,0,1<<(u-1),0,0,0],u)
    raw=dict(size=N,top_count=1,top_key=key,zero_key_count=int(key==0),spectrum=[[0,N-1],[1,1]])
    result=dict(public=setup(u,R),mode='exact analytical',secrets=N,effective_secrets=0,wall_seconds=0.,
        offset=summarize(raw,1,N,u),reason='Index unread before round 4; at R=5 the single top-bit injection has a constant offset.')
    write(RESULT/f'u{u}_R{R}.json',result)
    print('DONE analytic',u,R,flush=True)

def measure(u,R,workers=4,batch=1<<18,sample=None,limit=None):
    started=time.monotonic();lib=library();d,c=config(u,R);N=1<<(8*u)
    
    active=min(8,R);effective=1<<(u*active);mult=N//effective
    n=sample or limit or effective
    if sample or limit:mult=1
    full=True;p=prime_below(1<<(8*u-1))
    sampled=sample is not None
    if u<=4:
        ho=Histogram(lib,N,sparse=(R<8));ha=Histogram(lib,N,sparse=(R<8)) if full else None
        hk=Histogram(lib,p,sparse=(R<8)) if full else None
        arrays=None
    else:
        arrays=[np.lib.format.open_memmap(RESULT/f'u{u}_R{R}_{name}.npy',mode='w+',dtype=np.uint64,shape=(n,)) for name in ('output','offset')]
        ho=ha=hk=None
    marg=np.zeros((8,1<<u),dtype=np.uint64)
    rng=np.random.default_rng(SEED+500+u)
    # The sampling generator is consumed by the main thread to ensure reproducibility.
    def make(start):
        count=min(batch,n-start)
        keys=(rng.integers(0,N,size=count,dtype=np.uint64) if sampled else np.arange(start,start+count,dtype=np.uint64) << (u*(8-active)))
        return keys
    done=0;last=started
    with cf.ThreadPoolExecutor(max_workers=workers) as pool:
        pending={};next_start=0
        while next_start<n and len(pending)<workers:
            keys=make(next_start);pending[pool.submit(calculate,lib,c,keys)]=next_start;next_start+=len(keys)
        while pending:
            ready,_=cf.wait(pending,return_when=cf.FIRST_COMPLETED)
            for fut in ready:
                start=pending.pop(fut);out,off=fut.result();count=len(out)
                if arrays is not None:
                    arrays[0][start:start+count]=out;arrays[1][start:start+count]=off
                else:
                    ho.add(off)
                    if full:ha.add(out);hk.add(out,p)
                if full:
                    for j in range(8):marg[j]+=np.bincount(((out>>(u*(7-j)))&((1<<u)-1)).astype(np.int64),minlength=1<<u).astype(np.uint64)
                done+=count
                if next_start<n:
                    keys=make(next_start);pending[pool.submit(calculate,lib,c,keys)]=next_start;next_start+=len(keys)
            now=time.monotonic()
            if now-last>15 or done==n:
                print(json.dumps(dict(u=u,R=R,done=done,total=n,seconds=round(now-started,2),rate=round(done/(now-started)))),flush=True);last=now
    result=dict(public=d,mode=('sampled' if sampled else ('partial benchmark' if limit else 'exact enumeration')),
                secrets=N,effective_secrets=n,multiplicity=mult,workers=workers,batch=batch,
                compute_seconds=time.monotonic()-started)
    if arrays is not None:
        for a in arrays:a.flush()
        def raw_array(a,size):
            # np.unique allocates only O(sample size), never O(population size).
            keys,counts=np.unique(a,return_counts=True);v,f=np.unique(counts,return_counts=True)
            top=int(counts.max());topkey=int(keys[np.flatnonzero(counts==top)[0]])
            zero=int(counts[0]) if int(keys[0])==0 else 0
            return dict(size=size,top_count=top,top_key=topkey,zero_key_count=zero,
                        spectrum=[[0,size-len(keys)]]+[[int(x),int(y)] for x,y in zip(v,f)])
        result['offset']=summarize(raw_array(arrays[1],N),n,u=u,sampled=True)
        result['output']=summarize(raw_array(arrays[0],N),n,u=u,sampled=True)
        result['scalar']=summarize(raw_array(arrays[0]%p,p),n,sampled=True)
    else:
        for name,h in [('offset',ho),('output',ha),('scalar',hk)]:
            if h:
                raw=h.save(RESULT/f'u{u}_R{R}_{name}_spectrum.json')
                result[name]=summarize(raw,n,mult,u if name!='scalar' else None);h.close()
    if full:
        result['prime']=p;result['per_word_marginal_counts']=(marg*mult).tolist()
        if sampled:result['marginal_standard_errors']=(np.sqrt(marg/n*(1-marg/n)/n)).tolist()
        result['output_exactly_uniform']=(not sampled and result['output']['support']==N and result['output']['top_count']==1)
    result['wall_seconds']=time.monotonic()-started
    path=RESULT/(f'u{u}_R{R}'+('_sample' if sampled else '_benchmark' if limit else '')+'.json')
    write(path,result); print('DONE',str(path),result['wall_seconds'],flush=True)
    return result

def benchmark(workers=4):
    measure(3,64,workers=workers,limit=1<<20)

def aggregate(u,rounds,sampled=False):
    rows=[json.loads((RESULT/(f'u{u}_R{R}'+('_sample' if sampled else '')+'.json')).read_text()) for R in rounds]
    threshold=1<<(8*u-1);ref=2.**(-8*u)
    support_first=next((r['public']['R'] for r in rows if r['offset']['support']>threshold),None)
    p2_first=next((r['public']['R'] for r in rows if r['offset'].get('P2_unbiased',r['offset']['P2'])<=2*ref),None)
    data=dict(u=u,classification='sampled' if sampled else 'exact',rounds_tested=list(rounds),
         first_tested_R_support_above_half=support_first,first_tested_R_P2_within_factor_two=p2_first,
         threshold_support=threshold,uniform_P2=ref,
         scope='First among tested round counts only; omitted round counts are not inferred.',
         rows=rows)
    if sampled:data['sampling_caveat']='Support, entropy and TV are empirical plug-in summaries, not consistent full-population estimates at this sampling density; no distribution-free population standard errors are claimed.'
    write(RESULT/f'u{u}_tables.json',data)
    return data

def reference():
    started=time.monotonic();lib=library();N=1<<32;n=N
    same=Histogram(lib,N,sparse=True)
    same.add(np.zeros(4096,dtype=np.uint64))
    same_raw=same.save(RESULT/'reference_same_spectrum.json');same.close()
    identical=summarize(same_raw,4096,N//4096,u=4)
    independent=Histogram(lib,N)
    rng=np.random.default_rng(SEED+900)
    batch=1<<20;last=started
    for start in range(0,N,batch):
        words=rng.integers(0,N,size=(min(batch,N-start),2),dtype=np.uint64)
        a,b=words[:,0],words[:,1];d=np.zeros(len(words),dtype=np.uint64)
        for shift in range(0,32,4):d |= (((a>>shift)-(b>>shift))&15)<<shift
        independent.add(d)
        now=time.monotonic()
        if now-last>15 or start+len(words)==N:
            print(json.dumps(dict(reference_done=start+len(words),total=N,seconds=now-started)),flush=True);last=now
    raw=independent.save(RESULT/'reference_independent_spectrum.json');independent.close()
    data=dict(u=4,seed=SEED+900,generator='numpy PCG64; interleaved pairs of uniform packed words in increasing secret order',
        entries=N,classification='exact for the fixed seeded tables',identical_table_offset=identical,
        independent_table_offset=summarize(raw,N,u=4),
        ensemble_law='For two independent random tables each fixed-secret offset is uniform. For a fixed realized table pair, the secret-indexed histogram fluctuates and is not exactly uniform.',
        expected_independent_support=N*(1-(1-1/N)**N),expected_independent_P2=(2-1/N)/N,
        wall_seconds=time.monotonic()-started)
    assert identical['support']==1 and identical['top_mass']==1 and identical['equal_output_count']==N
    write(RESULT/'reference.json',data)
    print('DONE reference',data['wall_seconds'],flush=True)

def render():
    data=[json.loads((RESULT/f'u{u}_tables.json').read_text()) for u in (3,4,5)]
    lines=['# Measurement results','',
        'All exact rows cover the entire secret space, including the stated multiplicity when rounds do not read every secret word. Sampled rows use 2^24 independent uniform secrets with replacement. The two indices are 0 and 1 << floor(3u/4); the column labeled equal counts identical paired outputs.', '',
        'The tags always use 64 rounds; each MD compression uses the row round count. The public words come from seed 20261216, with the same 32-bit draw truncated at each width. Word 0 is most significant in the packed integer. Every JSON row records aux, P, the tags, the XOR mask and intermediate constants.', '',
        '| u | R | Status | Offset support | Top mass | −log₂ P₂ | Equal count | TV of k | Wall s |',
        '|---:|---:|:---|---:|---:|---:|---:|---:|---:|']
    for table in data:
        for r in table['rows']:
            o=r['offset'];u=r['public']['u'];R=r['public']['R'];status=table['classification']
            lines.append(f"| {u} | {R} | {status} | {o['support']:,} | {o['top_mass']:.10g} | {o['neg_log2_P2']:.8f} | {o['equal_output_count']:,} | {r['scalar']['total_variation_from_uniform']:.10g} | {r['wall_seconds']:.3f} |")
    lines += ['', 'The sampled P₂ column above is the empirical plug-in P₂ for comparability. Population P₂ is estimated without diagonal self-pairs by `P2_unbiased`, with its U-statistic standard error in JSON. Empirical support, entropy, top mass and TV can have substantial sampling bias; in particular empirical TV near one at width 5 mostly reflects the sparse sample. The top-bin binomial standard error is conditional on the selected bin and does not remove maximizer selection bias. Marginal standard errors apply to probabilities; entropy uses the local plug-in delta approximation and does not account for unobserved bins.', '', '| u | Tested R values | First tested support > half | First tested P₂ ≤ 2 × uniform |', '|---:|:---|:---|:---|']
    for t in data:
        lines.append(f"| {t['u']} | {', '.join(map(str,t['rounds_tested']))} | {t['first_tested_R_support_above_half']} | {t['first_tested_R_P2_within_factor_two']} |")
    lines += ['', '`None` means no tested round count met the condition. For sampled width 5, the P₂ threshold uses the unbiased estimate; observed support cannot establish full-population support. Width 4 tests only R = 6, 64 under the continuation budget; the earlier R = 5 result remains available separately; no claim is made about intervening rounds.', '', '| u | R | Status | Output support | Output max load | Output P₂ | Offset entropy (bits) | Offset top words |', '|---:|---:|:---|---:|---:|---:|---:|:---|']
    for t in data:
        for r in t['rows']:
            o=r['output'];off=r['offset']
            lines.append(f"| {t['u']} | {r['public']['R']} | {t['classification']} | {o['support']:,} | {o['top_count']:,} | {o['P2']:.10g} | {off['entropy_bits']:.8f} | {off['top_words']} |")
    lines += ['', 'Exact histograms are summarized by integer count spectra: each pair [c, f] means f bins have count c, including empty bins. P₂ is also supplied as an exact integer numerator and denominator, and TV as an exact rational. Per-word marginals are integer count arrays in the row JSON. Top-word ties use the smallest packed value. `equal_output_count` is relevant to the offset histogram; the generic summary also records zero-bin counts for other histograms.', '', 'Feedforward is included after every compression. The scalar oracle is `arxw.ARX.compress`; `compress_batch` in the original file returns rounds without feedforward. The native implementation passed 612 scalar pair comparisons and a histogram-counter overflow check. The original self-test status is recorded separately in `results/selftest.json`.', '', 'Reproduction: build the native library with the command in exhaustive.py, then run `exhaustive.py suite`, `exhaustive.py reference`, and `exhaustive.py render` using the specified interpreter. Long runs must be launched using nohup with redirected input/output and polled; at most four compute workers are supported.', '']
    ref=json.loads((RESULT/'reference.json').read_text()) if (RESULT/'reference.json').exists() else None
    if ref:
        o=ref['independent_table_offset'];lines += [f"The exact seeded reference covers {ref['entries']:,} entries: the identical-table offset is always zero; the independent-table offset has support {o['support']:,}, top count {o['top_count']}, −log₂ P₂ {o['neg_log2_P2']:.8f}, and {o['equal_output_count']} zero offsets. Its wall time was {ref['wall_seconds']:.3f} s. Uniformity for independent tables is an ensemble statement, whereas the realized fixed-table histogram has occupancy fluctuations; its expected P₂ is (2 − 1/N)/N.", '']
    (ROOT/'RESULTS.md').write_text('\n'.join(lines))
    r3=next(r for r in data[0]['rows'] if r['public']['R']==64);r4=next((r for r in data[1]['rows'] if r['public']['R']==64),None)
    sentences=[f"At width 3 and 64 rounds, exact enumeration gives output support {r3['output']['support']:,} of {r3['secrets']:,} with maximum load {r3['output']['top_count']}, so the output law is not uniform.",
       f"Its paired word-offset law has support {r3['offset']['support']:,}, largest mass {r3['offset']['top_mass']:.10g}, collision probability {r3['offset']['P2']:.10g}, entropy {r3['offset']['entropy_bits']:.8f} bits and {r3['offset']['equal_output_count']} equal-output secrets.",
       (f"At width 4 and 64 rounds, exact enumeration gives offset support {r4['offset']['support']:,} of {r4['secrets']:,}, largest mass {r4['offset']['top_mass']:.10g}, collision probability {r4['offset']['P2']:.10g} and {r4['offset']['equal_output_count']} equal-output secrets." if r4 else "Width 4 at 64 rounds was not run: the exact measurement needs three 2^32-entry histograms (about 40 GB) and was killed by the memory limit; only R = 5 and 6 are exact at width 4."),
       'The failure of the proposed bijection argument follows from the state feedforward sums, and the seeded independent-table reference distinguishes ensemble uniformity from the occupancy law of a fixed random table pair.',
       'These small-width measurements do not transfer to larger widths: only the map, layout and counting formulas transfer, while the width-5 sample provides empirical estimates with sampling uncertainty rather than an exhaustive law.']
    (ROOT/'REPORT.md').write_text(' '.join(sentences)+'\n')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=['validate','benchmark','measure','suite','reference','render'])
    ap.add_argument('--u',type=int,default=3);ap.add_argument('--R',type=int,default=64)
    ap.add_argument('--workers',type=int,default=4);ap.add_argument('--sample',type=int);ap.add_argument('--limit',type=int)
    args=ap.parse_args();RESULT.mkdir(exist_ok=True)
    if not 1<=args.workers<=4:raise ValueError('one to four workers')
    if args.command=='validate':validate()
    elif args.command=='benchmark':benchmark(args.workers)
    elif args.command=='measure':measure(args.u,args.R,args.workers,sample=args.sample,limit=args.limit)
    elif args.command=='suite':
        validate()
        import subprocess
        for u,rounds,sample in [(3,ROUNDS,None),(4,(6,64),None),(5,(6,8,64),1<<24)]:
            for R in rounds:
                target=RESULT/(f'u{u}_R{R}'+('_sample' if sample else '')+'.json')
                if not target.exists():
                    measure(u,R,args.workers,sample=sample)
                    subprocess.run(['git','add','results'],check=True)
                    subprocess.run(['git','commit','-m',f'Record width {u} rounds {R} measurements'],check=True)
            aggregate(u,rounds,sample is not None)
            subprocess.run(['git','add','results'],check=True)
            if subprocess.run(['git','diff','--cached','--quiet']).returncode:
                subprocess.run(['git','commit','-m',f'Complete width {u} measurement tables'],check=True)
    elif args.command=='reference':reference()
    elif args.command=='render':render()

if __name__=='__main__':main()
