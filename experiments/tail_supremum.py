"""Strict collision-tail bound. All exponents use millionths."""
from fractions import Fraction as Q
from ranked_rows import check, schedule, R1, R2, R3, LAST, STEP

END = 4331
CROSS = 225


def large(tail=2*(R1+1)):
    schedule()
    # Only the initial A moment uses this tail parameter.
    assert R1+1-4*END < 2*R3 and R2+1+END < R1 and 200000+END < R3
    count = words = 0
    for l in range(CROSS, END, STEP):
        u = min(l+STEP, END)
        for f in range(0, (u+1)//2, STEP):
            g = min(f+STEP, (u+1)//2)
            for e in range(0, LAST+1, 500):
                check(l,u,f,g,e,delta=0,tail=tail,width=500)
                count += 1
                words += 16 if u<=1100 else 8
    print(f'Large surplus: {count} profiles, {words} axis words')


def small(saving=21114):
    lo, hi = Q('4.91728599309353'), Q('4.91728599309354')
    assert lo**3-5*lo**2+2 < 0 < hi**3-5*hi**2+2
    low, high = {-1:10**6,0:10**6}, {-1:10**6,0:10**6}
    for j in range(1,29):
        low[j] = (5-hi)*low[j-1]+2/hi*low[j-2]
        high[j] = (5-lo)*high[j-1]+2/lo*high[j-2]
        if j>=4:
            assert Q('.55')*high[j-1] < low[j] and high[j] < Q('.86')*low[j-1]
            assert Q('.45')*high[j-2] < low[j] and high[j] < Q('.48')*low[j-2]
    assert Q('.65')*high[16] < low[17] and high[17] < Q('.71')*low[16]
    assert Q('.65') < 5-hi+2/hi/Q('.71') and 5-lo+2/lo/Q('.65') < Q('.71')
    assert Q('.45') < (5-hi)*Q('.65')+2/hi and (5-lo)*Q('.71')+2/lo < Q('.47')
    # Label and width surplus coefficients before interval n.
    G, lam, D, A, prev = 5, 2, 0, 0, 0
    for n in range(1,25):
        j = n+3
        a = Q('.03')*n*n
        A += a
        b = Q('1.05')+A
        p = a+b
        D += b
        U = min(CROSS,(Q(4*10**6-low[1],2)-sum(low[i] for i in range(1,j)))/lam)
        m = D//a+1
        assert 0<U and D < m*a
        assert m*(D+Q('1.08'))*U < min(saving, low[j])
        assert (D+Q('.56'))*U < 110000
        assert D*U < 1550 and A*U < 320
        assert D*U < Q('.017')*low[j-2]
        assert (p+prev)*U < Q('.015')*low[j-2]
        if j>=17:
            assert (D+p+prev)*U < Q('.0001')*low[j]
        assert G >= 3*p and lam >= prev
        z = 2*G-3*p
        assert z > Q('.03')*(n+1)**2+b+Q('.03')*(n+1)**2
        if n==24:
            assert G >= 4**(n-1) and lam >= 4**(n-2)
        prev = p
        G, lam = 2*z+lam, lam+z
    # For n >= 24 use a coarser polynomial envelope and geometric growth.
    n = 24
    assert 4**(n-2) > 100*n**4
    assert Q(25,24)**8 < 4*Q('.65')
    assert Q(2000*n**6,4**(n-2)) < low[n+3]
    assert Q(20000*n**4,4**(n-2)) < Q('.0001')*low[n+3]
    E = [10**6,890000,471000]
    fib = [1,1]
    for j in range(2,18):
        fib.append(fib[-1]+fib[-2])
        if j>=3:
            seeds = [(E[k-1]+high[k]-(1 if k<=3 else Q('.985'))*low[k-2])/fib[j-k]
                     for k in range(2,j+1)]
            E.append(max(Q(10**6,fib[j]),*seeds))
        if j<=16:
            assert Q(220000 if j%2 else 130000,2**((j+1)//2)) < Q('.34')*low[j]
        if j>=4:
            assert E[j-1]/2+min(1550,Q('.017')*low[j-2]) < low[j]
    assert E[17] < Q('.44')*low[16]
    print('Small surplus: prefix, recurrence, energy, moment and tail margins passed')


if __name__ == '__main__':
    small()
    large()
