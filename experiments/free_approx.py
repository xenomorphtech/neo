"""Factorization, rank cutoff and trace checks for FREE_APPROX.md."""
import numpy as np
from fractions import Fraction as F
from itertools import product


def hadamard(n):
    W=np.ones((1,1),dtype=np.int64)
    while len(W)<n:
        W=np.block([[W,W],[W,-W]])
    return W


def dense_noise():
    for t in (2,4,8,16):
        r=t*t
        W=hadamard(r)
        assert np.array_equal(W@W.T,r*np.eye(r,dtype=np.int64))
        # A sign witness attaining the upper bound by Cauchy-Schwarz.
        s=hadamard(t).ravel()
        assert abs(W@s).sum()==r*t
        V=8*t*np.eye(r,dtype=np.int64)
        H=V+W
        assert abs(H).sum()>=r*r-r+8*r*t-r
        assert F(int(abs((H-V)@s).sum()),int(abs(V).sum()))==F(1,8)


def check(seed,k):
    rng=np.random.default_rng(seed)
    d,n,r=7,24,2
    p=rng.uniform(.1,1,d)
    p/=sum(p)
    q=rng.uniform(.1,1,n)
    q[0]=20
    q/=sum(q)
    # A known factorization bound tau via a planted contraction.
    C=rng.normal(size=(d,n))
    C/=np.linalg.norm(C,ord=2)
    tau=.18
    D=tau*np.sqrt(p[:,None])*C*np.sqrt(q)
    left=rng.normal(size=(d,r))
    right=rng.normal(size=(r,n))
    H=left@right
    H*=.8/abs(H).sum(axis=0).max()
    V=H+D
    assert abs(V).sum(axis=0).max()<=1
    actual=max(abs(np.array(s)@D).sum() for s in product([-1,1],repeat=d))
    assert actual<=tau+1e-12
    J=q<=8/n
    assert 7*n/8<=sum(J)<n
    b=abs(V).sum(axis=1)+n*p
    X=V[:,J]/np.sqrt(b[:,None])
    Y=D[:,J]/np.sqrt(b[:,None])
    # Full-stack k=1 variant. First remove the approximant on the
    # right, then project away a nonsymmetric tail in the correct order.
    basis=np.linalg.qr(right[:,J].T)[0]
    T=np.eye(sum(J))-basis@basis.T
    Frow=rng.normal(size=(1,sum(J)))
    tail=np.linalg.qr(T@Frow.T)[0]
    test=T@(np.eye(sum(J))-tail@tail.T)
    assert abs(np.trace(test)-(sum(J)-r-1))<1e-10
    assert np.linalg.norm(Frow@test)<1e-10
    assert np.linalg.norm((X-Y)@test)<1e-10
    assert np.linalg.norm(X@test,ord=2)<=np.sqrt(8)*tau/n+1e-10
    M=X.T@X
    assert abs(M).sum(axis=0).max()<=1+1e-12
    u=8*(tau/n)**2
    assert np.linalg.norm(Y,ord=2)**2<=u
    eig,Q=np.linalg.eigh(M)
    assert (eig>u).sum()<=r
    h=np.ones_like(eig)
    for _ in range({1:0,3:1,9:2}[k]):
        h=3*h-4*eig/u*h**3
    raw=h/k
    cut=raw.copy()
    cut[eig>u]=0
    R=(Q*cut)@Q.T
    assert np.linalg.norm(R,ord=2)<=1+1e-9
    assert np.linalg.norm(X@R,ord=2)**2<=u/k**2+1e-10
    E=rng.uniform(-1,1,M.shape)
    excess=(Q*(raw-cut))@Q.T
    assert abs(np.trace(E@excess))<=n*np.sqrt(r)*abs(raw).max()+1e-10


if __name__=='__main__':
    dense_noise()
    for seed in range(32):
        for k in (1,3,9):
            check(seed,k)
    print('4 exact dense noise systems and 96 rank and spectral truncation tests passed')
