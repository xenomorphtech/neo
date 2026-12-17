"""Exact millionth-exponent certificates with a single loss per interval."""
from fractions import Fraction as Q
from itertools import product

# lower/upper F2 power, followed by (A cap, B cap, moment order).
profiles = [
    (1690,2600,[(77,991,13),(284,1275,8),(886,2161,5)]),
    (2600,3200,[(217,1731,8),(974,2705,5),(4319,7024,3)]),
    (3200,3650,[(393,2357,6),(2323,4680,4),(14600,19280,2)]),
    (3650,3908,[(556,2778,5),(2779,5557,3),(21641,27198,2)])]

def check(R,lo,u,caps):
    unit = 10**6
    s = 975500
    r = [unit,unit,(5-R+2/R)*unit]
    for _ in range(5):
        r.append(5*r[-1]-2*r[-3])
    w = 4*unit-r[2]
    assert r[2]-s//2>1690 and s//4-2*3908<r[4]
    assert r[3]+3908<r[2]
    h = u-1690
    g = h//2
    assert g*2==h
    # Medium and high rows after two drops, with the wide column strip.
    assert max(590000-190000,590000+r[3]-unit,890000+r[3]-unit,410000)<=410000
    assert 190000+u < r[4]
    assert max(Q(unit,3),890000+r[3]-unit,500000+r[4]-r[2]) < 338000
    da=db=maxdiff=0
    for a,b,m in caps:
        da+=b
        db+=a
        assert b>db+h
        maxdiff=max(maxdiff,da-a)
        cut=da-a+g+10
        assert 0<cut<165000 and m*(cut+g)<33000
        assert m*a>da+max(0,m*(cut+g)-24500)
        assert da<unit-835000-g+a
        assert da<r[3]-Q(835000+g-a,2)
        assert db<min(r[2]-110000-g,r[4]+2*lo-Q(110000+g,2))
        assert g+165000+da-a<r[3]
        assert db<min(r[2]-410000-u,r[4]+2*lo-Q(410000+u+g,2))
    # At step four A uses the three component tests. B uses indicators.
    a,b,_=caps[0]
    paid4=r[5]+10*lo-5*(a+b)
    assert paid4>max(33000,165000+g+maxdiff,Q(338000+u+2*lo,2)+da-b)
    assert paid4>(r[4]+2*lo)/2+db-a
    for word in product((0,1),repeat=3):
        # Start at the least admissible size and label exponents.
        axes=[r[3]+lo,r[4]+2*lo]
        label=sum(r[2:5])+2*lo
        for j,(axis,(a,b,_)) in enumerate(zip(word,caps),4):
            paid = 2*(label+sum(axes))-w-5*(a+b)
            assert paid>0
            if j==5:
                assert paid>axes[axis]/2+max(da,db)
            axes[0]-=b
            axes[1]-=a
            axes[axis]=paid
            label+=paid
        assert 2*label>w


if __name__=='__main__':
    lo,hi=Q('4.91728599309353'),Q('4.91728599309354')
    assert lo**3-5*lo**2+2<0<hi**3-5*hi**2+2
    for root in lo,hi:
        for row in profiles:
            check(root,*row)
    print('Retained caps: four profiles, both root endpoints, all eight axis words passed')
