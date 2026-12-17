"""Exact Cartesian product checks and interval enclosure for TENSOR_BANDS.md."""
from fractions import Fraction as F
from itertools import product
from random import Random
import numpy as np
from walsh_graph import initial,graph,step

def tensor(u,v,w):
    return np.kron(np.kron(u,v),w)

def finite(q,a):
    # Integer graph with one point at each input. Use distinct linear maps.
    X=np.array([[int(y==(i*x)%q) for i in range(a)]
                for x in range(q) for y in range(q)],dtype=object)
    I=np.eye(a,dtype=object)
    G=X.T@X
    E=q*I-G
    full=q*I
    blocks=[(X.T,X,full,I,full,I),(E,I,X.T,X,full,I),(E,I,E,I,X.T,X)]
    total=tensor(E,E,E)
    # For every deletion the shared coefficients and that residual column
    # must reconstruct a projected unit vector with positive site masses.
    parts=[(total.copy(),np.eye(a**3,dtype=object))]
    for u,v,s,t,g,h in blocks:
        left=tensor(u,s,g)
        right=tensor(v,t,h)
        assert left.shape[1]==q*q*a*a
        assert abs(right).sum(axis=0).max()==(
            abs(v).sum(axis=0).max()*abs(t).sum(axis=0).max()*abs(h).sum(axis=0).max())
        assert abs(left).max()==abs(u).max()*abs(s).max()*abs(g).max()
        total+=left@right
        parts.append((left,right))
    assert np.array_equal(total,q**3*np.eye(a**3,dtype=object))
    assert abs(tensor(E,E,E)).max()==abs(E).max()**3
    d=a**3
    lam=[1+i%3 for i in range(d-1)]
    lam.append(-sum(lam))
    norm=sum(map(abs,lam))
    signs=[1 if v>0 else -1 for v in lam]
    gains=[F(1,128*(i+1)**2) for i in range(len(parts))]
    bounds=[max(1,abs(left).max()) for left,_ in parts]
    cost=max(sum(F(8*b*sum(abs(right[:,i])),q**3)/gain
                 for (_,right),b,gain in zip(parts,bounds,gains)) for i in range(d))
    delta=1/(128*cost)
    base=gains[0]/32
    for i in range(d):
        common=mass=F(0)
        direction=np.zeros(d,dtype=object)
        for (left,right),gain,b in zip(parts,gains,bounds):
            scaled=F(-1,lam[i]*q**3)*delta
            raw=left@right[:,i]
            direction+=raw*scaled
            paid=abs(scaled)*8*b*sum(abs(right[:,i]))/gain
            common+=gain*paid
            mass+=paid
        assert 0<=common<base and mass+(base-common)/gains[0]<F(1,16)
        score=sum(x*y for x,y in zip(lam,direction))
        actual=[base+y-s*score/norm for y,s in zip(direction,signs)]
        target=[base+delta*s/norm for s in signs]
        assert sum(x*y for x,y in zip(lam,target))==delta
        assert [j for j in range(d) if actual[j]!=target[j]]==[i]

def sampled():
    # One compressed Walsh stage on each axis. Avoid materializing a^6 entries.
    a=80
    q=8
    maps=initial(q,a)
    X=graph(maps,q,q)
    nxt,U,norm=step(maps,q,q,2)
    Y=graph(nxt,2,q)
    shared=[(-U,X,norm*q),(Y.T,Y,4)]
    E=q*np.eye(a,dtype=object)-X.T@X
    error=[(E,np.eye(a,dtype=object),q)]
    full=error+shared
    rng=Random(118)
    def entry(block,i,j):
        return F(int(block[0][i]@block[1][:,j]),block[2])
    for i in range(a):
        for j in range(a):
            assert sum(entry(b,i,j) for b in full)==(i==j)
    for k in range(500):
        i=tuple(rng.randrange(a) for _ in range(3))
        j=tuple(i[l] if k&(1<<l) else rng.randrange(a) for l in range(3))
        total=F(0)
        for family in [(shared,full,full),(error,shared,full),
                       (error,error,shared),(error,error,error)]:
            for b,c,d in product(*family):
                total+=entry(b,i[0],j[0])*entry(c,i[1],j[1])*entry(d,i[2],j[2])
        assert total==(i==j)

def ledger():
    lo,hi=F('4.9'),F(5)
    for _ in range(140):
        r=(lo+hi)/2
        if r**3-5*r**2+2<0:
            lo=r
        else:
            hi=r
    for r in (lo,hi):
        x=2/(r-2/r)
        p=2-x
        w=p/x
        z=(1-2*x)/(2+2*x)
        h=z+p*(1+z)
        g=4/(F(5,2)+h)
        assert g==2*(1+x)/3 and 4-3*g/2==1+p
        assert F('.96226944170')<g<F('.96226944171')
        assert F('.03920997')<z<F('.03920998')
        assert 1-w/3+2*p/3>0 and w>1
        for u in (0,z):
            b=(1+u)/3
            f=(1-2*u)/6
            assert 3*f==F(1,2)-u and 2*b+2*f==1
            assert 2*b-f<=p*b
            assert u+w*f+2*p*b<=h
        assert z+w*(F(1,2)-z)==h
    print('Tensor bands: crossover',float(g))

if __name__=='__main__':
    ledger()
    for q,a in [(2,2),(3,3),(5,4)]:
        finite(q,a)
    sampled()
    print('3 full integer products, 99 exact slot repairs, 6400 axis entries and 500 sampled Walsh tensor entries passed')
