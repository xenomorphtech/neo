"""Check two-target selection and the wide-row rank saving."""
from itertools import combinations
from math import comb
import numpy as np
from sparse_localization import projection


def trial(seed):
    rng = np.random.default_rng(seed)
    a, b, budget = 8, 14, 4
    late = np.repeat(np.arange(64), 5)
    labels = np.r_[late, np.full(120, -1)]
    n = len(labels)
    early = np.zeros((b, n))
    wide = np.zeros((64, n))
    owners = []
    for j, label in enumerate(labels):
        first = rng.choice(a, 2, replace=False)
        owners.append(first)
        extra = rng.choice(np.arange(a,b), 1 if label>=0 else 2, replace=False)
        for i in np.r_[first,extra]:
            early[i,j] = rng.choice([-1,1])*rng.uniform(.3,2)
        if label>=0:
            wide[label,j] = rng.choice([-1,1])*rng.uniform(.3,2)
    items = [((j,),set(owners[j])) for j in np.flatnonzero(labels<0)]
    for label in range(len(wide)):
        js = np.flatnonzero(labels==label)
        for i,j in zip(js[::2],js[1::2]):
            items.append(((i,j),{owners[i][0],owners[j][0]}))
    count = sum(len(js) for js,_ in items)
    assert count == n-len(wide)
    total = 0
    best = []
    for picked in combinations(range(a),budget):
        chosen = set(picked)
        keep = [j for js,targets in items if targets<=chosen for j in js]
        total += len(keep)
        if len(keep)>len(best):
            best,rows = keep,list(chosen)
    assert total == sum(len(js)*comb(a-len(t),budget-len(t)) for js,t in items)
    assert len(best)*a*(a-1) >= count*budget*(budget-1)
    h = len(best)
    v = early[:,best]
    removed = v[rows].copy()
    v[rows] = 0
    assert np.max(np.count_nonzero(v,axis=0)) <= 2
    w = wide[:,best]
    assert np.linalg.matrix_rank(w)<=h//2
    b0 = np.eye(h)-projection(v)
    assert np.linalg.norm(abs(b0),2) <= 1+6*np.log(2*b+1)
    gram = w.T@w / np.linalg.norm(w.T@w,1)
    c = b0@gram@b0
    assert np.linalg.norm(b0@gram-gram@b0)>1e-5
    p = np.eye(h)
    k = 1
    for _ in range(1+seed%3):
        p = 3*p-4*c@p@p@p
        k *= 3
    test = b0@(p/k)@(p/k)
    tail = rng.normal(size=(h,2))@rng.normal(size=(2,h))+rng.normal(size=(h,budget))@removed
    t = test@(np.eye(h)-projection(tail@test))
    assert np.trace(t) >= h/2-b-budget-2-1e-8
    assert np.linalg.norm(tail@t)<1e-7 and np.linalg.norm(v@t)<1e-7
    assert np.linalg.norm(t.T@gram@t,2)*k*k <= 1+1e-7


def packed(seed):
    rng = np.random.default_rng(seed)
    # Three early entries and two late entries. Each late row pair occurs three times.
    labels = np.repeat(np.arange(90),3)
    n = len(labels)
    early = np.zeros((14,n))
    late = np.zeros((180,n))
    targets = []
    for j,label in enumerate(labels):
        x,y = rng.choice(8,2,replace=False)
        targets.append((x,y))
        early[[x,y,rng.integers(8,14)],j] = 1
        late[[2*label,2*label+1],j] = rng.uniform(.1,2,2)
    for size in (2,3):
        items = []
        for start in range(0,n,3):
            js = list(range(start,start+size))
            targets0 = {i for j in js for i in targets[j][:(2 if size==2 else 1)]}
            items.append((js,targets0))
        counts = []
        for pick in combinations(range(8),4):
            chosen = set(pick)
            cols = [j for js,ts in items if ts<=chosen for j in js]
            counts.append(len(cols))
        assert sum(counts)==sum(size*comb(8-len(ts),4-len(ts)) for _,ts in items)
        pick = list(combinations(range(8),4))[int(np.argmax(counts))]
        cols = [j for js,ts in items if ts<=set(pick) for j in js]
        first = early[:,cols].copy()
        first[list(pick)] = 0
        if size==2:
            first = np.vstack((first,late[::2,cols]))
            rest = late[1::2,cols]
        else:
            rest = late[:,cols]
        assert np.count_nonzero(first,axis=0).max()<=2
        assert size*np.linalg.matrix_rank(rest) <= (size-1)*len(cols)


if __name__ == '__main__':
    for seed in range(48):
        trial(seed)
        packed(seed)
    print('48 four-entry systems, 10080 subset counts, paired filters and five-entry triples passed')
