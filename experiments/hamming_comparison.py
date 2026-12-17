"""Product averaging, distance shells and the cost of a polynomial comparison."""
from decimal import Decimal
from fractions import Fraction as F
from math import comb, factorial, log, sqrt
import numpy as np


def shell(d, q, j, ell):
    return sum(F(comb(j, i)*comb(d-j, ell-i), comb(d, ell))
               * F(-1, q-1)**(ell-i) for i in range(ell+1))


def direct():
    d, q = 2, 32
    a = np.ones((q, q))/q
    i = np.eye(q)
    v = np.vstack((np.kron(np.ones((1,q)), i), np.kron(i, np.ones((1,q)))))/d
    m = v.T @ v * d/q
    assert np.array_equal(m, (np.kron(a, i)+np.kron(i, a))/d)
    signs = np.kron(np.ones(q), np.tile([1,-1], q//2))
    assert np.array_equal(m @ signs, signs/d)
    assert abs(v @ signs).sum() == q*q/d  # nt², not nt
    for j in range(d+1):
        p = [np.kron(i-a,i-a), np.kron(a,i-a)+np.kron(i-a,a), np.kron(a,a)][j]
        assert np.allclose(m @ p[:, :5], j/d*p[:, :5])
        if j == 1:
            rng = np.random.default_rng(8)
            # Orthonormal basis of the two one-constant tensor spaces.
            u = np.ones((q, 1))/sqrt(q)
            w = np.linalg.qr(u, mode='complete')[0][:, 1:]
            basis = np.hstack((np.kron(u, w), np.kron(w, u)))
            for _ in range(12):
                keep = rng.permutation(q*q)[:7*q*q//8]
                removed = np.setdiff1d(np.arange(q*q), keep)
                x = v/4
                # Column losses use positivity of the level projector on lines.
                lost = x[:, removed] @ basis[removed]
                total = basis.shape[1]/d
                assert np.sum(lost**2) <= total/8 + 1e-10
                assert np.allclose(np.sum((x @ basis)**2, axis=1), total/(2*q))
                # Check the triangle bound with arbitrary row and column losses.
                rows = rng.permutation(2*q)[2:]
                response = x[rows][:,keep] @ basis[keep,3:]
                bound = sqrt((basis.shape[1]-3)/d)-sqrt(total/8)-sqrt(total/q)
                assert np.linalg.norm(response) >= bound
                compressed = basis[keep].T @ basis[keep]
                assert np.isclose(np.trace(compressed), 7*basis.shape[1]/8)
                assert np.sum(compressed[:, 3:]**2) >= (7/8)**2*basis.shape[1]-3
        for ell, col in enumerate([0, 1, q+1]):
            assert p[0, col]/p[0, 0] == float(shell(d,q,j,ell))


def check():
    for d in range(4, 33, 4):
        q = 16*d
        for j in range(d//4+1):
            for ell in range(d+1):
                assert abs(shell(d,q,j,ell)) <= F(1,3)**ell
        for ell in range(1,d//4):
            row = [shell(d,q,j,ell) for j in range(d+1)]
            for _ in range(ell+1):
                row = [y-x for x,y in zip(row,row[1:])]
            assert not any(row)
    for j in range(2,101):
        d = (factorial(j)*16**j)**2
        # Compare log probabilities without forming the ambient dimension.
        a = Decimal(1)/(16*d)
        ratio = sum(log(1-i/d) for i in range(j)) - float((d-j)*a/(1-a))  # lower bound
        assert -.1 < ratio <= 0
        assert 1/(16*j) < 1/sqrt(log(16*d)) < 1
    for t in np.geomspace(1e-4,1/16,64):
        k = 1
        while k < 2/t:
            k *= 3
        x = np.linspace(0,t*t,1001)
        h = np.ones_like(x)
        r = 1
        while r < k:
            h = 3*h-4*x*h**3
            r *= 3
        assert np.all(1-(h/k)**2 >= x/(2*t*t)-1e-10)


if __name__ == '__main__':
    direct()
    check()
    print('Product Gram, masked losses, exact shell decay and degree, tail scales and 64 comparison filters passed')
