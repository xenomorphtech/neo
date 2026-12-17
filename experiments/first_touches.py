"""Integer exponent certificates for the first-touch width estimate."""
from fractions import Fraction
from itertools import product

UNIT = 10**6
S = 977100
DELTA = 890
END = 4110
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
    assert R2+1+END < R1 and R1+1 < 1000*DELTA
    assert max(600000-200000,600000+R2+1-UNIT,
               890000+R2+1-UNIT,400000) <= 400000
    assert 200000+END < R3
    assert max(890000+R2+1-UNIT,500000+R3+1-R1) < 338000


def profile(u, f, g):
    h = u-DELTA-2*f
    D = L = 0
    for _ in range(3):
        # b=L+a+h+1 makes D_new-a independent of a.
        z = D+L+h+1
        t = z+g+10
        a, m = min(((z+max(0,m*(t+g)-(UNIT-S)))//(m-1)+1,m)
                   for m in range(2,150) if m*(t+g)<60000)
        L += a
        b = L+h+1
        D += b
        assert b > L+h and 0 < t == D-a+g+10 < 200000
        assert m*(t+g)<60000 and m*a > D+max(0,m*(t+g)-(UNIT-S))
        assert R1+1+t < UNIT
        assert R2 > 200000+g+D-a
        assert D < UNIT-800000-g+a and 2*(R2-D) > 800000+g-a
        assert L < R1-400000-u and L < R1-110000-g
        yield a,b,D,L


def check(l,u,f,g):
    caps = list(profile(u,f,g))
    a4,b4,_,_ = caps[0]
    size = R3+2*l
    label = R1+R2+R3+2*l
    paid4 = 2*(label+R2+l+size)-W-3*(a4+b4)
    for a,b,D,L in caps:
        assert 2*(size-L) > max(400000+u+g,110000+g)
        assert paid4 > max(60000,200000+g+D-a)
        assert 2*(paid4-D+b4) > 338000+u+2*l
        assert 2*(paid4-L+a4) > size
    for word in product((0,1),repeat=3):
        axes = [R2+l,size]
        current = label
        for j,(axis,(a,b,D,L)) in enumerate(zip(word,caps),4):
            paid = 2*(current+sum(axes))-W-3*(a+b)
            assert paid > 0
            if j == 5:
                assert 2*(paid-max(caps[-1][2:])) > axes[axis]
            axes[0] -= b
            axes[1] -= a
            assert min(axes)>0
            axes[axis] = paid
            current += paid
        assert 2*current > W


if __name__ == '__main__':
    schedule()
    count = 0
    for l in range(DELTA,END,STEP):
        u = min(l+STEP,END)
        for f in range(0,(u-DELTA+1)//2,STEP):
            g = min(f+STEP,(u-DELTA+1)//2)
            check(l,u,f,g)
            count += 1
    print(f'First touches passed for {count} profiles and {8*count} axis words at s={S/UNIT}')
