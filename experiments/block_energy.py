"""Exact mixed energy, pure exceptions and restriction checks for BLOCK_ENERGY.md."""
from fractions import Fraction as F
from itertools import product
from random import Random

from masked_probe import field
from probe_cone import transform


def verify():
    a,b = 4,16
    q,d = a*b,b*b
    small,_ = field(2)
    big,power = field(4)
    rng = Random(140)
    mixed = [bool(t%a and t//a) for t in range(q)]
    pairs = list(product(range(b),repeat=2))
    bank = [[big(c,y)^big(e,power(y,2)) for c,e in pairs] for y in range(b)]
    assert all(len(set(zip(bank[y],bank[z])))==d for y in range(1,b)
               for z in range(1,y))
    coeff = [i%a for i in range(d)]
    for trial in range(6):
        if trial:
            rng.shuffle(coeff)
        energy = []
        for u in range(q):
            counts = [0]*q
            for i,c in enumerate(coeff):
                counts[small(c,u%a)+a*bank[u//a][i]] += 1
            energy.append([t*t for t in transform(counts)])
        clean = [[v if not x or not y or (mixed[x] and mixed[y]) else 0
                  for y,v in enumerate(row)] for x,row in enumerate(energy)]
        total = sum(sum(row[1:]) for row in clean[1:])
        assert total<=(a-1)**2*d*d
        assert sum(sum(row[1:]) for row in energy[1:])==total+2*(a-1)*(b-1)*d*d
        for M,N in [(energy,clean),(list(zip(*energy)),list(zip(*clean)))]:
            for x,row in enumerate(N):
                if mixed[x]:
                    assert M[x]==row
                assert min(transform(row))>=0 and sum(transform(row))==q*d*d
            for mask in range(1,q):
                U = [x for x in range(q) if (mask&x).bit_count()%2==0]
                for x in U:
                    restricted = [v if y in U else 0 for y,v in enumerate(N[x])]
                    assert min(transform(restricted))>=0
        print(f'coupling {trial}, mixed energy {F(total,d*d)}, omitted energy 90')


def scale():
    lo,hi = F('4.91728'),F('4.91729')
    assert lo**3-5*lo**2+2<0<hi**3-5*hi**2+2
    x = 2/(lo-2/lo)
    assert x<F('.444') and F('.75')*x<F('.334')
    assert F('2.25')*x<1 and (2-x)/x>F('3.5')
    assert F('.06')*40>F('2.25') and F('.94')*2<F('2.25')<F('.94')*3


if __name__=='__main__':
    scale()
    verify()
