"""Exact row inflation examples and numerical tests of the two matrix norms."""
from fractions import Fraction as F
import numpy as np
from free_approx import hadamard


def exact(t):
    # D is a Walsh matrix divided by 8t, V=0. The sign norm is n/8.
    n=t*t
    W=hadamard(n)
    signs=hadamard(t).ravel()
    assert abs(W@signs).sum()==n*t
    assert np.array_equal(W.T@W,n*np.eye(n,dtype=np.int64))
    C=1+F(t,8)
    b=1+F(t,8)/C
    assert n*b<=2*n and F(t,8)/b<=C
    # The weighted Gram matrix is scalar even when C grows.
    assert F(n,64*t*t)/b<=F(1,8)**2


def check(seed):
    rng=np.random.default_rng(seed)
    n=48
    rows=17
    p=rng.uniform(.2,1,rows)
    p/=p.sum()
    q=rng.uniform(.1,1,n)
    q[0]=24
    q/=q.sum()
    W=rng.normal(size=(rows,n))
    W/=np.linalg.norm(W,ord=2)
    eps=rng.uniform(.01,.25)
    D=(eps*n)*np.sqrt(p[:,None])*W*np.sqrt(q)
    C=1+abs(D).sum()/n
    J=(q<=8/n)&(abs(D).sum(axis=0)<=8*C)
    assert J.sum()>=3*n/4
    b=abs(D).sum(axis=1)/C+n*p
    assert b.sum()<=2*n
    X=D[:,J]/np.sqrt(b[:,None])
    M=X.T@X
    assert abs(M).sum(axis=0).max()<=8*C*C
    assert np.linalg.norm(M,ord=2)<=8*eps**2
    N=M/(8*eps**2)
    E=rng.uniform(-1,1,N.shape)
    # H_9(x)/9 = 1 - 120x/9 + 432x²/9 - 576x³/9 + 256x⁴/9.
    coeff=np.array([9,-120,432,-576,256])/9
    I=np.eye(len(N))
    T=I
    for _ in range(2):
        T=3*T-4*N@T@T@T
    T/=9
    powers=[np.linalg.matrix_power(N,j) for j in range(5)]
    assert np.allclose(T,sum(c*A for c,A in zip(coeff,powers)))
    assert np.linalg.norm(X@T,ord=2)<=np.sqrt(8)*eps/9+1e-10
    # Trim rows and columns even when they capture the largest masses.
    keep_r=np.argsort(abs(D).sum(axis=1))[:-3]
    keep_c=np.argsort(abs(D).sum(axis=0))[:-n//16]
    small=D[np.ix_(keep_r,keep_c)]
    cost=1+abs(small).sum()/n
    remaining=(q[keep_c]<=8/n)&(abs(small).sum(axis=0)<=8*cost)
    assert remaining.sum()>=11*n/16
    mass=abs(small).sum(axis=1)/cost+n*p[keep_r]
    Y=small[:,remaining]/np.sqrt(mass[:,None])
    assert np.linalg.norm(Y,ord=2)<=np.sqrt(8)*eps+1e-12
    assert abs(Y.T@Y).sum(axis=0).max()<=8*cost**2
    peak=max(abs(np.trace(E@A)) for A in powers)
    assert abs(np.trace(E@T))<=peak*abs(coeff).sum()+1e-10


if __name__=='__main__':
    for t in [2,4,8,16]:
        exact(t)
    for seed in range(64):
        check(seed)
    print('4 rational mass examples and 64 weighted covariance and moment tests passed')
