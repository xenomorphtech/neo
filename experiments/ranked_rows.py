"""Integer exponent certificates for the second restriction of ranked rows."""
from fractions import Fraction
from itertools import product

UNIT = 10**6
S = 978620
DELTA = 130
END = 4300
LAST = 24000
STEP = 25
R1, R2, R3 = 489442, 447212, 236060  # rounded down
W = 4*UNIT - R1


def schedule():
    lo, hi = Fraction('4.91728599309353'), Fraction('4.91728599309354')
    assert lo**3-5*lo**2+2 < 0 < hi**3-5*hi**2+2
    for root in lo, hi:
        x = (5-root+2/root)*UNIT
        for bound in (R1, R2, R3):
            assert bound < x < bound+1
            x = 5*x-2*UNIT
    assert R1-S//2 > DELTA and S//4-2*END < R3
    assert R2+1+END < R1 and R1+1 < 10000*DELTA
    assert max(600000-200000,600000+R2+1-UNIT,
               890000+R2+1-UNIT,400000) <= 400000
    assert 200000+END < R3
    assert max(890000+R2+1-UNIT,500000+R3+1-R1) < 338000


def profile(u, f, g, e, delta=DELTA, tail=S, width=4000):
    h = u-delta-2*f
    D = L = 0
    for _ in range(4 if u <= 1100 else 3):
        # b=L+a+h+1 makes D_new-a independent of a.
        z = D+L+h+1
        t = z+g+10
        a, m = min(((z+max(0,m*(t+g)-(UNIT-tail)))//(m-1)+1,m)
                   for m in range(2,150) if m*(t+g)<180000)
        # The last bin is unbounded. Only the first count applies there.
        limit = t+g if e == LAST else min(t+g,(t+g+1)//2+e+width)
        if a > limit:
            a, m = limit+1, 0
        L += a
        b = L+h+1
        D += b
        assert b > L+h and 0 < t == D-a+g+10 < 200000
        if m:
            assert m*(t+g)<180000 and m*a > D+max(0,m*(t+g)-(UNIT-tail))
        else:
            assert a>t+g or (e<LAST and 2*(a-e-width)>t+g)
        # At step three the parent density term fits the square-root term.
        assert 2*(R3+1+2*u)+250000+g < 2*R1
        assert R1+1+t < UNIT
        assert R2 > 250000+g+D-a
        assert D < UNIT-750000-g+a and 2*(R2-D) > 750000+g-a
        assert L < R1-400000-u and L < R1-110000-g
        yield a,b,D,L


def check(l, u, f, g, e, delta=DELTA, tail=S, width=4000):
    caps = list(profile(u, f, g, e, delta, tail, width))
    a4,b4,_,_ = caps[0]
    size = R3+2*l+e
    label = R1+R2+R3+2*l
    paid4 = 2*(label+R2+l+size)-W-3*(a4+b4)
    for a,b,D,L in caps:
        assert 2*(R3+2*l-L) > max(400000+u+g-b,110000+g)
        assert paid4 > max(180000,125000+g+D-a)
        assert 2*(paid4-D+b4) > 338000+u+2*l+e-a
        assert 2*(paid4-L+a4) > size
    for word in product((0,1),repeat=len(caps)):
        axes = [R2+l,size]
        current = label
        for j,(axis,(a,b,D,L)) in enumerate(zip(word,caps),4):
            paid = 2*(current+sum(axes))-W-3*(a+b)
            assert paid > 0
            if 5 <= j < 3+len(caps):
                assert 2*paid > axes[axis]+max(caps[-1][2:])
            axes[0] -= b
            axes[1] -= a
            assert min(axes)>0
            axes[axis] = paid
            current += paid
        assert 2*current > W


if __name__ == '__main__':
    schedule()
    count = words = 0
    for l in range(DELTA,END,STEP):
        u = min(l+STEP,END)
        for f in range(0,(u-DELTA+1)//2,STEP):
            g = min(f+STEP,(u-DELTA+1)//2)
            for e in range(0,LAST+1,4000):
                check(l,u,f,g,e)
                count += 1
                words += 16 if u <= 1100 else 8
    print(f'Ranked rows passed for {count} profiles and {words} axis words at s={S/UNIT}')
