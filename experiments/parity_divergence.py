"""Independent high-precision comparison of finite probability laws.
Each row gives multiplicity, probability numerator and reference numerator.
Natural logs, squared Hellinger convention 1 minus affinity.
"""
from decimal import Decimal as R, localcontext
from k_tv import ORDER
from itertools import product
from canonical_tv import partitions


def measures(rows):
    ptotal = R(sum(m*p for m,p,q in rows))
    qtotal = R(sum(m*q for m,p,q in rows))
    atoms = [(m,R(p)/ptotal,R(q)/qtotal) for m,p,q in rows]
    assert all(p >= 0 and q > 0 for m,p,q in atoms)
    affinity = sum(m*(p*q).sqrt() for m,p,q in atoms)
    return {
        'TV': sum(m*abs(p-q) for m,p,q in atoms)/2,
        'KL': sum(m*p*(p/q).ln() for m,p,q in atoms if p),
        'H²': 1-affinity,
        'Renyi(1/2)': -2*affinity.ln(),
        'Renyi(2)': sum(m*p*p/q for m,p,q in atoms).ln(),
    }


def checks():
    # Both positive deviations are merged. TV stays fixed but ratios differ.
    a = measures([(1,5,3),(1,4,3),(1,0,3)])
    b = measures([(1,9,6),(1,0,3)])
    assert abs(a['TV']-b['TV']) < R('1e-90')
    assert all(a[k]>b[k] for k in a if k!='TV')
    # Equal ratios within a pair, including a zero-mass class.
    a = measures([(1,1,1),(1,2,2),(1,0,1)])
    b = measures([(1,3,3),(1,0,1)])
    assert all(abs(a[k]-b[k]) < R('1e-90') for k in a)


def grid():
    """Check equality against cross products, independently of ratio rounding."""
    cases = tv_only = 0
    with localcontext() as ctx:
        ctx.prec = 65
        for f in partitions(3):
            for p in product(range(4),repeat=3):
                if sum(p) != 3:
                    continue
                for q in product(range(1,5),repeat=3):
                    if sum(q) != 6:
                        continue
                    initial = measures([(1,x,y) for x,y in zip(p,q)])
                    grouped = measures([(1, sum(p[i] for i in range(3) if f[i]==b),
                                         sum(q[i] for i in range(3) if f[i]==b))
                                        for b in set(f)])
                    sufficient = all(f[i]!=f[j] or p[i]*q[j]==p[j]*q[i]
                                     for i,j in product(range(3),repeat=2))
                    equal = {k for k in initial if abs(initial[k]-grouped[k])<R('1e-55')}
                    assert all(k in equal or grouped[k]<initial[k] for k in initial)
                    assert all((k in equal)==sufficient for k in initial if k!='TV')
                    assert not sufficient or 'TV' in equal
                    tv_only += equal=={'TV'}
                    cases += 1
    assert cases==500
    return cases, tv_only


def parity(precision):
    with localcontext() as ctx:
        ctx.prec = precision
        checks()
        H = (ORDER-1)//2
        B = 2**256-ORDER-1
        D = 2*H+B
        before = measures([(B,2,1),(2*H-B,1,1)])
        after = measures([(B,3,2),(H-B,2,2)])
        drop = {k:before[k]-after[k] for k in before}
        exact = {
            'TV': R(B*B)/(2*H*D),
            'KL': R(B)/D*(2*(R(4)/3).ln()+(R(2)/3).ln()),
            'H²': R(B)*(R(6).sqrt()-R(2).sqrt()-1)/R(2*H*D).sqrt(),
        }
        e = R(B)/(2*H)
        for a,k in [(R('0.5'),'Renyi(1/2)'), (R(2),'Renyi(2)')]:
            for c,values in [(1,before),(2,after)]:
                moment = (1+c*e*((1+R(1)/c)**a-1))/(1+e)**a
                assert abs(moment.ln()/(a-1)-values[k]) < R(10)**(4-precision)
        for k,v in exact.items():
            assert abs(drop[k]-v) < R(10)**(4-precision)
        assert all(v>0 for v in drop.values())
        return {k:(before[k],after[k],drop[k],drop[k]/before[k]) for k in before}


if __name__=='__main__':
    cases, tv_only = grid()
    print(f'{cases} comparisons passed, {tv_only} preserved TV alone')
    low, high = parity(130), parity(180)
    print('Metric      before         after          decrease       fraction lost')
    for key in high:
        assert all(abs((a-b)/b)<R('1e-45') for a,b in zip(low[key],high[key]))
        print(f'{key:11}', *(f'{v:.8e}' for v in high[key]))
