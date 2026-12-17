"""Stationary scaling, signed graph compression and three-entry Walsh examples."""
import numpy as np


def projection(x):
    return np.linalg.pinv(x, rcond=1e-10) @ x


def check(seed):
    rng = np.random.default_rng(seed)
    r = 7
    eye = np.eye(r)
    edges = [(i,(i+1)%r) for i in range(r)]
    edges += [tuple(rng.choice(r,2,replace=False)) for _ in range(11)]
    rates = np.zeros((r,r))
    raw = []
    for u,v in edges:
        a,b = rng.uniform(.3,2,2)
        if seed%4 == 0:
            b = a
        sign = 1 if seed%8 == 0 else rng.choice([-1,1])
        raw.append((u,v,a,b,sign))
        rates[u,v] += a*a
        rates[v,u] += b*b
    gen = rates-np.diag(rates.sum(axis=1))
    system = gen.T.copy()
    system[-1] = 1
    h = np.sqrt(np.linalg.solve(system,eye[-1]))
    assert np.all(h>0)
    orig, graph, coefs = [], [], []
    for u,v,a,b,sign in raw:
        a,b = a*h[u], b*h[v]
        orig.append(a*eye[u]-sign*b*eye[v])
        mid = np.sqrt(a*b)
        graph.append(mid*(eye[u]-sign*eye[v]))
        col = [(len(graph)-1,1)]
        if abs(a-b)>1e-11:
            delta = abs(a-b)/np.sqrt(2)
            for w,z in [(u,a-mid),(v,-sign*(b-mid))]:
                graph.append(delta*eye[w])
                col.append((len(graph)-1,z/delta))
        coefs.append(col)
    if seed%3:
        orig.append(eye[0])
        graph.append(eye[0])
        coefs.append([(len(graph)-1,1)])
    orig.append(np.zeros(r))
    coefs.append([])
    a = np.array(orig).T
    c = np.array(graph).T
    s = np.zeros((c.shape[1],a.shape[1]))
    for i,col in enumerate(coefs):
        for j,z in col:
            s[j,i] = z
    assert np.linalg.norm(abs(s),2)**2 <= 3+1e-9
    assert np.allclose(c@s,a) and np.allclose(c@c.T,a@a.T)
    # Two consistently oriented lifted edges per signed edge.
    lift = np.zeros((2*r+1,2*c.shape[1]))
    for j,v in enumerate(c.T):
        u,*other = np.flatnonzero(v)
        for layer in range(2):
            target = 2*r
            if other:
                w = other[0]
                target = w+r*(layer if v[w]*v[u]<0 else 1-layer)
            lift[u+layer*r,2*j+layer] = v[u]
            lift[target,2*j+layer] = -v[u]
    odd = np.kron(np.eye(c.shape[1]),np.array([[1],[-1]]))/np.sqrt(2)
    compressed = odd.T @ projection(lift) @ odd
    assert np.allclose(compressed,projection(c))
    assert np.allclose(s.T @ compressed @ s,projection(a))
    assert np.allclose(projection(a),projection(a/h[:,None]))
    assert np.linalg.norm(abs(projection(a)),2) <= 6*np.log(2*r+1)
    # Restrict both axes, including an extra nuclear error and a nonsymmetric tail.
    n = a.shape[1]
    keep = rng.permutation(n)[:-3]
    hsize = len(keep)
    f = rng.normal(size=(n,2)) @ rng.normal(size=(2,n))
    y = rng.normal(size=(n,r)) @ a
    error = rng.normal(size=(n,n))*.001
    rem = np.eye(n)-y-error-f
    p = projection(a[:,keep])
    mask = np.ix_(keep,keep)
    q = projection(f[mask] @ (np.eye(hsize)-p))
    t = np.eye(hsize)-p-q
    assert np.linalg.norm((y[mask]+f[mask])@t) < 1e-8
    assert np.trace(t) >= hsize-r-2-1e-8
    tau = np.linalg.norm(rem[mask],ord='nuc')
    charge = hsize*abs(error[mask]).max()*(1+6*np.log(2*r+1)+np.sqrt(2))
    assert abs(np.trace(error[mask]@t)) <= charge+1e-8
    assert hsize-charge <= r+2+tau+1e-8


def three(k):
    d = 2**k
    b = 4*(k+1)
    c = k*b
    rows = (k+1)*d
    n = (2*b+k)*d
    a = np.zeros((rows,n))
    e = np.eye(d)
    a[:d,:b*d] = np.tile(e,b)
    a[-d:,-b*d:] = np.tile(e,b)
    h = np.array([[1,1],[1,-1]])/np.sqrt(2)
    walsh = e
    for i in range(k):
        u = np.kron(np.kron(np.eye(2**i),h),np.eye(2**(k-i-1)))
        walsh = u@walsh
        sl = slice((b+i)*d,(b+i+1)*d)
        a[i*d:(i+1)*d,sl] = -np.sqrt(c)*u.T
        a[(i+1)*d:(i+2)*d,sl] = np.sqrt(c)*e
    assert np.count_nonzero(a,axis=0).max()==3 and rows<=n/8
    cross = a[:,-d:].T @ np.linalg.solve(a@a.T,a[:,:d])
    assert np.allclose(cross,walsh/(3*b))
    assert b*b*abs(cross).sum()/n >= np.sqrt(d)/7


def signed_cells(k):
    assert k%2 == 0
    d = 2**k
    e = np.eye(d)
    a = np.zeros(((k+1)*d,(k+2)*d))
    a[:d,:d] = e
    a[-d:,-d:] = e
    h = np.array([[1,1],[1,-1]])
    walsh = e
    for i in range(k):
        v = np.kron(np.kron(np.eye(2**i),h),np.eye(2**(k-i-1)))
        walsh = v@walsh/np.sqrt(2)
        sl = slice((i+1)*d,(i+2)*d)
        a[i*d:(i+1)*d,sl] = -v.T if i%2==0 else -e
        a[(i+1)*d:(i+2)*d,sl] = e if i%2==0 else v
    colors = np.array([2 if i%2 else j.bit_count()%2 for i in range(k+1) for j in range(d)])
    for color in range(3):
        assert np.count_nonzero(a[colors==color],axis=0).max() == 1
    assert set(np.unique(a)) == {-1.,0.,1.}
    cross = a[:,-d:].T @ np.linalg.solve(a@a.T,a[:,:d])
    assert np.allclose(cross,walsh/(2+k/2))
    if k==2:
        p = projection(np.tile(a,8))
        assert np.isclose(abs(p).sum()/len(p),abs(projection(a)).sum()/a.shape[1])


if __name__ == '__main__':
    for seed in range(64):
        check(seed)
    for k in range(1,7):
        three(k)
    for k in (2,4,6):
        signed_cells(k)
    print('3 signed-cell systems, 64 signed and unequal graph lifts, 6 three-entry Walsh chains passed')
