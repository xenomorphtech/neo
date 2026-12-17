"""Mixed projections, spectral clipping and cross-band budget checks."""
import numpy as np


def trial(seed):
    rng = np.random.default_rng(seed)
    n,r,k = 40,24,3**(1+seed%3)
    v = rng.normal(size=(r,n))
    a = abs(v).sum(axis=0).max()
    scale = np.sqrt(a*abs(v).sum(axis=1))
    x = v/scale[:,None]
    u = rng.uniform(-1,1,(n,r))
    y = u*scale
    assert np.allclose(y@x,u@v)
    lam,basis = np.linalg.eigh(x.T@x)
    lam = np.maximum(lam,0)
    arg = np.arcsin(np.sqrt(lam))
    response = (np.sinc(k*arg/np.pi)/np.sinc(arg/np.pi))**2
    operator = (basis*response)@basis.T
    h = k*operator@x.T
    assert np.linalg.norm(h,2)<=1+1e-8
    eps = 0.35
    keep = (k*k*lam >= eps**2)&(k*k*lam <= eps**(-2))
    clipped = basis[:,keep]@(basis[:,keep].T@h)
    assert np.linalg.norm(h-clipped,2) <= eps+1e-8
    raw = rng.normal(size=(n,5))
    q,_ = np.linalg.qr(raw)
    q = q@q.T
    f = raw@rng.normal(size=(5,n))
    e = np.eye(n)-f-y@x
    p = np.eye(n)-q
    terms = ((p@u)*(operator@v.T)).sum(axis=0)
    assert np.isclose(terms.sum(),np.trace(p@(np.eye(n)-e)@operator))
    z = rng.normal(size=(n,n))
    total = 0
    for indices in np.array_split(np.arange(n),5):
        proj = basis[:,indices]@basis[:,indices].T
        weight = 1+k*k*lam[indices].max()
        total += np.linalg.norm((np.eye(n)-proj)@(z+y@x)@proj)**2/weight
    assert total <= 2*np.linalg.norm(z)**2+2*np.linalg.norm(y)**2/k**2+1e-8


def paired(seed):
    # In an orthogonal two-plane per atom, the projected pairings cancel.
    rng = np.random.default_rng(seed)
    r = 12
    basis,_ = np.linalg.qr(rng.normal(size=(2*r,2*r)))
    a,b = np.split(basis,2,axis=1)
    h = (a+b)/np.sqrt(2)
    common = rng.normal(size=(2*r,1))
    u = (b-a)/2 + common/np.linalg.norm(common)/5
    for proj,sign in ((a@a.T,-1),(b@b.T,1)):
        left,right = proj@u,proj@h
        assert np.linalg.norm(right,2)<=1
        assert np.min(sign*(left*right).sum(axis=0))>0.2
        subset = rng.choice(r,size=8,replace=False)
        sv = np.linalg.svd(left[:,subset],compute_uv=False)
        assert sv.sum() >= 0.2*len(subset)
        assert np.linalg.norm(sv[sv<=10]) >= 0.1*np.sqrt(len(subset))


def separated():
    from two_scale import code
    for q,d in ((4,32),(8,181),(16,512)):
        v = np.array(list(code(q,d)),dtype=np.int64)
        r = 3
        n = d+r
        unit = np.eye(n,dtype=np.int64)
        # Clear the common denominator 2q².
        coarse = np.zeros((n,q*q+r),dtype=np.int64)
        coarse[:r,:r] = unit[:r,:r]
        coarse[r:,r:] = v
        coeff = 2*coarse.T
        coeff[:r] *= q*q//2
        correction = q*q*unit[r:,r:]-v@v.T
        assert abs(correction).max()<=q
        total = coarse@coeff
        total[:r,:r] += q*q*unit[:r,:r]
        total[r:,r:] += 2*correction
        assert np.array_equal(total,2*q*q*unit)
        assert not np.any(coarse[:r,r:]) and not np.any(coarse[r:,:r])
    # Check the asymptotic cutoff inequalities separately from the small codes.
    for power in (90,100,110):
        q = 2.**power
        d = q**2.5
        r = np.floor(2**(-150)*q*q)
        n = d+r
        widths = np.array([r,q*q+r,d])
        charges = np.array([0.5,1,1/q])
        roots = np.cbrt(widths**2*charges)
        scales = widths*roots.sum()/roots
        m = (n*n/(16*8192*roots.sum()**3))**2
        assert scales[0]<m<scales[1]<n/8<scales[2]


if __name__ == '__main__':
    for i in range(96):
        trial(i)
        paired(i)
    separated()
    print('Atom mixing: 3 exact split identities, 3 scale checks, 96 weighted systems, 480 bands and 192 paired projection checks')
