"""Integer checks of the smoothing inequality and quadratic subfield example."""
from masked_probe import field


def smoothing():
    v = 8
    U = range(v)
    chi = [[(-1)**((x & y).bit_count()) for y in U] for x in U]
    # All subspaces U' and their annihilators, including the zero map.
    spaces = [tuple(x for x in U if mask >> x & 1) for mask in range(1, 256, 2)]
    spaces = [S for S in spaces if all(x ^ y in S for x in S for y in S)]
    kernels = [tuple(y for y in U if all(chi[x][y] == 1 for x in S)) for S in spaces]
    assert len(spaces) == 16
    tests = []
    for mask in range(1, 256):
        Z = [x for x in U if mask >> x & 1]
        ft = [sum(row[x] for x in Z) for row in chi]
        means = [v//len(S)*len(set(S).intersection(Z)) for S in spaces]
        tests.append((ft, means))
    checks = 0
    for mask in range(1, 256):
        w = [(mask >> x) & 1 for x in U]
        if sum(w) < 4:
            continue
        if sum(w) >= 7:
            w[w.index(1)] = 2
        total = sum(w)
        r = [sum(w[x]*w[x ^ y] for x in U) for y in U]
        g = [sum(b*a for a,b in zip(row,w))**2 for row in chi]
        assert all(sum(a*b for a,b in zip(row,g)) == v*r[y] for y,row in enumerate(chi))
        for family in [range(16), [0, 1, 1, 3, 9], [15, 13], [8]]:
            hits = [sum(y in kernels[i] for i in family) for y in U]
            cost = sum(w[x]*max((hits[x ^ y] for y in U if y != x and w[y]), default=0)
                       for x in U)
            assert max(hits[y]*r[y] for y in range(1,v)) <= max(w)*cost
            for ft, means in tests:
                excess = 0
                for i in family:
                    lhs = means[i]*total**2
                    assert lhs <= v*sum(r[y]*ft[y] for y in kernels[i])
                    excess += max(0, lhs-v*r[0]*ft[0])
                assert excess <= v*max(w)*cost*sum(map(abs,ft[1:]))
                checks += 1
    print(checks, 'exact smoothed restriction bounds')


def subfield(n):
    q = 1 << n
    mul, power = field(n)
    F = {x for x in range(q) if power(x, 1 << (n//2)) == x}
    assert len(F)**2 == q
    sq = [mul(x,x) for x in range(q)]
    for u in range(q):
        Z = {z for z in range(q) if mul(sq[u],z)^mul(u,sq[z]) in F
             and mul(sq[sq[u]],z)^mul(u,sq[sq[z]]) in F}
        if u in F:
            assert F <= Z
        else:
            bar = power(u, len(F))
            assert Z == {0, u, bar, u ^ bar}
    print(q, 'all subfield and exterior character sets verified')


if __name__ == '__main__':
    smoothing()
    for n in (4, 6, 8):
        subfield(n)
