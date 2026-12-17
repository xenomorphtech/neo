"""Integer checks for the trace-norm cone and centered Frobenius maps."""
from random import Random

from masked_probe import field
from probe_local import binary_rank


def transform(a):
    a = list(a)
    step = 1
    while step < len(a):
        for i in range(0, len(a), 2*step):
            for j in range(i, i+step):
                a[j], a[j+step] = a[j]+a[j+step], a[j]-a[j+step]
        step *= 2
    return a


def check(h,k):
    Q = 1 << h
    T = Q**k
    q = T*T
    mul,pow_e = field(2*h*k)
    frob = [[pow_e(x,Q**j) for x in range(q)] for j in range(2*k)]

    def form(x):
        y = mul(x,frob[k][x])
        s = 0
        for row in frob[:k]:
            s ^= row[y]
        return s

    cone = [int(form(x)==0) for x in range(q)]
    walsh = transform(cone)
    assert Q*walsh[0] == q-(Q-1)*T
    assert max(map(abs,walsh[1:]))*Q <= (Q-1)*T
    # E0 is the degree-k intermediate field, C the allowed middle coefficients.
    C = [c for c in range(q) if frob[1][c ^ frob[k][c]] == c ^ frob[k][c]]
    assert len(C) == T*Q
    basis = [1 << j for j in range(2*h*k)]
    def trace(x):
        s = 0
        for _ in basis:
            s ^= x
            x = mul(x,x)
        assert s in (0,1)
        return s

    dual_basis = [sum(trace(mul(u,v)) << i for i,v in enumerate(basis))
                  for u in basis]
    assert binary_rank(dual_basis) == len(basis)
    for w in range(1,q):
        idx = 0
        for i,dual in enumerate(dual_basis):
            if (w >> i) & 1:
                idx ^= dual
        assert Q*walsh[idx] == T*(1-Q*cone[w])
    if Q > 3:
        # Impose the relative trace equations on every binary matrix entry.
        # Testing all E multiples under the absolute pairing is equivalent.
        scalars = [x for x in range(1,q) if frob[1][x]==x]
        constraints = []
        for u in range(1,q):
            if not cone[u]:
                continue
            for scalar in scalars:
                z = mul(u,scalar)
                mask = 0
                for i,dual in enumerate(dual_basis):
                    if (z >> i) & 1:
                        mask ^= dual
                constraints.append(sum(mask << (i*len(basis)) for i in range(len(basis))
                                       if (u >> i) & 1))
        dim = len(basis)**2-binary_rank(constraints)
        assert dim == h*(k*(2*k-1)+1)
        print(f'Binary solution space of the cone equations has dimension {dim}')
    params = [(a,0,0) for a in basis] + [(0,b,0) for b in basis]
    params += [(0,0,c) for c in C]

    def evaluate(a,b,c,x):
        return (mul(a,frob[k+1][x]) ^ frob[k-1][mul(a,x)]
                ^ mul(b,frob[k+2][x]) ^ frob[k-2][mul(b,x)]
                ^ mul(c,frob[k][x]))

    for x in range(1,q):
        # The parameter family is closed under transpose.
        rank = binary_rank(evaluate(a,b,c,x) for a,b,c in params)
        assert rank == 2*h*k-h*cone[x]
    # With lambda fixed, the differences use c in F. Each independent
    # probe pair gives three E-linear constraints on the two outputs.
    alt = [(a,b,c) for a,b,c in params if frob[k][c]==c]
    rng = Random(h*100+k)
    for _ in range(100):
        u,v = rng.randrange(1,q),rng.randrange(1,q)
        while mul(frob[1][u],v) == mul(u,frob[1][v]):
            v = rng.randrange(1,q)
        assert binary_rank(evaluate(a,b,c,u)*q ^ evaluate(a,b,c,v)
                           for a,b,c in alt) == 4*h*k-3*h
    for _ in range(300):
        a,b,c = rng.randrange(q),rng.randrange(q),rng.choice(C)
        if a or b or c:
            rank = binary_rank(evaluate(a,b,c,x) for x in basis)
            assert rank >= 2*h*k-4*h
        x = rng.randrange(q)
        z = rng.randrange(q)
        assert trace(mul(evaluate(a,b,c,x),z)) == trace(mul(x,evaluate(a,b,frob[k][c],z)))
    print(f'Q={Q}, k={k}, cone={walsh[0]}, max nonzero Walsh={max(map(abs,walsh[1:]))}, '
          f'{q-1} evaluation ranks verified')


if __name__ == '__main__':
    check(1,4)
    check(2,3)
