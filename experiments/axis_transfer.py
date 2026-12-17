"""Exact primal, dual and band checks for AXIS_TRANSFER.md."""
from fractions import Fraction as F


def check(x, e):
    c = 1/x-2
    k = c+2
    r = 1-e/c
    D = k+1+r*(k+F(1,2))+r*r*k
    s = c/D
    f = k/D
    b = (k+F(1,2))/D-(1-r)*f
    a = 1-b-f
    axes = (a,b,f)
    assert min(axes)>F(1,4) and sum(axes)==1
    # Compare against independently evaluated original term costs.
    for u in (0, s/2, s):
        sizes = [(1-s+u)*v for v in axes]
        sides = [(v-u)/2 for v in sizes]
        assert sum(sides)==(1-s)/2-u
        for j in range(3):
            assert 3*sides[j]>sizes[j]
            assert 2*sides[j]+sum(sizes)-sizes[j]==1-s
            total = u+sum(2*sizes[i]-sides[i] for i in range(j))
            total += (2*c+3)*sides[j]+(F(3,2)+e)*sum(sizes[j+1:])
            assert total<=F(3,2)+5*s/2
            assert (total==F(3,2)+5*s/2)==(u==s)
    for trial in (axes,(1,0,0),(0,1,0),(0,0,1)):
        assert sum(r**j*(c*v+e*sum(trial[j+1:])) for j,v in enumerate(trial))==c
    return 1-s


if __name__=='__main__':
    for x in map(F, ['.44340416255','.44340416256']):
        values = [check(x,(F(1,2)-x)*i/100) for i in range(101)]
        assert all(a>b for a,b in zip(values,values[1:]))
        assert values[-1]==2*(1+x)/3
        assert all(v-values[-1]>=(F(1,2)-x)*(100-i)/900 for i,v in enumerate(values))
        assert F('.96911640007')<values[0]<F('.96911640009')
        print('Axis transfer at x =',float(x),'thresholds for beta = 2.5, 2.525, Walsh',
              *(float(check(x,e)) for e in (0,F('.025'),F(1,2)-x)))
