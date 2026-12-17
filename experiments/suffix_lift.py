"""Exact checks for theory/SUFFIX_LIFT.md."""
from fractions import Fraction as Q
import numpy as np


def lift(t):
    # Remainders I, e1 e1^T, e2 e2^T, 0. The middle step regains
    # a lost direction, so it cannot be an unmodified Gram chain.
    I = np.eye(3,dtype=object)
    factors = [I,I[:1],I[1:2],I[:0]]
    blocks = [(I[1:].T,I[1:]),(I[:2].T*np.array([1,-1]),I[:2]),(I[1:2].T,I[1:2])]
    states = [np.vstack([f]+[t*V for _,V in blocks[j:]]) for j,f in enumerate(factors)]
    prep = I-states[0].T@states[0]
    assert abs(prep).max()==3*t*t
    total = prep.copy()
    for j,(U,V) in enumerate(blocks):
        X,Y = states[j:j+2]
        Z = np.zeros((3,len(X)),dtype=object)
        k = len(factors[j])
        Z[:,k:k+len(V)] = (1/t)*U+t*V.T
        assert np.array_equal(X.T@X-Y.T@Y,Z@X)
        assert (abs(Z).max(axis=0) @ abs(X)).max() <= 1+t*t
        total += Z@X
    assert np.array_equal(total,I)


def spectrum(n,t):
    # P projects onto the graph of a normalized Walsh matrix. A=2P
    # has diagonal one, with off-diagonal entries at most 1/sqrt(n).
    W = np.array([[1]],dtype=object)
    while len(W)<n:
        W = np.block([[W,W],[W,-W]])
    s = int(n**.5)
    assert s*s==n
    I = np.eye(2*n,dtype=object)
    H = W*Q(1,s)
    X = np.hstack((I[:n,:n],H))
    A = X.T@X
    P = A*Q(1,2)
    L = I-P
    assert np.array_equal(P@P,P)
    B = A+t*L
    assert np.array_equal(B@L,t*L)
    assert np.array_equal(B@P,A)
    assert abs(B-I).max() <= Q(1,s)
    # The low-only correction has no high projection and zero capped charge.
    assert np.trace(L)==n and not (P@L).any()
    # A change of coefficient rows mixes the two spectral subspaces.
    V = I
    for v in V:
        h,l = P@v,L@v
        assert h@h == l@l == Q(1,2)
        assert v@(B-I)@v == h@h-(1-t)*(l@l)
        # threshold 3/2, so squared weighted high norm is 1/4
        assert min((1-t)*(l@l),Q(1,2)*(h@h))==Q(1,4)


if __name__=='__main__':
    for t in (Q(1,8),Q(1,64),Q(1,1024)):
        lift(t)
        for n in (4,16):
            spectrum(n,t*t)
    print('3 exact non-nested lifts and 6 Walsh spectral tests passed')
