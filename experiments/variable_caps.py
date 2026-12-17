"""Integer margins for three variable collision caps after the third drop."""
from fractions import Fraction as Q
from itertools import product

# Power exponents in millionths. Tuples (A cap, B cap, moment order).
profiles = [
    (2940,3300,360,[(20,384,24),(104,508,13),(405,1017,7)]),
    (3300,3600,660,[(45,709,18),(316,1070,8),(2477,3863,3)])]


def schedule():
    unit = 10**6
    s = 973000
    lo,hi = Q('4.91728599309353'),Q('4.91728599309354')
    assert lo**3-5*lo**2+2<0<hi**3-5*hi**2+2
    for R in lo,hi:
        r = [unit,unit,(5-R+2/R)*unit]
        for j in range(5):
            r.append(5*r[-1]-2*r[-3])
        w = 4*unit-r[2]
        assert r[2]-s//2 > 2940
        assert s//4-2*3600 < r[4]
        assert r[3]+3600 < r[2]
        assert 330*2+2940==3600
        assert 2*2940+r[4]-(471000+3600+330)/2 > 3200
        assert r[2]-471000-3600>3200
        for lower, upper, h, caps in profiles:
            assert upper-2940==h
            da, db = [], []
            X=Y=0
            for a,b,m in caps:
                D,L = X+b,Y+a
                assert m*a>D and b-h>L and L<=3200
                assert m*(D+680)<unit-s
                assert D < r[3]-(850000+330)/2
                assert D+680 < 150000
                da.append(D)
                db.append(L)
                X+=2*b
                Y+=2*a
            # Worst possible width surplus before the ignored interval.
            g=5*lower
            labels=sum(r[2:5])+2*lower
            for j,(a,b,m) in enumerate(caps,4):
                loss=5*(a+b)
                reset=2*g-loss
                assert reset>0
                if j==4:
                    assert r[5]+reset > (r[3]+upper+max(da))/2
                    # B can be larger than its minimum. Its surplus is
                    # absorbed by using G to the power -3/2.
                    assert r[5]+Q(3,2)*g-loss > (r[4]+max(db))/2
                if j==5:
                    assert r[6]+Q(3,2)*g-loss > (r[4]+max(da+db))/2
                labels+=r[j+1]+reset
                g=2*reset
            assert 2*labels>w
            # Independent simulation with both choices of axis at each drop.
            for word in product((0,1),repeat=3):
                sizes=[r[3]+lower,r[4]+2*lower]
                label=sum(r[2:5])+2*lower
                for axis,(a,b,_) in zip(word,caps):
                    sizes[0]-=b
                    sizes[1]-=a
                    new=2*(label+sum(sizes))-w-3*(a+b)
                    assert new>0
                    sizes[axis]=new
                    label+=new
                assert 2*label>w
    print('Variable caps: both profiles, both cubic endpoints and all eight suffix words passed')


if __name__=='__main__':
    schedule()
