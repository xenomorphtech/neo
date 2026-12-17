"""Width fits, exact two-round classes, block bijections, and reference tables."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import subprocess
import time
import numpy as np
from scipy.stats import norm, poisson
from arxw import ARX
from tables import ROOT, base_block, build, sigma_tables, summary
from checks import mix64, step

OUT = ROOT/'results'


def save(name, data):
    path = OUT/name
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(data,indent=2)+'\n')
    temporary.replace(path)


def rows():
    return [row for u in range(3,9)
            for row in json.loads((OUT/f'tables_u{u}.json').read_text())['rows']]


def fits():
    groups = defaultdict(list)
    for row in rows():
        groups[row['scale'],row['r'],row['b']].append(row)
    result, events, nondecreasing = [], [], []
    for (scale,r,b), group in sorted(groups.items()):
        group.sort(key=lambda x:x['u'])
        u = np.array([x['u'] for x in group])
        y = np.log2([x['p_max'] for x in group])
        if len(u)>1:
            slope,k = np.polyfit(u,y,1)
            c = -float(slope)
            residual = y-(slope*u+k)
        else:
            c,k,residual = None,None,None
        entry = dict(scale=scale,r=r,b=b,widths=u.tolist(),
                     missing_widths=[v for v in range(3,9) if v not in u],
                     c=c,k=None if k is None else float(k),
                     residual_log2_p=None if residual is None else residual.tolist(),
                     rmse_log2_p=None if residual is None else float(np.sqrt(np.mean(residual**2))),
                     observations=[dict(u=x['u'],p_max=x['p_max'],method=x['method'],
                                        p_max_se=x['p_max_se'],max_count=x['max_count']) for x in group],
                     sparse_sample_warning=any(x['method']=='sampled' and x['max_count']<=10 for x in group))
        result.append(entry)
        if len(group)>1 and all(v['p_max']>=a['p_max'] for a,v in zip(group,group[1:])):
            nondecreasing.append([scale,r,b])
        for a,v in zip(group,group[1:]):
            if v['p_max']>=a['p_max']:
                events.append(dict(scale=scale,r=r,b=b,u_from=a['u'],u_to=v['u'],
                                   p_from=a['p_max'],p_to=v['p_max'],
                                   methods=[a['method'],v['method']]))
    save('width_fits.json',dict(model='log2(p_max) = -c*u + k; unweighted least squares',
         bit_convention='absolute bit b; absent b>=u cells are not extrapolated',
         caveats=['r=5 omits u=4 under the runtime cutoff',
                  'selected empirical modes are upward biased; sparse samples can flatten fits',
                  'a one-width series has no identifiable slope; two-width fits have zero residual by construction'],
         fits=result,non_decrease_events=events,fully_nondecreasing_series=nondecreasing))
    lines = ['# Width-curve fits','',
             'All coefficients and residuals are derived from the exact/sampled observations identified in the JSON. '
             'Residuals are observed minus fitted log2(p_max), in increasing width order. '
             'Absolute bits absent at smaller widths are omitted; r=5 omits u=4. '
             'One-width series have no slope, and two-width fits have no residual degrees of freedom.','',
             '| scaling | r | b | widths | c | k | residuals (bits) | sparse sampled mode |',
             '|---|---:|---:|---|---:|---:|---|---|']
    for x in result:
        f=lambda v:'unavailable' if v is None else f'{v:.6f}'
        residual='unavailable' if x['residual_log2_p'] is None else ', '.join(f(v) for v in x['residual_log2_p'])
        lines.append(f"| {x['scale']} | {x['r']} | {x['b']} | {','.join(map(str,x['widths']))} | {f(x['c'])} | {f(x['k'])} | {residual} | {'yes' if x['sparse_sample_warning'] else 'no'} |")
    lines += ['', 'Every observed failure of strict decrease (including equality):','',
              '| scaling | r | b | widths | p_max before | p_max after | methods |',
              '|---|---:|---:|---|---:|---:|---|']
    for x in events:
        lines.append(f"| {x['scale']} | {x['r']} | {x['b']} | {x['u_from']}→{x['u_to']} | {x['p_from']:.10g} | {x['p_to']:.10g} | {' / '.join(x['methods'])} |")
    lines += ['', 'Series nondecreasing at every available width transition: '+
              '; '.join(f'{s}, r={r}, b={b}' for s,r,b in nondecreasing)+'.', '',
              'Sampled increases are descriptive observations, not significance claims; '
              'the binomial error at a selected mode does not include mode selection.']
    (ROOT/'FITS.md').write_text('\n'.join(lines)+'\n')


def marginal_classes(u, scale, b, which):
    """Count all (e,f,g) or (a,b,c), marginalizing bit selectors exactly."""
    M = 1<<u
    B = base_block(u)
    q = ((B[8]^(1<<b))-B[8])&(M-1)
    sigma = sigma_tables(u,scale)[0 if which==1 else 1]
    counts = np.zeros(M,dtype=np.int64)
    for x in range(M):
        xp = (x+q)&(M-1)
        h = np.zeros(M,dtype=np.int64)
        h[0] = 1
        for bit in range(u):
            w = 1<<bit
            if not ((x^xp)&w):
                h *= 4
            elif which==1:
                h = 2*h+np.roll(h,w)+np.roll(h,-w)
            else:
                signed = w if x&w else -w
                h = 2*h+2*np.roll(h,signed)
        counts += np.roll(h,sigma[x]-sigma[xp])
    assert counts.sum()==M**3
    return counts


def binary_rank(vectors):
    basis = {}
    for v in vectors:
        while v:
            i = v.bit_length()-1
            if i in basis:
                v ^= basis[i]
            else:
                basis[i] = v
                break
    return len(basis)


def projection():
    result = []
    for row in rows():
        if row['r']!=2:
            continue
        u,scale,b = row['u'],row['scale'],row['b']
        a = ARX(u,scale)
        P1,P0 = a.projection(1,b),a.projection(0,b)
        s1,s0 = sigma_tables(u,scale)
        E1 = [i for i in range(u) if s1[1<<b]&(1<<i)]
        E0 = [i for i in range(u) if s0[1<<b]&(1<<i)]
        h1,h0 = marginal_classes(u,scale,b,1),marginal_classes(u,scale,b,0)
        p1,p0 = h1.max()/2**(3*u),h0.max()/2**(3*u)
        p = float(p1*p0)
        candidate = 2.0**(-len(P1)-len(P0)-1)
        matches = p==candidate
        structure = []
        if b==u-1:
            for sigma,effective,h in ((s1,E1,h1),(s0,E0,h0)):
                mask = sum(1<<i for i in effective if i<u-1)
                vectors = [sigma[1<<i]&mask for i in range(u)]
                rank = binary_rank(vectors)
                redundant = u-2 in effective and binary_rank(vectors+[1<<(u-2)])==rank
                exponent = rank+(0 if redundant else 1)
                assert np.count_nonzero(h)==1<<exponent
                assert len(set(h[h!=0].tolist()))==1
                structure.append(dict(lower_sign_rank=rank,selector_redundant=redundant,modal_exponent=exponent))
        reasons = []
        if not matches:
            reasons.append(f'The exact marginal modal exponents are {-math.log2(p1):.8g} and {-math.log2(p0):.8g}; their sum {-math.log2(p):.8g} differs from the proposed exponent {len(P1)+len(P0)+1}.')
            if b<u-1:
                reasons.append('The injection is an additive +/-2^b shift of the entering a,e, not a fixed XOR bit flip; carry chains and bitwise selectors change the marginal laws.')
            if E1!=P1 or E0!=P0:
                reasons.append(f'ARX.projection deduplicates positions, but repeated equal rotations cancel in the actual XOR; effective supports are {E1} and {E0}.')
            if b==u-1:
                reasons.append('There are two independent selector coins in the joint law; replacing both by a universal +1 exponent is invalid unless a marginal collision removes one coin.')
                reasons.append(f"The lower-sign ranks are {structure[0]['lower_sign_rank']} and {structure[1]['lower_sign_rank']}; the respective selector coins are redundant: {structure[0]['selector_redundant']}, {structure[1]['selector_redundant']}.")
                reasons.append('Modulo 2^u, a top-position sign has no freedom (+top=-top); selector additions and signed-sum collisions must be counted in each marginal.')
                lower1 = sum(1<<i for i in E1 if i<u-1)
                lower0 = sum(1<<i for i in E0 if i<u-1)
                rank1 = binary_rank([s1[1<<i]&lower1 for i in range(u)])
                rank0 = binary_rank([s0[1<<i]&lower0 for i in range(u)])
                if rank1<len(E1)-(u-1 in E1) or rank0<len(E0)-(u-1 in E0):
                    reasons.append('The projected lower sign bits have deficient linear rank and are not independent fair bits.')
            reasons.append('P1/P0 overlap alone cannot explain joint concentration: (D1,D2) -> (D1+D2,D1) is bijective, and D1,D2 depend on disjoint uniform state words.')
        if row['method']=='exact':
            assert row['p_max']==p,(u,scale,b,row['p_max'],p)
            assert row['support']==np.count_nonzero(h1)*np.count_nonzero(h0)
        result.append(dict(u=u,scale=scale,b=b,P1=P1,P0=P0,
            projection_size_sum=len(P1)+len(P0),overlap=len(set(P1)&set(P0)),
            effective_P1=E1,effective_P0=E0,top_bit_structure=structure,
            marginal_D1_counts=h1.tolist(),marginal_D2_counts=h0.tolist(),
            marginal_total=1<<(3*u),p_max_D1=float(p1),p_max_D2=float(p0),
            exact_class_p_max=p,table_p_max=row['p_max'],table_method=row['method'],
            table_p_max_se=row['p_max_se'],formula_p_max=candidate,formula_holds=matches,
            log2_ratio=float(math.log2(p/candidate)),reasons=reasons))
    save('projection.json',dict(method='exact selector class counting for r=2 at all widths',
        proof='D1=Sigma1(e)-Sigma1(e+q)+Ch(e,f,g)-Ch(e+q,f,g); D2=Sigma0(a)-Sigma0(a+q)+Maj(a,b,c)-Maj(a+q,b,c). Their independent laws determine the joint output bijectively.',rows=result))
    lines = ['# Two-round projection check','',
        'All class probabilities below are exact; main-table estimates retain their sampled labels. '
        'The selector class counts sum to 2^(3u) separately for D1 and D2, '
        'and p_max equals max Pr(D1) times max Pr(D2). '
        'The stored JSON contains both marginal histograms, effective XOR supports, and every failure reason.','',
        '| u | scaling | b | P1 | P0 | size sum | overlap | exact p_max | main p_max (method) | formula | holds |',
        '|---:|---|---:|---|---|---:|---:|---:|---|---:|---|']
    for x in result:
        lines.append(f"| {x['u']} | {x['scale']} | {x['b']} | {x['P1']} | {x['P0']} | {x['projection_size_sum']} | {x['overlap']} | {x['exact_class_p_max']:.12g} | {x['table_p_max']:.12g} ({x['table_method']}) | {x['formula_p_max']:.12g} | {'yes' if x['formula_holds'] else 'no'} |")
    lines += ['', 'The fixed-XOR projection argument applies only to top-bit injection. '
        'For lower bits the entering paired words differ by modular addition, which produces variable XOR carry chains. '
        'ARX.projection returns a set and therefore does not cancel duplicate rotations, while the actual Sigma XOR does. '
        'There are two independent selector coins in the joint output; the generic exponent has +2, '
        'and collisions can make one or both redundant, so a universal +1 is invalid. '
        'For top-bit injection, modulo reduction removes the sign freedom of a projected top bit, '
        'and projected sign bits can also have deficient rank. '
        'The overlap between P1 and P0 does not itself cause joint collisions, because their two independent '
        'marginal offsets can be recovered from output a and e.','', 'Every failing case:', '']
    for x in result:
        if not x['formula_holds']:
            lines.append(f"- u={x['u']}, {x['scale']}, b={x['b']}: exact/formula = 2^({x['log2_ratio']:.6g}). "+' '.join(x['reasons']))
    (ROOT/'PROJECTION.md').write_text('\n'.join(lines)+'\n')


def base_dependence():
    u,j = 4,8
    rng = np.random.default_rng(20261216)
    blocks = [base_block(u),[0]*16,rng.integers(0,16,size=16).tolist()]
    blocks[1][j] = blocks[0][j]
    result = []
    for row in rows():
        if row['u']!=u or row['r']!=3:
            continue
        b,scale = row['b'],row['scale']
        a = ARX(u,scale)
        m = a.mask
        q = [((B[j]^(1<<b))-B[j])&m for B in blocks]
        original = {tuple(off):count for off,count in row['distribution']}
        distributions = [original if v==q[0] else
                         {tuple((-v)&m for v in off):count for off,count in original.items()}
                         for v in q]
        tv = []
        for first,second in ((0,1),(0,2),(1,2)):
            h,g = distributions[first],distributions[second]
            distance = sum(abs(h.get(v,0)-g.get(v,0)) for v in h.keys()|g.keys())/(2*(1<<32))
            tv.append(dict(blocks=[first,second],total_variation=distance,method='exact via bijection'))
        # Verify the relabeling pointwise against independent vector steps.
        s1,s0 = (np.array(t,dtype=np.uint32) for t in sigma_tables(u,scale))
        x = rng.integers(0,16,size=(4096,8),dtype=np.uint32)
        k0 = (a.K[j+1]+blocks[0][j+1])&m
        def evaluate(state,qq,B):
            y = state.copy()
            y[:,[0,4]] = (y[:,[0,4]]+qq)&m
            for t in (j+1,j+2):
                k = (a.K[t]+B[t])&m
                state,y = step(state,k,s1,s0,m),step(y,k,s1,s0,m)
            return (state-y)&m
        off = evaluate(x.copy(),q[0],blocks[0])
        for idx,B in enumerate(blocks):
            shifted = x.copy()
            reverse = q[idx]!=q[0]
            if reverse:
                shifted[:,[0,4]] = (shifted[:,[0,4]]+q[0])&m
            ki = (a.K[j+1]+B[j+1])&m
            shifted[:,7] = (shifted[:,7]+k0-ki)&m
            want = (-off)&m if reverse else off
            assert np.array_equal(evaluate(shifted,q[idx],B),want)
        result.append(dict(scale=scale,b=b,q_by_block=q,pairs=tv,
                           pointwise_bijection_checks=4096,method='exact via bijection'))
    save('base_dependence.json',dict(u=u,r=3,seed=20261216,blocks=blocks,
        proof='After injection the state is uniform. Absorb the first following round constant into its entering h; the final round constant cancels from the offset. If q changes sign, exchange the two paired evaluations, reflecting every offset. This is a bijection of all states.',
        caveat='At u=4 the truncated padding length is zero, so default and zero-except-word-j blocks are identical.',rows=result))
    lines=['# Base-block dependence','',
        'All total variation distances are exact, obtained from the stored u=4 histograms by a proved state bijection. '
        'The bijection was also checked pointwise on 4096 states per scaling and bit. '
        'Blocks are default (0), zero except unchanged word j (1), and seeded random (2); '
        'their complete words are in the JSON. At u=4, blocks 0 and 1 coincide because the padding length truncates to zero.','',
        '| scaling | b | q for blocks 0,1,2 | TV(0,1) exact | TV(0,2) exact | TV(1,2) exact |',
        '|---|---:|---|---:|---:|---:|']
    for x in result:
        values=[v['total_variation'] for v in x['pairs']]
        lines.append(f"| {x['scale']} | {x['b']} | {x['q_by_block']} | {values[0]:g} | {values[1]:g} | {values[2]:g} |")
    lines += ['', 'For three active rounds, changing later base words only translates a uniform entering h or cancels in the final subtraction. '
        'A changed injection-word bit can reverse q, reflecting the distribution. '
        'For a non-top bit the unchanged shifted copies of -q at output words c and g make the reflected support disjoint, giving TV=1; '
        'the top-bit shift equals its own negative and gives TV=0.']
    (ROOT/'BASE_BLOCK.md').write_text('\n'.join(lines)+'\n')


def reference():
    n,M = 1<<24,1<<32
    seed = 20261216
    rng = np.random.default_rng(seed)
    # Distinct sampled inputs: evaluate the same two lazily generated tables consistently.
    # Odd multiplication permutes the 32-bit domain; each table has an independent seed.
    state = (np.arange(n,dtype=np.uint64)*np.uint64(0x9e3779b1))&np.uint64(M-1)
    keys = rng.integers(0,1<<64,size=2,dtype=np.uint64)
    first = mix64(state^keys[0])&np.uint64(M-1)
    second = mix64(state^keys[1])&np.uint64(M-1)
    offset = np.zeros(n,dtype=np.uint32)
    same = np.zeros(n,dtype=np.uint32)
    for word in range(8):
        shift = np.uint64(4*word)
        a,b = (first>>shift)&np.uint64(15),(second>>shift)&np.uint64(15)
        offset |= (((a-b)&np.uint64(15))<<shift).astype(np.uint32)
        same |= (((a-a)&np.uint64(15))<<shift).astype(np.uint32)
    _,same_counts = np.unique(same,return_counts=True)
    values,counts = np.unique(offset,return_counts=True)
    same_summary,independent = summary(same_counts),summary(counts)
    assert same_summary['p_max']==1 and same_summary['support']==1
    # Exercise exactly the native sort/count/statistics path used by sampled ARX tables.
    prefix = ROOT/'.work/reference_native'
    config = prefix.with_suffix('.txt')
    table_keys = [[int(key)&0xffffffff,int(key)>>32]+[0]*14 for key in keys]
    config.write_text(' '.join(map(str,[4,2,n,8,0,seed,prefix,
                                      *table_keys[0],*table_keys[1],0,0,0,0,3])))
    subprocess.run([str(build()),str(config)],check=True)
    native = []
    for r,stats in ((2,same_summary),(3,independent)):
        raw = json.loads(Path(str(prefix)+f'_r{r}.json').read_text())
        for key in ('n','support','max_count'):
            assert raw[key]==stats[key]
        assert math.isclose(raw['sum_squares']/n**2,stats['P2'],rel_tol=1e-12)
        assert math.isclose(raw['entropy'],stats['entropy'],rel_tol=1e-12,abs_tol=1e-12)
        native.append(raw)
    assert native[0]['max_key']==0
    assert native[1]['max_key']==int(values[np.argmax(counts)])
    collision_pairs = int(np.sum(counts.astype(np.int64)*(counts.astype(np.int64)-1))//2)
    expected_pairs = n*(n-1)/(2*M)
    interval = poisson.interval(.95,expected_pairs)
    P2_unbiased = 2*collision_pairs/(n*(n-1))
    word_checks = []
    for word in range(8):
        h = np.bincount((offset>>np.uint32(4*word))&np.uint32(15),minlength=16)
        chi2 = float(np.sum((h-n/16)**2/(n/16)))
        from scipy.stats import chi2 as chi_square
        word_checks.append(dict(word=word,counts=h.tolist(),chi2=chi2,
                                p_value=float(chi_square.sf(chi2,15))))
    save('reference.json',dict(u=4,n=n,method='sampled distinct states',seed=seed,
        table_keys=[int(v) for v in keys],table_generator='two independently keyed counter mixers, low 32 bits, split into eight 4-bit words',
        same_table=same_summary,independent_tables=independent,native_summaries=native,
        native_summary_parity='OK: counts, support, mode and tie choice, P2, entropy',
        uniform_ensemble_p=1/M,independent_P2_unbiased=P2_unbiased,
        collision_pairs=collision_pairs,expected_collision_pairs=expected_pairs,
        poisson_95_collision_interval=list(interval),
        collision_check_inside_95=bool(interval[0]<=collision_pairs<=interval[1]),
        word_uniformity=word_checks,
        interpretation='Independent random tables give uniform offsets in the ensemble. A fixed seeded pair has a random occupancy histogram, not exactly equal atom counts. The mixer is a reproducible pseudorandom surrogate, not a proof of independence. Empirical mode/support/entropy at n<2^32 are not population uniformity tests.'))
    lines=['# Random-table reference check','',
        f'Sampled {n:,} distinct u=4 states using seed {seed}; both tables are fixed, lazily evaluated pseudorandom functions with separate keys. '
        'The identical-table offset is always zero. Both offset arrays were independently regenerated '
        'in the native kernel and passed through its shared sort/count/statistics path; '
        'support, modal count and tie choice, P2, and entropy agree with the Python summary function.','',
        '| check | method | p_max | support | P2 (empirical) | entropy |',
        '|---|---|---:|---:|---:|---:|']
    for label,stats in [('same table',same_summary),('independent tables',independent)]:
        lines.append(f"| {label} | sampled | {stats['p_max']:.12g} | {stats['support']} | {stats['P2']:.12g} | {stats['entropy']:.9f} |")
    lines += ['', f'The independent-table collision count is {collision_pairs:,}, versus the uniform-ensemble expectation '
        f'{expected_pairs:.6f} and Poisson 95% interval [{interval[0]:.0f}, {interval[1]:.0f}]. '
        f'The unbiased collision estimate of P2 is {P2_unbiased:.12g}, versus the uniform value {1/M:.12g}. '
        'All eight word-marginal uniformity tests and counts are stored in the JSON.','',
        'Exact equality of atom masses is not the correct requirement for one fixed random table pair: '
        'even exhaustive sampling of 2^32 inputs gives random occupancies (mean one per output). '
        'Uniformity holds over the random-table ensemble. '
        'At this sample size, empirical support and entropy are bounded by 2^24 and 24 bits; '
        'they cannot recover population support 2^32 or entropy 32 bits.']
    (ROOT/'REFERENCE.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('item',choices=('fits','projection','base','reference'))
    args = parser.parse_args()
    globals()[{'base':'base_dependence'}.get(args.item,args.item)]()
    print('OK',args.item,flush=True)
