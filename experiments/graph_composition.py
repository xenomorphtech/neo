"""Exact tests for theory/GRAPH_COMPOSITION.md."""
from collections import Counter
from itertools import product
from functools import reduce
from operator import xor

from tensor_coupling import powers
from walsh_graph import mul


def field(q,k):
    """Enumerate GF(q^k) in a polynomial basis over GF(q)."""
    M = [[mul(x,y,q) for y in range(q)] for x in range(q)]
    p = powers(k,q,M)
    def coords(x):
        return [(x//q**i)%q for i in range(k)]
    def times(x,y):
        z = 0
        for i,a in enumerate(coords(x)):
            for j,b in enumerate(coords(y)):
                if a and b:
                    z ^= sum(M[M[a][b]][c]*q**h for h,c in enumerate(p[i+j]))
        return z
    T = [[times(x,y) for y in range(q**k)] for x in range(q**k)]
    inv = [0]+[row.index(1) for row in T[1:]]
    return M,T,inv


def span(basis,T,q):
    return {reduce(xor,(T[c][b] for c,b in zip(cs,basis)),0)
            for cs in product(range(q),repeat=len(basis))}


def lift(q,k,terms):
    M,T,inv = field(q,k)
    n = q**k
    E = [q**j for j in range(k)]
    D = []
    for _ in range(terms):
        D.append([next(v for v in range(1,n) if all(
            T[v][e]%q==int(i==j) for j,e in enumerate(E))) for i in range(k)])
        E = [T[e][e] for e in E]
    W,Z = [],[[] for _ in D]
    for i in range(k):
        bad = span(W,T,q)
        for row,z in zip(D,Z):
            bad |= {T[row[i]][inv[a]] for a in span(z,T,q) if a}
        w = next(x for x in range(1,n) if x not in bad)
        W.append(w)
        for row,z in zip(D,Z):
            z.append(T[row[i]][inv[w]])
    assert all(len(span(z,T,q))==n for z in [W]+Z)
    # The output coordinate forms are paired with the constant term.
    decode = [sum((T[w][x]%q)*q**i for i,w in enumerate(W)) for x in range(n)]
    assert sorted(decode)==list(range(n))
    # Test the diagonal response for every basis impulse, every global
    # parameter, and every scalar in the original field.
    for x in range(n):
        u = x
        local = [(x//q**i)%q for i in range(k)]
        for z in Z:
            for i,a in enumerate(z):
                for scalar in range(q):
                    out = decode[T[T[a][scalar]][u]]
                    assert (out//q**i)%q==M[scalar][local[i]]
            u = T[u][u]
            local = [M[h][h] for h in local]
    return T,decode,Z


def end_to_end():
    # Two coupled graph initializations over GF(8), followed by two
    # genuine output reductions to GF(4). Keep columns as graph tables.
    T,decode,Z = lift(8,2,3)
    maps = []
    for i in range(1,10):
        a,b,c = (T[row[0]][i%8]^T[row[1]][i//8] for row in Z)
        maps.append([decode[T[a][x]^T[b][T[x][x]]^T[c][T[T[x][x]][T[x][x]]]]
                     for x in range(64)])
    def gram(fs):
        return [[sum(x==y for x,y in zip(f,g)) for g in fs] for f in fs]
    assert max(v for i,row in enumerate(gram(maps)) for j,v in enumerate(row) if i!=j)<=4
    T,decode,Z = lift(4,2,1)
    # Split two three-bit coordinates into constant and linear chunks.
    P = [[(y%4)^((y//8%4)*4)^decode[T[h][T[Z[0][0]][y//4%2]^
          T[Z[0][1]][y//32]]] for y in range(64)] for h in range(16)]
    assert max(sum(row[y]==0 for row in P) for y in range(1,64))==1
    def trans(f):
        return [sum(b*((z&f[b]).bit_count()%2)
                    for b in (1<<j for j in range(len(f).bit_length()-1)))
                for z in range(16)]
    labels = [maps]
    for _ in range(2):
        new = []
        for fs in labels:
            for row in P:
                compressed = [[row[y] for y in f] for f in fs]
                dual = [trans(f) for f in compressed]
                assert all(16*a==len(fs[0])*b for u,v in zip(gram(compressed),gram(dual))
                           for a,b in zip(u,v))
                new.append(dual)
        labels = new
    assert len(labels)==256


def scaling():
    # All multisets of four measurements in a two-bit space, including
    # missing outputs and repeated measurements. Test pairs of binary maps.
    from itertools import combinations_with_replacement
    for fs in combinations_with_replacement(range(4),4):
        counts = Counter(fs)
        rho16 = sum(n*n for n in counts.values())
        for masks in combinations_with_replacement(range(4),2):
            hits = [sum((z&m).bit_count()%2==0 for m in masks) if z else 0
                    for z in range(4)]
            charge8 = sum(max(hits[y^z] for z in counts) for y in fs)
            increase32 = sum(hits[y^z] for y in fs for z in fs)
            assert 4*charge8 >= increase32 >= 16-2*rho16
            assert max(0,4-charge8)**2 <= 2*rho16


if __name__=='__main__':
    scaling()
    for q,k,s in [(4,3,2),(8,2,3),(16,2,4)]:
        lift(q,k,s)
    end_to_end()
    print('Field lifts, local responses and two coupled transpose stages verified')
