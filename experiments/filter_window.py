"""Exact polynomial checks and noncommuting projection tests for FILTER_WINDOW."""
from fractions import Fraction as F
import numpy as np


def cheb(k,x):
    a,b=1,x
    for _ in range(1,k):
        a,b=b,2*x*b-a
    return b


def response(k,b,x):
    h=1
    j=1
    while j<k:
        h=3*h-4*x*h**3
        j*=3
    return (h/F(k))*cheb(k,(1+b-2*x)/(1-b))/cheb(k,(1+b)/(1-b))


def scalar():
    count=0
    for k in [3,9,27]:
        for s in [F(1,4),F(1,3),F(1,2),F(2,3)]:
            b=s*s
            q=(1+s)/(1-s)
            G=k*q**k/2
            assert G>k and cheb(k,(1+b)/(1-b))==(q**k+q**(-k))/2
            for x in [F(i,128) for i in range(129)]+[1/G**2,b]:
                p=response(k,b,x)
                assert abs(p)<=1
                if x<=1/G**2 or x>=b:
                    assert x*p*p*G**2<=1
                count+=1
    print(count,'rational spectral response tests passed')


def projections():
    rng=np.random.default_rng(725)
    for n in [32,64,128]:
        k=9
        b=F(1,4)
        G=k*3**k/2
        eig=[0]*(n-4)+[F(1,10**10),F(1,100),F(1,4),F(1,2)]
        U=np.linalg.qr(rng.normal(size=(n,n)))[0]
        R=(U*np.array([float(response(k,b,x)) for x in eig]))@U.T
        X=U[:, -4:]*np.sqrt(np.array(eig[-4:],dtype=float))
        # Mix eigenvectors to get a sum of noncommuting rank-one matrices.
        X=X@np.linalg.qr(rng.normal(size=(4,4)))[0]
        Frow=rng.normal(size=(2,n))
        Frow[0]=U[:,0]+100000*U[:,-2]
        basis=np.linalg.qr(np.column_stack([U[:,-3],R@Frow.T]))[0]
        T=R@(np.eye(n)-basis@basis.T)
        assert np.linalg.norm(Frow@T)<1e-10
        assert np.trace(T)>=n-2*4-3
        assert np.linalg.norm(X.T@T,ord=2)*G<=1+1e-8
        assert np.linalg.norm(T@T.T-T.T@T)>1e-3
    print('3 noncommuting spectral and tail projection tests passed')


def frame():
    from two_scale import code
    for q in (4,16):
        t=int(q**0.5)
        u=q*q
        n=t*u
        V=np.array([v for i,v in enumerate(code(q,q**3)) if i%q<t],dtype=np.int64)
        assert np.array_equal(V.T@V,n*np.eye(u,dtype=np.int64))
        # P=VV^T/n. Check the absolute sum one row at a time.
        for row in V:
            assert abs(V@row).sum()==u+(t-1)*u*q
        assert n*n//q==u*u and n==t**5
    print('Two exact character frames at dimensions 32 and 1024 passed')


if __name__=='__main__':
    scalar()
    projections()
    frame()
