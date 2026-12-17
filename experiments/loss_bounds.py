"""Sharp TV-constrained bounds. Exact constructions and high-precision scores."""
from decimal import Decimal as R, localcontext
from fractions import Fraction as F
from itertools import product

from canonical_tv import partitions
from k_tv import ORDER


def dec(x):
    return R(x.numerator) / x.denominator


def tv(law):
    return sum(m*abs(x-1) for m,x in law)/2


def check_law(law, lo, hi):
    assert sum(m for m,x in law)==1 and sum(m*x for m,x in law)==1
    assert all(m>=0 and lo<=x<=hi for m,x in law)


def lift(lo, hi, v, w, t):
    """Return input and output laws as (reference mass, likelihood ratio)."""
    cap = (1-lo)*(hi-1)/(hi-lo)
    assert 0<=w<=v<=cap
    output = [(t,1+w/t),(1-t,1-w/(1-t))] if w else [(F(1),F(1))]
    check_law(output,lo,hi)
    mix = (v-w)/(cap-w) if w<cap else F(0)
    atoms = []
    for mass,y in output:
        # Minimum-TV split on one side of 1 and maximum-TV split on [lo,hi].
        a,b = (lo,F(1)) if y<=1 else (F(1),hi)
        block = []
        for weight,x,z in [(1-mix,a,b),(mix,lo,hi)]:
            block += [(mass*weight*(z-y)/(z-x),x),(mass*weight*(y-x)/(z-x),z)]
        assert sum(m for m,x in block)==mass
        assert sum(m*x for m,x in block)==mass*y
        atoms.extend((m,x) for m,x in block if m)
    check_law(atoms,lo,hi)
    assert tv(atoms)==v and tv(output)==w
    return atoms,output


def stats(law):
    weights = [(dec(m),dec(x)) for m,x in law]
    out = {'KL':sum(m*x*x.ln() for m,x in weights),
           'H²':1-sum(m*x.sqrt() for m,x in weights)}
    for a in (R('.01'),R('.5'),R('.99'),R('1.01'),R(2),R(10)):
        out[str(a)] = sum(m*x**a for m,x in weights).ln()/(a-1)
    return out


def parity():
    e=F(2**256-ORDER-1,ORDER-1)
    lo=1/(1+e)
    hi=2*lo
    v,w=e*(1-e)*lo,e*(1-2*e)*lo
    inp,out=lift(lo,hi,v,w,2*e)
    assert sum(m for m,x in inp if x==hi)==e
    assert out==[(2*e,3*lo/2),(1-2*e,lo)]
    initial,final=stats(inp),stats(out)
    # Alternative binary outputs span the feasible interval.
    for j in range(16):
        t0=w/(hi-1)
        t=t0+(2*e-t0)*j/16
        a,b=lift(lo,hi,v,w,t)
        sa,sb=stats(a),stats(b)
        assert all(abs(sa[k]-initial[k])<R('1e-110') and sb[k]>final[k] for k in sa)
    d=v-w
    # Same TV loss, different endpoints. Use a fully explicit witness.
    alt_in,alt_out=lift(lo,hi,d+w/2,w/2,1-w/2/(1-lo))
    actual=initial['KL']-final['KL']
    alt=stats(alt_in)['KL']-stats(alt_out)['KL']
    assert alt>actual
    print(f'Parity KL decrease {actual:.12e}, alternative {alt:.12e}, ratio {alt/actual:.9f}')
    # A second feasible witness comes close to the absolute input KL bound.
    w2=w*(1-F(1,10**19))
    a,b=lift(lo,hi,d+w2,w2,1-w2/(1-lo))
    near=stats(a)['KL']-stats(b)['KL']
    assert 0 < 1-near/initial['KL'] < R('1e-17')
    print(f'KL at same TV loss {near:.12e}, upper bound {initial["KL"]:.12e}, relative gap {1-near/initial["KL"]:.5e}')
    # Another interval permits positive KL loss even at zero TV loss.
    a,b=lift(F(1,2),F(2),F(1,6),F(1,6),F(1,2))
    assert stats(a)['KL']>stats(b)['KL']


def grid():
    # Exact rational verification for Pearson chi-squared, φ(x)=(x-1)^2.
    lo,hi=F(1,2),F(2)
    cap=(1-lo)*(hi-1)/(hi-lo)
    def score(law):
        return sum(m*(x-1)**2 for m,x in law)
    def optimum(w):
        return min(1-w/(1-lo),max(F(1,2),w/(hi-1)))
    n=0
    for f in partitions(4):
        for r in product((F(1,2),F(3,4),F(1),F(5,4),F(3,2),F(2)),repeat=4):
            if sum(r)!=4:
                continue
            inp=[(F(1,4),x) for x in r]
            out=[(F(f.count(b),4),sum(x for x,y in zip(r,f) if y==b)/f.count(b))
                 for b in set(f)]
            v,w=tv(inp),tv(out)
            a,b=lift(lo,hi,v,w,optimum(w))
            actual=score(inp)-score(out)
            upper=score(a)-score(b)
            _,lower_law=lift(lo,hi,v-w,v-w,optimum(v-w))
            assert score(lower_law)<=actual<=upper
            assert upper==(hi-lo)*v-w*w/(optimum(w)*(1-optimum(w)))
            n+=1
    for i in range(21):
        for j in range(i+1):
            v,w=cap*i/20,cap*j/20
            a,b=lift(lo,hi,v,w,optimum(w))
            assert score(a)==(hi-lo)*v
            assert score(b)==w*w/(optimum(w)*(1-optimum(w)))
    print(f'{n} exact comparisons and 231 endpoint constructions passed')


if __name__=='__main__':
    grid()
    with localcontext() as ctx:
        ctx.prec=150
        parity()
