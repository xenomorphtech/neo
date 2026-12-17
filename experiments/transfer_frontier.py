"""Exact enclosure of the active-transfer endpoint and auxiliary margins."""
from fractions import Fraction as F


def margins(x, r):
    # Every expression returned is affine in each argument separately.
    w = F('3.5')+x
    y = (1+w)/2
    yield y-2
    yield (2-r)*F('.9')+2*r-w
    yield 1-106*x-F('.9')
    for l, j, z, k, old, e in [
        (0,F('1.94'),2,F('2.245'),0,66*x),
        (F('.5')-x,F('1.44'),F('1.5')-3*x,F('1.65'),F('.5')+x,16*x)
    ]:
        yield 2*(l+j)-w-F('.21')-e
        yield 2*(l+F('.21'))+r*z-w
        yield 2*l+r*k-w
        yield y-k-old
        yield 2*(l+z)-w
    yield F('.03')-66*x
    yield 2-F('1.44')-F('.5')-33*x-66*x-16*x
    yield F('.5')-9*x
    yield F('.5')-x


def check():
    lo, hi = map(F, ('1.5615528128088302','1.5615528128088303'))
    assert lo**2+lo < 4 < hi**2+hi
    bounds = [(r-F('1.5'))/(21+106*r) for r in (lo,hi)]
    assert 0 < bounds[0] < bounds[1]
    for x in bounds:
        w = F('3.5')+x
        p = 2*w/(1+w)
        assert F('1.555588145596945') < p < F('1.555588145596946')
        assert p-F(14,9) > 73*(F('1.555556')-F(14,9))
        for r in (lo,hi):
            values = list(margins(x, r))
            assert min(values) > 0
        for l, z, i, e, t, k in [
            (0,2,1,2*x,0,F('.5')+x),
            (0,2,1,66*x,16*x,F('.5')+33*x),
            (F('.5')-x,F('1.5')-3*x,F('.5')-x,16*x,0,F('.5')+7*x)
        ]:
            a = w-2*(l+z)
            assert a+z-i+2*t == k
            assert a+(z-i-e)/2+2*t == 0
            assert t < e
    print(len(values), 'strict margins at all four rectangle corners and three exact transfer balances')


if __name__ == '__main__':
    check()
