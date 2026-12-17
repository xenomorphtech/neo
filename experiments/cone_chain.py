"""Cone rotations, occupied widths, and exact costs of four compressions."""
from fractions import Fraction as F
from masked_probe import field
from probe_cone import transform


def rotations(h,k):
    Q, T = 2**h, 2**(h*k)
    q, b = T*T, T//Q
    mul, power = field(2*h*k)
    bar = [power(x,T) for x in range(q)]
    norm = [mul(x,bar[x]) for x in range(q)]
    def tr(x):
        s = 0
        for _ in range(k):
            s ^= x
            x = power(x,Q)
        return s

    W = [x for x in range(q) if x==bar[x] and tr(x)==0]
    U = [x for x in range(q) if norm[x]==1]
    Z = [tr(n)==0 for n in norm]
    assert len(W)==b and len(U)==T+1
    # Index transforms by the coordinate masks of absolute trace functionals.
    def trace(x):
        s = 0
        for _ in range(2*h*k):
            s ^= x
            x = mul(x,x)
        return s
    columns = [sum(trace(mul(1<<i,1<<j))<<i for i in range(2*h*k))
               for j in range(2*h*k)]
    masks = [0]
    for c in columns:
        masks += [v^c for v in masks]
    assert len(set(masks))==q
    freq, hits = [0]*q, [0]*q
    for a in U:
        B = [mul(a,x) for x in W]
        assert len(set(B))==b and all(Z[z] for z in B)
        indicator = [0]*q
        for z in B:
            freq[z] += 1
            indicator[z] = 1
        spectrum = transform(indicator)
        assert set(spectrum)=={0,b}
        for mask,v in enumerate(spectrum):
            hits[mask] += v//b
    assert freq[0]==T+1 and freq[1:]==Z[1:]
    assert hits[0]==T+1
    for w in range(1,q):
        assert hits[masks[w]]==(1 if Z[w] else Q+1)
    # Enumerate the hyperplane sites for one child, including the zero probe.
    sites = 1 + sum(tr(mul(z,y) ^ bar[mul(z,y)])==0
                    for z in W if z for y in range(q))
    assert sites==1+(b-1)*q//Q and sites<=b*q//Q
    print(f'Q={Q}, k={k}: {len(U)} rotations, {q-1} displacement counts, {sites} sites')


def costs():
    lo, hi = F('4.91728'), F('4.91729')
    def cubic(r):
        return r**3-5*r**2+2
    assert cubic(lo)<0<cubic(hi)
    delta, t = F(1,96), F(47,96)
    sizes = [F(1),F(1),t,F('.445'),F('.23'),F('.17')]
    assert all(sizes[i-2]>sizes[i] for i in range(2,6))
    costs = [2*F('2.2')-1+4*delta]
    for j in range(2,7):
        width = sum(sizes[2:j])+sum(sizes[j-2:j])-(delta if j==3 else 0)
        costs.append(2*width-(sizes[j] if j<6 else 0))
    assert costs[1:]==[F(337,96),F(1397,400),F(421,120),F(4211,1200),F(4163,1200)]
    assert max(costs)==F(337,96)<lo-2/lo-1
    print('Cone chain exponents:', ', '.join(map(str,costs)))


if __name__=='__main__':
    costs()
    rotations(1,4)
    rotations(2,3)
