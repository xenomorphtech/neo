"""Reproducible native/reference parity and width-32 sampling checks."""
import json
from pathlib import Path
import numpy as np
from scipy.stats import poisson
from arxw import ARX, compress_batch
from tables import ROOT, base_block, run_case, sigma_tables, summary


def mix64(i):
    with np.errstate(over='ignore'):
        z = i + np.uint64(0x9e3779b97f4a7c15)
        z = (z ^ (z >> np.uint64(30))) * np.uint64(0xbf58476d1ce4e5b9)
        z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94d049bb133111eb)
        return z ^ (z >> np.uint64(31))


def step(x, k, s1, s0, mask):
    a,b,c,d,e,f,g,h = x.T
    t1 = (h+s1[e]+((e&f)^((~e)&g))+k)&mask
    t2 = (s0[a]+((a&b)^(a&c)^(b&c)))&mask
    return np.array([(t1+t2)&mask,a,b,c,(d+t1)&mask,e,f,g]).T


def native_parity(tag='_verify'):
    cells = []
    for u in range(3,9):
        for scale in ('floor','round'):
            b = u-2
            n, seed = 1<<14, 20261216
            a = ARX(u,scale)
            m, B = a.mask, base_block(u)
            z = mix64(np.arange(n,dtype=np.uint64)+np.uint64(seed))
            x = np.array([(z>>np.uint64(u*i))&np.uint64(m)
                          for i in range(8)],dtype=np.uint32).T
            q = ((B[8]^(1<<b))-B[8])&m
            y = x.copy()
            y[:,[0,4]] = (y[:,[0,4]]+q)&m
            rows = run_case(u,scale,b,n=n,tag=tag)
            s1,s0 = (np.array(t,dtype=np.uint32) for t in sigma_tables(u,scale))
            # Invert the injection round and compare to the scalar authoritative map.
            initial = []
            for A,Bb,C,D,E,F,G,H in x[:16].tolist():
                t2 = (int(s0[Bb])+((Bb&C)^(Bb&D)^(C&D)))&m
                t1 = (A-t2)&m
                h = (t1-int(s1[F])-((F&G)^((~F)&H))-a.K[8]-B[8])&m
                initial.append([Bb,C,D,(E-t1)&m,F,G,H,h])
            ref = ARX(u,scale)
            ref.K = a.K[8:]+a.K[:8]
            shortB = B[8:]+[0]*8
            shortBp = shortB.copy()
            shortBp[0] ^= 1<<b
            for r in range(2,6):
                k = (a.K[8+r-1]+B[8+r-1])&m
                x,y = step(x,k,s1,s0,m),step(y,k,s1,s0,m)
                off = (x-y)&m
                vals,counts = np.unique(off,axis=0,return_counts=True)
                row = rows[r-1]
                assert len(counts)==row['support']
                assert int(counts.max())==row['max_count']
                assert int(counts@counts)==row['sum_squared_counts']
                assert vals[np.argmax(counts)].tolist()==row['max_offset']
                for i,state in enumerate(initial):
                    want = [(v-w)&m for v,w in zip(ref.rounds(state,shortB,r),
                                                  ref.rounds(state,shortBp,r))]
                    assert off[i].tolist()==want,(u,scale,r)
                cells.append([u,scale,b,r])
            print('parity',u,scale,flush=True)
    # Check the salvaged exact table's coverage and every stored full histogram.
    data = json.loads((ROOT/'results/tables_u3.json').read_text())
    assert {(r['scale'],r['b'],r['r']) for r in data['rows']} == {
        (s,b,r) for s in ('floor','round') for b in range(3) for r in range(1,6)}
    for row in data['rows']:
        assert row['method']=='exact' and row['n']==1<<24
        if row['r']<=3:
            dist = row['distribution']
            assert dist==sorted(dist)
            got = summary([c for _,c in dist])
            for key in ('n','support','max_count','p_max','P2','entropy'):
                assert np.isclose(got[key],row[key],rtol=1e-12,atol=1e-12)
    return dict(status='OK',native_cells=cells,scalar_states_per_cell=16,
                vector_states_per_cell=1<<14,salvaged_u3='coverage and full r<=3 summaries checked')


def width32():
    fixtures = json.loads((ROOT/'fixtures.json').read_text())
    n = fixtures['rows_e1search']['sample_size']
    expected = fixtures['rows_e1search']['rows'][0]['expected_under_law']
    support = fixtures['rows_coordinator_probe']['word_structure']['a_distinct']*2
    assert n/support==expected
    rng = np.random.default_rng(20261216)
    B = base_block(32)
    Bp = B.copy()
    Bp[8] ^= 1<<31
    S = rng.integers(0,1<<32,size=(n,8),dtype=np.uint32)
    offsets = compress_batch(S,B,10,32)-compress_batch(S,Bp,10,32)
    atoms,counts = np.unique(offsets,axis=0,return_counts=True)
    interval = poisson.interval(.95,expected)
    simultaneous = poisson.interval(1-.05/support,expected)
    outside = np.flatnonzero((counts<interval[0])|(counts>interval[1]))
    assert len(counts)==support
    return dict(method='sampled',seed=20261216,**summary(counts),
                expected_atom_count=expected,poisson_95_interval=list(interval),
                counts=counts.tolist(),offsets=atoms.tolist(),
                outside_pointwise_95=outside.tolist(),
                poisson_bonferroni_95_interval=list(simultaneous),
                all_inside_bonferroni=bool(((counts>=simultaneous[0])&
                                          (counts<=simultaneous[1])).all()),
                interpretation='Pointwise 95% intervals are not a simultaneous acceptance rule.')


if __name__=='__main__':
    result = dict(parity=native_parity(),width32=width32())
    (ROOT/'results/validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print('OK',flush=True)
