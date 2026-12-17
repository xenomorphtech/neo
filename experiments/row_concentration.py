"""Exact tests for theory/ROW_CONCENTRATION.md."""
from fractions import Fraction as F
import numpy as np


def scaling_loop(d):
    # X = diag(eta,1,...) H/sqrt(d) with the constant row first.
    H = np.array([[1]],dtype=object)
    while len(H)<d:
        H = np.block([[H,H],[H,-H]])
    s = int(d**.5)
    assert s*s==d
    for eta in [F(1,2),F(1,d),F(1,d**3)]:
        X = H*F(1,s)
        X[0] *= eta
        D = np.full((d,d),(1-eta**2)/d,dtype=object)
        assert np.array_equal(X.T@X+D,np.eye(d,dtype=object))
        U = np.zeros((d,d),dtype=object)
        U[:,0] = -(1-eta**2)/(s*eta)
        assert np.array_equal(U@X,-D)
        separate = (abs(U).max(axis=0) @ abs(X)).max()
        common = abs(U).max()*abs(X).sum(axis=0).max()
        assert separate == (1-eta**2)/d
        assert common/separate == (d-1+eta)/eta
        # Squared H in the sufficient Frobenius test of GRAM_STABILITY.
        H2 = (U*U).sum()*abs(X).sum(axis=0).max()**2/(d*d*separate**2)
        assert H2 == (common/separate)**2/d


def projection_test(k):
    # C = I minus block means. Split it into all pair contrasts in
    # each block. Reserve m of those directions for the low rank part.
    d = k*k
    f = F(1,k)
    m = k*k//64
    assert k%8==0 and m>=1
    rows = [(i,j) for start in range(0,d,k) for i in range(start,start+k)
            for j in range(i+1,start+k)]
    reserved = [(2*i,2*i+1) for i in range(m)]
    middle = [p for p in rows if p not in reserved]
    mass = F(2*len(middle),k)
    # Each middle term is (ei-ej)(ei-ej)^T/k.
    # A projector supported on k0 disjoint pair contrasts has
    # leverage 1/2 on 2*k0 coordinates, and zero elsewhere.
    # Sum the triangle-inequality upper bounds before squaring.
    for k0 in range(m+1):
        mass_by_coordinate = [F(0)]*d
        for i,j in middle:
            mass_by_coordinate[i] += F(1,k)
            mass_by_coordinate[j] += F(1,k)
        weighted_sq = sum(mass_by_coordinate[:2*k0],F(0))**2/2
        assert weighted_sq <= d*k0*max(mass_by_coordinate)**2
    removed = reserved[:]
    for _ in range(m+1):
        # P kills removed, whose supports are disjoint.
        used = {i for edge in removed for i in edge}
        assert len(used)==2*len(removed)
        trace = F(0)
        witness = None
        for i,j in middle:
            e = 2-F((i in used)+(j in used),2)
            if (i,j) in removed:
                e = F(0)
            trace += e/k
            if witness is None and i not in used and j not in used:
                witness = (i,j)
        assert isinstance(trace,F) and trace==d-k-len(removed) and trace>F(d,2)
        assert witness is not None
        # ||P v||_2² / ||v||_1² = 1/2 for a fresh contrast.
        assert F(1,2)>F(d,4)/mass**2
        removed.append(witness)


if __name__=='__main__':
    for n in [4,16,64]:
        scaling_loop(n)
    for k in [8,16,24,32]:
        projection_test(k)
    print('9 invertible scaling loops and 4 projected contrast systems verified')
