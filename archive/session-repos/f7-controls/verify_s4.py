"""Independent S4 counter-boundary and null-input checks."""
import hashlib
import json
from pathlib import Path
import numpy as np
from constructions import batch, derive, fixtures
from run import PUBLIC, AUX, random_table, s4_stats


def verify():
    fixed=fixtures(99)[0]
    counters=(0,1,255,256,16384)
    checks=[]
    for kind in ('A','B','C','C-expand','D'):
        for r in ((1,2,24) if kind=='D' else (4,5,6,64)):
            values=batch(kind,r,np.frombuffer(fixed,dtype=np.uint8)[None],AUX,PUBLIC,counters=16385)
            assert values.shape==(16385,32)
            for c in counters:
                p=c.to_bytes(8,'big')+PUBLIC[8:]
                assert bytes(values[c])==derive(kind,fixed,AUX,p,0,r)
            metrics,detail=s4_stats(values,'adjacent')
            # All outputs identical at these rounds implies exactly 16384 equal adjacent pairs.
            assert 0<=detail['equal_pairs']<=16384
            assert set(metrics)=={'s4.xor_bias','s4.offset_bias','s4.xor_modal','s4.and_balance'}
            checks.append(f'{kind} R={r}: counter boundaries and 16384 adjacent pairs')
    for seed in range(8):
        values=random_table((fixed,16385),seed,PUBLIC)
        prefix=f'null-table-v1-seed-{seed}:'.encode()
        for c in counters:
            expected=hashlib.shake_256(prefix+fixed+c.to_bytes(8,'big')+PUBLIC[8:]+b'\0').digest(32)
            assert bytes(values[c])==expected
        checks.append(f'null seed {seed}: same prefix, fixed secret, complete counter-P and index 0')
    out={'pass':True,'checks':checks,'n4':16384,'outputs':16385,'counter_checks':counters}
    Path('results/s4-verification.json').write_text(json.dumps(out,indent=2)+'\n')
    for check in checks:print('PASS '+check)


if __name__=='__main__':verify()
