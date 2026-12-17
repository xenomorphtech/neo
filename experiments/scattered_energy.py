"""Rational margins and finite checks of the release mechanism."""
from fractions import Fraction as Q
from random import Random

from four_agreement import spaces
from probe_cone import transform


def schedule():
    lo,hi = Q('4.91728'),Q('4.91729')
    assert lo**3-5*lo**2+2<0<hi**3-5*hi**2+2
    a,b,c,e = 5-hi,5-lo,2/hi,2/lo
    L,H = {-1:Q(1),0:Q(1)},{-1:Q(1),0:Q(1)}
    P = [1,1]
    for i in range(1,22):
        L[i],H[i] = a*L[i-1]+c*L[i-2], b*H[i-1]+e*H[i-2]
        P.append(P[-1]+P[-2])
    for i in range(1,20):
        assert Q('.14')/2**((i+1)//2)<Q('.34')*L[i]
    assert Q('.334')/P[19]<Q('.44')*L[18]*2/(hi-c)
    # Separate first-step bound after promoting the largest rows and columns.
    sparse,energy = Q('.14'),Q('.94')
    first = energy-sparse/2
    assert H[2]-1+energy<first
    assert Q('.75')<energy<1
    E = [energy,first]
    for j in range(2,20):
        seeds = [(E[k-1]+H[k]-L[k-2])/P[j-k] for k in range(2,j+1)]
        E.append(max([energy/P[j],*seeds]))
    gaps = [(2*L[j]-E[j-1])/L[j] for j in range(1,21)]
    assert min(gaps)>Q('.002') and gaps.index(min(gaps))==2
    assert E[19]<Q('.44')*L[18]
    assert E[2]==Q('.47')
    print('Energy exponent 0.94 passes steps 1 to 20, tightest relative gap above 0.002 at step 3')
    # Linear total energy with a collision tail. B is restricted first.
    tail, head, jump = Q('.94'), Q('.037'), Q('.0006')
    first = 1-Q('.22')/2
    assert tail/2 < L[1] and first < 2*L[2]
    assert H[1]-head/2 < Q('.471')
    assert H[2] < Q('.471') and tail/2+head/2+jump < L[1]
    assert H[2]/2 < L[3] and tail/4 < L[3]
    assert Q('.5')+H[3]-L[1] < 2*L[4]
    assert max(Q(1,3),first+H[2]-1) < 2*L[4]
    assert 16*jump*Q('1.5') > H[3]/2-L[5]
    assert 64*jump*Q('1.5') > Q('.06')*H[4]
    E = [Q(1),first,Q('.471')]
    for j in range(3,18):
        seeds = [(E[k-1]+H[k]-L[k-2])/P[j-k] for k in range(2,j+1)]
        E.append(max([1/P[j],*seeds]))
    assert all(E[j-1]<2*L[j] for j in range(2,19))
    assert E[17]<Q('.44')*L[16]
    for j in range(1,17):
        initial = Q('.22') if j%2 else head
        assert initial/2**((j+1)//2)<Q('.34')*L[j]
    assert Q('.65')<L[17]/H[16] and H[17]/L[16]<Q('.71')
    for j in range(2,17,2):
        assert Q('.13')/2**(j//2)<Q('.34')*L[j]
    print('Linear energy: adaptive promotion, surplus branch and restart at 17 passed')
    r,s = Q('.65'),Q('.71')
    assert r<L[19]/H[18] and H[19]/L[18]<s
    assert r<a+c/s and b+e/r<s
    assert Q('.45')<a*r+c and b*s+e<Q('.47')
    assert Q('.34')/2/Q('.45')<Q('.38')
    assert s+Q('.38')-Q('.68')<Q('.44')
    assert Q('.80')-1+Q('.47')<Q('.44')*r
    assert Q('.44')/r<Q('.80')<2*Q('.45')
    assert Q('.45')*Q('2.5')>1
    assert Q('.34')+Q('.49')<1
    assert Q('.38')/2<Q('.44')
    assert Q('.20')*Q('.489')*Q('1.5')>Q('.06')
    print('Early count bounds, late invariant interval, release and restart margins passed')


def transfer():
    rng = Random(39)
    q,d = 16,13
    subspaces = list(spaces(q))
    maps = [[rng.randrange(q) for _ in range(4)] for _ in range(d)]
    R = []
    for x in range(q):
        law = [0]*q
        for cols in maps:
            y = 0
            for i,c in enumerate(cols):
                if x>>i&1:
                    y ^= c
            law[y] += 1
        R.append([z*z for z in transform(law)])
    # Mask a fixed exceptional line on each axis. Leave the active sets arbitrary.
    W = [[v if i>1 and j>1 else 0 for j,v in enumerate(row)] for i,row in enumerate(R)]
    count = 0
    for M in (W,list(zip(*W))):
        for _ in range(6):
            active = set(rng.sample(range(2,q),9))
            opposite = set(rng.sample(range(2,q),7))
            head = set(sorted(active,key=lambda x: -sum(M[x]))[:3])
            for B in subspaces:
                tail = (active-head)&B
                assert len(head)*sum(sum(M[x]) for x in tail)<=len(tail)*sum(sum(M[x]) for x in head)
                test = [sum(M[x][y] for x in tail) for y in range(q)]
                assert sum(map(abs,transform(test)))<=2*q*d*d*len(tail)
                for A in subspaces:
                    core = sum(M[x][y] for x in B-active for y in A-opposite)
                    new = sum(M[x][y] for x in tail for y in A-opposite)
                    assert new<=sum(test[y] for y in A)
                    assert core+new==sum(M[x][y] for x in B-head for y in A-opposite)
                    count += 1
    print(f'Checked {count} restricted rectangles with scattered active sets')


if __name__=='__main__':
    schedule()
    transfer()
