"""One-label estimates and concentration tests for LABEL_SPECTRUM.md."""
from itertools import combinations_with_replacement
from math import ceil, sqrt
import numpy as np


def gram(y):
    return (y[:, None] == y).astype(np.int64)


def check(fibers):
    # Integer numerators, with a common denominator equal to the fiber count.
    d = len(fibers[0][0])
    C = len(fibers[0][1])
    N = len(fibers)
    before = np.zeros((d,d), dtype=np.int64)
    after = np.zeros((C,d,d), dtype=np.int64)
    active = hits = 0
    touches = np.zeros(C, dtype=np.int64)
    for outputs, hashes in fibers:
        y = np.array(outputs)
        A = gram(y)
        B = np.array([gram(np.array([(int(x)&h).bit_count()%2 for x in y]))
                      for h in hashes])
        D = B-A
        assert D.min()>=0
        peak = D.sum(axis=0).max(axis=0)
        hits += peak.sum()
        active += len(set(y[peak>0]))
        touches += D.max(axis=1).sum(axis=1)
        before += A
        after += B
    # a = hits/(N*C*d). The squared Frobenius bound is averaged over children.
    delta = after-before
    assert (delta*delta).sum() <= hits*N*d
    assert max(touches)<=hits
    top = np.cumsum(np.linalg.eigvalsh(before)[::-1])
    for child,diff,t in zip(after,delta,touches):
        assert np.linalg.matrix_rank(diff)<=active
        assert np.abs(np.linalg.eigvalsh(diff)).sum()<=2*t+1e-8
        new = np.cumsum(np.linalg.eigvalsh(child)[::-1])
        for k in range(1,d+1):
            assert new[k-1]<=top[min(k+active,d)-1]+1e-8
            assert new[k-1]<=top[k-1]+sqrt(k)*np.linalg.norm(diff)+1e-8


def schedule():
    t = (5-sqrt(17))/2
    for m in range(1,20001):
        rank = ceil(m/2)
        assert ceil(m**t/2)+int(m/8) <= rank
    for log_m in (0,1,8,64,1024):
        log_L = 0
        for j in range(64):
            log_M = t**j * log_m
            assert abs(2*(log_L+log_M)-t*log_M-(2-t)*log_m)<1e-9
            log_L += t*log_M


if __name__=='__main__':
    cases = [(out,h) for out in combinations_with_replacement(range(4),4)
             for h in combinations_with_replacement(range(4),3)]
    for i,case in enumerate(cases):
        check([case])
        check([cases[(i+113*j)%len(cases)] for j in range(5)])
    schedule()
    print(2*len(cases),'label transitions and 20000 rank allowances passed')
