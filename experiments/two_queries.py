"""Exact tests of finite abelian duality and adaptive masked list counting."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import gcd
from random import Random


def margins():
    w, j, e, loss, r = map(F, ('3.5008','1.80032','.09984','.04912','1.56155'))
    assert (2-j)/2 == e == 2*j-w
    assert (w-r*F('.9152'))/2-F('.992') < F('.044')
    assert loss-F('.0128') == F('.03632')
    assert F('.2')-2+e+F('.5008')+F('1.4976')-F('.4992') < -loss
    for f in [F(0), F('.044')]:
        assert f-e < -loss
        assert w-F('3.5')-2*f+(f-e)/2 <= -loss


def elements(moduli):
    return list(product(*(range(m) for m in moduli)))


def add(x, y, moduli):
    return tuple((a+b) % n for a,b,n in zip(x,y,moduli))


def apply(matrix, x, target):
    return tuple(sum(a*b for a,b in zip(row,x)) % n for row,n in zip(matrix,target))


def dual(matrix, source, target):
    # Standard cyclic pairings have phase a*b/n in each factor.
    return [[matrix[i][j]*m//n for i,n in enumerate(target)]
            for j,m in enumerate(source)]


def abelian(rng):
    source, target = [rng.choice([(3,), (4,6), (8,2), (9,3), (6,6), (12,)])
                      for _ in range(2)]
    def hom():
        return [[rng.randrange(gcd(n,m))*(n//gcd(n,m)) for m in source] for n in target]
    f,g = hom(),hom()
    ft,gt = [dual(t,source,target) for t in (f,g)]
    a,b = elements(source),elements(target)
    assert dual(ft,target,source) == f
    left = sum(apply(f,x,target)==apply(g,x,target) for x in a)
    right = sum(apply(ft,t,source)==apply(gt,t,source) for t in b)
    assert left*len(b) == right*len(a)
    # Quotient by a cyclic subgroup which need not be a coordinate factor.
    h = rng.choice(b)
    subgroup = {tuple(0 for _ in target)}
    z = h
    while z not in subgroup:
        subgroup.add(z)
        z = add(z,h,target)
    ann = [t for t in b if sum(F(u*v,n) for u,v,n in zip(t,h,target)) % 1 == 0]
    assert len(ann)*len(subgroup) == len(b)
    def diff(x,y):
        return add(x,tuple(-v for v in y),target)
    collapsed = sum(diff(apply(f,x,target),apply(g,x,target)) in subgroup for x in a)
    restricted = sum(apply(ft,t,source)==apply(gt,t,source) for t in ann)
    assert collapsed*len(ann) == restricted*len(a)
    x,y = rng.choice(a),rng.choice(a)
    assert diff(apply(f,add(x,y,source),target),apply(f,x,target)) == apply(f,y,target)
    return 1 < len(subgroup) < len(b)


def adaptive(rng):
    d,m = 32,8
    rows = [[rng.randrange(4) for _ in range(d)] for _ in range(m)]
    labels = [rng.randrange(7) for _ in range(d)]
    light = {z for z,n in Counter(labels).items() if n <= 6}
    mask = [[rng.random() < .8 for _ in range(d)] for _ in range(m)]
    j,k = 3,2
    sites = [set(rng.sample(range(4),j)) for _ in range(m)]
    hits = energy = trace = 0
    for x,row in enumerate(rows):
        second = [rng.randrange(m) for _ in range(4)]
        answers = {(a,b):set(rng.sample(range(7),k)) for a,b in product(range(4),repeat=2)}
        guesses = {(a,z) for a in sites[x] for b in sites[second[a]]
                   for z in answers[a,b] if z in light}
        assert len(guesses) <= j*j*k
        counts = Counter((a,z) for i,(a,z) in enumerate(zip(row,labels))
                         if mask[x][i] and z in light)
        energy += sum(t*t for t in counts.values())
        trace += sum(mask[x][i] and mask[x][l] and labels[i] in light
                     and labels[i]==labels[l] and row[i]==row[l]
                     for i,l in product(range(d),repeat=2))
        for i,(a,z) in enumerate(zip(row,labels)):
            t = second[a]
            b = rows[t][i]
            if mask[x][i] and a in sites[x] and b in sites[t] and z in answers[a,b] & light:
                assert (a,z) in guesses
                hits += 1
    assert trace == energy and hits**2 <= m*j*j*k*trace
    return hits


if __name__ == '__main__':
    margins()
    rng = Random(3632)
    proper = sum(abelian(rng) for _ in range(800))
    hits = sum(adaptive(rng) for _ in range(300))
    assert proper > 300 and hits > 0
    print(f'Two queries: 800 abelian tests ({proper} proper nonzero kernels), '
          f'300 adaptive masked traces ({hits} hits), exact margins')
