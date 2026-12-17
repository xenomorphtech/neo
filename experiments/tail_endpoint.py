"""Uniform endpoint margins, in millionths as in tail_supremum.py."""
from fractions import Fraction as Q
from tail_supremum import CROSS, large, small


def check():
    root = Q('4.91728599309354')
    assert root**3-5*root**2+2 > 0
    R = [10**6,10**6]
    for _ in range(27):
        R.append((5-root)*R[-1]+2/root*R[-2])
    G, labels, D, A = 5, 2, 0, 0
    margins = []
    for n in range(1,25):
        j = n+3
        a = Q('.03')*n*n
        A += a
        b = Q('1.05')+A
        D += b
        assert D == Q('1.05')*n+Q('.0025')*n*(n+1)**2*(n+2)
        m = D//a+1 if n<24 else 2*(D//a+1)
        U = min(CROSS,((4*10**6-R[2])/2-sum(R[2:j+1]))/labels)
        assert m*a-D >= Q('.01')
        assert a >= Q('.03') and b-A-1 == Q('.05')
        assert Q('.55')-Q('.5') == Q('.05')
        margins.append(min(21000,R[j+1])-m*(D+Q('1.08'))*U)
        assert (D+Q('.55'))*U < 110000
        z = 2*G-3*(a+b)
        G, labels = 2*z+labels, labels+z
    assert min(margins)>1
    # Beyond this point m <= .271 n^2, D+1.08 <= .0041 n^4.
    n = 24
    assert Q('.0025')*(1+Q(1,n))**2*(1+Q(2,n))+Q('1.05')/n**3 < Q('.004')
    assert 2*(Q('.004')/Q('.03')+Q(1,n*n)) < Q('.271')
    assert Q('.271')*Q('.0041') < Q('.002')
    assert Q(4000*n**6,4**(n-2)) < R[n+4]/2
    assert Q(25,24)**6 < 4*Q('.65')
    assert 4*Q('.55')>1
    # Polynomial factors in the weighted first-step tail and the final cap.
    # After n=24 the geometric divisor beats even degree 14.
    assert Q(25,24)**14 < 2
    print('Endpoint: 23 early moments, doubled tail envelope, rank weights and horizon checked')


def sharpness():
    # The ratio q^4/B relative to the Walsh order is 1/sqrt(B^2/q^(2r1)).
    low, high = Q(489442,10**6), Q(489443,10**6)
    n, k = 2000, 979
    assert Q(2*k,n)==Q('.979') and 1 <= n-2*k < k
    assert 0 < k-n*high < k-n*low < Q(1,4)
    assert Q(2,5) < 5*low-2-2*(Q(k,n)-low)
    # Check exact integer ratios for several scales using dyadic
    # approximations from above and below to the first scheduled size.
    for m in (1,5,10,50,100):
        B, field = 2**(k*m), 2**m
        for r in (low,high):
            exponent = r*n*m
            ratio = B / Q(2**int(exponent))
            assert ratio >= 1 and ratio**4 <= 16*field
    print('Tail sharpness: 979/2000, gap, second compression and scale bounds passed')


if __name__ == '__main__':
    check()
    sharpness()
    small(saving=21000)
    large(tail=979000)
