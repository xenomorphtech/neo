"""Band counts under noncommuting positive updates and common compressions."""
import numpy as np


def trial(seed):
    rng = np.random.default_rng(seed)
    n, rank, steps = 48, 1+seed%5, 12
    d = rng.normal(size=(n,n))
    c = rng.normal(size=(rank,n))
    d = d.T@d/(5*n)
    c = c.T@c/(5*n)
    assert np.linalg.norm(c@d-d@c)>1e-6
    a = 2.**(-5-seed%8)
    width = 1+seed%4
    b = a*2**width
    total = 0
    for j in range(1,steps+1):
        base = d/2**j
        vals,vecs = np.linalg.eigh(base+c)
        band = (vals>a)&(vals<b)
        u = vecs[:,band]
        old = np.linalg.eigvalsh(base)
        assert band.sum() <= ((old>a)&(old<b)).sum()+rank
        total += band.sum()
        # Two nonnegative multipliers supported in the same band.
        for weights in (a/vals[band],1-a/vals[band]):
            root = (u*np.sqrt(weights))@u.T
            y = rng.normal(size=(3,n))
            v = rng.normal(size=(4,n))
            z = np.vstack((y,v))@root
            q,s,_ = np.linalg.svd(z.T,full_matrices=False)
            q = q[:,s>1e-8]
            p = (root@q)@(root@q).T
            error = root@root-p
            assert np.linalg.norm(np.vstack((y,v))@error)<1e-7
            assert np.linalg.norm(error@(base+c)@error,2) <= b+1e-9
            assert np.linalg.norm((np.eye(n)-u@u.T)@p)<1e-8
    assert total <= width*n+steps*rank


def coupled(bands,d):
    signs = np.diag([1]*d+[-1]*d)
    v = 1/np.arange(1,bands+1,dtype=float)
    matrix = np.kron(np.outer(v,v),signs)
    pinched = np.kron(np.diag(v*v),signs)
    spectrum = np.linalg.eigvalsh(matrix)
    assert (spectrum>1e-9).sum() == (spectrum < -1e-9).sum() == d
    for j,scale in enumerate(v):
        indices = slice(2*j*d,2*(j+1)*d)
        assert np.allclose(matrix[indices,indices],scale**2*signs)
    assert np.linalg.norm(matrix-pinched)**2 >= 2*d*(bands-1)*v[-1]**4-1e-10


if __name__ == '__main__':
    for i in range(64):
        trial(i)
    for bands in range(2,10):
        for d in (1,2,4):
            coupled(bands,d)
    print('Band inertia: 24 coupled examples, 768 noncommuting band counts and 1536 retained-row compressions')
