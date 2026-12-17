"""Exact dyadic extraction and tensor checks for theory/FACTORIZATION.md."""
from fractions import Fraction as Q
from itertools import product


def extract(d):
    # F_j = quadratic + a C² bump at center j. Each split at
    # center i and its reflection decreases only coordinate i.
    h = Q(1, 4*d)
    t = h*h/48
    z = h*h/2
    centers = [Q(1, 2)+(2*i+1)*h for i in range(d)]

    def value(x, c):
        return (x-1)**2/2 + 2*t*max(0, 1-((x-c)/h)**2)**3

    def loss(f, c):
        return sum(f(y-h)+f(y+h)-2*f(y) for y in (c, 2-c))/4

    for i, c in enumerate(centers):
        for j, b in enumerate(centers):
            assert loss(lambda x: value(x, b), c) == z-t*(i == j)

    # Each atom is a pair of vectors (column, coefficient row).
    blocks = [ [([1]*d, [z/t]*d)] ]
    n = 1
    while n < d:
        radius = Q(3, 4*n)
        scale = 4*radius**2
        block = []
        for k in range(n):
            y = Q(1, 2)+(2*k+1)*radius
            def hat(x):
                return max(Q(0), 1-abs(x-y)/radius)
            u = [(value(y, b)-(value(y-radius,b)+value(y+radius,b))/2)/scale
                 for b in centers]
            v = [-scale*loss(hat, c)/t for c in centers]
            block.append((u, v))
        assert mass(block) <= 2*scale/t
        blocks.append(block)
        n *= 2

    def remainder(x, b):
        step = Q(3, 2*n)
        a = Q(1, 2)+step*min(n-1, (x-Q(1, 2))//step)
        return value(x,b)-value(a,b)-(x-a)/step*(value(a+step,b)-value(a,b))

    scale = Q(8, n*n)
    blocks.append([([-loss(lambda x: remainder(x, b), c)/scale for b in centers],
                    [scale/t*(i == j) for j in range(d)]) for i,c in enumerate(centers)])
    return blocks


def mass(block):
    return max(sum(map(abs, col)) for col in zip(*(v for _, v in block)))


def tensor(left, right):
    def kron(x,y):
        return [a*b for a,b in product(x,y)]
    for a,b in product(left,right):
        block = [(kron(u,s),kron(v,t)) for (u,v),(s,t) in product(a,b)]
        assert mass(block) == mass(a)*mass(b)
        yield block


def check(blocks,d):
    for block in blocks:
        assert all(len(u)==len(v)==d and max(map(abs,u))<=1 for u,v in block)
    for i,j in product(range(d),repeat=2):
        assert sum(u[i]*v[j] for block in blocks for u,v in block)==(i==j)


if __name__=='__main__':
    for d in [3,4,5,9,16,17]:
        check(extract(d),d)
    check(list(tensor(extract(3),extract(5))),15)
    print('Dyadic identities at 6 dimensions and tensor 3 × 5 verified exactly')
