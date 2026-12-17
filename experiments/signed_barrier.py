"""Integer and exact rational checks for theory/SIGNED_BARRIER.md."""
from fractions import Fraction as Q
from random import Random
import numpy as np


def positive_definite(A):
    """Sylvester criterion by fraction-free elimination."""
    B = A.copy()
    prev = 1
    while B.size:
        pivot = B[0,0]
        if pivot <= 0:
            return False
        C = pivot*B[1:,1:] - B[1:,0:1]*B[0:1,1:]
        assert (C % prev == 0).all()
        B = C // prev
        prev = pivot
    return True


def verify(X,T,G,t):
    N,d = X.shape
    M = len(G)
    I = np.eye(N,dtype=object)
    assert M < N and (np.diag(G.T @ G)==t).all()
    L = abs(X).sum(axis=0).max()
    H = 1
    while H <= 65536 and (L*H<T or not positive_definite(H*N*(X @ X.T)-d*T*I)):
        H *= 2
    assert H <= 65536
    Y = G @ X
    R = t*I-G.T @ G
    U = X.T @ R
    assert np.array_equal(U @ X + Y.T @ Y,t*(X.T @ X))
    E = Q((R*R).sum(),t*t)
    energy = Q((U*U).sum(),t*t)
    assert E >= Q(N*N,M)-N
    assert energy >= Q(d*T,H*N)*E
    W = N*N*Q(abs(U).max()*L,t*T)
    assert W*t*H >= N*N
    assert E*T*N**2 <= H**3*W**2
    assert Q(1,M) <= Q(1,N)+H**3*W**2/(T*N**4)
    return Y,H


def chain(signed):
    rng = Random(937)
    T = 1
    X = np.eye(48,dtype=object)
    losses = []
    for width,t in [(24,5),(12,4),(6,3),(3,2)]:
        G = np.zeros((width,len(X)),dtype=object)
        for j in range(len(X)):
            for i in rng.sample(range(width),t):
                G[i,j] = rng.choice([-1,1]) if signed else 1
        X,H = verify(X,T,G,t)
        T *= t
        losses.append(H)
    print(f'signed={signed}, certified H bounds {losses}')


def independence(r):
    # Two tight maps can cancel most of the absolute column mass.
    A = np.array([[1]],dtype=object)
    while len(A)<r:
        A = np.block([[A,A],[A,-A]])
    B = np.block([[A,A],[A,-A]])
    C = np.hstack([B,B])
    D = np.hstack([A,A])
    X = D @ C
    assert np.array_equal(X @ X.T,8*r*r*np.eye(r,dtype=object))
    assert abs(X).sum(axis=0).max()==2*r and (2*r*r)//(2*r)==r
    # Identical supports with equal signs preserve mass but destroy rank.
    Z = np.ones((r,2*r),dtype=object)
    assert abs(Z).sum(axis=0).max()==r and not positive_definite(Z @ Z.T)


if __name__=='__main__':
    for signed in [False,True]:
        chain(signed)
    for r in [2,4,8,16]:
        independence(r)
    G = np.array([[1,2,1,1,1]]*4 + [[1,-2,-1,-1,-1]]*4,dtype=object).T
    R = 8*np.eye(8,dtype=object)-G.T @ G
    assert (np.diag(R)==0).all() and R.any()
    assert not (np.ones((16,8),dtype=object) @ R).any()
    print('Frame and column mass counterexamples verified')
