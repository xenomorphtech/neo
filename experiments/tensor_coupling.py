"""Exact field, rank and character checks for theory/TENSOR_COUPLING.md."""
from itertools import product
from math import isqrt
from two_scale import mul


def inverse(A,M):
    n = len(A)
    B = [list(row)+[int(i==j) for j in range(n)] for i,row in enumerate(A)]
    for j in range(n):
        h = next((h for h in range(j,n) if B[h][j]),None)
        if h is None:
            return
        B[j],B[h] = B[h],B[j]
        inv = M[B[j][j]].index(1)
        B[j] = [M[inv][x] for x in B[j]]
        for i in range(n):
            if i!=j:
                B[i] = [x^M[B[i][j]][y] for x,y in zip(B[i],B[j])]
    return [row[n:] for row in B]


def xor_sum(values):
    z = 0
    for x in values:
        z ^= x
    return z


def powers(k,q,M):
    # Find a monic polynomial with no monic factor of degree <= k/2.
    def divides(p,h):
        rem = list(p)
        for j in reversed(range(len(p)-len(h)+1)):
            a = rem[j+len(h)-1]
            for i,c in enumerate(h):
                rem[i+j] ^= M[a][c]
        return not any(rem)
    for co in product(range(q),repeat=k):
        if not co[0]:
            continue
        if any(divides(co+(1,),h+(1,)) for n in range(1,k//2+1)
               for h in product(range(q),repeat=n)):
            continue
        p = [[1]+[0]*(k-1)]
        for _ in range(2*k-2):
            z = p[-1]
            p.append([x^M[z[-1]][c] for x,c in zip([0]+z[:-1],co)])
        return p


def peak(A,q,M):
    # All binary linear frequencies by the unnormalized Walsh transform.
    points = list(product(range(q),repeat=len(A)))
    vals = []
    for x in points:
        v = [xor_sum(M[a][b] for a,b in zip(x,row)) for row in A]
        for y in points:
            vals.append(1-2*(xor_sum(M[a][b] for a,b in zip(v,y))&1))
    step = 1
    while step<len(vals):
        for i in range(0,len(vals),2*step):
            for j in range(i,i+step):
                a,b = vals[j],vals[j+step]
                vals[j],vals[j+step] = a+b,a-b
        step *= 2
    return max(map(abs,vals))


def check(q,k):
    r = isqrt(q)
    M = [[mul(i,j,q,{4:7,16:19}[q]) for j in range(q)] for i in range(q)]
    sub = [i for i in range(q) if M[i][i]==i] if r==2 else [
        i for i in range(q) if M[M[i][i]][M[i][i]]==i]
    assert len(sub)==r
    u = next(i for i in range(q) if i not in sub)
    p = powers(k,q,M)
    inv = inverse(p[::2],M)
    assert inv is not None
    for a in product(sub,repeat=k):
        if not any(a):
            continue
        L = [xor_sum(M[x][y] for x,y in zip(row,a)) for row in inv]
        t = [xor_sum(M[x][y] for x,y in zip(row,L)) for row in p]
        A = [[t[i+j] for j in range(k)] for i in range(k)]
        assert t[::2]==list(a) and inverse(A,M) is not None
        B = [[a[i] if i==j else M[u][a[i]^a[j]] for j in range(k)] for i in range(k)]
        i = next(i for i in range(k) if a[i])
        j = (i+1)%k
        assert M[a[i]][a[j]]!=M[B[i][j]][B[j][i]]
        if q==4 and k<=3:
            assert peak(A,q,M)==q**k
            if sum(bool(v) for v in a)==1:
                assert peak(B,q,M)==q**(2*k-2)
    print(f'q={q}, k={k}, all {r**k-1} nonzero label differences verified')


def perturbed_slice():
    # Two labels differing at one position. The signs on the two free
    # axes can both change, with disjoint errors for the two labels.
    from fractions import Fraction as Q
    size = 16
    for count in range(5):
        def ratio(x,y,z):
            # Nonlinear pairwise sign tables, with zero on the fixed axis
            # meaning that only the free-axis disagreements remain.
            parity = int(1<=y<=2*count)+int(1<=z<=2*count)
            parity += (x*y*y)//7+(x*z*z)//7
            return (-1)**parity
        totals = [sum(ratio(x,y,z) for y,z in product(range(size),repeat=2))
                  for x in range(size)]
        spectrum = [sum((-1)**((a&x).bit_count()%2)*totals[x] for x in range(size))
                    for a in range(size)]
        bound = (1-4*Q(count,size))**2/size
        assert Q(sum(spectrum),size**4)==bound
        assert Q(max(map(abs,spectrum)),size**3)>=bound


if __name__=='__main__':
    perturbed_slice()
    for q,k in [(4,2),(4,3),(4,4),(16,2),(16,3),(16,4)]:
        check(q,k)
