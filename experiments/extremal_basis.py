"""Rational deletion certificates with a nearby input and one idle class."""
from fractions import Fraction as F
from math import cos, pi
import basis_margin
from basis_margin import C,R,lagrange,product_poly,evaluate
from math import lcm

def check(n,basis=basis_margin):
    weights=basis.weights(n)
    def point(t):
        return C+R*F(round(2**46*cos(t)),2**46)
    x=[point(pi*i/n) for i in range(n+1)]
    a,b=x[n-n%2],x[0]
    out=list(range(1,n-n%2,2))
    mid=min(out,key=lambda i: abs(x[i]-C))
    h=F(1,32)
    k=min(range(2,n-1,2),key=lambda i:abs(x[i]-C))
    z=point((pi*k+float(h))/n)
    p=product_poly(x)
    polys=[lagrange(p,y) for y in x]
    cards=[basis.transform(f) for f in polys]
    ell=[evaluate(f,z) for f in polys]
    eps=1/(20000*sum(F(1,i) for i in range(1,n+1)))
    def moment(v):
        return sum((x[i]-C)*v[i] for i in out)
    moves=[]
    for j,c in enumerate(weights):
        raw=[eps*(card[-1]/weights[-1]-card[j]/c) for card in cards]
        t=moment(raw)/moment(ell)
        moves.append([u-t*l for u,l in zip(raw,ell)]+[t])
    x.append(z)
    extra=[i for i in range(1,n+2) if i not in out and x[i]!=a]
    # Allocate the worst required reserve at each site, with strict slack.
    reserve=[max(abs(row[i]) for row in moves)+eps/n for i in range(n+2)]
    v=[F(0)]*(n+2)
    for i in extra:
        v[i]=reserve[i]
    for i in out:
        v[i]=-reserve[i]
    v[mid]-=F(1,10)
    idle=max(abs(sum(row[i] for i in out)) for row in moves)+eps/100
    rem=1-idle+sum(v[i] for i in out)
    low=(rem*x[1]-sum(v[i]*x[i] for i in out)+idle*C-1)/(x[1]-x[out[-1]])
    assert 0<low<rem
    v[out[-1]]-=low
    v[1]-=rem-low
    v[0]=sum((a-y)*t for y,t in zip(x,v))/(b-a)
    v[n-n%2]=-sum(v)
    # Clear denominators once per score before the exact dot products.
    columns=[]
    for col in zip(*(basis.features(y,n) for y in x)):
        den=lcm(*(v.denominator for v in col))
        columns.append((den,[int(den*v) for v in col]))
    def losses(row):
        assert sum(row)==sum(t*y for t,y in zip(row,x))==0
        rest=1+sum(row[i] for i in out)
        assert rest>0 and rest*C-sum(row[i]*x[i] for i in out)==1
        assert all(row[j]>0 for j in extra)
        for i in out:
            mass=-row[i]
            mean=mass*x[i]
            if i==mid:
                mass-=sum(row[j] for j in extra)
                mean-=sum(row[j]*x[j] for j in extra)
            assert mass*a<mean<mass*b
        den=lcm(*(t.denominator for t in row))
        nums=[int(den*t) for t in row]
        return [F(sum(t*y for t,y in zip(nums,col)),den*d) for d,col in columns]
    target=losses(v)
    target[-1]+=eps/weights[-1]
    gap=sum(t*c for t,c in zip(target,weights))-2
    assert gap>eps/3
    for j,row in enumerate(moves):
        result=losses([t+d for t,d in zip(v,row)])
        assert [k for k in range(n-1) if result[k]!=target[k]]==[j]
    return gap/basis.size(n)

if __name__=='__main__':
    for n in (16,17,24,25,32,33):
        print(n-1,float(check(n)),flush=True)
