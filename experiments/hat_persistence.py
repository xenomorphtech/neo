"""Convex chord gaps, nested subspaces and weak-column trace charges."""
from fractions import Fraction as F
import numpy as np


def gaps():
    # Curvature concentrated at a point gives a tent-shaped chord gap.
    # Work on the unit interval with the mean at 1/3.
    def gap(x,t):
        return min(x*(1-t), t*(1-x))
    for j in range(1,100):
        t = F(j,100)
        assert gap(F(1,2),t) >= F(3,4)*gap(F(1,3),t)
    assert gap(F(1,2),F(1,3)) == F(3,4)*gap(F(1,3),F(1,3))


def trial(seed):
    rng = np.random.default_rng(seed)
    n = 80
    base = rng.uniform(2/9,1,n)
    q,_ = np.linalg.qr(np.column_stack((base,rng.normal(size=(n,15)))))
    # Negative midpoint discrepancies are represented by their magnitudes.
    u = rng.random((n,64))*(rng.random((n,64))<rng.uniform(0.01,1,64))
    v = rng.normal(size=(64,n))
    v /= abs(v).sum(axis=0).max()
    a = abs(v).sum(axis=0).max()
    tau = 0.18*np.sqrt(n)
    size = np.linalg.norm(u,axis=0)
    projected = []
    remaining = []
    for i in (1,3,8,16):
        sub = q[:,:i]
        image = sub@(sub.T@u)
        projected.append(np.linalg.norm(image,axis=0))
        remaining.append(np.linalg.norm(u-image,axis=0))
    projected = np.array(projected)
    remaining = np.array(remaining)
    assert np.all(projected[0]+1e-12 >= (2/9)*size**2/np.sqrt(n))
    all_cuts = ((projected>tau)&(remaining>tau)).all(axis=0)
    assert np.array_equal(all_cuts,(projected[0]>tau)&(remaining[-1]>tau))
    active = remaining[-1]>tau
    assert np.all(projected[:,active] >= 2*tau*size[active]/(9*np.sqrt(n)))
    weak = projected[0]<=tau
    d = u[:,weak]@v[weak]
    limit = np.sqrt(4.5*tau*np.sqrt(n))
    assert np.linalg.norm(d) <= np.sqrt(n)*a*limit+1e-10
    z,_ = np.linalg.qr(rng.normal(size=(n,n)))
    r = (z*rng.random(n))@z.T
    end = q@q.T
    assert np.linalg.norm(end@r-r@end)>1e-5
    assert abs(np.trace(end@d@r)) <= np.sqrt(16*n)*a*limit+1e-9
    # Project away prescribed directions on opposite sides of the end cut.
    inside = q[:,:3]@q[:,:3].T
    outside = np.eye(n)-end
    y,_ = np.linalg.qr(outside@rng.normal(size=(n,5)))
    removed = y@y.T
    assert np.linalg.norm(removed@end)<1e-9
    for side,drop,s in ((end,inside,3),(outside,removed,5)):
        mask = np.linalg.norm((side-drop)@u,axis=0)<=tau
        product = u[:,mask]@v[mask]
        assert abs(np.trace(drop@product@r))<=n*a*np.sqrt(s)+1e-8
        assert abs(np.trace(side@product@r))<=n*a*(tau+np.sqrt(s))+1e-8


if __name__ == '__main__':
    gaps()
    for i in range(96):
        trial(i)
    print('Hat persistence: 99 rational chord gaps and 96 nested tests at four cuts')
