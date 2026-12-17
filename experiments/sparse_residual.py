"""Exact moment, ordered residual, signed factor and crossover checks."""
from fractions import Fraction as F
from itertools import combinations, product
import numpy as np
from walsh_graph import initial,graph

def moments(n,s):
    rows=[]
    for supp in combinations(range(n),s):
        for signs in product((-1,1),repeat=s):
            row=[0]*n
            for j,v in zip(supp,signs):
                row[j]=v
            rows.append(row)
    H=np.array(rows,dtype=object)
    assert not H.sum(axis=0).any()
    assert np.array_equal(n*(H.T@H),s*len(H)*np.eye(n,dtype=object))
    dots=H@H[0]
    assert n*sum(dots*dots)==s*s*len(H)

def check(n,k,sizes,seed):
    rng=np.random.default_rng(seed)
    # Use an initial Walsh graph and its terminal Gram, scaled by eight.
    X=graph(initial(8,n),8,8)
    I=np.eye(n,dtype=object)
    blocks=[(8*I-X.T@X,I),(X.T,X)]
    eye=np.eye(k,dtype=object)
    residual=eye.copy()
    denom=1
    accumulated=0
    for s in sizes:
        H=np.zeros((n,k),dtype=object)
        for i in range(k):
            H[rng.choice(n,s,replace=False),i]=rng.choice([-1,1],s).tolist()
        assert np.array_equal(abs(H).sum(axis=0),np.full(k,s))
        D=residual@H.T
        signed=np.array(rng.choice([-1,1],n).tolist(),dtype=object)
        terms=[]
        for U,V in blocks:
            left=(D*signed)@U
            right=(V*signed)@H
            assert max(abs(right).sum(axis=0))<=s*max(abs(V).sum(axis=0))
            terms.append(left@right)
        assert np.array_equal(sum(terms),8*D@H)
        accumulated=s*accumulated+sum(terms)
        residual=residual@(s*eye-H.T@H)
        denom*=s
        assert np.array_equal(accumulated+8*residual,8*denom*eye)
    # Retain the same indices on both sides, without restricting inner factors.
    idx=np.argsort((residual**2).sum(axis=1))[:k//2]
    assert np.array_equal((accumulated+8*residual)[np.ix_(idx,idx)],
                          8*denom*np.eye(len(idx),dtype=object))

def exponents():
    lo,hi=F('4.9'),F(5)
    for _ in range(120):
        r=(lo+hi)/2
        if r**3-5*r**2+2<0:
            lo=r
        else:
            hi=r
    xl,xh=[2/(r-2/r) for r in (hi,lo)]
    pl,ph=2-xh,2-xl
    wl,wh=pl/xh,ph/xl
    zl=(wl/2-ph-F(1,12))/(wh+F(1,3))
    zh=(wh/2-pl-F(1,12))/(wl+F(1,3))
    assert F('.03000855')<zl<zh<F('.03000856')
    gl=4/(F(5,2)+ph+F(1,12)+4*zh/3)
    gh=4/(F(5,2)+pl+F(1,12)+4*zl/3)
    assert F('.95695140294')<gl<gh<F('.95695140296')
    for z in (F(0),zh):
        a=[F(1,6)+2*z/3-j*z for j in range(3)]
        assert min(a)>0 and max(a)<F(1,4)
        assert sum(a)==F(1,2)-z
        assert len(set(x+j*z for j,x in enumerate(a)))==1
    print('Sharp degree exponent through gamma',float(gl))

if __name__=='__main__':
    exponents()
    for s in range(1,6):
        moments(6,s)
    for j,(n,k) in enumerate([(16,26),(32,48),(80,114)]):
        check(n,k,[5,4,3],j+70)
    print('Five exact moment checks and three signed Walsh residual products passed')
