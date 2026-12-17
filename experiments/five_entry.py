"""Local filters, uniform thinning, and overlap charges for the five-entry proof."""
from fractions import Fraction as F
from itertools import combinations
from math import comb
import numpy as np


def sampling():
    targets = [set(x) for x in [(), (0,), (1,), (0,2), (3,4), (1,3,5), (0,2,6)]]
    a,b = 8,6
    choices = list(map(set,combinations(range(a),b)))
    def prob(s):
        return F(comb(a-len(s), b-len(s)), len(choices))
    lam = min(map(prob,targets))
    rates = [lam/prob(s) for s in targets]
    for i,x in enumerate(targets):
        assert sum(rates[i] for pick in choices if x<=pick) == len(choices)*lam
        for j,y in enumerate(targets):
            total = sum(rates[i]*rates[j] for pick in choices if x|y<=pick)
            assert total == len(choices)*prob(x|y)*rates[i]*rates[j]
            if not x&y:
                assert total <= len(choices)*lam**2
            elif i!=j:
                assert total > len(choices)*lam**2


def principal():
    # Paired neighborhoods, unequal demand sizes and a nonsymmetric rank-one tail.
    rng = np.random.default_rng(55)
    n = 32
    m = np.kron(np.eye(n//2),np.ones((2,2))*.5)
    p = np.eye(n)-m
    early = np.zeros((8,n))
    early[0] = rng.normal(size=n)  # automatic row
    for j in range(n):
        rows = rng.choice(np.arange(1,8),1+(j%4==0),replace=False)
        early[rows,j] = rng.uniform(.25,1,len(rows))
    targets = [(set(np.flatnonzero(early[:,p[:,j]!=0].any(axis=1)))-{0}) for j in range(n)]
    y = rng.normal(size=(n,8))@early
    tail = rng.normal(size=(n,1))@rng.normal(size=(1,n))
    a = (y+tail)@p
    w = p-a
    prob = np.array([comb(7-len(s),4-len(s))/comb(7,4) for s in targets])
    lam = min(prob)
    moment = trace = 0.
    for pick in combinations(range(1,8),4):
        keep = np.array([s<=set(pick) for s in targets])
        rates = keep*lam/prob
        mask = np.outer(rates,rates)
        np.fill_diagonal(mask,rates)
        moment += (mask*w**2).sum()
        trace += np.diag(a)@rates
        assert np.linalg.matrix_rank(a[np.ix_(keep,keep)],tol=1e-8) <= 6
    shared = np.array([[i==j or bool(x&z) for j,z in enumerate(targets)]
                       for i,x in enumerate(targets)])
    assert moment/comb(7,4) <= lam**2*(w*w).sum()+(w[shared]**2).sum()
    assert np.isclose(trace/comb(7,4),lam*np.trace(a))


def trial(seed):
    rng = np.random.default_rng(seed)
    n = 96
    # Sparse two-endpoint columns with irregular signed weights.
    rows = 48
    v = np.zeros((rows,n))
    for j in range(n):
        endpoints = [j%rows,(j+1+j//rows)%rows]
        v[endpoints,j] = rng.uniform(-1,1,2)
    u = rng.uniform(-1,1,(n,rows))
    y = u@v
    mass = abs(v).sum(axis=1)
    a = abs(v).sum(axis=0).max()
    m = (v.T/mass)@v/a
    reach = np.eye(n,dtype=bool)
    links = (abs(v).T@abs(v))>0
    h = np.eye(n)
    k = 1
    for _ in range(1+seed%2):
        h = 3*h-4*m@h@h@h
        k *= 3
    p = (h/k)@(h/k)
    for _ in range(k-1):
        reach = reach@links
    assert np.max(abs(p[~reach]),initial=0) < 1e-11
    assert np.trace(p) >= n-rows-1e-8
    assert np.linalg.norm(y@p,'fro') <= n*a/k+1e-8
    early = np.zeros((50,n))
    for j in range(n):
        early[rng.choice(50,3,replace=False),j] = rng.normal(size=3)
    demands = (early!=0)@reach
    # Selecting all demands in some neighborhoods kills all other early rows there.
    pick = demands[:,[2,3]].any(axis=1)
    keep = ~demands[~pick,:].any(axis=0)
    assert np.linalg.norm(early[~pick]@p[:,keep]) < 1e-8
    # Here select one demanded label per column for exact mask accounting.
    ids = rng.integers(8,size=n)
    z = (rng.normal(size=(n,n))+y)@p
    total = 0
    for pick in combinations(range(8),4):
        use = np.isin(ids,pick)
        total += np.sum(z[np.ix_(use,use)]**2)
    extra = np.sum(z[ids[:,None]==ids[None,:]]**2)
    assert total/comb(8,4) <= .25*np.sum(z*z)+extra+1e-8


if __name__ == '__main__':
    sampling()
    principal()
    for seed in range(40):
        trial(seed)
    print('Exact thinned mask probabilities, 40 local filters and 2835 principal masks passed')
