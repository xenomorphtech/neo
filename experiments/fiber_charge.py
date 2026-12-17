"""Exact collision accounting and numerical trace norm checks for FIBER_CHARGE.md."""
from fractions import Fraction as Q
from itertools import combinations_with_replacement
import numpy as np


def check(groups):
    d = len(groups[0][0])
    charge = [0]*d
    width = 0
    total = np.zeros((d,d))
    for outputs, masks in groups:
        c = len(masks)
        hits = [sum((z & h).bit_count()%2 == 0 for h in masks) if z else 0
                for z in range(4)]
        M = np.array([[hits[x^y] for x in outputs] for y in outputs])
        caps = M.max(axis=0).tolist()
        active = {x for x,a in zip(outputs,caps) if a}
        assert (M*M).sum() <= sum(caps)**2
        assert np.linalg.matrix_rank(M) <= len(active)
        D = M/c
        norm = np.abs(np.linalg.eigvalsh(D)).sum()/d
        assert norm <= 2+1e-12
        assert norm**2 <= len(active)*(sum(caps)/(d*c))**2+1e-12
        width += len(active)
        total += D
        charge = [v+Q(a,c) for v,a in zip(charge,caps)]
    R = len(groups)
    mass = max(charge)/R
    z = np.abs(np.linalg.eigvalsh(total/R)).sum()/d
    assert z**3 <= float(2*width*mass**2/R)+1e-12
    return width, mass


def main():
    cases = [(out,h) for out in combinations_with_replacement(range(4),4)
             for h in combinations_with_replacement(range(4),2)]
    for case in cases:
        check([case])
    for i in range(len(cases)):
        check([cases[(i+j*71)%len(cases)] for j in range(7)])
    # Only one fiber changes. A linear average-rank bound would fail.
    for R in (16,64,256):
        width,a = check([((0,0,1,1),(2,))]+[((0,0,1,1),(1,))]*(R-1))
        assert width == 2 and a == Q(1,R)
        assert Q(1,2*R)**2 > width*a*a/R
    print('350 single and 350 mixed fiber checks, 3 sparse counterexamples passed')


if __name__ == '__main__':
    main()
