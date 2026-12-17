"""Finite trace and rank tests for the suffix, with noncommuting projectors."""
import numpy as np


def trial(seed):
    rng = np.random.default_rng(seed)
    n = 48
    mid = rng.normal(size=(4,n))
    g0 = (mid.T/abs(mid).sum(axis=1))@mid/abs(mid).sum(axis=0).max()
    u = rng.uniform(-1,1,(n,70))
    q,_ = np.linalg.qr(rng.normal(size=(n,9)))
    q = q@q.T
    p = np.eye(n)-q
    # Plant atom columns wholly on either side and others crossing the cut.
    u[:,:8] = p@u[:,:8]
    u[:,8:16] = q@u[:,8:16]
    u /= np.maximum(1,abs(u).max(axis=0))
    threshold = 0.5
    short = np.minimum(np.linalg.norm(p@u,axis=0),np.linalg.norm(q@u,axis=0))
    mask = short>threshold
    assert mask.any() and (~mask).any()
    low = rng.normal(size=(70,5))@rng.normal(size=(5,n))
    noise = rng.normal(size=low.shape)*10.**(-(seed%5))
    if seed%6 == 0:
        noise[:] = 0
    v = low+noise
    a = abs(v).sum(axis=0).max()
    v /= a
    low /= a
    a = 1.
    rows = v[mask]
    d = np.linalg.norm(rows-low[mask],axis=1)
    e = d.sum()
    b = abs(rows).sum(axis=1)
    if e:
        b += n*a*d/e
    x = rows/np.sqrt(a*b[:,None])
    w = 0.25
    gram = 0.5*g0+w*x.T@x
    assert np.linalg.norm(gram,1)<=1+1e-10
    vals,z = np.linalg.eigh(gram)
    arg = np.arcsin(np.sqrt(np.clip(vals,0,1)))
    k = 3**(2+seed%3)
    response = (np.sinc(k*arg/np.pi)/np.sinc(arg/np.pi))**2
    r = (z*response)@z.T
    assert np.trace(p@r) >= n-9-4-5-k*k*w*e**2/(n*a*a)-1e-7
    assert np.linalg.norm(x@r,2)*k*np.sqrt(w) <= 1+1e-7
    assert abs(np.trace(p@u[:,mask]@rows@r)) <= np.sqrt(2*n)*n*a/(k*np.sqrt(w))+1e-7
    small = u[:,~mask]
    filtered = v[~mask]@r
    lhs = abs(((p@small).T*filtered).sum(axis=1)).sum()
    full = abs((small.T*filtered).sum(axis=1)).sum()
    assert lhs <= full+threshold*n*a+1e-7
    assert np.linalg.norm(p@r-r@p)>1e-6


def departures(seed):
    rng = np.random.default_rng(seed)
    steps = 28
    start = rng.integers(0,steps,80)
    stop = rng.integers(start+1,steps+1)
    # Integer units for the two charges and the departure budget.
    exact = 13
    zero = rng.integers(0,36,80)
    weights = np.minimum(exact,zero)
    crossing = [(start<=i)&(i<stop) for i in range(steps)]
    cap = 8+seed%110
    groups = [[0]]
    spent = 0
    for j in range(1,steps):
        loss = weights[stop==j].sum()
        if spent+loss>cap:
            groups.append([j])
            spent = 0
        else:
            groups[-1].append(j)
            spent += loss
    assert (len(groups)-1)*cap <= weights.sum()
    for group in groups:
        common = np.logical_and.reduce([crossing[j] for j in group])
        missing = crossing[group[0]]&~common
        copy = missing&(exact<=zero)
        assert exact*copy.sum()+zero[missing&~copy].sum()<=cap


if __name__ == '__main__':
    for i in range(96):
        trial(i)
        departures(i)
    print('Prefix mixing: 96 mixed suffixes, including 16 exact low-rank comparisons, and 96 nested sequences')
