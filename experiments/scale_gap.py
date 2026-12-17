"""Two polynomial tests separated by principal restriction and a rank update."""
from fractions import Fraction as F
from itertools import product
from math import ceil, prod
import numpy as np
from sparse_localization import projection


def response(v, rounds):
    mass = abs(v).sum(axis=1)
    v = v[mass>0]
    mass = mass[mass>0]
    a = abs(v).sum(axis=0).max()
    m = (v.T/mass)@v/a
    p = np.eye(len(m))
    k = 1
    for _ in range(rounds):
        p = 3*p-4*m@p@p@p
        k *= 3
    p = (p/k)@(p/k)
    assert np.linalg.norm(p@m@p,2)*k*k <= 1+1e-7
    assert np.linalg.norm(p,1) <= 7**k
    return p,k,a


def trial(seed):
    rng = np.random.default_rng(seed)
    n = 108
    late = np.zeros((27,n))
    early = np.zeros((12,n))
    for j in range(n):
        late[j//4,j] = rng.uniform(.25,1)
        early[j//12,j] = rng.normal()
        early[9+j//36,j] = rng.normal()
    p,_,_ = response(late,1)
    demand = (early!=0)@(abs(p)>0)
    picked = list(rng.choice(9,size=6,replace=False))+[9,10,11]
    available = np.where(~np.delete(demand,picked,axis=0).any(axis=0))[0]
    j = np.sort(rng.choice(available,size=51,replace=False))
    h = len(j)
    mask = np.ix_(j,j)
    u0 = rng.normal(size=(n,12))
    f = rng.normal(size=(n,2))@rng.normal(size=(2,n))
    tail = ((f+u0@early)@p)[mask]
    assert np.linalg.matrix_rank(tail,tol=1e-8)<=len(picked)+2
    assert np.linalg.norm(tail-(f+u0@early)[mask]@p[mask])>1e-4
    v = rng.normal(size=(8,n))*(rng.random((8,n))<.27)
    u = rng.uniform(-1,1,(n,8))
    vj = (v@p)[:,j]
    assert abs(vj).sum(axis=0).max() <= abs(v).sum(axis=0).max()*np.linalg.norm(p,1)+1e-9
    r,k,a = response(vj,1+seed%3)
    assert np.linalg.norm(r@p[mask]-p[mask]@r)>1e-6
    q = projection(tail@r)
    t = r@(np.eye(h)-q)
    assert np.linalg.norm(tail@t)<1e-7
    assert np.trace(p[mask]@t) >= np.trace(p[mask])-len(v)-len(picked)-2-1e-7
    assert abs(np.trace(u[j]@vj@t)) <= h*a*np.sqrt(len(v))/k+1e-8
    w = rng.normal(size=(h,h))
    bound = h*abs(w).max()*np.linalg.norm(r,1)+np.sqrt(len(picked)+2)*np.linalg.norm(w)
    assert abs(np.trace(w@t)) <= bound+1e-8


def rounding():
    # Enumerate the draw distribution on each side of the bucket threshold.
    tau = F(1,4)
    left = ((F(1),F(-1,2),F(1,3)),(F(-1),F(1),F(0)))
    for units in range(1,13):
        b = units*tau/3
        v = (b/6,-b/3,b/2)
        count = ceil(b/tau)
        mag = max(b,tau)
        draws = [(abs(c)/mag, j, (1 if c>0 else -1)*mag/count)
                 for j,c in enumerate(v)]
        draws.append((1-b/mag,0,F(0)))
        total = variance = cost = F(0)
        mean = [F(0)]*3
        for outcome in product(draws, repeat=count):
            weight = prod(item[0] for item in outcome)
            x = [F(0)]*3
            for _,j,c in outcome:
                x[j] += c
                if c:
                    cost += weight
            assert sum(map(abs,x))<=b+tau
            total += weight
            mean = [z+weight*c for z,c in zip(mean,x)]
            variance += weight*sum(sum(a*(y-z) for a,y,z in zip(row,x,v))**2
                                   for row in left)
        assert total==1 and tuple(mean)==v
        assert variance<=len(left)*tau*b and cost<=2*b/tau


if __name__ == '__main__':
    rounding()
    for i in range(64):
        trial(i)
    print('12 exact rounding laws and 64 two-filter tests with rank updates and noncommuting restrictions passed')
