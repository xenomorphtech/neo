"""Equal Grams with incompatible predictions, exact integer arithmetic."""
from random import Random
from itertools import combinations
import numpy as np


def trial(q, rng, repeats):
    # Enumerate measurement indices and every transcript of each sampled strategy.
    d = q**7
    points = np.array(np.unravel_index(np.arange(d), (q,)*7)).T
    shear = points.copy()
    shear[:,6] = (shear[:,6] + (points[:,0:6:2]*points[:,1:6:2]).sum(axis=1)) % q
    assert len(np.unique(np.ravel_multi_index(shear.T,(q,)*7))) == d
    def vector():
        return np.array([rng.randrange(q) for _ in range(7)])
    total = 0
    for _ in range(repeats):
        y = vector()
        y[-1] = rng.randrange(1,q)
        a = points @ vector() % q
        second = np.array([vector() for _ in range(q)])
        b = (points*second[a]).sum(axis=1) % q
        target = shear @ y % q
        counts = np.bincount((a*q+b)*q+target,minlength=q**3).reshape(q*q,q)
        assert np.all(q*counts.max(axis=1) <= 2*counts.sum(axis=1))
        total += np.count_nonzero(counts.sum(axis=1))
        i,j = rng.sample(range(d),2)
        for data in (points,shear):
            assert q*np.count_nonzero((points @ (data[i]-data[j])) % q == 0) == d
    return total


def transpose(q, size):
    # Build a polynomial with leading coefficient 1 for each transcript direction.
    from walsh_graph import mul, dot
    field = range(q)
    prod = np.array([[mul(a,b,q) for b in field] for a in field])
    pairing = np.array([[dot(a,b) for b in field] for a in field])
    checked = 0
    for x,u in combinations(range(1,q),2):
        # X(X+x)(X+u)(X+x+u) vanishes on the four-point span.
        polynomial = [prod[prod[t,t^x],prod[t^u,t^x^u]] for t in field]
        assert polynomial.count(0) == 4
        images = prod[:size,polynomial]
        for y in range(1,q):
            characters = pairing[y,images]
            _,counts = np.unique(characters,axis=0,return_counts=True)
            assert counts.max() <= 4
            checked += 1
    return checked


if __name__ == '__main__':
    rng = Random(2813)
    total = trial(3,rng,180) + trial(5,rng,40)
    print(f'Equal Gram shear: 220 adaptive strategies, {total} nonempty transcripts')
    directions = sum(transpose(q,size) for q,size in [(8,8),(16,8),(16,16)])
    print(f'Walsh transpose: {directions} query-pair and target tests')
