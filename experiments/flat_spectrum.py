"""Rational margins, exact query cells and spectral checks for flat graph families."""
from fractions import Fraction as F
from itertools import combinations
import numpy as np
from walsh_graph import initial, evaluate, dot


def margins():
    lo, hi = F('1.5615528128'), F('1.5615528129')
    assert lo*lo+lo < 4 < hi*hi+hi
    for r in (lo,hi):
        for t in (F(0), F('.001')):
            x = (r-F('1.5'))/(13+26*r)-4*t/13
            w = F('3.5')+x
            assert 0 < x < F('.00115') and 13*x+4*t < F('.01495')
            if not t:
                assert F('1.5556689454') < 2*w/(1+w) < F('1.5556689455')
            else:
                assert 2*w/(1+w) > F(4376,2813)
            p, e = 10*x+3*t, 42*x+12*t
            i, z = F('.5')-x, F('1.5')-x-t
            g = 2*(i+z)-w
            assert 1-i+2*p == F('.5')+21*x+6*t
            assert 1-2*i+4*p == e
            assert z-i-g == F('.5')+5*x+t and z-i-2*g == p
            assert 2*(i+g)+r*(1-26*x-8*t) == w
            assert e < (2-F('1.89'))/2 and w-2*F('1.89')+F('.21') < -e
            assert F('1.4')+1-i+2*p+t-2 < -p
            assert w-2*(i+F('1.4'))+F('.21') < -p
            for l, width, rank, old in [(0,2,F('2.245'),0),(i,z,F('1.65'),1-i)]:
                assert 2*(l+F('.21'))+r*width > w
                assert 2*l+r*rank > w and rank+old < (1+w)/2
        w = F('2.25')*r
        assert (w-F('3.5')) < F('.014') and w > F('3.5')
        assert 1+F('1.65')*r > w and 2*F('.71')+F('1.5')*r > w
        assert w-2*F('1.94')+F('.21') < -F('.06')
    assert 9*F(4376,2813)/4 > F('3.5')


def spectrum(rows, outputs):
    m,d = rows.shape
    assert np.all(rows[0] == 0)
    for row in rows[1:]:
        assert np.all(np.bincount(row,minlength=outputs) == d//outputs)
    for a,b in combinations(rows[1:],2):
        assert np.all(np.bincount(a*outputs+b,minlength=outputs**2) == d//outputs**2)
    X = (rows[:,None,:] == np.arange(outputs)[None,:,None]).reshape(-1,d).astype(float)
    expected = np.zeros(m*outputs)
    expected[-1] = (m+outputs-1)/(m*outputs)
    expected[-1-(m-1)*(outputs-1):-1] = 1/(m*outputs)
    assert np.allclose(np.linalg.eigvalsh(X@X.T/(d*m)),expected,rtol=0,atol=1e-11)


def prefix():
    q,b = 16,4
    d = q*q*2
    raw = np.array(initial(q,d)[0]).T
    spectrum(raw,q)
    hashes = np.array([[evaluate(a,h,b) for a in range(q)] for h in range(b)])
    overlaps = (hashes[:,:,None] == hashes[:,None,:]).sum(axis=0)
    assert np.all(np.max(overlaps-b*np.eye(q),axis=0) == 1)
    count = 0
    for proj in hashes:
        first = proj[raw]
        spectrum(first,b)
        second = np.zeros((b,d),dtype=int)
        for y in range(1,b):
            for j in range(4):
                second[y] |= np.array([dot(y,v) for v in first[1<<j]]) << j
        spectrum(second,q)
        assert np.array_equal((first[:,:,None]==first[:,None,:]).sum(axis=0),
                              b*(second[:,:,None]==second[:,None,:]).sum(axis=0))
        for x,u in combinations(range(1,q),2):
            cells = b*first[x]+first[u]
            for target in second[1:]:
                freq = np.bincount(q*cells+target,minlength=b*b*q).reshape(-1,q)
                assert np.all(b*freq.max(axis=1) <= 2*freq.sum(axis=1))
                count += np.count_nonzero(freq.sum(axis=1))
        for proj2 in hashes:
            spectrum(proj2[second],b)
    return count


if __name__ == '__main__':
    margins()
    print(f'Flat spectra: rational margins, 25 spectra and {prefix()} compressed query cells')
