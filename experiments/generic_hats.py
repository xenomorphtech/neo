"""Finite checks for stability of the deletion simplices and hat projections."""
from fractions import Fraction as F
import numpy as np


def interpolate():
    mesh = [F(i,16) for i in range(17)]
    data = {F(0):F(0),F(1):F(0),F(1,3):F(0)}
    for n in (1,2,4,8):
        for i in range(n):
            data[F(2*i+1,2*n)] = (data[F(i,n)]+data[F(i+1,n)])/2+2*i+n
    def polynomial(x):
        total = 0
        for t,v in data.items():
            term = v
            for y in data:
                if y!=t:
                    term *= (x-y)/(t-y)
            total += term
        return total
    assert all(polynomial(x)==data[x] for x in mesh+[F(1,3)])
    for n in (1,2,4,8):
        for i in range(n):
            assert polynomial(F(2*i+1,2*n))-(polynomial(F(i,n))+polynomial(F(i+1,n)))/2==2*i+n


def trial(seed):
    rng = np.random.default_rng(seed)
    d = 12
    z = rng.random(d)
    t = rng.uniform(.2,.5,d)*rng.choice([-1,1],d)
    w = z[:,None]-np.diag(t)
    target = .9*z+.1*w.mean(axis=1)+rng.normal(size=d)*1e-6
    w += rng.normal(size=w.shape)*1e-6
    for i in range(d):
        mask = np.arange(d)!=i
        weights = np.linalg.solve(np.vstack((w[mask],np.ones(d))),np.r_[target[mask],1])
        assert weights.min()>0 and np.allclose((w@weights)[mask],target[mask])
    # Hat columns are negative and the first has uniformly bounded magnitudes.
    cols = -rng.uniform(.25,1,(d,11))
    basis,_ = np.linalg.qr(np.column_stack((cols[:,:1],target,cols[:,1:7])))
    later = cols[:,7:10]
    for j in (4,6,8):
        front = basis[:,1:j]
        assert np.linalg.matrix_rank(front.T@later)==3
        assert np.linalg.matrix_rank(later-basis[:,:j]@(basis[:,:j].T@later))==3


if __name__ == '__main__':
    interpolate()
    for i in range(80):
        trial(i)
    print('Generic hats: 15 exact midpoint assignments, 960 deletion simplices, 480 projected ranks')
