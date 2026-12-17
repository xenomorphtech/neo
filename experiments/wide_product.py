"""Finite trace and inertia checks for the actual wide product."""
import numpy as np
from scale_gap import response


def span(matrix):
    u,s,_ = np.linalg.svd(matrix,full_matrices=False)
    basis = u[:,s>1e-9]
    return basis@basis.T


def trial(seed):
    rng = np.random.default_rng(seed)
    h = 128
    eye = np.eye(h)
    rank = 1+seed%3
    m = 2
    f = 1/(16*np.sqrt(m))
    v = rng.normal(size=(4,h))
    r,k,a = response(v,2)
    mid = rng.uniform(-1,1,(h,len(v)))@v * (k/(8*a*np.sqrt(len(v))))
    err = rng.uniform(-2*f,2*f,(h,h))
    left = rng.normal(size=(h,rank))
    raw = left@(left+0.25*rng.normal(size=left.shape)).T
    base = eye-mid-err
    # Calibrate the trace only. These need not meet asymptotic entry bounds.
    tail = raw*(np.trace(base@r@r)/np.trace(raw@r@r))
    w = base-tail
    sym = (w+w.T)/2
    vals,vecs = np.linalg.eigh(sym)
    q0 = span((tail@r).T)
    q1 = span(np.column_stack(((tail@r).T,r@vecs[:,-2*m:])))
    for q in (q0,q1):
        t = r@(eye-q)@r
        assert np.linalg.norm(tail@t) < 1e-7
        assert np.trace(t) >= h-h/8-1e-7
        assert abs(np.trace(mid@t)) <= h/8+1e-7
        assert abs(np.trace(err@r@q@r)) <= h/4+1e-7
        assert abs(np.trace(err@r@r)) <= h/16
        # Keep the same compression when changing the intermediate contribution.
        for fraction in (0,0.25,0.5,1):
            suffix = sym + fraction*(mid+mid.T)/2
            assert abs(np.trace(suffix@r@r)) <= h/16
            assert np.trace(suffix@t)>h/3
            assert np.trace(suffix@r@q@r)<-h/4
    assert np.linalg.norm(r@(eye-q1)@r@vecs[:,-2*m:]) < 1e-7
    assert np.maximum(vals[:-2*m],0).sum()>h/3
    assert np.trace(sym@r@q0@r)<-h/4
    assert (vals < -h/(16*m)).sum()>1/(64*abs(w).max()**2)


if __name__ == '__main__':
    for i in range(96):
        trial(i)
    print('Wide product: 96 nonsymmetric identities and 192 compressions and 768 joint trace tests')
