"""Check strict cutoff ties, isolated-hit accounting, and transfer classification."""
import json
from pathlib import Path
from calibration import calibrate


def verify():
    nulls=[{'seed':s,'metrics':{'m':s+1.0}} for s in range(8)]
    reals=[]
    for kind in ('A','B','C','D','C-expand'):
        for r in (2,3,4,5):
            value=9.0 if r==2 and kind in ('A','B','C') else 8.0 if r==4 and kind in ('A','D','C-expand') else 0.0
            reals.append({'construction':kind,'rounds':r,'common_rounds':r,'metrics':{'m':value}})
    rules,removed,grid=calibrate(reals,nulls,['m'])
    assert abs(rules['q999']['thresholds']['m']-7.993)<1e-12
    assert rules['family_wise']['thresholds']['m']==8.0
    assert removed['core_count']==2 and removed['core_isolated_count']==2 and removed['supplementary_count']==1
    assert rules['family_wise']['classification']['m']['shared_ABC_rounds']==[2]
    assert rules['family_wise']['classification']['m']['label']=='transfers'
    assert rules['family_wise']['floors']['m']['A']=={'own':2,'common':2}
    assert rules['family_wise']['floors']['m']['D'] is None
    assert grid['entry_count']==128
    # A statistic firing solely in the diagnostic alternative is not a core hit.
    for rec in reals:rec['metrics']['m']=9.0 if rec['construction']=='C-expand' else 0.0
    rules,_,_=calibrate(reals,nulls,['m'])
    assert rules['family_wise']['classification']['m']['label']=='does not fire'
    result={'pass':True,'checks':['linear eight-seed q999','strict ties at family maximum do not fire',
        'isolated core and supplementary removals counted separately','transfer uses shared A/B/C rounds',
        'diagnostic-only hits cannot classify core constructions','null round-grid coverage']}
    Path('results/calibration-verification.json').write_text(json.dumps(result,indent=2)+'\n')
    for check in result['checks']:print('PASS '+check)


if __name__=='__main__':verify()
