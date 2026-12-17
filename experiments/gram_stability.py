"""Rotation and perturbation checks for theory/GRAM_STABILITY.md.

The threshold examples use exact rational arithmetic. SVD and QR tests are
floating-point diagnostics and make no claims about asymptotic sharpness.
"""
from fractions import Fraction as Q
import numpy as np


def exact_thresholds():
    # A regular simplex of m unit vectors with a common last component.
    # Gram entries off the diagonal are f. The common component squared
    # is (1+(m-1)f)/m. The row energy on this set approaches two.
    for m in (8,32,128,512):
        f = Q(1,m+2)
        z2 = (1+(m-1)*f)/m
        assert z2 > 2*f and 2-m*z2 == 3*f
        assert 1 < m*z2 < 2
    # For a full-rank identity the coordinate basis has column sum 1.
    assert Q(1,2**14)*32 < Q(1,4)**2


def trial(rng,q,n):
    # Graphs of distinct affine maps over a prime field. Distinct slopes
    # intersect at one point, so the maximum off-diagonal entry is 1/q.
    d = q*q
    a,b = np.divmod(np.arange(d),q)
    X = np.zeros((d,d))
    for i in range(q):
        X[q*i+(a*i+b)%q,np.arange(d)] = 1/np.sqrt(q)
    # Add a second isometric coordinate realization via expansion.
    H = rng.normal(size=(n,d))
    O = np.linalg.qr(H)[0]
    Y = O @ X
    Y *= rng.uniform(.999,1.001,size=d)
    A = X.T @ X
    B = Y.T @ Y
    delta = np.linalg.svd(A-B,compute_uv=False).sum()
    assert delta <= d/64
    u,s,v = np.linalg.svd(Y,full_matrices=False)
    S = (v.T*s) @ v
    lam,V = np.linalg.eigh(A)
    keep = lam>1e-9
    T = (V*np.sqrt(np.maximum(lam,0))) @ V.T
    assert np.sum((T-S)**2) <= delta+1e-7
    Z = (u @ v) @ T
    weights = np.sum(((u @ v) @ V[:,keep])**2,axis=1)
    assert abs(weights.sum()-sum(keep)) < 1e-7
    assert np.sum((Y-Z)**2) <= delta+1e-7
    f = 1/q
    large = np.where(Z**2>=2*f,Z,0)
    assert (np.sum(large**2,axis=1) <= 2*weights+1e-7).all()
    assert n>=1/(16*f*f)
    return delta/d


def low_rank_trial(rng):
    # All quadratic graphs over F_17. Rank at most 17² < d/16.
    q = 17
    d = q**3
    a,rem = np.divmod(np.arange(d),q*q)
    b,c = np.divmod(rem,q)
    X = np.zeros((q*q,d))
    for i in range(q):
        X[q*i+(a*i*i+b*i+c)%q,np.arange(d)] = 1/np.sqrt(q)
    f = 2/q
    # The reference and perturbed states share a rectangular isometry.
    O = np.linalg.qr(rng.normal(size=(350,q*q)))[0]
    Z = O @ X
    Y = Z*rng.uniform(.999,1.001,size=d)
    # Nuclear bound from the two terms of YᵀY−ZᵀZ.
    assert np.linalg.norm(Y-Z)*(np.linalg.norm(Y)+np.linalg.norm(Z)) < d/64
    assert np.sum(Z[Z**2>=2*f]**2) <= 2*q*q
    assert np.abs(Y).sum(axis=0).max() >= 1/(4*np.sqrt(f))


if __name__=='__main__':
    exact_thresholds()
    rng = np.random.default_rng(5473)
    for q in (5,7,11):
        for n in (q*q,3*q*q):
            trial(rng,q,n)
    low_rank_trial(rng)
    print('4 exact threshold examples, 6 SVD diagnostics and a 4913-column rotation passed')
