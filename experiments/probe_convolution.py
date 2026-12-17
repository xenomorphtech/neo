"""Check the sum test, its subspace obstruction and the inherited schedules."""
from random import Random

from four_agreement import spaces
from masked_probe import field
from probe_cone import transform
from second_compression import schedule


def check():
    rng = Random(721)
    q = 16
    subspaces = list(spaces(q))
    for _ in range(100):
        p = [0]+[rng.randrange(13) for _ in range(q-1)]
        conv = [sum(p[x]*p[x^z] for x in range(q)) for z in range(q)]
        assert transform(conv)==[x*x for x in transform(p)]
        assert sum(map(abs,transform(conv)))==q*sum(x*x for x in p)
        assert conv[0]<=max(p)*sum(p)
        for B in subspaces:
            assert sum(p[x] for x in B)**2<=sum(conv[x] for x in B)
    print(f'100 pair measures on {len(subspaces)} subspaces passed')


def obstruction():
    # Orthogonal splitting X + U + V of dimensions 2, 2, 4.
    mul,_ = field(4)
    X = set(range(4))
    hits = set()
    for c in range(16):
        D = {(u<<2) ^ (mul(c,u)<<4) for u in range(4)}
        assert not hits.intersection(D)
        hits.update(D-{0})
        B = {x for x in range(256) if all((x&y).bit_count()%2==0 for y in D)}
        assert X<=B and len(B)==64
    assert len(hits)==48
    print('16 kernels with disjoint nonzero parts preserve a common plane')


if __name__=='__main__':
    schedule(convolution=True)
    check()
    obstruction()
