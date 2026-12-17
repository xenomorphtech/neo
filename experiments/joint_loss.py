"""Joint loss support oracle on a grid. All probabilities are under Q.
Each witness row is (Q mass, input likelihood ratio, output likelihood ratio).
Different rows remain distinct even when their input ratios coincide.
"""
from bisect import bisect_left
from math import log, sqrt, fsum


def features(x):
    return (abs(x-1)/2, x*log(x), 1-sqrt(x), (x-1)**2)


def dot(a,b):
    return fsum(x*y for x,y in zip(a,b,strict=True))


def hull(x,v):
    """Indices of vertices of the least concave majorant."""
    stack=[]
    for i in range(len(x)):
        while len(stack)>1:
            a,b=stack[-2:]
            if (v[b]-v[a])*(x[i]-x[b]) > (v[i]-v[b])*(x[b]-x[a]):
                break
            stack.pop()
        stack.append(i)
    return stack


def split(x,vertices,i):
    j=bisect_left(vertices,i)
    if i==vertices[j]:
        return [(1,i)]
    a,b=vertices[j-1:j+1]
    t=(x[i]-x[a])/(x[b]-x[a])
    return [(1-t,a),(t,b)]


def support(x,inner,outer):
    """Maximize E[inner(X)+outer(Y)] on grid x with E[X|Y]=Y, E[Y]=1."""
    assert len(x)==len(inner)==len(outer) and all(a<b for a,b in zip(x,x[1:]))
    inner_hull=hull(x,inner)
    second=[outer[i]+sum(t*inner[j] for t,j in split(x,inner_hull,i))
            for i in range(len(x))]
    groups=split(x,hull(x,second),x.index(1))
    rows=[(mass*t,x[j],x[i]) for mass,i in groups for t,j in split(x,inner_hull,i)]
    return sum(mass*second[i] for mass,i in groups),rows


def grid(n):
    return [i/n for i in range(n//2,2*n+1)]


def maximize(direction,n=256):
    x=grid(n)
    inner=[dot(direction,features(v)) for v in x]
    return support(x,inner,[-a for a in inner])


def evaluate(rows):
    assert all(m>=0 and .5<=x<=2 and .5<=y<=2 for m,x,y in rows)
    assert abs(fsum(m for m,x,y in rows)-1)<1e-9
    assert abs(fsum(m*x for m,x,y in rows)-1)<1e-9
    for b in set(y for m,x,y in rows):
        assert abs(fsum(m*(x-y) for m,x,y in rows if y==b))<1e-9
    return tuple(fsum(m*(features(x)[j]-features(y)[j]) for m,x,y in rows)
                 for j in range(4))


def error(direction,n):
    """Continuum discretization error in [1/2,2], excluding roundoff."""
    _,k,h,c=direction
    return (2*abs(k)+sqrt(.5)*abs(h)+2*abs(c))/(4*n*n)
