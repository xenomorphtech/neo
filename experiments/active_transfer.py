"""Active-site transfer on arbitrary partitions and an exact exponent ledger."""
from fractions import Fraction as F
import numpy as np


def ledger():
    w, r = F('3.500001'), F('1.561')
    assert r*r+r < 4 and w*4/9 == F(388889,250000) > F(14,9)
    assert r*F('1.99999')+(2-r)*F('.9') > w
    assert F('1.96')-2+F('.000002') < -2*F('.0199')
    assert F('1.999995')-2+F('.000002') < 0
    assert F('1.46')+F('.509')+F('.020')-2 < -F('.004')
    assert F('1.49970')+F('.50008')+F('.0002')-2 < 0
    for stage in range(2):
        l, n, small, touch, gain, k, old, inp = map(F, (
            ('0','1.999995','1.96','.000005','.49998','2.245','0','.999998'),
            ('.49998','1.49970','1.46','.00003','.49930','1.65','.50008','.49990')
        )[stage])
        a = w-2*(l+n)
        assert -a-touch > gain and a < 0
        assert w-2*(l+small)+F('.21') < -F('.02')
        assert 2*(l+F('.21'))+r*n > w
        assert 2*l+r*k > w and k+old < F('2.25')
        assert 1-F('.000001')-old > inp
        for err, trim, power in ([('.00019','.00003','.50008'),('.0199','.004','.509')]
                                 if not stage else [('.0039','.0002','.502')]):
            e, p, h = map(F, (err, trim, power))
            assert a+n-inp+2*p < h
            assert a+(n-inp-e)/2+2*p < 0 and e > p
    slack=2*(F('.49998')+F('.49930'))+r*(2-F('.020')-F('.509')-F('.502'))-w
    assert slack > 0
    print('Active transfer exact suffix slack',slack)


def root(A):
    v, U = np.linalg.eigh(A)
    return (U*np.sqrt(np.maximum(v, 0)))@U.T


def sample(rng):
    d, m, sites, children = 30, 6, 13, 11
    sizes = rng.integers(2, sites+1, size=m)
    graph = np.zeros((m,sites,d))
    for i, s in enumerate(sizes):
        graph[i,rng.integers(s,size=d),np.arange(d)] = 1/np.sqrt(d*m)
    X = graph.reshape(-1,d)
    G = X.T@X
    # A + D dominates G, including singular cases.
    U = np.linalg.qr(rng.normal(size=(d,d)))[0]
    Z = root(G)@U
    cut = rng.integers(1,d)
    A, D = Z[:,:cut]@Z[:,:cut].T, Z[:,cut:]@Z[:,cut:].T
    T = np.linalg.pinv(root(A+D), rcond=1e-7)@root(A)
    assert np.linalg.norm(T,2) < 1+1e-6
    assert np.linalg.eigvalsh(A-T.T@G@T).min() > -1e-6
    E = np.eye(d)-T
    eta = np.linalg.norm(X@E)**2
    assert eta <= np.trace(D)+1e-6
    bins = rng.integers(0, sites, size=(children,m,sites))
    hit = bins[:,:,:,None]==bins[:,:,None,:]
    occupied = graph.any(axis=2)
    hit &= occupied[None,:,:,None] & occupied[None,:,None,:] & ~np.eye(sites,dtype=bool)
    maxima = hit.mean(axis=0).max(axis=2)
    active = maxima>0
    n = active.sum()
    mass = (graph**2).sum(axis=2)
    a = (mass*maxima).sum()
    tau = rng.uniform(.15,.95)
    good = maxima<=a/tau
    K = int(rng.integers(1,5))
    errors, counts, crosses = [], [], []
    residual = graph@E
    cross = np.abs(residual@residual.transpose(0,2,1))
    for h, table in zip(hit,bins):
        Y=np.zeros_like(X)
        W=np.zeros_like(X)
        for j in range(m):
            for z in np.unique(table[j]):
                rows = table[j]==z
                idx = sites*j+z
                Y[idx]=graph[j,rows].sum(axis=0)
                if (rows & occupied[j]).sum()<=K:
                    W[idx]=graph[j,rows & good[j]].sum(axis=0)
        kept = good & (h.sum(axis=2)<K)
        crosses.append((cross*h*kept[:,:,None]*kept[:,None,:]).sum())
        errors.append(np.linalg.norm(W@E)**2)
        assert errors[-1] <= eta+crosses[-1]+1e-8
        counts.append((mass*good*(h.sum(axis=2)>=K)).sum())
        assert np.linalg.eigvalsh(K*A-(W@T).T@(W@T)).min()>-1e-6
        assert np.linalg.norm(Y-W)**2<=tau+counts[-1]+1e-8
    assert np.mean(crosses)<=2*a/tau*np.sqrt(eta*n/m)+1e-6
    assert np.mean(errors)<=eta+2*a/tau*np.sqrt(eta*n/m)+1e-6
    assert np.mean(counts)<=a*n/(m*K*tau)+1e-8


if __name__=='__main__':
    ledger()
    rng=np.random.default_rng(8142)
    for _ in range(200):
        sample(rng)
    print('200 partition families and 2200 children checked for active transfer')
