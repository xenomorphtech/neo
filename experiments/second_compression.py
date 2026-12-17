"""Exact schedule and trimmed Gram tests for SECOND_COMPRESSION.md."""
from fractions import Fraction as F
from itertools import product
from random import Random

from four_agreement import spaces
from masked_probe import field


def schedule(convolution=False):
    P, r, s, k = map(F, ('1.555557','1.56155','.000044','.5619'))
    assert r*r+r < 4
    if convolution:
        k = F(".56172")
    for row in [('3.50002','.499979','.4997','.498','.60','2.239'),
                ('3.486','.513','.51','.50','.55','1.999')]:
        w,t,u,v,f,c = map(F,row)
        assert w > (P/(2-P) if c>2 else F('2.24')*P)
        M = 1-c/36
        assert 4-w>t and 2*t+s>1 and t<k<2*u
        assert 2*t+r*(1+F('.62')-s)>w
        z = 2*(t+k+1-2*s)-w-36*s
        rank_floor = F(".804912" if convolution else ".805812")
        assert 1-12*s>z>F(".62")
        m = k-s+2*z-1
        assert 2>2*k-25*s>m>=rank_floor and 2*(t+z)+r*rank_floor>w
        slope = F(1,2) if convolution else 1
        assert 1-c/(36 if convolution else 18)>t
        assert M+slope*(k-t)+5*s<1 and M/2+4*s<u
        assert t/2<v and (u+s)/2+2*s<v and F('.5')+2*s-v-2*(1-s-t)<0
        assert 1-s>t>u>v>F('.267') and f>max(v,k/2) and v-3*s>F('.23')
        assert 8*F('.23')>w/2
        for path in product('AB',repeat=3):
            L,b,a = t,t,1-s
            for side,target in zip(path,(u,v,f)):
                assert 2*(L+b+a)-w>target
                L += target
                if side=='B':
                    b = target
                elif target!=f:
                    assert target<a
                    a = target
            assert a>=v and 2*L+r*v>w
        print(f'w={w}, z={z}, rank exponent={m}, eight schedules passed')


def gram():
    q,J = 8,2
    mul,power = field(3)
    maps = [[mul(i,x)^mul(j,power(x,2)) for x in range(q)]
            for i,j in product(range(q),repeat=2)]
    d = len(maps)
    rng = Random(179)
    tests = 0
    for B,A in product(list(spaces(q)),repeat=2):
        b,a = len(B),len(A)
        D = {x for x in range(q) if all((x&y).bit_count()%2==0 for y in A)}
        assert a*len(D)==q
        keep = [[rng.randrange(5)>0 for x in range(q)] for i in maps]
        first = second = 0
        for i,j in product(range(d),repeat=2):
            hits = sum(keep[i][x] and keep[j][x] and
                       (maps[i][x]^maps[j][x]) in D for x in B)
            if i!=j:
                assert hits*a<=J*q
            first += hits
            second += hits**2
        assert a*second<=a*d*b*b+J*q*first
        tests += 1
    print(f'Trimmed agreement bound checked on {tests} subspace pairs')


if __name__=='__main__':
    schedule()
    gram()
