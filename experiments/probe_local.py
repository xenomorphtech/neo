"""Exact finite checks for the local Fourier bound and paired polynomial rows."""
from itertools import product, combinations
from random import Random
from masked_probe import field


def binary_rank(rows):
    pivots = {}
    for x in rows:
        while x:
            b = x.bit_length()
            if b not in pivots:
                pivots[b] = x
                break
            x ^= pivots[b]
    return len(pivots)


def relations():
    # Formal Frobenius powers are distinct even for the binary coefficients.
    # For each nonzero pair P,Q check the entire linear relation map.
    for p,q in product(range(16), repeat=2):
        if not (p or q):
            continue
        vectors = []
        for j in range(4):
            gap = 8 >> j
            for i in range(14-gap):
                vectors.append((p << (7*i+j)) ^ (q << (7*(i+gap)+j)))
        assert binary_rank(vectors) == len(vectors) == 41
    print('255 formal relation maps of rank 41')


def cone_checks():
    # Small projected example with the last two gaps, 2 and 1.
    mul,power = field(2)
    def pack(x):
        return sum(a << (2*i) for i,a in enumerate(x))
    lines = [{pack([mul(a,power(t,i)) for i in range(4)]) for a in range(1,4)}
             for t in range(4)] + [{a << 6 for a in range(1,4)}]
    cone = set.union(*lines) | {0}
    for x in product(range(4), repeat=4):
        pairs = [(power(x[i],2**j),power(x[i+gap],2**j))
                 for j,gap in enumerate((2,1)) for i in range(4-gap)]
        singular = all(mul(a,d)==mul(b,c) for (a,b),(c,d) in combinations(pairs,2))
        assert singular == (pack(x) in cone)
    mixed = [a^b for A,B in combinations(lines,2) for a in A for b in B]
    assert len(set(mixed)) == len(mixed) == 90
    rng = Random(499)
    for _ in range(400):
        U = {0}
        for _ in range(rng.randrange(10)):
            y = rng.randrange(256)
            U |= {x^y for x in U}
        Z = U & cone
        tail = len(Z)-1-max(len(U & L) for L in lines)
        assert tail**2 <= 2*len(U)
        # Averaging over ambient frequencies repeats each restricted one equally.
        norm = sum(abs(sum((-1)**((x&w).bit_count()) for x in Z)) for w in range(256))
        assert (norm-256)**2 <= 256**2*tail
    print('256 cone tests, 90 unique mixed sums, 400 restricted Fourier norms')


def full_rows():
    n = 5
    mul,power = field(n)
    rng = Random(400)
    for t,a in product(range(32),repeat=2):
        x = [mul(a,power(t,i)) for i in range(14)]
        ratio = power(t,8)
        y,z = 0,0
        for j in range(4):
            gap = 8 >> j
            for i in range(14-gap):
                c = rng.randrange(32)
                y ^= mul(c,power(x[i],2**j))
                z ^= mul(c,power(x[i+gap],2**j))
        assert z == mul(y,ratio)
    print('1024 paired evaluations on the 14-coordinate curve')


if __name__ == '__main__':
    relations()
    cone_checks()
    full_rows()
