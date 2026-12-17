"""Numerical checks of the simultaneous coarse and fine interpolation system."""
import numpy as np
from numpy.polynomial.chebyshev import chebint,chebvander

def average_matrix(y,h,n):
    # Two antiderivatives in x, evaluated at y and y±h.
    integ=chebint(np.eye(n+1),m=2,scl=.75,axis=0)
    def values(x):
        return chebvander((x-1.25)/.75,n+2)
    return ((values(y+h)+values(y-h)-2*values(y))@integ)/(h[:,None]**2)

def check(d,m,N,seed):
    rng=np.random.default_rng(seed)
    D=d+m//2
    n=d+m-2
    k=n-D
    c=2*N+1
    # Cos(D theta)=1/2, one root on every monotonicity interval.
    j=np.arange(D)
    angles=np.pi*(j+np.where(j%2==0,1/3,2/3))/D
    assert np.max(abs(np.cos(D*angles)-.5))<1e-10
    idx=np.argsort(-np.sin(angles))[:d]
    fy=1.25+.75*np.cos(angles[idx])
    fh=.16*np.sin(angles[idx])/d
    centers=.67+(np.arange(c)+.5)*1.16/c
    widths=np.full(c,.285/c)
    assert (abs(centers[:,None]-fy)<widths[:,None]).sum(axis=1).min()>1
    cardinal=np.linalg.inv(chebvander(np.cos(angles),D-1))[:,idx]
    fine=np.zeros((n+1,d))
    fine[:D]=cardinal
    # Sample plateau functions, take Cesaro means, multiply by 1-2 T_D.
    count=64*(k+1)
    x=1.25+.75*np.cos(2*np.pi*np.arange(count)/count)
    plateaus=np.clip(2-abs(x[:,None]-centers)/widths,0,1)
    assert plateaus.sum(axis=1).max()<=1+1e-12
    kernel=np.fft.rfft(plateaus,axis=0).real[:k+1]*(2/count)
    kernel[0]/=2
    kernel*=1-np.arange(k+1)[:,None]/(k+1)
    broad=np.zeros((n+1,c))
    broad[:k+1]=kernel
    broad[D:D+k+1]-=kernel
    broad[D-k:D+1]-=kernel[::-1]
    assert abs(chebvander(np.cos(angles),n)@broad).max()<1e-10
    basis=np.column_stack([broad,fine])
    avg=np.vstack([average_matrix(centers,widths,n),average_matrix(fy,fh,n)])
    op=avg@basis
    norm=lambda a: np.linalg.norm(a,np.inf)
    C,B,E,F=op[:c,:c],op[:c,c:],op[c:,:c],op[c:,c:]
    assert norm(F-np.eye(d))<.1
    assert norm(C-np.eye(c))<.4
    assert norm(B@np.linalg.solve(F,E))<.1
    U=rng.uniform(-1,1,(d,N))
    V=rng.uniform(-1,1,(N,d))/N
    residual=np.eye(d)-U@V
    r=abs(residual).max(axis=0)
    t=2**np.floor(np.log2(np.maximum(1,d*np.sin(angles[idx])/m)))
    signs=(-1.)**np.arange(d)
    lam=signs/t**1.5
    heavy=lam*lam.sum()>0
    if heavy.any():
        lam[heavy]*=-lam[~heavy].sum()/lam[heavy].sum()
    total=abs(lam).sum()
    P=np.eye(d)-np.outer(signs,lam)/total
    columns=P@np.column_stack([U,-U,np.zeros(d),-residual*signs/r])
    coeff=basis@np.linalg.solve(op,columns.T)
    assert abs(avg@coeff-columns.T).max()<1e-9
    S=4*abs(coeff).sum(axis=0).max()
    coeff/=S
    coeff[0]+=1
    assert abs(coeff@lam).max()<1e-10
    g=np.r_[widths,fh]**2/2
    loss=(avg@coeff)*g[:,None]
    weights=S*np.vstack([np.maximum(-V/lam,0),np.maximum(V/lam,0),
                         np.zeros(d),np.diag(r/abs(lam))])
    mass=weights/g[:,None]
    delta=1/(128*mass.sum(axis=0).max())
    mass*=delta
    base=g[c-1]/32
    mass[c-1]+=(base-g@mass)/g[c-1]
    rem=1-mass.sum(axis=0)
    singleton=(1-np.r_[centers,fy]@mass)/rem
    assert mass.min()>=0 and rem.min()>.9
    assert singleton.min()>.5 and singleton.max()<2
    target=base+delta*signs/total
    assert abs(target@lam/delta-1)<1e-4
    assert abs((loss.T@mass-target[:,None])/delta+np.diag(1/lam)).max()<1e-4
    print('shifted grid',d,m,N,'coarse error',round(norm(C-np.eye(c)),5),
          'coupling',round(norm(B@np.linalg.solve(F,E)),5))

if __name__=='__main__':
    for case in [(96,80,1,51),(161,100,2,52),(240,96,2,53),(320,80,1,54)]:
        check(*case)
