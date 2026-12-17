"""Approximate both outputs of a dense polynomial, then restrict and filter."""
from fractions import Fraction as F
from itertools import product
import numpy as np
from scale_gap import response
from sparse_localization import projection


def exact():
    # The image has two coordinates. Include the input coordinates in the norm.
    v = [F(1,3), F(-1,2), F(1,6)]
    atoms = [(1,0,0,2,1), (0,-1,0,-1,2), (0,0,1,-1,-1)]
    mu = [sum(abs(w)*a[i] for w,a in zip(v,atoms)) for i in range(5)]
    for d in range(1,6):
        v2 = F(0)
        for choice in product(range(3), repeat=d):
            prob = F(1)
            for j in choice:
                prob *= abs(v[j])
            v2 += prob*sum((sum(F(atoms[j][i],d) for j in choice)-mu[i])**2
                           for i in range(5))
        moment = sum(abs(w)*sum(z*z for z in a) for w,a in zip(v,atoms))
        assert v2 == (moment-sum(z*z for z in mu))/d


def trial(seed):
    rng = np.random.default_rng(seed)
    n = 80
    v = rng.normal(size=(13,n))
    v /= abs(v).sum(axis=0).max()
    u = rng.uniform(-1,1,(n,len(v)))
    noise = rng.uniform(-.5,.5,(n,n))
    image = u@v+noise
    p,_,_ = response(v,1)
    assert np.count_nonzero(abs(p)>1e-10) == n*n
    draws = 16
    z = np.zeros_like(p)
    combined = np.vstack([np.eye(n),image/np.sqrt(n)])
    for j,col in enumerate(p.T):
        mass = abs(col).sum()
        probs = abs(col)/mass
        limit = mass**2*(1+1.5**2)/draws
        for _ in range(100):
            counts = rng.multinomial(draws,probs)
            sample = counts*np.sign(col)*mass/draws
            if np.linalg.norm(combined@(sample-col))**2 <= limit+1e-12:
                z[:,j] = sample
                break
        else:
            raise AssertionError('No acceptable draw')
        assert np.isclose(abs(z[:,j]).sum(),mass)
    assert np.count_nonzero(z,axis=0).max()<=draws
    assert np.linalg.norm(z-z.T)>1e-5
    # Form dictionary requirements after replacing the dense test.
    c = np.eye(24)[:,rng.integers(0,24,size=n)]
    demands = (c!=0)@(z!=0)
    assert np.count_nonzero(demands,axis=0).max()<=draws
    pick = rng.choice(24,22,replace=False)
    j = np.flatnonzero(~np.delete(demands,pick,axis=0).any(axis=0))
    assert len(j)>0
    assert np.allclose(np.delete((c@z)[:,j],pick,axis=0),0)
    dictionary = rng.normal(size=(len(j),24))
    assert np.allclose((dictionary@c@z)[:,j],(dictionary[:,pick]@c[pick]@z)[:,j])
    v2 = rng.normal(size=(5,n))
    r,_,_ = response((v2@z)[:,j],1)
    tail = rng.normal(size=(len(j),4))@rng.normal(size=(4,n))+dictionary@c
    q = projection((tail@z)[:,j]@r)
    assert np.trace(q)<=len(pick)+4+1e-8
    test = r@(np.eye(len(j))-q)
    mask = np.ix_(j,j)
    loss = np.sqrt(len(j))*np.linalg.norm((z-p)[:,j])
    assert np.trace(z[mask]@test) >= np.trace(p[mask])-len(v2)-np.trace(q)-loss-1e-8
    assert np.linalg.norm((tail@z)[:,j]@test)<1e-8


if __name__ == '__main__':
    exact()
    for seed in range(48):
        trial(seed)
    print('5 exact joint second moments, 3840 sampled columns and 48 restrictions passed')
