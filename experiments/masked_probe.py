"""Exact checks for MASKED_PROBE.md. Elements use a binary polynomial basis."""
from collections import Counter
from itertools import product
from random import Random


def field(n):
    q = 1 << n

    def mul(a,b):
        z = 0
        while b:
            if b&1:
                z ^= a
            b >>= 1
            a <<= 1
            if a>=q:
                a ^= modulus
        return z

    # Find an irreducible modulus by excluding all small monic factors.
    def divides(a,b):
        while a.bit_length()>=b.bit_length():
            a ^= b << (a.bit_length()-b.bit_length())
        return a == 0
    modulus = next(m for m in range(q+1,2*q,2)
                   if not any(divides(m,f) for f in range(3,1+(1<<(n//2+1)),2)
                              if f.bit_length()<=n//2+1))
    def power(a,k):
        z = 1
        while k:
            if k&1:
                z = mul(z,a)
            a = mul(a,a)
            k >>= 1
        return z
    return mul,power


def families(n,k):
    q,s = 1<<n,1<<k
    mul,power = field(n)
    def freq(x,y):
        return tuple(mul(power(x,s**j),y)^mul(power(y,s**j),x) for j in (1,2,3))
    if q<=128:
        counts = Counter(freq(x,y) for x,y in product(range(1,q),repeat=2))
        assert counts.pop((0,0,0)) == (q-1)*(s-1)
        assert max(counts.values())<=s**4
        print('field',q,'base',s,'max nonzero multiplicity',max(counts.values()))
    if q<=s**6:
        return
    rng = Random(q)
    def rank(rows):
        pivots = {}
        for row in rows:
            while row:
                p = row.bit_length()
                if p not in pivots:
                    pivots[p] = row
                    break
                row ^= pivots[p]
        return len(pivots)

    def trace(x):
        y = 0
        for _ in range(n):
            y ^= x
            x = mul(x,x)
        assert y in (0,1)
        return y
    basis = [1<<i for i in range(n)]
    tensor = [[freq(x,y) for y in basis] for x in basis]
    for _ in range(64):
        x,y = rng.randrange(1,q),rng.randrange(1,q)
        a,b,_ = freq(x,y)
        assert mul(a,power(x,s*s))^mul(b,power(x,s))^mul(power(a,s),x)==0
        coeff = [rng.randrange(q) for _ in range(3)]
        assert any(coeff)
        def bit(z):
            return trace(mul(coeff[0],z[0])^mul(coeff[1],z[1])^mul(coeff[2],z[2]))
        rows = [sum(w*bit(z) for w,z in zip(basis,row)) for row in tensor]
        r = rank(rows)
        assert r%2==0 and r>=n-6*k
    print('field',q,'base',s,'64 alternating ranks and root identities checked')


def restrictions():
    # Enumerate every pair of probe subspaces for GF(16) over GF(4).
    # Uniform coefficients give uniform outputs on the annihilator
    # of the dependent frequencies at each nonzero probe.
    mul,power = field(4)
    subfield = [x for x in range(16) if power(x,4)==x]
    assert len(subfield)==4
    spaces = {frozenset([0])}
    for x in range(1,16):
        spaces |= {V.union(y^x for y in V) for V in spaces}
    assert len(spaces)==67
    def character(w,z):
        return (w&z).bit_count()%2
    tests = 0
    for V in spaces:
        if len(V)<8:
            continue
        for U in spaces:
            if len(U)<2:
                continue
            words = {tuple(character(w,z) for z in sorted(U)): w for w in range(16)}
            assert len(words)==len(U)
            for bits,w in words.items():
                if not any(bits):
                    continue
                live = sites = 0
                for u in V-{0}:
                    H = U.intersection(mul(u,c) for c in subfield)
                    assert len(H)<=4
                    if all(not character(w,z) for z in H):
                        live += 1
                        sites += len(U)//len(H)
                assert 8*live>=len(V)
                assert 32*sites>=len(V)*len(U)
                tests += 1
    print(tests,'restricted displacement tests passed')


def translations():
    # Counts out of eight for every law on four sites, averaged over
    # a nontrivial displacement. Check the TV-to-overlap implication.
    checks = 0
    for p in product(range(9),repeat=4):
        if sum(p)!=8:
            continue
        for w in (1,2,3):
            double = [p[i]+p[i^w] for i in range(4)]
            if sum(abs(2*p[i]-double[i]) for i in range(4))>4:
                continue
            active = [i for i in range(4) if p[i] and p[i^w]]
            assert sum(min(p[i],p[i^w]) for i in range(4))>=4
            assert sum(p[i] for i in active)>=4
            checks += 1
    print(checks,'coset comparisons checked')


if __name__=='__main__':
    translations()
    restrictions()
    for args in [(4,2),(7,1),(14,2)]:
        families(*args)
