"""Small graph and weighted polynomial tests for WEIGHTED_BANDS.md."""
from fractions import Fraction as F
from math import isqrt
import numpy as np
from degree_surplus import interpolation
from walsh_graph import mul

def exact_ledger():
    # u = sqrt(t) and Q are powers of two in this subsample.
    for j in range(3,32):
        Q=2**j
        for l in range(0,j+2):
            u=2**l
            t=u*u
            fine=F(1,t*t)
            if t<Q:
                q=Q//u
                fine/=q
                assert q*q*t==Q*Q
                assert F(q,Q)**3==F(1,u**3)
                assert fine==F(1,Q*u**3)
            else:
                assert Q*fine*t==F(Q,t)<=1
    for Q in (3,8,127,256):
        direct=sum(F(Q,2**j) for j in range(40) if 2**j>=Q)
        assert direct<2
    for m in (3,7,16,101,1024):
        for d in (m,2*m+1,17*m):
            # t^(-3/2) rounded up, with an exact geometric upper bound.
            total=0
            for i in range(d):
                t=2**((1+i//m).bit_length()-1)
                total+=F(1,t*isqrt(t))
            assert total<8*m

def check(d,m,fields):
    D=sum(q*q for q in fields)
    y,h,basis,mat,op=interpolation(d,m,D,weighted=True)
    coarse=2*D+1
    assert np.all(np.diff(h[coarse:])>=-1e-15)
    U=np.zeros((d,D))
    V=np.zeros((D,d))
    lam=np.zeros(d)
    start=offset=0
    # Tiny tests use all affine maps for each field and a direct final band.
    for j,q in enumerate(fields+[0]):
        size=q*q if q else d-start
        assert size>=2
        idx=slice(start,start+size)
        if q:
            X=np.zeros((size,size),dtype=int)
            for i in range(size):
                for x in range(q):
                    X[q*x+(mul(i//q,x,q)^(i%q)),i]=1
            assert np.max(abs(X.T@X-q*np.eye(size)))==1
            U[idx,offset:offset+size]=X.T
            V[offset:offset+size,idx]=X/q
            offset+=size
        p=size//2
        t=2**j
        weight=t**(-1.5) if q else t**(-2)*2**len(fields)
        lam[idx]=weight*np.r_[np.ones(p),np.full(size-p,-p/(size-p))]
        start+=size
    assert abs(lam.sum())<1e-12
    s=np.sign(lam)
    norm=abs(lam).sum()
    P=np.eye(d)-np.outer(s,lam)/norm
    assert np.allclose(P@np.ones(d),1) and np.allclose(lam@P,0)
    assert abs(P).sum(axis=1).max()<=2+1e-12
    R=np.eye(d)-U@V
    residual=abs(R).max(axis=0)
    cols=P@np.column_stack([U,-U,np.zeros(d),-R*s/residual])
    coeff=basis@np.linalg.solve(op,cols.T)
    S=4*abs(coeff).sum(axis=0).max()
    coeff/=S
    coeff[0]+=1
    assert abs(coeff@lam).max()<1e-10
    g=h*h/2
    atoms=(mat@coeff)*g[:,None]
    raw=S*np.vstack([np.maximum(-V/lam,0),np.maximum(V/lam,0),
                     np.zeros(d),np.diag(residual/abs(lam))])
    mass=raw/g[:,None]
    delta=1/(128*mass.sum(axis=0).max())
    base=g[coarse-1]/32
    mass*=delta
    mass[coarse-1]+=(base-g@mass)/g[coarse-1]
    rest=1-mass.sum(axis=0)
    singleton=(1-y@mass)/rest
    assert mass.min()>=0 and rest.min()>.9
    assert singleton.min()>.5 and singleton.max()<2
    target=base+delta*s/norm
    assert abs(target@lam/delta-1)<1e-6
    assert abs((atoms.T@mass-target[:,None])/delta+np.diag(1/lam)).max()<1e-6

if __name__=='__main__':
    exact_ledger()
    for case in [(54,48,[2]),(117,114,[4]),(145,140,[4,2])]:
        check(*case)
    print('Weighted bands: exact dyadic budgets and 316 numerical deletion witnesses')
