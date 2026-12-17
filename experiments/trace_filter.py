"""Rational checks of the trace filter with signed rows and asymmetric tails."""
from fractions import Fraction as F
import numpy as np
from random import Random


def check(seed,d,n):
    rng=Random(seed)
    def draw(a,b):
        return np.array([[F(rng.randint(-3,3),3) for _ in range(b)] for _ in range(a)],
                        dtype=object)
    I=np.eye(d,dtype=object)
    V=draw(n,d)
    U=draw(d,n)
    tail=draw(1,d)
    low=draw(d,1)@tail
    D=U@V
    E=I-D-low
    masses=abs(V).sum(axis=1)
    # Unequal budgets on noncommuting rank-one summands.
    weights=[F(2*(i+1),n*(n+1)) for i in range(n)]
    parts=[np.outer(v,v)/(mass*max(abs(v))) for v,mass in zip(V,masses)]
    M=sum(w*A for w,A in zip(weights,parts))
    if n>1:
        assert (parts[0]@M-M@parts[0]).any()
    assert max(abs(M).sum(axis=0))<=1
    H=I.copy()
    for k in (1,3,9):
        if k>1:
            H=3*H-4*M@H@H@H
        R=H*F(1,k)
        assert max(abs(R).sum(axis=0))<=7**((k-1)//2)
        assert np.trace(M@R@R)*k*k<=n
        w=tail@R
        Q=(w.T@w)/(w@w.T)[0,0]
        T=R@(I-Q)
        assert not (low@T).any()
        assert not (Q@Q-Q).any()
        assert np.trace(T)>=d-2*n-1
        assert abs(T).sum()<=d*(7**((k-1)//2)+1)
        assert np.trace(T)==np.trace(E@T)+np.trace(D@T)
        for i,(w,A) in enumerate(zip(weights,parts)):
            ai=max(abs(V[i]))
            assert w*k*k*np.trace(R@A@R)<=1
            assert w*k*k*sum((V[i]@T)**2)<=ai*masses[i]
            assert w*(k*(V[i]@T@U[:,i]))**2<=(d*ai)**2


if __name__=='__main__':
    for seed,d,n in [(1,8,1),(2,16,2),(3,24,3),(4,16,2)]:
        check(seed,d,n)
    print('Trace filter passed 12 rational signed matrix checks at indices 1, 3, 9')
