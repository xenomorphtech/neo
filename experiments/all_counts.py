"""Close the gap between the endpoint and first-restriction budgets."""
from fractions import Fraction as Q
from itertools import product
from first_restriction import check as first_check
from ranked_rows import check, schedule, R1, R2, R3, LAST, STEP


def bridge():
    schedule()
    assert Q(979,1000) < Q(48,49) < Q(979592,10**6)
    gap = 979000//2 - (R1+1)
    assert gap > 50 and 5*gap > 225
    assert Q(1,2)-Q(24,49) == Q(1,98)
    assert R1+1-4*4331 < 2*R3 and R2+1+4331 < R1 and 200000+4331 < R3
    for word in product(range(2), repeat=6):
        for delta in (Q(0), Q(1,98)):
            first_check(word, delta)
    count = words = 0
    for l in range(225,4331,STEP):
        u = min(l+STEP,4331)
        for f in range(50,(u+1)//2,STEP):
            g = min(f+STEP,(u+1)//2)
            for e in range(0,LAST+1,500):
                check(l,u,f,g,e,delta=0,tail=979592,width=500)
                count += 1
                words += 16 if u<=1100 else 8
    print(f'All counts: {count} profiles and {words} axis words plus 128 affine endpoint checks')


def examples():
    # Exponents relative to the original rounded schedule in units of log T.
    y = {1:Q(1),2:-Q(4,3),4:-Q(1)}
    assert sum(y.values()) == -Q(4,3)
    for j in range(2,9):
        width = sum(y.get(i,0) for i in range(1,j))+y.get(j-1,0)+y.get(j-2,0)
        cost = 2*width-y.get(j,0)
        if j==2:
            assert cost == Q(16,3)
            assert cost-2/Q(6,19) == -1
        else:
            assert cost<=-1
    for n in range(49,78,2):
        k = (n-1)//2
        for r in [Q(R1,10**6),Q(R1+1,10**6)]:
            gap = Q(k,n)-r
            assert 0 < gap*n < Q(6,19)
            assert 1 <= n-2*k < k
            # Proper binary restrictions, with positive reference bit ratios.
            r2,r3,r4 = 5*r-2,25*r-12,125*r-60-2*r
            r5 = 5*r4-2*r2
            r6 = 5*r5-2*r3
            assert Q(489,1000) < r+gap < Q(1,2)
            assert Q('.4') < r2-Q(4,3)*gap < Q('.46')
            assert 0 < r5 < r3 < r+gap
            assert 0 < r6 < r4-gap < r2-Q(4,3)*gap
    print('Sharpness: all 15 odd denominators 49 through 77 and all affected widths passed')


if __name__=='__main__':
    examples()
    bridge()
