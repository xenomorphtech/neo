"""Exact signed resolvent sweep checks for WEIGHT_SWEEP.md."""
from fractions import Fraction as F
from random import Random
import numpy as np


def inverse(A):
    n=len(A)
    T=np.hstack((A.copy(),np.eye(n,dtype=object)))
    for i in range(n):
        assert T[i,i]>0
        T[i]*=1/T[i,i]
        for j in range(n):
            if i!=j:
                T[j]-=T[j,i]*T[i]
    assert np.array_equal(T[:,:n],np.eye(n,dtype=object))
    return T[:,n:]


def psd(A):
    assert np.array_equal(A,A.T)
    while A.size:
        assert A[0,0]>=0
        if A[0,0]:
            A=A[1:,1:]-np.outer(A[1:,0],A[0,1:])/A[0,0]
        else:
            assert not A[0].any()
            A=A[1:,1:]


def check(seed,n,r,k,J):
    rng=Random(seed)
    def covariance(rows):
        X=np.array([[F(rng.randint(-3,3),4*n) for _ in range(n)]
                    for _ in range(rows)],dtype=object)
        return X.T@X
    C=covariance(r)
    D=covariance(n)
    assert (C@D-D@C).any()
    I=np.eye(n,dtype=object)*F(1)
    psd(I-C-D)
    E=covariance(n)
    psd(I-E)
    R=lambda t: inverse(I+k*k*(C+t*D))
    total=0
    loss=0
    for j in range(1,J+1):
        t=F(1,2**j)
        B=C+t*D
        H=I
        l=1
        while l<k:
            H=3*H-4*B@H@H@H
            l*=3
        H=H*F(1,k)
        W=(k*k)*B@H@H@H@H
        psd(W)
        psd(I-W)
        A=R(t)
        B2=inverse(I+2*k*k*B)
        P=R(2*t)-B2
        psd(P)
        assert np.trace(P)<=r
        psd(6*(A-B2)-W)
        total+=W
        loss+=P
    psd(6*(R(F(1,2**J))-R(1)+loss)-total)
    assert np.trace(E@total)<=6*(np.trace(E)+J*r)
    assert np.trace(total)<=6*(n+J*r)


if __name__=='__main__':
    for seed in range(1,7):
        check(seed,4+seed%3,1+seed%2,3 if seed%2 else 9,5)
    print('30 exact noncommuting resolvent comparisons and 6 full weight sweeps passed')
