"""Check the list and spectral bounds on the same finite joint collision statistic."""
from collections import Counter
from fractions import Fraction as F
from random import Random
import numpy as np


def margins():
    w, r, c, v, h, k = map(F, ('3.5008','1.56155','.4992','1.4976','1.9984','.5056'))
    assert 2*w/(1+w) == F(4376,2813)
    assert 2*F('.992')+r*(v-k) > w
    assert w-2*c-v-c == k
    assert 3*w-3*c-2*v-2-2*h == F('.0128')
    assert F('.2')-F('1.4208')+v-c < -F('.0128')
    assert F('1.984')+r*F('.972') > w
    assert v > 1 and F('.972') < F('1.4208')


def check(rng):
    m = 1 << rng.randrange(2, 6)
    d = rng.randrange(12, 55)
    rows = np.zeros((m, d), dtype=np.int64)
    for x in range(1, m):
        bit = x & -x
        if bit == x:
            rows[x] = [rng.randrange(16) for _ in range(d)]
        else:
            rows[x] = rows[x ^ bit] ^ rows[bit]
    y = rng.randrange(1, m)
    labels = rows[y] & 7
    freq = Counter(labels)
    cap = rng.randrange(1, max(freq.values())+1)
    light = np.array([freq[z] <= cap for z in labels])
    j = rng.randrange(1, 17)
    lists = [set(a for a,_ in Counter(row).most_common(j)) for row in rows]
    equal = (labels[:,None] == labels) & light[:,None]
    gram = np.zeros((d,d), dtype=np.int64)
    hits = energy = 0
    for x, row in enumerate(rows):
        gram += row[:,None] == row
        counts = Counter((a,z) for a,z,l in zip(row,labels,light) if l)
        guesses = {(a,(a^b)&7) for a in lists[x] for b in lists[x^y]}
        successes = sum(counts[q] for q in guesses)
        assert successes >= sum(l and a in lists[x] and b in lists[x^y]
                                for a,b,l in zip(row,rows[x^y],light))
        hits += successes
        energy += sum(t*t for t in counts.values())
    assert hits**2 <= m*j*j*energy
    assert energy == int((equal*gram).sum())
    # G=gram/(md), H=equal/cap. Compare the two sides after a spectral cut.
    G, H = gram/(m*d), equal/cap
    eig = np.linalg.eigvalsh(G)
    cut = eig[rng.randrange(d)]
    captured = np.trace(H@G)
    assert abs(captured-energy/(m*d*cap)) < 1e-10
    assert captured <= cut*d/cap + np.maximum(eig-cut,0).sum() + 1e-10
    assert np.linalg.eigvalsh(H)[-1] <= 1+1e-10
    return hits > 0


if __name__ == '__main__':
    margins()
    rng = Random(4376)
    nonzero = sum(check(rng) for _ in range(600))
    assert nonzero > 300
    print(f'List spectrum: rational endpoint, 600 finite trace tests ({nonzero} nonzero successes)')
