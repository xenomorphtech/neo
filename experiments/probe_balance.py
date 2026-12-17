"""Exact tests of the path estimates in PROBE_BALANCE.md."""
from fractions import Fraction as Q
from itertools import combinations, product
from walsh_graph import dot, initial, mul


def transpose(f, v):
    return [sum(b*dot(z,f[b]) for b in (1<<j for j in range(len(f).bit_length()-1)))
            for z in range(v)]


def local(values, v, hashes):
    # Outputs lie in an effective subspace of size v. Its elements need
    # not be consecutive in the ambient integer encoding.
    S = set(values)
    assert len(S)*8 >= 7*v
    def charge(y):
        return max((sum(P[y]==P[z] for P in hashes) for z in S if z!=y),default=0)
    hits = {y:charge(y) for y in S}
    return sum(x>0 for x in hits.values()), [hits[y] for y in values]


def exhaustive():
    # All nontrivial linear functionals on eight points, plus zero.
    fs = [[dot(x,z) for x in range(8)] for z in range(8)]
    for missing in range(8):
        values = [x for x in range(8) if x!=missing]
        for hashes in combinations(fs,3):
            n,h = local(values,8,hashes)
            assert n>=6
            assert Q(sum(h),21) >= Q(3,4)*max(Q(1,3),
                sum(Q(1,2*len(set(P))) for P in hashes)/3)


def run(maps):
    # The auxiliary maps span all initial matrices. Their combined
    # output span tracks the effective side, even at inactive labels.
    basis = [[y*dot(x,z) for x in range(8)] for y,z in product((1,2,4),repeat=2)]
    def size(fs):
        span = {0}
        for y in set().union(*fs):
            span |= {x^y for x in span}
        return len(span)
    d = len(maps)
    for family in (maps,[transpose(f,8) for f in maps]):
        for u in range(1,8):
            ys = [f[u] for f in family]
            assert sum(max(d-8*ys.count(y),0) for y in range(8))<=d
    states = [(maps,basis)]
    history = []
    for step,(V,B) in enumerate([(8,4),(8,4),(4,2),(4,2)]):
        next_states = []
        width = proxy = 0
        charge = [0]*d
        cost = Q(0)
        for l,(fs,bs) in enumerate(states):
            if not bs:
                next_states.extend([([],[])]*3)
                continue
            a,v = size([transpose(f,V) for f in bs]), size(bs)
            assert a>=2 and v>=2
            # Deliberately mix rank-deficient, injective-on-image and
            # zero compressions, with choices depending on history.
            hashes = [[x%B for x in range(V)], [x%2 for x in range(V)],
                      [0 if (step+l)%3==0 else x//2%B for x in range(V)]]
            for ys in zip(*fs):
                if len(set(ys))==1:
                    continue
                n,h = local(ys,v,hashes)
                width += n
                charge = [s+t for s,t in zip(charge,h)]
            for P in hashes:
                def compress(f):
                    return [P[y] for y in f]
                new = [compress(f) for f in bs]
                b = size(new)
                if b<v:
                    proxy += a*v
                    cost += max(Q(1,3),Q(1,b))
                if b==1:
                    next_states.append(([],[]))
                else:
                    next_states.append(([transpose(compress(f),B) for f in fs],
                                        [transpose(f,B) for f in new]))
        assert proxy <= 8*width
        assert cost <= 8*Q(max(charge),len(states[0][0][0]))
        history.append((width,proxy,cost))
        states = next_states
    assert all(w and n and c for w,n,c in history)
    terminal = sum(sum(len(set(ys)) for ys in zip(*fs)) for fs,bs in states if bs)
    proxy = sum(size(bs)*size([transpose(f,2) for f in bs]) for fs,bs in states if bs)
    assert 0 < 3*proxy <= 8*terminal
    return history


def exceptions(q):
    maps = [[mul(w,x,q)^mul(b,mul(x,x,q)^x,q) for x in range(q)]
            for w,b in product(range(q//2),range(q))]
    for fs,exception in [(maps,1),([transpose(f,q) for f in maps],q//2)]:
        for u in range(1,q):
            ys = [f[u] for f in fs]
            if u==exception:
                assert len(set(ys))==q//2
            else:
                assert all(ys.count(y)==q//2 for y in range(q))


if __name__=='__main__':
    for q in (8,16):
        exceptions(q)
    exhaustive()
    maps = initial(8,24)[0]
    for family in (maps,[f for i,f in enumerate(maps) if i%8]):
        print(len(family),run(family))
    print('448 local checks and two four-stage path tests passed')
