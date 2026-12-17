"""Rational tests for the shared compression and weighted energy estimate."""
from fractions import Fraction as F
from itertools import product
from random import Random
import numpy as np
from weight_sweep import inverse,psd


def check(seed):
    rng=Random(seed)
    n=6
    def draw(r,s):
        return np.array([[F(rng.randint(-3,3),3) for _ in range(s)]
                         for _ in range(r)],dtype=object)
    V=draw(3,n)
    tail=draw(1,n)
    low=draw(n,1)@tail
    I=F(1)*np.eye(n,dtype=object)
    masses=abs(V).sum(axis=1)
    a=abs(V).max(axis=1)
    weights=[F(1,6),F(1,3),F(1,2)]
    M=sum(w*np.outer(v,v)/(b*c) for w,v,b,c in zip(weights,V,masses,a))
    B=inverse(I+9*M)
    T=B@B
    psd(I-B)
    psd(I-36*B@M@B)
    # Keep the tail and the first coefficient row for every left factor.
    W=np.vstack([tail,V[:1]])@B
    Q=W.T@inverse(W@W.T)@W
    P=B@Q@B
    assert not (Q@Q-Q).any()
    assert (Q@B-B@Q).any()
    psd(P)
    psd(T-P)
    assert not (low@(T-P)).any()
    assert not (V[:1]@(T-P)).any()
    U=draw(n,3)
    count=0
    for signs in product([-1,0,1],repeat=3):
        H=U*np.array(signs,dtype=object)
        D=H@V
        assert np.trace((low+D)@(T-P))==np.trace(H[:,1:]@V[1:]@(T-P))
        energy=sum((D@B).flat[i]**2 for i in range(n*n))
        assert 36*energy<=n*n*sum(c*c/w for c,w in zip(a,weights))
        count+=1
    return count


def repair():
    v=np.array([F(i,2) for i in (1,-1,1,-1)],dtype=object)
    u=np.array([F(1,2)]*4,dtype=object)
    I=F(1)*np.eye(4,dtype=object)
    tail=I-2*np.outer(v,v)
    for B in (F(0),F(1,4),F(1,2),F(3,4),F(1),F(2)):
        w=2*B*v
        A=tail+np.outer(w,v)
        P=np.outer(v,v) if B<=1 else np.outer(u,u)
        bound=np.trace(P@tail)+B*abs(v@P).sum()
        assert abs(w).max()<=B and np.trace(P)==1
        assert bound==min(2*B-1,1)
        psd(P)
        psd(A-bound*I)
    print('Six matching primal and dual repair values passed')


if __name__=='__main__':
    repair()
    total=sum(check(seed) for seed in range(1,7))
    print(total,'signed and deleted replacements with 6 shared rational compressions passed')
