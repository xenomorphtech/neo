"""Endpoint distances, matrix-preserving recombination and spectral trimming."""
from fractions import Fraction as F
from itertools import product
import numpy as np


def exact():
    ts = (F(1,3),F(2,3),F(1))
    for a,b,c,d in product(range(-3,4),repeat=4):
        for t in ts:
            assert (a+t*b)/(1+t)*((1+t)*c)+b*(d-t*c)==a*c+b*d
            assert abs((1+t)*c)+abs(d-t*c)<=3*abs(c)+abs(d)
        if abs(a)>=1 and abs(d)>=1:
            assert any(min(abs(a+t*b),abs(c+t*d))>=F(1,8) for t in ts)


def residual(z,prev):
    if not prev:
        return z
    q,_ = np.linalg.qr(np.column_stack(prev))
    return z-q@(q.T@z)


def trial(seed):
    rng = np.random.default_rng(seed)
    n,s = 60,10
    basis,_ = np.linalg.qr(rng.normal(size=(n,n)))
    front = basis[:,1:18]
    back = basis[:,42:]
    matrices = [[],[],[]]
    before = np.zeros((n,n))
    after = before.copy()
    charges = np.zeros((4,n))
    choices = []
    primary = []
    for i in range(s):
        u,w = -rng.random((2,n))
        v,z = rng.normal(size=(2,n))
        f,g = sorted(rng.integers(0,4,2),reverse=True)
        v,z = v/4**f,z/4**g
        charges[f] += abs(v)
        charges[g] += abs(z)
        before += np.outer(u,v)+np.outer(w,z)
        early,late = (u,w) if i%2 else (w,u)
        bound = min(np.linalg.norm(residual(front.T@early,matrices[0])),
                    np.linalg.norm(residual(back.T@late,matrices[1])))
        for t in (1/3,2/3,1):
            y = (u+t*w)/(1+t)
            l,r = front.T@y,back.T@y
            if min(np.linalg.norm(residual(l,matrices[0])),
                   np.linalg.norm(residual(r,matrices[1])))>=bound/16:
                break
        else:
            raise AssertionError('no admissible slope')
        after += np.outer(y,(1+t)*v)+np.outer(w,z-t*v)
        matrices[0].append(l)
        matrices[1].append(r)
        matrices[2].append((1+t)*v)
        choices.append((f,g,(1+t)*v,z-t*v))
        primary.append(y)
    assert np.allclose(before,after)
    updated = np.zeros_like(charges)
    for f,g,v,z in choices:
        updated[f] += abs(v)
        updated[g] += abs(z)
    budget = max(4**j*max(c) for j,c in enumerate(charges))
    assert all(max(c)*4**j<=4*budget for j,c in enumerate(updated))
    for vectors in matrices:
        m = np.column_stack(vectors)
        m /= np.linalg.norm(m,axis=0).max()
        delta = np.min(abs(np.diag(np.linalg.qr(m)[1])))
        assert np.count_nonzero(np.linalg.svd(m,compute_uv=False)<delta**4/16)<s/4
    y = np.column_stack(primary)
    for j in (18,24,32,42):
        for mat,end in ((basis[:,1:j].T@y,front.T@y),(basis[:,j:].T@y,back.T@y)):
            assert np.linalg.eigvalsh(mat.T@mat-end.T@end).min()>-1e-8


if __name__ == '__main__':
    exact()
    for i in range(96):
        trial(i)
    print('Hat pairs: 2401 exact cases, 960 paired steps and 768 endpoint comparisons')
