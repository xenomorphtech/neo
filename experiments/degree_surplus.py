"""Numerical checks for endpoint tests and exact polynomial slot interpolation."""
import numpy as np
from numpy.polynomial.legendre import leggauss
from numpy.polynomial.chebyshev import chebvander

def trace_test(m,rng):
    k=2*m
    d=12*m
    # A random m-dimensional subspace of the paired cardinal space.
    q=np.linalg.qr(rng.standard_normal((k,m)))[0]
    r=rng.uniform(-1,1,(k,d-1))
    a=np.linalg.lstsq(r,q,rcond=None)[0]@q.T
    assert np.allclose(r@a,q@q.T)
    lengths=np.linalg.norm(a,axis=1)
    tests=a/lengths[:,None]
    assert np.max(abs(tests))<=1+1e-12
    assert np.allclose(np.diag(a@tests.T),lengths)
    assert np.trace(r@a)<=np.sqrt(k)*lengths.sum()+1e-10

def interpolation(d,m,D,weighted=False):
    n=d+m-2
    period=2*n+1
    theta=np.arange(n+1)*2*np.pi/period
    coarse=2*D+1
    start=(n+1-3*coarse)//2
    c=start+3*np.arange(coarse)+1
    available=np.r_[1:start,start+3*coarse:n+1]
    assert len(available)>=d
    fine=available[np.argsort(-np.sin(theta[available]))[:d]]
    if weighted:
        fine=fine[np.argsort(np.sin(theta[fine]))]
    centers=np.r_[c,fine]
    y=1.25+.75*np.cos(theta[centers])
    h=np.r_[np.full(coarse,.55/n),np.full(d,.08*np.min(np.sin(theta[fine]))/n)]
    assert np.all(y-h>.5) and np.all(y+h<2)
    if weighted:
        h[coarse:]=.08*np.sin(theta[fine])/n
    grid=np.zeros((n+1,len(centers)))
    for j,i in enumerate(c):
        grid[i-1:i+2,j]=1
    grid[fine,np.arange(d)+coarse]=1
    even=np.vstack([grid,grid[-1:0:-1]])
    basis=np.fft.rfft(even,axis=0).real/period
    basis[1:]*=2
    assert np.allclose(chebvander(np.cos(theta),n)@basis,grid)
    # Integrate the triangular kernel separately on its two polynomial pieces.
    nodes,weights=leggauss((n+3)//2)
    mat=np.zeros((len(y),n+1))
    for sign in (-1,1):
        s=(y[:,None]+sign*h[:,None]*(nodes+1)/2-1.25)/.75
        mat+=np.einsum('ijk,j->ik',chebvander(s,n),weights*(1-nodes)/4)
    op=mat@basis
    assert np.linalg.norm(op-np.eye(len(y)),np.inf)<.6
    return y,h,basis,mat,op

def check(d,m,D,rng):
    y,h,basis,mat,op=interpolation(d,m,D)
    coarse=2*D+1
    # A synthetic shared block plus one residual column per deletion.
    U=rng.uniform(-1,1,(d,D))
    V=rng.uniform(-1,1,(D,d))/D
    R=np.eye(d)-U@V
    lam=np.ones(d)
    lam[d//2:]=-(d//2)/(d-d//2)
    norm=lam@lam
    proj=np.eye(d)-np.outer(lam,lam)/norm
    cols=proj@np.column_stack([U,-U,np.zeros(d),-R*np.sign(lam)])
    coeff=basis@np.linalg.solve(op,cols.T)
    # Sum of absolute Chebyshev coefficients bounds curvature everywhere.
    scale=4*max(abs(coeff).sum(axis=0))
    curvature=coeff/scale
    curvature[0]+=1
    vals=mat@curvature
    assert np.allclose(vals,1+cols.T/scale)
    assert np.max(abs(curvature@lam))<1e-10
    gains=h*h/2
    raw=np.vstack([np.maximum(-V/lam,0),np.maximum(V/lam,0),
                   np.zeros(d),np.diag(1/abs(lam))])*scale
    mass=raw/gains[:,None]
    delta=min(1/(64*max(mass.sum(axis=0))),gains[coarse-1]/(64*max(raw.sum(axis=0))))
    base=gains[coarse-1]/32
    mass*=delta
    mass[coarse-1]+=(base-gains@mass)/gains[coarse-1]
    rem=1-mass.sum(axis=0)
    singleton=(1-y@mass)/rem
    assert mass.min()>=0 and rem.min()>.9
    assert singleton.min()>.5 and singleton.max()<2
    target=base+delta*lam/norm
    error=(vals.T*gains)@mass-target[:,None]
    assert np.max(abs(error/delta+np.diag(1/lam)))<1e-7
    assert abs(target@lam/delta-1)<1e-7

if __name__=='__main__':
    rng=np.random.default_rng(412)
    for m in (1,2,7,13):
        trace_test(m,rng)
    cases=[(32,24,2),(64,40,4),(95,48,4),(128,72,8)]
    for args in cases:
        check(*args,rng)
    print('Degree surplus: four projected traces and',sum(d for d,_,_ in cases),'polynomial deletion tests')
