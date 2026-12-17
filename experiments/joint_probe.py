"""Rational checks for the joint probe proof, including two successive restrictions."""
from fractions import Fraction as Q
from itertools import product
from walsh_graph import dot, mul


def schedule():
    lo, hi = Q(491728,100000), Q(491729,100000)
    assert lo**3-5*lo**2+2<0<hi**3-5*hi**2+2
    a,b = 5-hi,5-lo
    c,e = 2/hi,2/lo
    x,y = 2/(hi-c),2/(lo-e)
    r,s = Q(489,1000),Q(916,1000)
    assert r<a+c and b+e<s and r<a+c/s and b+e/r<s
    assert Q(44,100)<a*r+c and b*s+e<Q(49,100)
    L,H = [x,x],[y,y]
    F = [1,1]
    for _ in range(14):
        L.append(a*L[-1]+c*L[-2])
        H.append(b*H[-1]+e*H[-2])
        F.append(sum(F[-2:]))
    S = Q(334,1000)
    assert 3*y-1+Q(2,1000)<S
    assert S<Q(19,10)*L[2]
    for j in range(2,11):
        background = S/F[j-1]+H[j+1]-L[j-1]
        assert background<S/F[j+1]
        assert S/F[j-1]<Q(19,10)*L[j+1]
        if j>=8:
            assert S/F[j-1]<Q(51,100)*L[j-1]
    for j in range(1,4):
        assert H[j-1]/2-L[j+1]<Q(3,2)*Q(4,1000)*4**(j-1)
    assert H[3]/2<Q(3,2)*Q(4,1000)*4**3
    print('Cubic interval, ratios, background bounds and large-q thresholds passed')


def local(q,triples):
    d = len(triples)
    def entry(u,z):
        u2 = mul(u,u,q)
        v = [mul(a,u,q)^mul(b,u2,q)^mul(c,mul(u2,u2,q),q) for a,b,c in triples]
        return Q(sum((-1)**dot(y,z) for y in v),d)**2
    matrix = [[entry(u,z) for z in range(q)] for u in range(q)]
    assert sum(sum(row[1:]) for row in matrix[1:])<=Q(q**3,d)-1
    count = 0
    for A in (matrix, list(zip(*matrix))):
        for row in A[1:]:
            # Each coefficient is an exact probability.
            coeff = [sum(row[z]*(-1)**dot(z,w) for z in range(q))/q
                     for w in range(q)]
            assert min(coeff)>=0 and sum(coeff)==1
        # Uniform random hyperplanes, followed by random binary lines.
        nonzero = range(1,q)
        sub = [[i for i in nonzero if not dot(i,w)] for w in nonzero]
        eta = Q(q//2-1,q-1)
        groups = {}
        for i in nonzero:
            h = sum(A[i][1:])
            if not h:
                continue
            level = Q(1)
            while level>h:
                level /= 2
            while 2*level<=h:
                level *= 2
            groups.setdefault(level,[]).append(i)
        for h,ids in groups.items():
            x = sum(sum(A[i][1:]) for i in ids)
            for U in sub:
                chosen = set(U).intersection(ids)
                k = len(chosen)
                y = sum(sum(A[i][1:]) for i in chosen)
                assert y<=2*h*k and x>=h*len(ids)
                values = [sum(A[i][z] for i in chosen) for z in nonzero]
                b = 2*y/q
                excess = sum(max(Q(0),v-b) for v in values)/(q-1)
                assert excess<=k*(Q(2,q)+2*eta)
                for z in values:
                    assert z<=2*b or y*z<=4*h*k*k
                    count += 1
    return count


if __name__=='__main__':
    schedule()
    total = 0
    for q in (4,8):
        triples = list(product(range(q),repeat=3))
        for d in (q+1,q*q//2+3,q*q+1):
            total += local(q,triples[::3][:d])
    print(total,'two-drop degree class checks passed')
