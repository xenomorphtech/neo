"""Rational layer inequalities, disjoint sign rounding and scaled filters."""
from fractions import Fraction as F
from itertools import product
import numpy as np
from random import Random
from spectral_scales import X,H,value,size


def dot(x,y):
    return sum(a*b for a,b in zip(x,y))


def layer(V,x):
    support=[i for i,t in enumerate(x) if t]
    b=[sum(map(abs,row)) for row in V]
    mass=[sum(abs(row[i]) for i in support) for row in V]
    target=sum(dot(row,x)**2/bj for row,bj in zip(V,b))
    levels=sorted(set(map(abs,x))|{F(0)})
    total=0
    best=None
    for lo,hi in zip(levels,levels[1:]):
        s=[int(z>=hi)-int(z<=-hi) for z in x]
        score=sum(m*abs(dot(row,s))/bj for row,bj,m in zip(V,b,mass))
        total+=(hi**2-lo**2)*score
        if score*dot(x,x)>=dot(s,s)*target:
            best=s,score
    assert target<=total and best
    return best


def check(seed):
    rng=Random(seed)
    V=[[F(rng.randrange(-4,5),4) for _ in range(12)] for _ in range(6)]
    pieces=[]
    charge=0
    for j in range(4):
        x=[F(rng.choice([-3,-2,-1,1,2,3]),3) if i//3==j else F(0)
           for i in range(12)]
        s,c=layer(V,x)
        # The proof removes the whole band, including coordinates
        # at which the selected threshold vector vanishes.
        pieces.append(s)
        charge+=c
    scores=[]
    for signs in product([-1,1],repeat=4):
        z=[dot(signs,col) for col in zip(*pieces)]
        scores.append(sum(abs(dot(row,z)) for row in V))
    assert sum(scores)>=len(scores)*charge


def round_bands(seed):
    rng=np.random.default_rng(seed)
    n=36
    V=rng.integers(-4,5,(14,n)).astype(float)
    # Subtract the two class means before trimming, retaining the
    # original mass denominators through all principal restrictions.
    H=np.repeat(V.reshape(2,7,n).mean(axis=1),7,axis=0)
    D=V-H
    b=np.abs(D).sum(axis=1)
    cap=np.abs(D).sum(axis=0).max()
    M=D.T@(D/b[:,None])/cap
    J=np.arange(n)
    z=np.zeros(n)
    bands=[]
    scale=0.01
    h=int(np.ceil(np.log2(8/scale)))
    while len(J)>=3*n/4:
        eig,U=np.linalg.eigh(M[np.ix_(J,J)])
        assert eig[-1]>scale
        x=U[:,-1]
        labels=np.floor(-np.log2(np.maximum(abs(x),1e-100))).astype(int)
        candidates=[]
        for j in np.unique(labels):
            ids=J[labels==j]
            y=x[labels==j]*2.**j
            candidates.append((y@M[np.ix_(ids,ids)]@y/(y@y),ids,y))
        rate,S,y=max(candidates,key=lambda t:t[0])
        assert rate>=scale/(2*(2*h+1))
        w=abs(D[:,S]).sum(axis=1)/b
        signed=[np.sign(y)*(abs(y)>=t) for t in abs(y)]
        charge,s=max(((w@abs(D[:,S]@s),s) for s in signed),key=lambda t:t[0])
        assert charge>=cap*scale*len(S)/(8*(2*h+1))
        z[S]=s
        bands.append((S,charge))
        J=np.setdiff1d(J,S)
    # Conditional expectation bound via the rowwise weighted average.
    expected_lower=sum(charge for _,charge in bands)
    row_max=np.max([abs(D[:,S]@z[S]) for S,_ in bands],axis=0).sum()
    assert row_max+1e-9>=expected_lower
    assert expected_lower>=cap*scale*n/(32*(2*h+1))
    def orient(signs):
        output=z.copy()
        for sign,(S,_) in zip(signs,bands):
            output[S]*=sign
        return output
    best=max((orient(s) for s in product([-1,1],repeat=len(bands))),
             key=lambda v:abs(D@v).sum())
    assert abs(D@best).sum()+1e-9>=row_max
    plus=np.where(best==0,1,best)
    minus=np.where(best==0,-1,best)
    assert max(abs(D@plus).sum(),abs(D@minus).sum())+1e-9>=expected_lower
    return len(bands)


if __name__=='__main__':
    for seed in range(64):
        check(seed)
    print('256 exact layer tests and 64 disjoint sign averages passed')
    print(sum(round_bands(i) for i in range(100)),'bands selected in 100 numerical rounding trials')
    for B,k in [(16,1),(4,3),(8,9),(16,27)]:
        u=F(4,B**2)
        filt=H(k,X*(1/u))*F(1,k)
        assert size(filt)<=(7/u)**k
        for i in range(101):
            x=u*i/100
            p=value(filt,x)
            assert abs(p)<=1 and x*p*p*k*k<=u
    print('404 scaled filter checks passed')
