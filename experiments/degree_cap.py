"""Numerical checks of the degree surplus argument on random subspaces."""
import numpy as np
from numpy.polynomial.chebyshev import chebval,chebder

def check(d,m,rng):
    n=d+m
    length=n+1
    theta=np.arange(length)*2*np.pi/length
    idx=2*np.arange(m+1)+1
    j=np.arange(length)
    # Chebyshev coefficients of paired translates of the normalized kernel.
    bumps=(4*(length-j)/length**2)[:,None]*np.cos(np.outer(j,theta[idx]))
    bumps[0]/=2
    grid=chebval(np.cos(theta),bumps)
    assert np.max(abs(grid-(np.eye(length)[idx]+np.eye(length)[-idx])))<1e-10
    constraints=rng.normal(size=(m,length))
    constraints[:,:2]=0
    v=np.linalg.svd(constraints@bumps,full_matrices=True)[2][-1]
    poly=bumps@(v/max(abs(v)))
    assert np.linalg.norm(constraints@poly)<1e-10
    assert max(abs(chebval(np.linspace(-1,1,5001),poly)))<=1+1e-10
    i=idx[np.argmax(abs(v))]
    x=np.cos(theta[i-1:i+2])
    y=chebval(x,poly)
    curvature=abs(2*np.diff(np.diff(y)/np.diff(x))[0]/(x[2]-x[0]))
    cap=8*np.pi**2*(m+1)/length**2
    assert curvature>=1.999999/cap**2
    peak=max(abs(chebval(np.cos(np.linspace(0,np.pi,10001)),chebder(poly,2))))
    assert peak>=curvature*.999

if __name__=='__main__':
    rng=np.random.default_rng(118)
    cases=[(d,m) for d in (12,24,48,96) for m in range(1,d//4+1)]
    for d,m in cases:
        check(d,m,rng)
    print(len(cases),'degree caps with paired kernel interpolation and curvature checks')
