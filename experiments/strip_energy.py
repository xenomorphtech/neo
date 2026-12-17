"""Exact Fourier and collision checks for STRIP_ENERGY.md."""
from collections import Counter
from fractions import Fraction as F
from random import Random

from four_agreement import spaces
from masked_probe import field
from probe_cone import transform


def transpose(A):
    return [sum(((A[1<<i]&u).bit_count()%2)<<i for i in range(len(A).bit_length()-1))
            for u in range(len(A))]


def verify():
    a,b = 4,8
    q = a*b
    small,_ = field(2)
    big,power = field(3)
    rng = Random(703)
    # Mix a uniform scalar with a zero atom. The alternating matrix on
    # two bits has a uniform random off-diagonal bit.
    base = [(alt,0 if k==0 else g,flag)
            for alt in range(2) for g in range(a) for k in range(16) for flag in range(2)]
    d = len(base)
    subspaces = list(spaces(q))
    for trial in range(4):
        # Half the large coefficient pairs retained, density two.
        large = rng.sample([(c,e) for c in range(b) for e in range(b)],b*b//2)
        large *= d//len(large)
        rng.shuffle(large)
        maps = []
        for (alt,g,flag),(c,e) in zip(base,large):
            A = []
            for z in range(q):
                x,y = z%a,z//a
                sx = (alt*((x>>1)^((x&1)<<1))) ^ small(g,x)
                ty = big(c,y)^big(e,power(y,2))
                A.append((sx^(flag*(y&1))) + a*(ty^(flag*(x&1))))
            maps.append(A)
        R = []
        for z in range(q):
            counts = Counter(A[z] for A in maps)
            R.append([t*t for t in transform([counts[w] for w in range(q)])])
        core = sum(R[z][w] for z in range(a,q) for w in range(a,q))
        assert core<=2*2*a*a*d*d
        for M,bank in [(R,list(map(transpose,maps))),(list(zip(*R)),maps)]:
            joint = 0
            for u in range(1,a):
                joint += sum(n*n for n in Counter(A[u] for A in bank).values())
                joint -= F(sum(n*n for n in Counter(A[u]//a for A in bank).values()),a)
            leakage = [sum(row[1:a]) if z%a else 0 for z,row in enumerate(M)]
            assert sum(leakage)==q*joint and 0<joint<=F(d*d,128)
            # Test a restriction of the strip itself as well as the full strip.
            for P in spaces(a):
                f = [sum(row[u] for u in P if u) if z%a and z//a else 0
                     for z,row in enumerate(M)]
                assert sum(map(abs,transform(f)))<=4*q*d*d*(len(P)-1)
                for H in subspaces:
                    restricted = [v if z in H else 0 for z,v in enumerate(f)]
                    assert sum(map(abs,transform(restricted)))<=4*q*d*d*(len(P)-1)
        print(f'coupling {trial}, core {F(core,d*d)}, reverse leakage {F(joint,d*d)}')


if __name__=='__main__':
    verify()
