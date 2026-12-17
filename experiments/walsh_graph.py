"""Integer graph transforms and rational cost checks for theory/WALSH.md."""
from fractions import Fraction as Q
import numpy as np


def mul(x,y,q):
    modulus = {2:3, 4:7, 8:11, 16:19}[q]
    z = 0
    while y:
        if y&1:
            z ^= x
        x <<= 1
        if x>=q:
            x ^= modulus
        y >>= 1
    return z


def dot(x,y):
    return (x&y).bit_count()%2


def evaluate(y,h,b):
    z = 0
    power = 1
    while y:
        z ^= mul(y%b,power,b)
        power = mul(power,h,b)
        y //= b
    return z


def initial(q,d):
    def f(i,x):
        y = mul(x,x,q)
        return mul(i%q,x,q)^mul(i//q%q,y,q)^mul(i//(q*q),mul(y,y,q),q)
    assert d<=q**3 and q>=8
    return [[[f(i,x) for x in range(q)] for i in range(d)]]


def graph(maps,a,v):
    X = np.zeros((len(maps)*a*v,len(maps[0])),dtype=object)
    for l,block in enumerate(maps):
        for i,f in enumerate(block):
            for x in range(a):
                X[(l*a+x)*v+f[x],i] = 1
    return X


def step(maps,a,v,b):
    # Local matrix without the common factor 1/(b sqrt(a)).
    G = np.array([[(-1)**(dot(u,x)^dot(z,evaluate(y,h,b)))
                   for x in range(a) for y in range(v)]
                  for h in range(b) for z in range(b) for u in range(a)],dtype=object)
    norm = a*b*b
    R = G.T @ G - norm*np.eye(a*v,dtype=object)
    assert not np.diag(R).any() and R.min()>=0
    degree = (v.bit_length()-2)//(b.bit_length()-1)
    assert R.max()*b <= degree*norm
    outputs, corrections = [], []
    for block in maps:
        X = graph([block],a,v)
        new = []
        for h in range(b):
            funcs = []
            for f in block:
                # Explicit transpose in the binary coordinate bases.
                funcs.append([sum(bit*dot(z,evaluate(f[bit],h,b))
                                  for bit in (1<<j for j in range(a.bit_length()-1)))
                              for z in range(b)])
            new.append(funcs)
        assert np.array_equal(G @ X,a*graph(new,b,a))
        outputs.extend(new)
        corrections.append(X.T @ R)
    U = np.hstack(corrections)
    assert U.max()*b <= degree*norm
    return outputs,U,norm


def check(q,d,sizes):
    maps = initial(q,d)
    a = v = q
    X = graph(maps,a,v)
    I = np.eye(d,dtype=object)
    error = q*I-X.T @ X
    assert abs(error).max() <= 4
    total = error*Q(1,q)
    for b in sizes:
        Y,U,norm = step(maps,a,v,b)
        total -= (U @ X)*Q(1,norm*len(maps)*a)
        maps,a,v = Y,b,a
        X = graph(maps,a,v)
        assert np.array_equal(total+(X.T @ X)*Q(1,len(maps)*a),I)
    print(f'd={d}, q={q}, hash sizes={sizes}, all Gram decompositions exact')


def schedules():
    def poly(x):
        return x**3-5*x**2+2
    lo,hi = Q(49,10),Q(5)
    for _ in range(120):
        r = (lo+hi)/2
        if poly(r)<0:
            lo = r
        else:
            hi = r
    def exponent(r):
        return 2-2/(r-2/r)
    assert Q('1.55659583744') < exponent(lo) < exponent(hi) < Q('1.55659583745')
    assert exponent(hi)**2+exponent(hi)<4
    # Independent finite-depth schedules obtained by balancing the final cost.
    def last(p,k):
        x = 2-p
        n,u,v = 2*x,x,x
        for _ in range(k):
            t = 2*n-p
            n,u,v = n-v+2*t,t,u
        return 2*n-p
    for k in range(1,21):
        p = Q(last(0,k),last(0,k)-last(1,k))
        assert last(p,k)==0 and p>exponent(hi)
        if k<=3:
            assert p==[Q(36,23),Q(176,113),Q(288,185)][k-1]
    print('Cubic root bracket and 20 finite schedules checked')


if __name__=='__main__':
    schedules()
    check(8,33,[4,2,2])
    check(8,67,[2,2,2])
    check(16,17,[4,4,2])
