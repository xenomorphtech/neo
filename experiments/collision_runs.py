"""Exact checks of the level count and light-row transfer."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from random import Random

from four_agreement import spaces
from probe_cone import transform


def levels(word):
    a,b = 1,1
    for side in word:
        if side=='A':
            a *= 2
        else:
            b *= 2
        yield side,a,b


def runs():
    rng = Random(316)
    n,q = 4,16
    visits = 0
    for size in (1,4,16,64):
        maps = [[rng.randrange(q) for _ in range(n)] for _ in range(size)]
        def evaluate(cols,x):
            y = 0
            for j,c in enumerate(cols):
                if x>>j&1:
                    y ^= c
            return y
        dual = [[sum(((c&z).bit_count()%2)<<j for j,c in enumerate(cols))
                 for z in (1,2,4,8)] for cols in maps]
        rows = {s:[[evaluate(cols,x) for cols in family] for x in range(q)]
                for s,family in zip('AB',(maps,dual))}
        def collision(row):
            return sum(v*v for v in Counter(row).values())
        costs = {s:[q*collision(row) for row in rows[s]] for s in 'AB'}
        for positions in combinations(range(2*n),n):
            word = ''.join('A' if i in positions else 'B' for i in range(2*n))
            hits = {s:[0]*q for s in 'AB'}
            touched = {s:[set() for _ in range(q)] for s in 'AB'}
            record = 1
            for side,a,b in levels(word):
                h,k = (a,b) if side=='A' else (b,a)
                U = list(range(0,q,k))
                for x in U:
                    old = [y//(h//2) for y in rows[side][x]]
                    sites = set(old)
                    touched[side][x].update(i for i,y in enumerate(old) if (y^1) in sites)
                    if size>=2*len(touched[side][x]):
                        assert 4*costs[side][x]>=h*size**2
                if h>record:
                    record = h
                    for x in U:
                        if size>=2*len(touched[side][x]):
                            hits[side][x]+=h//2
                visits += 1
            for s in 'AB':
                assert all(u*size**2<=4*v for u,v in zip(hits[s],costs[s]))
    print(f'Checked untouched masses and level sums at {visits} states')


def light():
    rng = Random(19)
    q = 16
    for _ in range(25):
        p = [rng.randrange(10) for x in range(q)]
        assert sum(map(abs,transform(p)))**2 <= q*q*max(p)*sum(p)
        for B in spaces(q):
            dual = [w for w in range(q) if all((w&x).bit_count()%2==0 for x in B)]
            assert q*sum(p[x] for x in B)==len(B)*sum(transform(p)[w] for w in dual)
    assert F('.14')<F('.44') and F('.44')+F('.14')<1
    assert F('.20')*F('.489')*F('1.5')>F('.06')
    print('25 light test functions, all subspaces and both early transfer margins passed')


if __name__=='__main__':
    runs()
    light()
