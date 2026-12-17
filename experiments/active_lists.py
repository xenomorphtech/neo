"""Exact width and conditional neighborhood checks for Active Lists."""
from collections import Counter
from fractions import Fraction as F
from random import Random


def margins():
    w, r = F('3.5008'), F('1.56155')
    assert F('.9758') == F('.5264') + F('.4494')
    for b in (F(0), F('.2')):
        assert 2*(b+F('.992')) + r*(F('.9714')-F('1.28')*b) > w
        total = (w-r*(F('.9152')-b))/2-b
        assert total-F('.992') < F('.044')
        for c in (F('.4992'), max(F('.4992'), total-F('.4928'))):
            u = (w+c)/2
            v = (w+total-c)/2-c
            m = w-2*c-F('.4494')-F('.28')*b-v
            assert v < F('1.51952') and 2*u+v < F('5.51952')
            parent = 2*(u-1)+v-F('1.9984')
            child = parent+v-F('1.9984')
            assert F('2.2504')-parent > F('.729')
            assert F('2.2504')-child > F('1.208')
            assert parent+m-F('1.4976') <= F('.557')-F('.28')*b
            assert child+m-F('1.4976') < F('.079')-F('.28')*b
        drop = F('.443')-F('.72')*b
        assert drop >= F('.299') and drop+b-1 == -F('.557')+F('.28')*b
        assert w-2*F('1.996')+F('.044')+drop < 0


def trial(rng):
    # For arbitrary partitions the list lemma only needs bounded label sizes.
    d, m = 256, rng.randrange(2, 19)
    labels = [rng.randrange(4) for _ in range(d)]
    cap = max(Counter(labels).values())
    rows = [[(z, rng.randrange(3)) for z in labels] for _ in range(m)]
    lists = [set(rng.sample(list(dict.fromkeys(row)), 8)) for row in rows]
    # Suppress a few entries to test that unsuccessful predictions are allowed.
    n = max(map(len, lists))
    threshold = F(d, 4*n)
    good = [0]*d
    missed = 0
    for row, guesses in zip(rows, lists):
        freq = Counter(row)
        for i, pair in enumerate(row):
            if pair not in guesses:
                missed += 1
            elif freq[pair] >= threshold:
                good[i] += 1
    assert sum(good) >= m*d-missed-m*n*threshold
    tested = 0
    for i, hits in enumerate(good):
        if 2*hits < m:
            continue
        matches = [sum(row[i] == row[j] for row in rows)
                   for j in range(d) if labels[i] == labels[j]]
        assert sum(matches) >= m*threshold/2
        assert sum(4*cap*k >= m*threshold for k in matches) >= threshold/4
        tested += 1
    return tested


if __name__ == '__main__':
    margins()
    rng = Random(443)
    count = sum(trial(rng) for _ in range(100))
    assert count > 10000
    print(f'Active lists: rational margins and {count} conditional neighborhoods checked')
