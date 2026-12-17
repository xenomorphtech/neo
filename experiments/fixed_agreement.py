"""Affine certificate on the full interval for fixed agreement limits."""
from fractions import Fraction as F
from itertools import product


def margins(x):
    w, t = F('3.5')+x, F('.5')-F('1.01')*x
    s, u = F('2.03')*x, F('.5')-F('9.15')*x
    v = F('.5')-42*x
    f, m, k = v+F('.1'), 1-35*x, F('.5')+F('1.6')*x
    half, z = F('.5'), F('.5')-4*x
    # Heavy sites (4), replacing the first spectral cutoff.
    yield from (4-w-t, 2*t+s-1, 2*u-k, 2*(2*t+1-s)-w-u, 4*(t+u)-w-v,
                2*(t+2*u+2*v)-w-f, 1-s-t, t-u, u-v, v-F('.267'),
                f-v, f-k/2, v-3*s-F('.23'), 8*F('.23')-w/2,
                1-m-k+t-5*s, u-m/2-4*s, v-t/2, v-(u+s)/2-2*s,
                2*(1-s-t)+v-half-2*s, 2*(t+u+v+f)+F('1.5')*v-w,
                m-t, 1-70*x, k-half-x)
    for word in product('AB', repeat=3):
        labels, b, a = t, t, 1-s
        for side, target in zip(word, (u, v, f)):
            yield 2*(labels+b+a)-w-target
            labels += target
            if side == 'B':
                b = target
            elif target != f:
                yield a-target
                a = target
        yield 2*labels+F('1.5')*a-w
    # Large branch, conservative common lower bounds for either orientation.
    yield from (2*(t+1+k)-w-half, 2*(t+half+1)-w-z,
                2*(t+half+z)+F('1.5')*z-w, z,
                F('1.56155')*(1+w)-2*w, F('3.5')*(1+w)-F('2.2')*2*w)


if __name__ == '__main__':
    left, right = list(margins(F(0))), list(margins(F(1, 200)))
    assert len(left) == len(right)
    assert min(left) >= 0 and min(right) > 0
    assert F(70, 32) < F('2.2')
    print(len(left), 'affine margins on (0,1/200], including all 8 small-branch words')
    # Section 6, compare to q^(-7/20) without fractional powers.
    for m in range(1, 101):
        b = 2**(2*m)
        q, alpha = b*b, F(1, 2**m)
        h = alpha+(1-alpha)/q
        assert h**20*q**7 >= 1
        assert (F(1, q)+alpha/b)**20*q**7 < 1
        assert (q+(b-1)*(1+alpha**2*(q-1))+(q-b)*(1+alpha**2*(b-1)))/q <= 4
        assert (b-1)*h**2 <= 2
    print('100 exact block mixtures checked')
