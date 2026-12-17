"""Exact checks of the two-stage strip split and horizon margins."""
from fractions import Fraction as Q
from random import Random

from four_agreement import spaces
from probe_cone import transform


def margins():
    a = Q('.489')
    assert 4*a*2/3 > Q('1.3')
    assert 4*a*a < 1 and 4*a > 1
    assert Q('.47') + Q('.0185') + Q('.0006') < Q('.48943')
    assert Q('.001') < min(Q('.48943')-Q('.47'),Q('.06'))
    assert Q('.084')*Q('1.5') > Q('.06')
    assert Q('.2')*a*Q('1.5') > Q('.06')
    # At 2i+6 the shortcut alone gives a power of q above three.
    assert Q('.08')*4**5 > 3
    for M in (1, 17, 1000, 10**6):
        j = 3
        while 3*Q(1,4)**(j-3) > a**j/(8000*M*j):
            j += 1
        eta = a**j/(8000*M*j)
        for i in range(3,j+100):
            assert min(eta, 3*Q(1,4)**(i-3)) <= a**i/(8000*M*i)
    print('Moment orders, exceptional density, factor and shortcut comparisons passed')


def basis_order(S):
    out = [0]
    for x in sorted(S):
        if x not in out:
            out += [x ^ y for y in out]
    assert set(out) == S
    return out


def tests():
    rng = Random(9803)
    q, d = 16, 21
    subspaces = list(spaces(q))
    maps = [[rng.randrange(q) for _ in range(4)] for _ in range(d)]
    R = []
    for x in range(q):
        law = [0]*q
        for cols in maps:
            y = 0
            for i,c in enumerate(cols):
                if x>>i & 1:
                    y ^= c
            law[y] += 1
        R.append([v*v for v in transform(law)])
    count = 0
    for mat in (R, list(zip(*R))):
        for B in subspaces:
            ordinary = [b for b in B if sum(mat[b]) <= 2*d*d]
            score = [sum(mat[b][z] for b in ordinary) for z in range(q)]
            P = sorted(range(1,q), key=score.__getitem__, reverse=True)[:7]
            cut = sum(score[z] for z in P)//5 + 1
            head = [z for z in P if score[z] >= cut]
            tail = [z for z in P if score[z] < cut]
            assert len(head)*cut <= sum(score[z] for z in P)
            assert sum(score[z]**2 for z in tail) <= cut*sum(score[z] for z in P)
            for A in subspaces:
                surviving = [z for z in head if z in A]
                f = [sum(mat[b][z] for z in surviving) for b in basis_order(B)]
                k = len(surviving)*d*d
                assert sum(sum(mat[b][z] for b in B) for z in tail if z in A) <= (
                    sum(score[z] for z in tail if z in A)
                    + (len(B)-len(ordinary))*len(set(tail)&A)*d*d)
                for m in (1,2,5,11):
                    moment = [v**m for v in f]
                    assert sum(moment) <= len(B)*(2*d*d)**m + (len(B)-len(ordinary))*k**m
                    coeffs = transform(moment)
                    assert min(coeffs) >= 0 and sum(coeffs) == len(B)*k**m
                    count += 1
    print(f'{count} adaptive strip moments checked on nested restrictions')


if __name__ == '__main__':
    margins()
    tests()
