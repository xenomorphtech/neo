"""Rational witnesses for both parities. All probabilities are under Q.
Run with python3 experiments/loss_hierarchy.py. No dependencies.
"""
from fractions import Fraction as F
from math import prod, cos, pi

L, U, C = F(1,2), F(2), F(5,4)


def moment(law,k):
    return sum(w*x**k for x,w in law)


def weights(nodes, powers, rhs):
    """Solve a generalized Vandermonde system over the rationals."""
    n=len(nodes)
    assert len(powers)==len(rhs)==n
    matrix=[[x**k for x in nodes]+[v] for k,v in zip(powers,rhs)]
    return solve(matrix)


def solve(matrix):
    n=len(matrix)
    for i in range(n):
        pivot=next(j for j in range(i,n) if matrix[j][i])
        matrix[pivot],matrix[i]=matrix[i],matrix[pivot]
        matrix[i]=[x/matrix[i][i] for x in matrix[i]]
        for j in range(n):
            if i!=j:
                matrix[j]=[a-matrix[j][i]*b for a,b in zip(matrix[j],matrix[i])]
    return [row[-1] for row in matrix]


def polynomial(roots):
    c=[F(1)]
    for r in roots:
        c=[a-r*b for a,b in zip([F(0)]+c,c+[F(0)])]
    return c


def odd_example(d):
    assert d>=3 and d%2==1
    m=(d+1)//2
    roots=[F(3,4)+F(i,m-1) for i in range(m)]
    # Uniform mass 1/2 on the roots, the other half at 3/4, gives mean one.
    out=[(r,F(1,2*m)+(F(1,2) if i==0 else 0)) for i,r in enumerate(roots)]
    inp=[(L,F(2,3)),(U,F(1,3))]
    assert moment(out,1)==moment(inp,1)==1
    # G(x) = product (x-r)^2 is maximized at both endpoints.
    # Each symmetric pair has |(x-C)^2-(r-C)^2| <= (U-C)^2-(r-C)^2.
    assert all(a+b==2*C and 2*(a-C)**2<(U-C)**2
               for a,b in zip(roots,reversed(roots)))
    coeff=polynomial(roots*2)
    assert all(coeff) and coeff[2]>0
    bound=prod((U-r)**2 for r in roots)
    orders=range(2,d+2)
    base={k:moment(inp,k)-moment(out,k) for k in orders}
    assert sum(coeff[k]*base[k] for k in orders)==bound
    for j in range(3,81):
        step=F(1,2**j)
        nodes=[r+h for r in roots for h in (-step,step)]
        if len(set(nodes))!=2*m or nodes!=sorted(nodes):
            continue
        target=base.copy()
        target[2]+=step**2
        witnesses={}
        for omit in orders:
            kept=[k for k in orders if k!=omit]
            rhs=[F(1),F(1)]+[moment(inp,k)-target[k] for k in kept]
            w=weights(nodes,[0,1]+kept,rhs)
            if min(w)<=0:
                break
            law=list(zip(nodes,w))
            assert moment(law,0)==moment(law,1)==1
            # Split each class of ratio y between the two input endpoints.
            rows=[]
            for y,mass in law:
                a=mass*(U-y)/(U-L)
                b=mass-a
                assert a>0 and b>0 and a*L+b*U==mass*y
                rows.extend([(a,L,y),(b,U,y)])
            actual={k:sum(mass*(x**k-y**k) for mass,x,y in rows) for k in orders}
            assert all(actual[k]==target[k] for k in kept)
            assert actual[omit]!=target[omit]
            witnesses[omit]=law
        if len(witnesses)==d:
            gap=sum(coeff[k]*target[k] for k in orders)-bound
            assert gap==step**2*coeff[2]>0
            return target,witnesses,gap
    raise ArithmeticError('no positive solution in the search range')


def affine(n):
    slope=(2-F(4,n*n))/(U-L)
    return 1-slope*U,slope


def chebyshev(n):
    # T_n(z(x)), where z maps [1/2,2] onto [-1+4/n²,1].
    a,b=[F(1)],list(affine(n))
    base=b
    for _ in range(2,n+1):
        c=[F(0)]*(len(b)+1)
        for i,x in enumerate(b):
            c[i]+=2*base[0]*x
            c[i+1]+=2*base[1]*x
        for i,x in enumerate(a):
            c[i]-=x
        a,b=b,c
    return b


def even_example(d):
    assert d>=4 and d%2==0
    n=d+1
    c=chebyshev(n)
    assert c[2]<0
    # cos supplies trial nodes only. All tests below use exact fractions.
    intercept,slope=affine(n)
    def node(i):
        return F(round(2**46*(cos(i*pi/n)-intercept)/slope),2**46)
    low,mid,high=node(n-1),node(2),U
    roots=[node(i) for i in range(n-2,0,-2)]
    assert L<low<roots[0]<1<roots[-1]<high and low<mid<high
    orders=range(2,n+1)
    def endpoint(k,y):
        return ((high-y)*low**k+(y-low)*high**k)/(high-low)
    adj={k:mid**k-endpoint(k,mid) for k in orders}
    beta=F(1,2**14)
    uniform=F(1,128)
    mean=sum(roots)/len(roots)
    left=(roots[-1]*(1-uniform)+uniform*mean-1)/(roots[-1]-roots[0])
    w=[uniform/len(roots)]*len(roots)
    w[0]+=left
    w[-1]+=1-uniform-left
    assert min(w)>0 and sum(w)==1
    out=list(zip(roots,w))
    assert moment(out,1)==1
    base={k:endpoint(k,F(1))+beta*adj[k]-moment(out,k) for k in orders}
    for j in range(6,43,2):
        step=F(1,2**j)
        nodes=[r+z for r in roots for z in (-step,step)]
        target=base.copy()
        target[2]-=step**2
        gap=sum(c[k]*target[k] for k in orders)-2
        if gap<=0:
            continue
        witnesses={}
        for omit in orders:
            mat=[[F(1)]*d+[F(0),F(1)],nodes+[F(0),F(1)]]
            for k in orders:
                if k!=omit:
                    mat.append([x**k for x in nodes]+[-adj[k],endpoint(k,F(1))-target[k]])
            solution=solve(mat)
            t=solution[-1]
            if min(solution)<=0:
                break
            rows=[]
            for y,mass in zip(nodes,solution[:-1]):
                a=(high-y-t*(high-mid))/(high-low)
                b=1-t-a
                if min(a,b)<=0:
                    break
                assert a*low+b*high+t*mid==y
                rows.extend((mass*r,x,y) for x,r in ((low,a),(mid,t),(high,b)))
            if len(rows)!=3*d:
                break
            assert all(L<=x<=U and L<=y<=U and m>0 for m,x,y in rows)
            assert sum(m for m,x,y in rows)==sum(m*x for m,x,y in rows)==1
            for y in nodes:
                assert sum(m*(x-z) for m,x,z in rows if z==y)==0
            for k in orders:
                assert (sum(m*(x**k-y**k) for m,x,y in rows)==target[k])==(k!=omit)
            witnesses[omit]=rows
        if len(witnesses)==d:
            return target,witnesses,gap
    raise ArithmeticError('increase precision of the trial nodes')


if __name__=='__main__':
    for d in range(3,12):
        target,witnesses,gap=(odd_example if d%2 else even_example)(d)
        print(f'd={d}, {len(witnesses)} projections, certified gap {float(gap):.5g}')
        if d==3:
            print('Target',*[str(v) for v in target.values()])
            for omit,law in witnesses.items():
                print('omit',omit,*(f'{x} @ {m}' for x,m in law))
