"""Exact small checks. Run with Python 3.10+ from any directory."""
from itertools import combinations, product, permutations
from collections import Counter


def envelope(h, b, t):
    """Worst minimum number of changed rows for a fixed Bayes mistake count."""
    costs = []
    for j in range(h + 1):
        if (t + j*b) % 2:
            continue
        a, c = (t + j*b)//2, (t - j*b)//2
        if not (0 <= c <= (h-j)*(b//2) and a <= (h+j)*(b//2)):
            continue
        u, r = divmod(a, h+j)
        costs.append(2*(a - j*u - min(j, r)))
    return max(costs, default=None)


def check_binary(h, b):
    n = 2*h*b
    labels = list(combinations(range(2*h), h))
    maxima = {}
    count = 0
    for ones in product(range(b+1), repeat=2*h):
        if sum(ones) != n//2:
            continue
        count += 1
        t = sum(min(x, b-x) for x in ones)
        cost = min(2*(n//2 - sum(ones[i] for i in s)) for s in labels)
        assert t <= cost and cost*(n+2*t) <= 2*n*t
        maxima[t] = max(cost, maxima.get(t, 0))
    for t in range(n//2+1):
        assert envelope(h, b, t) == maxima.get(t)
    print(f"{2*h} outputs x {b} rows: {count} tables, all error levels verified")


def direct_edits(k, q, b):
    # Fixed target order. Enumerate actual output assignments and all exact repairs.
    target = [i for i in range(k) for _ in range(q*b//k)]
    tables = set(permutations([i for i in range(q) for _ in range(b)]))
    exact = [z for z in tables if len(set(zip(target, z))) == q]
    decoders = [d for d in product(range(k), repeat=q)
                if all(d.count(i) == q//k for i in range(k))]
    def distance(y, z, weighted):
        return sum((i^j).bit_count() if weighted else int(i != j) for i,j in zip(y,z))
    for y in tables:
        counts = Counter(zip(target, y))
        t = q*b - sum(max(counts[i,j] for i in range(k)) for j in range(q))
        cost = min(sum(i != d[j] for i,j in zip(target,y)) for d in decoders)
        assert cost == min(distance(y,z,False) for z in exact)
        assert t <= cost <= 2*t
        if k == 2:
            def transport(d):
                left = [j for i,j in zip(target,y) if i == 0 and d[j] == 1]
                right = [j for i,j in zip(target,y) if i == 1 and d[j] == 0]
                return 2*min(distance(left,p,True) for p in permutations(right))
            assert min(map(transport,decoders)) == min(distance(y,z,True) for z in exact)
    print(f"{k} labels, {q} outputs x {b} rows: {len(tables)} assignments checked directly")


def check_pairing():
    from functools import lru_cache

    @lru_cache(None)
    def pairing(words):
        if not words:
            return 0
        return min((words[0]^words[j]).bit_count() +
                   pairing(words[1:j]+words[j+1:]) for j in range(1,len(words)))

    @lru_cache(None)
    def assignment(left, right):
        if not left:
            return 0
        return min((left[0]^v).bit_count() +
                   assignment(left[1:],right[:j]+right[j+1:])
                   for j,v in enumerate(right))

    def cost(ones, b):
        def fixed(zeros):
            left = tuple(i for i,n in enumerate(ones) if i not in zeros for _ in range(b-n))
            right = tuple(i for i,n in enumerate(ones) if i in zeros for _ in range(n))
            return 2*assignment(left,right)
        return min(fixed(z) for z in combinations(range(8),4))

    count = 0
    for ones in product(range(3), repeat=8):
        if sum(ones) == 8:
            ambiguous = tuple(i for i,n in enumerate(ones) if n == 1)
            assert cost(ones,2) == 2*pairing(ambiguous)
            count += 1
    assert cost((1,1,0,0,4,4,3,3),4) == 8
    print(f"3-bit cube: {count} pairing identities and multiplicity-four counterexample checked")


if __name__ == "__main__":
    for h,b in [(1,4),(2,4),(2,8),(3,3),(4,2),(4,4)]:
        check_binary(h,b)
    direct_edits(2,4,2)
    direct_edits(4,4,2)
    check_pairing()
