"""Exact exponent and finite list checks for theory/CONDITIONAL_LISTS.md."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from random import Random


def margins():
    w, r, j = map(F, ('3.5008', '1.56155', '1.96'))
    loss = F('.180')
    assert 2*j-w-F('.21') > loss and j < 2
    for b in (F(0), F('.2')):
        c = (w-r*(F('.9152')-b))/2-F('.4928')-b
        n = F('2.022')-F('.105')*b
        assert (w+c)/2 < n
        k = F('1.603')-F('1.27')*b
        small = F('.395')+F('.27')*b
        width = F('.629')-F('.375')*b
        assert 2*(b+F('.4992'))+r*k > w
        assert k+small+b+F('.0016') < 2
        assert n-1-small < width
        i = F('.558')-b/4
        g = F('.448')+b/4
        assert F('1.4976')-i-F('.4928') <= g
        assert F('1.4976')-i-F('.0128') <= 2*F('.4928')
        assert F('.5264')+g < F('.975')+b/4
        assert 2*(b+F('.992'))+r*(F('.9722')-5*b/4) > w
        cap = F('.939')+b/4
        assert i+cap < F('1.4976')
        total = 2*width+F('.501')
        assert total < (w+1)/2
        assert total-cap+loss+b-1 == 0


def trial(rng):
    # Distinct linear maps on a larger domain, restricted to a prefix subspace.
    m = 2**rng.randrange(2, 5)
    index = 2**rng.randrange(3)
    d = rng.randrange(8, 32)
    cols = rng.sample(range((m*index)**5), d)
    def evaluate(x, c):
        z = 0
        while x:
            if x & 1:
                z ^= c & 31
            x >>= 1
            c >>= 5
        return z
    rows = [[evaluate(x,c) for c in cols] for x in range(m*index)]
    agree = max(sum(row[i]==row[j] for row in rows)
                for i in range(d) for j in range(i))
    y = rng.randrange(1,m)
    labels = [a & 3 for a in rows[y]]
    cap = rng.randrange(1,d+1)
    counts = Counter(labels)
    allowed = {z for z in counts if counts[z] <= cap}
    limit, size = rng.randrange(1,9), rng.randrange(1,5)
    lists = []
    for row in rows[:m]:
        groups = defaultdict(set)
        for a in row:
            groups[a & 7].add(a)
        keys = [a for a in groups if len(groups[a]) <= size]
        rng.shuffle(keys)
        lists.append({a:groups[a] for a in keys[:limit]})
    success = energy = 0
    for x in range(m):
        guesses = set()
        for a, lifts in lists[x].items():
            for b in lists[x^y]:
                z = (a^b)&3
                if z in allowed:
                    guesses.update((z,u) for u in lifts)
        assert len(guesses) <= limit**2*size
        joint = Counter((z,u) for z,u in zip(labels,rows[x]) if z in allowed)
        success += sum(joint[g] for g in guesses)
        energy += sum(t*t for t in joint.values())
        for z,u,v in zip(labels,rows[x],rows[x^y]):
            if z in allowed and (u&7) in lists[x] and (v&7) in lists[x^y]:
                assert (z,u) in guesses
    assert success**2 <= m*limit**2*size*energy
    assert energy <= m*d + agree*cap*d
    return success


if __name__ == '__main__':
    margins()
    rng = Random(2813)
    hits = sum(trial(rng) for _ in range(600))
    assert hits > 0
    print(f'Conditional lists: exact margins, 600 binary families, {hits} successful predictions')
