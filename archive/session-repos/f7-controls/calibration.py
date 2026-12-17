"""Empirical seed quantiles and the requested maximum over seed/round null entries."""
import numpy as np

CORE = ('A','B','C','D')


def classify(reals, thresholds):
    kinds=sorted({x['construction'] for x in reals})
    floors,classification={},{}
    for metric,cutoff in thresholds.items():
        floors[metric]={};firing={}
        for kind in kinds:
            hits=[x for x in reals if x['construction']==kind and x['metrics'][metric]>cutoff]
            firing[kind]=sorted(x['rounds'] for x in hits)
            top=max(hits,key=lambda x:x['rounds']) if hits else None
            floors[metric][kind]=({'own':top['rounds'],'common':top['common_rounds']} if top else None)
        shared=sorted(set(firing.get('A',())) & set(firing.get('B',())) & set(firing.get('C',())))
        label='transfers' if shared else 'layout-specific' if any(firing.get(k) for k in CORE) else 'does not fire'
        classification[metric]={'label':label,'shared_ABC_rounds':shared,'firing_rounds':firing}
    return {'thresholds':thresholds,'floors':floors,'classification':classification}


def calibrate(reals, nulls, metrics):
    available=set.intersection(*(set(x['metrics']) for x in nulls))
    metrics=[m for m in metrics if m in available]
    grid=sorted({(r['construction'],r['rounds'],r['common_rounds']) for r in reals if r['construction'] in CORE})
    # The function T and the S4 input contain no R, so actual reuse is exact,
    # rather than an assumption about independent simulations at each round.
    entries=[{'seed':n['seed'],'construction':kind,'rounds':r,'common_rounds':common,
              'metrics':{m:n['metrics'][m] for m in metrics}}
             for n in nulls for kind,r,common in grid]
    q={m:float(np.quantile([n['metrics'][m] for n in nulls],.999,method='linear')) for m in metrics}
    f={m:float(max(e['metrics'][m] for e in entries)) for m in metrics}
    rules={'q999':classify(reals,q),'family_wise':classify(reals,f)}
    removed=[]
    for metric in metrics:
        for rec in reals:
            value=rec['metrics'][metric]
            if q[metric]<value<=f[metric]:
                kind,r=rec['construction'],rec['rounds']
                rounds=sorted(x['rounds'] for x in reals if x['construction']==kind)
                position=rounds.index(r)
                neighbors=rounds[max(0,position-1):position]+rounds[position+1:position+2]
                qhits=rules['q999']['classification'][metric]['firing_rounds'][kind]
                isolated=not any(x in qhits for x in neighbors)
                removed.append({'statistic':metric,'construction':kind,'rounds':r,
                    'common_rounds':rec['common_rounds'],'value':value,'q999':q[metric],
                    'family_wise_cutoff':f[metric],'isolated':isolated})
    removed_summary={'core_count':sum(x['construction'] in CORE for x in removed),
        'core_isolated_count':sum(x['construction'] in CORE and x['isolated'] for x in removed),
        'supplementary_count':sum(x['construction'] not in CORE for x in removed),
        'entries':removed,'isolated_definition':'No adjacent sampled grid point in the same construction/statistic also fires under q999.'}
    null_grid={'round_independent':True,'entry_count':len(entries),'seeds':len(nulls),
        'explanation':'The same seeded function and identical inputs are reused at each round; '
                      'no round-domain separation was introduced. These are repeated evaluations, not independent draws.',
        'entries':entries}
    return rules,removed_summary,null_grid
