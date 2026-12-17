"""Independent grid LP. A feasible solution supplies an explicit grouping.
Grid infeasibility alone never certifies continuum infeasibility.
"""
from math import exp, log
from random import Random

import numpy as np
from scipy.optimize import linprog

from joint_certificate import PAIRS, TARGET, triangle, witness
from joint_loss import evaluate, features, grid, maximize, support


def solve(n, direction=(0,0,0,0), targets=None, renyi=None):
    """Maximize a linear combination of (TV, KL, H², Pearson χ²) losses.
    targets maps coordinate numbers to losses. renyi maps orders to losses.
    """
    g=grid(n)
    x,y=np.meshgrid(g,g)
    x,y=x.ravel(),y.ravel()
    loss=np.array([features(v) for v in x])-np.array([features(v) for v in y])
    rows=[np.ones_like(x),y]+[(x-b)*(y==b) for b in g]
    rhs=[1,1]+[0]*len(g)
    for j,v in (targets or {}).items():
        rows.append(loss[:,j])
        rhs.append(v)
    for a,v in (renyi or {}).items():
        if a<=0 or a==1:
            raise ValueError('Use KL for order 1. Other orders must be positive.')
        rows.append(x**a-exp((a-1)*v)*y**a)
        rhs.append(0)
    ans=linprog(-(loss@direction),A_eq=rows,b_eq=rhs,method='highs',
                options={'primal_feasibility_tolerance':1e-10,'dual_feasibility_tolerance':1e-10})
    if ans.status==2:
        return None
    if not ans.success:
        raise ArithmeticError(ans.message)
    atoms=[(float(m),float(i),float(j)) for m,i,j in zip(ans.x,x,y) if m>0]
    scores=evaluate(atoms)
    assert all(abs(scores[j]-v)<1e-8 for j,v in (targets or {}).items())
    for a,v in (renyi or {}).items():
        r=sum(m*i**a for m,i,j in atoms)/sum(m*j**a for m,i,j in atoms)
        assert abs(log(r)/(a-1)-v)<1e-8
    return -ans.fun,atoms


if __name__=='__main__':
    rng=Random(409)
    for i in range(64):
        d=[rng.uniform(-4,4) for _ in range(4)]
        val,atoms=maximize(d,16)
        assert len(atoms)<=4
        assert abs(np.dot(d,evaluate(atoms))-val)<1e-10
        assert abs(solve(16,d)[0]-val)<1e-9
    for pair,specs in PAIRS.items():
        requested={j:float(TARGET[j]) for j in pair}
        assert solve(8,targets=requested)
        mixed=[(float((lo+hi)/2*m),float(x),float(y))
               for (lo,hi),spec in zip(triangle(pair),specs) for m,x,y in witness(spec)]
        assert all(abs(evaluate(mixed)[j]-v)<1e-12 for j,v in requested.items())
    assert solve(8,targets=dict(enumerate(map(float,TARGET)))) is None
    r={a:log((.5**a+1.5**a)/2)/(a-1) for a in (.5,2,3)}
    assert solve(8,targets={0:.25},renyi=r)
    # Exact supporting values of the TV/chi-square region at grid breakpoints.
    assert abs(solve(16,(-1.5,0,0,1))[0]-9/64)<1e-10
    print('64 support comparisons, three projections, joint exclusion, Rényi and χ² checks passed')
