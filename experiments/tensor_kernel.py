"""Exact tests of the tensor kernel argument in theory/TENSOR_KERNEL.md."""
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb, prod
import numpy as np

from two_scale import code


def frame(q,r):
    m = q*q
    # Take r full orthogonal bases from the character construction.
    V = np.array(list(code(q,r*m)),dtype=object)
    # code() cycles the quadratic label first. Select entire bases explicitly
    # when r < q, with the same linear labels in every basis.
    if r < q:
        V = np.array([v for i,v in enumerate(code(q,q*m)) if i%q<r],dtype=object)
    A = V @ V.T
    assert np.array_equal(V.T @ V,r*m*np.eye(m,dtype=object))
    assert set(A.flat) <= {m,0,q,-q}
    assert (np.diag(A)==m).all()
    assert ((abs(A).sum(axis=1)-m)==(r-1)*m*q).all()
    return A*Q(1,m)


def tensor_entries(A,q,r):
    # Representatives for a diagonal entry, a zero and both signs.
    vals = {A[i,j]:(i,j) for i,j in np.ndindex(A.shape)}
    I = np.eye(len(A),dtype=object)
    B = (r*I-A)*Q(1,r-1)
    for k in range(1,r//2+1):
        f = Q(r-k,r-k+k*q*(r-1))
        maximum = Q(0)
        for pairs in product(vals.values(),repeat=k):
            diagonal = all(i==j for i,j in pairs)
            hit = sum(A[pairs[j]]*prod(B[pairs[l]] for l in range(k) if l!=j)
                      for j in range(k))
            maximum = max(maximum,abs(int(diagonal)-(1-f)*hit/k))
        assert maximum==f


def direct_stack():
    # Two orthogonal bases in dimension four, used only for checking
    # the stacked identity. Keep 1/sqrt(C_j) outside both factors.
    I = np.eye(8,dtype=object)
    W = np.array([[1]],dtype=object)
    for _ in range(2):
        W = np.block([[W,W],[W,-W]])
    F = np.hstack([W,W*np.array([[1],[1],[1],[-1]])])*Q(1,2)
    E = I-F.T@F
    def kron(seq):
        z = np.array([[1]],dtype=object)
        for x in seq:
            z = np.kron(z,x)
        return z
    k = 2
    current = np.eye(8**k,dtype=object)
    for j in range(k+1):
        xs,us = [],[]
        for S in combinations(range(k),j):
            X = kron([F if i in S else I for i in range(k)])
            xs.append(X)
            if j==k:
                us.append(X.T)
            else:
                us.append(sum(kron([F.T if i in S else E if i==l else I
                                    for i in range(k)]) for l in range(k) if l not in S)*Q(1,k-j))
        X,U = np.vstack(xs),np.hstack(us)
        scale = Q(1,comb(k,j))
        assert np.array_equal(current,scale*(X.T @ X))
        assert scale*abs(U).max()*abs(X).sum(axis=0).max() == (1 if j==k else Q(1,2*(k-j)))
        current -= scale*(U @ X)
    assert not current.any()


def schedules(q,r,k):
    # Evaluate the averaged Gram states on all patterns of changed indices.
    for h in range(k+1):
        initial = Q(1 if h==0 else 0)
        total = Q(0)
        for j in range(k):
            before = Q(comb(k-h,j-h),comb(k,j)*q**h) if j>=h else Q(0)
            after = Q(comb(k-h,j+1-h),comb(k,j+1)*q**h) if j+1>=h else Q(0)
            # One changed coordinate lies outside the selected set.
            diff = -Q(h*comb(k-h,j+1-h),comb(k,j)*(k-j)*q**h) if j+1>=h and h else Q(0)
            assert before-after==diff
            total += diff
        assert total+Q(1,q**h)==initial
    f = Q(r-k,r-k+k*q*(r-1))
    assert Q(1,2*k*q)<=f<=Q(1,k*q)
    for j in range(k):
        width = Q(comb(k,j),r**j)
        assert width<=Q(1,2**j)
        assert width**2*Q(k,k-j)<=Q(j+1,4**j)
    assert k*q<=r**(2*k)


if __name__=='__main__':
    direct_stack()
    for q,r in [(4,4),(8,6)]:
        tensor_entries(frame(q,r),q,r)
    for r in (4,8,16,32,64):
        for k in range(1,r//2+1):
            schedules(r*r,r,k)
    print('Exact flat frames, sharp distance entries and 62 tensor schedules verified')
