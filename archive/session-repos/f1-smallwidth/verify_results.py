"""Check delivered coverage, histogram invariants, fit residuals, and reference evidence."""
import json
import math
import re
from collections import Counter
import numpy as np
from tables import ROOT, base_block, summary


def read(name):
    return json.loads((ROOT/'results'/name).read_text())


def main():
    all_rows = []
    for u in range(3,9):
        d = read(f'tables_u{u}.json')
        maxr = 4 if u==4 else 5
        expected = {(s,b,r) for s in ('floor','round') for b in range(u) for r in range(1,maxr+1)}
        assert {(v['scale'],v['b'],v['r']) for v in d['rows']}==expected
        assert len(d['rows'])==len(expected)
        for v in d['rows']:
            exact = u<=4 or v['r']==1
            assert v['method']==('exact' if exact else 'sampled')
            n = 1<<(8*u) if exact else 1<<(26 if u==5 else 24)
            assert v['n']==n
            assert 1<=v['support']<=n
            assert v['p_max']==v['max_count']/n
            assert 1/v['support']<=v['p_max']<=1
            assert v['p_max']**2<=v['P2']+1e-15
            assert 1/v['support']<=v['P2']+1e-15<=v['p_max']+2e-15
            assert -1e-12<=v['entropy']<=math.log2(v['support'])+1e-10
            B = base_block(u)
            q = ((B[8]^(1<<v['b']))-B[8])&((1<<u)-1)
            if v['r']<=4:
                for idx in (v['r']-1,v['r']+3):
                    assert v['max_offset'][idx]==(-q)&((1<<u)-1)
            if exact:
                assert v['p_max_se']==0
            else:
                assert math.isclose(v['p_max_se'],math.sqrt(v['p_max']*(1-v['p_max'])/n),rel_tol=1e-13)
                assert v['support_kind']=='observed only'
                assert math.isclose(v['P2_unbiased'],(v['sum_squared_counts']-n)/(n*(n-1)),rel_tol=1e-13,abs_tol=1e-30)
            if u<=4 and v['r']<=3:
                dist = v['distribution']
                assert dist==sorted(dist)
                assert len({tuple(offset) for offset,_ in dist})==len(dist)
                stats = summary([count for _,count in dist])
                for key in ('n','support','max_count','p_max','P2','entropy'):
                    assert math.isclose(stats[key],v[key],rel_tol=1e-12,abs_tol=1e-12)
                assert next(offset for offset,count in dist if count==v['max_count'])==v['max_offset']
            all_rows.append(v)
        # Through r=5, the shifted words retain every earlier variable offset.
        # Each later histogram must therefore refine the earlier histogram.
        for scale in ('floor','round'):
            for b in range(u):
                group = sorted((v for v in d['rows'] if v['scale']==scale and v['b']==b),
                               key=lambda v:v['r'])
                for earlier,later in zip(group,group[1:]):
                    assert later['p_max']<=earlier['p_max']
                    assert later['support']>=earlier['support']
                    assert later['P2']<=earlier['P2']+1e-15
                    assert later['entropy']>=earlier['entropy']-1e-10
    index = {(v['u'],v['scale'],v['r'],v['b']):v for v in all_rows}
    fits = read('width_fits.json')
    for f in fits['fits']:
        if len(f['widths'])==1:
            assert f['c'] is None and f['k'] is None
            continue
        residuals = []
        for u,expected in zip(f['widths'],f['residual_log2_p']):
            v = index[u,f['scale'],f['r'],f['b']]
            residual = math.log2(v['p_max'])-(-f['c']*u+f['k'])
            assert math.isclose(residual,expected,abs_tol=1e-12)
            residuals.append(residual)
        assert abs(sum(residuals))<1e-10
    projection = read('projection.json')
    assert len(projection['rows'])==sum(2*u for u in range(3,9))
    for v in projection['rows']:
        h1,h0 = v['marginal_D1_counts'],v['marginal_D2_counts']
        assert sum(h1)==sum(h0)==v['marginal_total']
        p = max(h1)*max(h0)/v['marginal_total']**2
        assert p==v['exact_class_p_max']
        assert (p==v['formula_p_max'])==v['formula_holds']
        if not v['formula_holds']:
            assert v['reasons']
        main_row = index[v['u'],v['scale'],2,v['b']]
        if main_row['method']=='exact':
            assert main_row['p_max']==p
    base = read('base_dependence.json')
    assert len(base['rows'])==8
    for v in base['rows']:
        for pair in v['pairs']:
            i,j = pair['blocks']
            assert pair['total_variation']==(0 if v['q_by_block'][i]==v['q_by_block'][j] else 1)
    reference = read('reference.json')
    assert reference['same_table']['support']==1
    assert reference['same_table']['p_max']==1
    assert reference['native_summary_parity'].startswith('OK')
    assert len(reference['native_summaries'])==2
    validation = read('validation.json')
    assert validation['parity']['status']=='OK'
    assert validation['width32']['support']==256
    execution = read('execution.json')
    assert execution['selftest']=='OK'
    assert execution['projected_all_eight_r5_case_minutes']>execution['cutoff_minutes']
    report = (ROOT/'REPORT.md').read_text().strip()
    sentences = re.split(r'(?<=[.!?])\s+(?=[A-Z])',report)
    assert len(sentences)==5,(len(sentences),sentences)
    result = dict(status='OK',main_rows=len(all_rows),methods=dict(Counter(v['method'] for v in all_rows)),
                  width_fit_series=len(fits['fits']),projection_cases=len(projection['rows']),
                  base_cases=len(base['rows']),report_sentences=len(sentences))
    (ROOT/'results/final_validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)


if __name__=='__main__':
    main()
