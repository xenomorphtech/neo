"""Seeded Monte Carlo for the actual modular-input agreement event."""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.stats import beta

import arxref as ref
from search import save

SEED = 0xD3400816


def interval(k,n):
    """Two-sided exact Clopper--Pearson binomial 95% interval."""
    return [float(beta.ppf(.025,k,n-k+1)) if k else 0.0,
            float(beta.ppf(.975,k+1,n-k)) if k < n else 1.0]


def rng_for(tag):
    import hashlib
    return np.random.default_rng(np.random.SeedSequence([SEED,*np.frombuffer(hashlib.sha256(tag.encode()).digest()[:16],dtype='<u4').tolist()]))


def random_block(rng,L=32):
    return np.array(ref.payload_block(rng.bytes(L)),dtype=np.uint32)


def check_layout(B,Bp,layout):
    L=(int(B[15])//8)-128
    Lp=(int(Bp[15])//8)-128
    assert 0 <= L <= 55 and 0 <= Lp <= 55
    raw,rawp=ref.words_to_bytes(B),ref.words_to_bytes(Bp)
    assert ref.payload_block(raw[:L])==list(map(int,B))
    assert ref.payload_block(rawp[:Lp])==list(map(int,Bp))
    if layout=='V1': assert L==Lp==32
    if layout=='V2': assert L==32 and Lp in (33,34,35)
    return L,Lp


def verify_instance(instance):
    S,B,Bp=([int(x,16) for x in instance[name]] for name in ('S','B','B_prime'))
    Sp=S.copy()
    for j in (0,4): Sp[j]=(Sp[j]+(1<<instance['b'])) & ref.M32
    assert ref.compress(S,B,instance['R'])==ref.compress(Sp,Bp,instance['R'])


def observe(S,B,Bp,R,b,tag,instances):
    Sp=S.copy()
    for j in (0,4): Sp[...,j]+=np.uint32(1<<b)
    out=ref.compress_np(S,B,R)
    outp=ref.compress_np(Sp,Bp,R)
    matches=np.flatnonzero(np.all(out==outp,axis=-1))
    for i in matches:
        row=dict(tag=tag,R=R,b=b,S=[f'{int(x):08x}' for x in S[i]],
                 B=[f'{int(x):08x}' for x in (B[i] if B.ndim==2 else B)],
                 B_prime=[f'{int(x):08x}' for x in (Bp[i] if Bp.ndim==2 else Bp)])
        verify_instance(row)
        instances.append(row)
    return len(matches)


def fixed_pair(rec,N,instances,batch=1<<16):
    tag=f"witness_R{rec['R']}_b{rec['b']}_{rec['layout']}"
    rng=rng_for(tag)
    B=random_block(rng)
    dw=np.array([int(x,16) for x in rec['witness']['delta_w']],dtype=np.uint32)
    Bp=B^dw
    lengths=check_layout(B,Bp,rec['layout'])
    count=0
    for start in range(0,N,batch):
        S=rng.integers(0,1<<32,size=(min(batch,N-start),8),dtype=np.uint32)
        count+=observe(S,B,Bp,rec['R'],rec['b'],tag,instances)
    W=rec['witness']['weight']
    return dict(tag=tag,R=rec['R'],b=rec['b'],layout=rec['layout'],N=N,count=count,
                probability=count/N,interval95=interval(count,N),W=W,model_probability=2.0**(-W),
                lengths=lengths,B=[f'{int(x):08x}' for x in B],B_prime=[f'{int(x):08x}' for x in Bp],
                input_difference='modular',interpretation='fixed chosen pair; no supremum estimate')


def baselines(N,pairs,states_per_pair,instances):
    rng=rng_for('same_block')
    B=random_block(rng)
    count=0
    for start in range(0,N,1<<16):
        S=rng.integers(0,1<<32,size=(min(1<<16,N-start),8),dtype=np.uint32)
        count+=observe(S,B,B,8,0,'same_block',instances)
    same=dict(tag='same_block',R=8,b=0,N=N,count=count,probability=count/N,interval95=interval(count,N),
              B=[f'{int(x):08x}' for x in B],B_prime=[f'{int(x):08x}' for x in B])
    rng=rng_for('random_pairs')
    tail=np.array(ref.payload_block(bytes(32))[8:],dtype=np.uint32)
    count=0
    for start in range(0,pairs,64):
        k=min(64,pairs-start)
        B=np.empty((k,16),dtype=np.uint32)
        Bp=np.empty_like(B)
        B[:,:8]=rng.integers(0,1<<32,size=(k,8),dtype=np.uint32)
        Bp[:,:8]=rng.integers(0,1<<32,size=(k,8),dtype=np.uint32)
        B[:,8:]=tail; Bp[:,8:]=tail
        B=np.repeat(B,states_per_pair,axis=0)
        Bp=np.repeat(Bp,states_per_pair,axis=0)
        S=rng.integers(0,1<<32,size=(k*states_per_pair,8),dtype=np.uint32)
        count+=observe(S,B,Bp,8,0,'random_pairs',instances)
    total=pairs*states_per_pair
    random=dict(tag='random_pairs',R=8,b=0,N=total,pairs=pairs,states_per_pair=states_per_pair,count=count,
                probability=count/total,interval95=interval(count,total) if count==0 else None,
                interval_note='At zero hits, the binomial zero-hit upper bound also conservatively bounds the mean conditional rate for these independently sampled states and fixed pairs; rates need not be equal across pairs.')
    return [same,random]


def run(records,N=1<<22,baseline_N=1<<20,pairs=1<<16,states_per_pair=1<<10,output='.'):
    import time
    t=time.monotonic(); cpu=time.process_time()
    output=Path(output)
    instances=[]; measurements=[]
    for R in (8,9,10):
        candidates=[r for r in records if r['R']==R and r['b']==0 and not r.get('control') and r.get('witness')]
        if not candidates: continue
        best=min(candidates,key=lambda r:(r['witness']['weight'],r['layout']))
        if R==8 or best['witness']['weight']<=20:
            measurements.append(fixed_pair(best,N,instances))
            save(output/'instances.json',instances)
    measurements.extend(baselines(baseline_N,pairs,states_per_pair,instances))
    for inst in instances: verify_instance(inst)
    save(output/'instances.json',instances)
    result=dict(seed=SEED,measurements=measurements,agreements=len(instances),scalar_verified=True,
                wall_seconds=time.monotonic()-t,cpu_seconds=time.process_time()-cpu)
    save(output/'mc_results.json',result)
    return result


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--small',action='store_true')
    args=ap.parse_args()
    records=[json.loads(p.read_text()) for p in Path('cells').glob('*.json')]
    kwargs=dict(N=1<<12,baseline_N=1<<12,pairs=64,states_per_pair=32) if args.small else {}
    print(json.dumps(run(records,**kwargs),indent=2))
