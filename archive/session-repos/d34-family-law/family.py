"""Exact integer transfer for word differences. All tuples use the order (A,E)."""
from collections import Counter, defaultdict
from functools import cache
from heapq import heappush, heappop
from itertools import product
from math import comb

import numpy as np

LEFT = (6, 11, 25)
RIGHT = (2, 13, 22)
TOP = (1, 4, 16, 64)


def sigma(x, n, rotations):
    mask = (1 << n) - 1
    result = 0
    for r in rotations:
        r %= n
        result ^= ((x >> r) | (x << (n - r))) & mask
    return result


def ch(e, f, g):
    return (e & f) ^ (~e & g)


def maj(a, b, c):
    return (a & b) ^ (a & c) ^ (b & c)


def step(state, w, k, n):
    a, b, c, d, e, f, g, h = state
    mask = (1 << n) - 1
    t = (h + sigma(e, n, LEFT) + ch(e, f, g) + k + w) & mask
    return ((t + sigma(a, n, RIGHT) + maj(a, b, c)) & mask,
            a, b, c, (d + t) & mask, e, f, g)


def pivots(n, run, rotations):
    """Basis for the free part of Sigma restricted to the affected bits."""
    affected = sigma(run, n, rotations)
    basis = [0] * n
    for i in range(n):
        if run >> i & 1:
            continue
        col = sigma(1 << i, n, rotations) & affected
        while col:
            j = (col & -col).bit_length() - 1
            if not basis[j]:
                basis[j] = col
                break
            col ^= basis[j]
    return affected, basis


class Transfer:
    """LSB-first weighted nondeterministic bit transducer for one summand."""

    def __init__(self, n, b, left):
        assert 0 <= b < n
        self.n, self.b, self.left = n, b, left
        self.edges = [None]  # leaf
        self.total = [1]
        self.bound = [1]
        self.full = [True]
        self._ids = {}
        rotations = LEFT if left else RIGHT
        s = 2 if left else 1
        roots = Counter()
        for length in range(1, n - b + 1):
            end = b + length
            run = ((1 << length) - 1) << b
            affected, basis = pivots(n, run, rotations)
            rank = sum(map(bool, basis))
            for overflow in range(1 + int(end == n)):
                fixed = run if overflow else run ^ (1 << (end - 1))
                sign = sigma(fixed, n, rotations) & affected

                @cache
                def walk(i, signs, carry):
                    if i == n:
                        return 0
                    q = [Counter(), Counter()]
                    digits = (0,)
                    if b <= i < end:
                        if left:
                            digits = (-1, 0, 0, 1)
                        else:
                            digits = (0, -1 if fixed >> i & 1 else 1)
                    for v in ((signs, signs ^ basis[i]) if basis[i] else (signs,)):
                        t = carry + ((affected >> i) & 1) - 2 * ((v >> i) & 1)
                        for h in digits:
                            z = t + h
                            q[z & 1][walk(i+1, v & ~(1 << i), z >> 1)] += 1
                    return self.node(q)

                roots[walk(0, sign, 0)] += 1 << ((1+s)*(n-length) - rank)
                walk.cache_clear()
        self.roots = tuple(roots.items())
        self.den = 1 << ((1+s)*n)
        assert self.mass(self.roots) == self.den
        del self._ids

    def node(self, branches):
        key = tuple(tuple(sorted(v.items())) for v in branches)
        if key not in self._ids:
            self._ids[key] = len(self.edges)
            self.edges.append(key)
            self.total.append(sum(map(self.mass, key)))
            self.bound.append(max(map(self.upper, key)))
            self.full.append(all(any(self.full[i] for i, _ in v) for v in key))
        return self._ids[key]

    def mass(self, v):
        return sum(w*self.total[i] for i, w in v)

    def upper(self, v):
        return sum(w*self.bound[i] for i, w in v)

    def advance(self, v, bit):
        out = defaultdict(int)
        for i, w in v:
            for j, a in self.edges[i][bit]:
                out[j] += w*a
        return tuple(out.items())

    def support(self):
        @cache
        def count(nodes, depth):
            if any(self.full[i] for i in nodes):
                return 1 << depth
            if not nodes:
                return 0
            return sum(count(frozenset(j for i in nodes for j, _ in self.edges[i][bit]),
                             depth-1) for bit in range(2))
        ans = count(frozenset(i for i, _ in self.roots), self.n)
        count.cache_clear()
        return ans

    def ranked(self):
        todo = [(-self.upper(self.roots), 0, 0, self.roots)]
        while todo:
            neg, depth, prefix, v = heappop(todo)
            if -depth == self.n:
                yield -neg, prefix
                continue
            for bit in range(2):
                child = self.advance(v, bit)
                if child:
                    heappush(todo, (-self.upper(child), depth-1, prefix | bit << -depth, child))

    def top(self, k=64):
        from itertools import islice
        return list(islice(self.ranked(), k))

    def counts(self):
        """Dense expansion only for small widths."""
        return [self.count(x) for x in range(1 << self.n)]

    def count(self, x):
        v = self.roots
        for i in range(self.n):
            v = self.advance(v, (x >> i) & 1)
        return self.mass(v)


def stats(top, den, support):
    return dict(support=support, denominator=den,
                counts={str(k): sum(t[0] for t in top[:k]) for k in TOP},
                mass={str(k): sum(t[0] for t in top[:k])/den for k in TOP})


def one_round(n, b, omega=0, k=65536, keep=64):
    """omega here and throughout is the modular offset Omega."""
    u, v = Transfer(n, b, True), Transfer(n, b, False)
    k = min(k, 1 << (2*n))
    # Best-first traversal of sorted rows of the product table.
    iu, iv = u.ranked(), v.ranked()
    lu, lv = [next(iu)], [next(iv)]
    heap = [(-lu[0][0]*lv[0][0], 0, 0)]
    top = []
    mask = (1 << n)-1
    while heap and len(top) < k:
        neg, i, j = heappop(heap)
        e = (omega + lu[i][1]) & mask
        top.append((-neg, (e+lv[j][1]) & mask, e))
        if j == 0:
            row = next(iu, None)
            if row:
                lu.append(row)
                heappush(heap, (-row[0]*lv[0][0], i+1, 0))
        if j+1 == len(lv):
            col = next(iv, None)
            if col:
                lv.append(col)
        if j+1 < len(lv):
            heappush(heap, (-lu[i][0]*lv[j+1][0], i, j+1))
    den = u.den*v.den
    su, sv = u.support(), v.support()
    result = stats(top, den, su*sv)
    result.update(factors=[su, sv], list_size=len(top),
                  list_count=sum(x[0] for x in top), list_mass=sum(x[0] for x in top)/den)
    return result, top[:keep]


def xor_count(u, v, omega, z, shortlist=(), incumbent=0):
    """Sum U(e-Omega)*V(z-2*(z&e)) over e. Track the carry into e."""
    n = u.n
    active = z & ((1 << (n-1))-1)

    @cache
    def project(i, carry, target, selected):
        if not selected:
            return u.total[i]
        return sum(w*project(j, (carry+x) >> 1, target >> 1, selected >> 1)
                   for x, branch in enumerate(u.edges[i])
                   if not ((carry+x) ^ target) & selected & 1
                   for j, w in branch)

    @cache
    def suffix(j, t):
        if not j:
            return 1
        return sum(w*suffix(h, t >> 1) for h, w in v.edges[j][t & 1])

    if shortlist and active.bit_count() > 6:
        # Each listed t selects at most one submask. Bound all other t together.
        bound = u.den*shortlist[-1][0]
        for w, t in shortlist[:-1]:
            sub = ((z-t) % (1 << n)) >> 1
            if not ((z-t) & 1 or sub & ~active):
                bound += (w-shortlist[-1][0])*sum(
                    h*project(i, omega, sub, active) for i, h in u.roots)
        if bound < incumbent:
            project.cache_clear()
            return 0
    total = 0
    sub = active
    while True:
        t = (z-2*sub) % (1 << n)
        left = sum(w*project(i, omega, sub, active) for i, w in u.roots)
        if left:
            total += left*sum(w*suffix(j, t) for j, w in v.roots)
        if sub == 0:
            break
        sub = (sub-1) & active
    project.cache_clear()
    suffix.cache_clear()
    return total


def low_xor(u, v, omega):
    """32-bit low-input-bit shortcut. See the modal XOR lemma."""
    z = sigma(1, 32, RIGHT)
    # Verify the sixteen exceptional atoms and next-largest count.
    peak = 614891469153850710
    expected = sorted(((peak-5592404*h-33554432*(j ^ k),
                        (z-2*((h << 30)+(j << 19)+(k << 10))+d) % (1 << 32))
                       for h, j, k, d in product(range(2), repeat=4)), reverse=True)
    first = v.top(17)
    assert sorted(first[:16], reverse=True) == expected
    assert first[16][0] == 38430716850427222
    for j, length in ((10, 4), (19, 13)):
        _, basis = pivots(32, (1 << length)-1, LEFT)
        assert basis[j-1] and basis[j]
    vals = {x: xor_count(u, v, omega, x) for x in (z, z ^ (1 << 31))}
    best = max(vals.values())
    return dict(modes=[x for x in vals if vals[x] == best],
                count=best, probability=best/(u.den*v.den))


def xor_modes(u, v, omega=0):
    """Certify a finite shortlist by bounding all omitted terms, then sum exactly."""
    assert (u.n, u.b, u.left) == (v.n, v.b, True) and not v.left
    if (u.n, u.b) == (32, 0):
        return low_xor(u, v, omega)
    from itertools import islice
    mask = (1 << u.n)-1
    iu, iv = u.ranked(), v.ranked()
    lu, lv = [], []
    while True:
        lu.extend(islice(iu, max(512, len(lu))))
        lv.extend(islice(iv, max(257, len(lv))))
        c = Counter()
        for (x, a), (y, t) in product(lu, lv[:-1]):
            e = (omega+a) & mask
            c[((e+t) & mask) ^ e] += x*y
        s = sum(x for x, _ in lu)
        bound = (u.den-s)*lv[0][0] + s*lv[-1][0]
        if bound < max(c.values(), default=0):
            break
        if s == u.den and sum(y for y, _ in lv) == v.den:
            for x, a in lu:
                e = (omega+a) & mask
                c[((e+lv[-1][1]) & mask) ^ e] += x*lv[-1][0]
            bound = 0
            break
    best = max(c.values())
    scores = {}
    viable = [z for z, w in c.items() if w+bound >= best]
    for z in sorted(viable, key=lambda z: (z.bit_count(), -c[z])):
        if c[z]+bound < best:
            continue
        scores[z] = xor_count(u, v, omega, z, lv[:33], best) if bound else c[z]
        best = max(scores[z], best)
    return dict(modes=sorted(z for z, val in scores.items() if val == best),
                count=best, probability=best/(u.den*v.den))


def brute_first(n, b, omega=0):
    """Exhaustive paired steps with multiplicities for the untouched input bits."""
    size, alpha = 1 << n, 1 << b
    mask = size-1
    hist = np.zeros((2, size), dtype=np.int64)
    words = np.arange(size, dtype=np.int64)
    changed = (words+alpha) & mask
    for run in np.unique(words ^ changed):
        ids = words[(words ^ changed) == run]
        aux = words[(words & ~int(run)) == 0]
        weight = (size//len(aux))**2
        # x and y are aligned only to evaluate both independent histograms at once.
        batch = max(1, (1 << 18)//(len(ids)*len(aux)))
        for i in range(0, len(aux), batch):
            x = ids[:, None, None]
            z = (x+alpha) & mask
            f = aux[None, :, None]
            g = aux[None, None, i:i+batch]
            old = step((x, f, g, 0, x, f, g, 0), 0, 17, n)
            new = step((z, f, g, 0, z, f, g, 0), omega, 17, n)
            d = [(j-h) & mask for j, h in zip(new, old)]
            assert all(np.all(d[j] == target) for j, target in
                       zip((1, 2, 3, 5, 6, 7), (alpha, 0, 0, alpha, 0, 0)))
            hist[0] += weight*np.bincount(d[4].ravel(), minlength=size)
            hist[1] += weight*np.bincount(((d[0]-d[4]) & mask).ravel(), minlength=size)
    assert np.all(hist.sum(axis=1) == size**3)
    return hist


def validate_first(n, b, omega):
    u, v = Transfer(n, b, True), Transfer(n, b, False)
    l, r = brute_first(n, b, omega)
    size = 1 << n
    assert np.array_equal(l, np.roll(u.counts(), omega))
    assert np.array_equal(r, np.array(v.counts())*size)
    # The Cartesian product gives all size**6 tuples, even above int64.
    if n <= 10:
        joint = l[:, None]*r[None, :]
        assert joint.sum() == size**6
        exact, top = one_round(n, b, omega, 64)
        assert np.count_nonzero(joint) == exact['support']
        biggest = np.sort(joint.ravel())[-64:][::-1]
        assert list(biggest[biggest > 0]) == [w*size for w, _, _ in top]
        e, t = np.ogrid[:size, :size]
        z = np.zeros(size, dtype=np.int64)
        np.add.at(z, ((e+t) % size) ^ e, joint)
        modes = xor_modes(u, v, omega)
        assert modes['count']*size == z.max()
        assert modes['modes'] == np.flatnonzero(z == z.max()).tolist()
    return int(np.count_nonzero(l)*np.count_nonzero(r))


def _interval(lo, end):
    """Disjoint aligned binary blocks [start,start+2**d)."""
    while lo < end:
        width = (end-lo).bit_length()-1
        if lo:
            width = min(width, (lo & -lo).bit_length()-1)
        yield lo, width
        lo += 1 << width


def _sum_masks(size, offsets, masks, weights):
    """Add uniform subset sums, eliminating one bit of the mask at a time."""
    rows, ids = np.unique(masks, return_inverse=True)
    tab = np.bincount((ids.reshape(masks.shape)*size + offsets).ravel(),
                      weights=weights.ravel(), minlength=len(rows)*size)
    # All partial counts are nonnegative integers <= 2**(4*n), n<=12 here.
    tab = tab.reshape(-1, size).astype(np.int64)
    while rows[-1]:
        bit = 1 << (int(rows[-1]).bit_length()-1)
        pos = rows.searchsorted(bit)
        out, idx = np.unique(np.concatenate([rows[:pos], rows[pos:]-bit]),
                             return_inverse=True)
        t = np.zeros((len(out), size), dtype=np.int64)
        t[idx[:pos]] = tab[:pos]
        t[idx[pos:]] += tab[pos:] + np.roll(tab[pos:], bit, axis=1)
        rows, tab = out, t
    return tab[0]


def left_two(n, b, omega):
    """Count (E1,E2) over x,f,g,u where u is the new base e."""
    size, alpha = 1 << n, 1 << b
    mask = size-1
    u = np.arange(size, dtype=np.int64)
    sig = sigma(u, n, LEFT)
    blocks = defaultdict(list)
    for x in range(size):
        xp = (x+alpha) & mask
        run = x ^ xp
        length = run.bit_count()
        limit = 1 << length
        flip = (x & run) >> b
        # On the run, d = (F xor flip) - (G xor flip).
        for d in range(1-limit, limit):
            e = (omega + int(sig[xp]-sig[x]) + d*alpha) & mask
            for lo, width in _interval(max(0, d), min(limit, limit+d)):
                free = (mask ^ run) | (((1 << width)-1) << b)
                f0 = ((lo ^ flip) << b) & ~free
                blocks[e].append((x, xp, f0, free, n-length, n-length+width))
    pop = np.array([i.bit_count() for i in range(size)])
    out = np.zeros((size, size), dtype=np.int64)
    for e, configs in blocks.items():
        up = (u+e) & mask
        # For a free bit of f, the coefficient is u_i-u'_i.
        for j in range(0, len(configs), 256):
            x, xp, f0, free, unused, nf = np.array(configs[j:j+256]).T[:, :, None]
            variable = free & (u ^ up)
            offset = (sig[up]-sig + ch(up, xp, f0)-ch(u, x, f0)
                      - (variable & up)) & mask
            weights = 1 << (unused+nf-pop[variable])
            out[e] += _sum_masks(size, offset, variable, weights)
    assert out.sum() == size**4
    return out


def right_slabs(n, b, es):
    """Count T2 over y,B,C,v for each fixed E1. Optionally keep A1 as well."""
    size, alpha = 1 << n, 1 << b
    mask = size-1
    v = np.arange(size, dtype=np.int64)
    sig = sigma(v, n, RIGHT)
    pop = np.array([i.bit_count() for i in range(size)])
    hist = {}
    # For fixed y, B xor C is independent of B. Group y by the flipped digits.
    groups = defaultdict(list)
    for y in range(size):
        yp = (y+alpha) & mask
        run = y ^ yp
        groups[run, y & run].append(sig[yp]-sig[y])
    for (run, y), shifts in groups.items():
        # T1's majority part is subset-y with subset contained in run.
        sub = v[v & ~run == 0]
        t1 = np.bincount(((np.array(shifts)[:, None]+sub-y) & mask).ravel(),
                         minlength=size) * (size//len(sub))
        hist[run, y] = t1
    for a in v:
        target = np.zeros((len(es), size), dtype=np.int64)
        for (run, y), t1 in hist.items():
            m = t1[(a-es) & mask]
            if not m.any():
                continue
            vp = (v+a) & mask
            # Outside run y can be set to zero, since B is fair.
            before, after = v ^ y, vp ^ (y ^ run)
            variable = before ^ after
            offset = (sig[vp]-sig + (vp & (y ^ run)) - (v & y)
                      - (variable & before)) & mask
            row = _sum_masks(size, offset, variable, 1 << (n-pop[variable]))
            nz = np.flatnonzero(m)
            if len(nz) < size//4:
                target[nz] += m[nz, None]*row
            else:
                target += m[:, None]*row
        yield target


def two_round(n, b, omega=0, full=False):
    """Exact reduced-width pair law. With full=True also count whole vectors."""
    assert 1 <= n <= 12
    size = 1 << n
    left = left_two(n, b, omega)
    es = np.flatnonzero(left.sum(axis=1))
    left = left[es]
    right = np.zeros_like(left)
    largest = np.zeros((len(es), 64), dtype=np.int64)
    nz = np.zeros(len(es), dtype=np.int64)
    for slab in right_slabs(n, b, es):
        right += slab
        if full:
            nz += np.count_nonzero(slab, axis=1)
            largest = np.partition(np.hstack([largest, slab]), -64, axis=1)[:, -64:]
    assert np.all(right.sum(axis=1) == size**4)
    ans = {}
    if full:
        support = int(nz @ np.count_nonzero(left, axis=1))
        best = []
        for row, slab in zip(left, largest):
            x = sorted(map(int, row), reverse=True)[:64]
            y = list(map(int, slab))
            best = sorted(best + [(a*t,) for a in x for t in y], reverse=True)[:64]
        ans['vector'] = stats(best, size**8, support)
    # Split into limbs when an int64 may overflow.
    if n <= 7:
        joint = left.T @ right
    else:
        joint = np.zeros((size, size), dtype=object)
        width = (62-n)//2
        for i in range(0, 4*n+1, width):
            a = (left >> i) & ((1 << width)-1)
            if not a.any():
                continue
            for j in range(0, 4*n+1, width):
                c = (right >> j) & ((1 << width)-1)
                if c.any():
                    joint += (a.T @ c).astype(object) * (1 << (i+j))
    assert joint.sum() == size**8
    indices = np.argpartition(joint.ravel(), -min(64, size**2))[-64:]
    top = sorted(((int(joint.flat[i]), int((i//size+i%size) % size), int(i//size))
                  for i in indices), reverse=True)
    ans['pair'] = stats(top, size**8, int(np.count_nonzero(joint)))
    ans['mode'] = top[0][1:]
    return ans


@cache
def weak_mass(n, delta, blocked, rotations, target):
    """Count fresh words with rank below target (upper bound)."""
    mask = (1 << n)-1
    cols = [sigma(1 << j, n, rotations) for j in range(n)]

    def visit(i, d, flips):
        if flips.bit_count() >= 15:
            return 1 << (n-i)
        if i == n or d == 0:
            affected = sigma(flips, n, rotations) & (mask >> 1)
            basis = {}
            free = mask & ~(blocked | flips)
            while free:
                col = cols[(free & -free).bit_length()-1] & affected
                free &= free-1
                while col:
                    pivot = col & -col
                    if pivot not in basis:
                        basis[pivot] = col
                        break
                    col ^= basis[pivot]
                if len(basis) >= target:
                    return 0
            return 1 << (n-i)
        if not d & 1:
            return 2*visit(i+1, d >> 1, flips)
        new = flips | (1 << i)
        return (visit(i+1, d >> 1, new) +
                visit(i+1, ((d+1) >> 1) % (1 << (n-i-1)), new))
    return visit(0, delta, 0)


def list_certificate(b, top):
    """Upper bound on mass of any 65536 full vectors at D=1, n=32, Omega=0."""
    assert b in (0, 31) and len(top) == (256 if b else 65536)
    blocked = 1 << 31 if b else 63
    bad = 0 if b else (2 << (160-6))
    price = top[0][0] >> 11 if b else top[-1][0]
    bound = (bad + 65536*price) << 64
    for i, (w, a, e) in enumerate(top):
        cost = max(w-price, 0) << 64
        if i < 384:
            good_e = (1 << 32) - weak_mass(32, e, blocked, LEFT, 3)
            good_a = (1 << 32) - weak_mass(32, a, blocked, RIGHT, 8)
            # Good part has individual atom cap w/2**11.
            lost = w*((1 << 64)-good_a*good_e)
            cost = min(cost, lost + (max(0, w - (price << 11)) << 64))
        bound += cost
    return dict(numerator=bound, denominator=1 << 224, upper=bound/2**224)


def selection(n, peak_count, den, q=1):
    """Return exact success as 1-(miss/size)**q, leaving q symbolic if desired."""
    size = 1 << n
    weights = {}
    for t in (0, 1, 2, 4):
        good = sum(comb(n, i) for i in range(t+1))
        weights[str(t)] = dict(good=good, miss=size-good, mean=size/good)
    return dict(size=size, q=q, weight=weights, thresholds={
        str(k): int(q > 0 and (peak_count << k) >= den) for k in (4, 8)})


def _sample_stats(keys):
    """Observed frequencies and one-sided binomial bounds for population top sets."""
    from math import log, sqrt
    n = len(keys)
    if keys.ndim > 1:
        keys = np.ascontiguousarray(keys).view('V'+str(keys.shape[1]*keys.itemsize)).ravel()
    freq = np.unique(keys, return_counts=True)[1]
    largest = np.sort(freq)[::-1]
    out = dict(observed=len(freq), hits={}, upper={})
    for k in (*TOP, 65536):
        hits = int(largest[:k].sum())
        out['hits'][str(k)] = hits
        # exp(-(Np-hits)^2/(2Np)) = 10**-6
        l = log(1e6)
        out['upper'][str(k)] = min(1, (hits+l+sqrt(l*l+2*l*hits))/n)
    return out


def sample(b, top, seed=20261216, count=1 << 21, omega=0):
    """Direct paired rounds. Same base draws for both b values."""
    from math import sqrt
    from arxref import K
    rng = np.random.default_rng(seed)
    old = tuple(rng.integers(0, 1 << 32, (8, count), dtype=np.uint32))
    new = tuple(x+np.uint32(1 << b) if j in (0, 4) else x for j, x in enumerate(old))
    result = dict(seed=seed, count=count, first={}, vectors={})
    for d in range(7):
        old = step(old, 0, K[d], 32)
        new = step(new, omega if not d else 0, K[d], 32)
        delta = [x-y for x, y in zip(new, old)]
        pair = (delta[0].astype(np.uint64) << 32) | delta[4]
        if d == 0:
            ids, freq = np.unique(pair, return_counts=True)
            keys = np.array([(a << 32) | e for _, a, e in top], dtype=np.uint64)
            idx = np.searchsorted(ids, keys)
            idx = np.minimum(idx, len(ids)-1)
            hits = np.where(ids[idx] == keys, freq[idx], 0)
            for k in (*TOP, 65536):
                p = sum(w for w, _, _ in top[:k])/2**160
                observed = int(hits[:k].sum())
                se = sqrt(p*(1-p)/count)
                z = (observed/count-p)/se if se else 0
                assert se or observed == p*count
                result['first'][str(k)] = dict(hits=observed, estimate=observed/count,
                                               se=se, z=z)
        else:
            if d == 1:
                result['pair2'] = _sample_stats(pair)
            v = np.column_stack(delta)
            result['vectors'][str(d)] = _sample_stats(v)
    return result


def case(n, b, omega=0):
    ans, top = one_round(n, b, omega, keep=65536)
    ans['mode'] = top[0][1:]
    ans['xor'] = xor_modes(Transfer(n, b, True), Transfer(n, b, False), omega)
    if n == 32:
        assert omega == 0
        ans['horizon'] = list_certificate(b, top)
        ans['selection'] = selection(n, top[0][0], ans['denominator'])
        ans['mc'] = sample(b, top)
    return ans


def direct_two(n, b, omega=0):
    """Unrestricted integer definition for tiny cross-checks, exponential cost."""
    size, alpha = 1 << n, 1 << b
    words = range(size)
    left = defaultdict(Counter)
    pair = Counter()
    best = []
    support = 0
    for x, f, g, u in product(words, repeat=4):
        xp = (x+alpha) % size
        e = (omega+sigma(xp, n, LEFT)-sigma(x, n, LEFT)+ch(xp, f, g)-ch(x, f, g)) % size
        up = (u+e) % size
        p = (sigma(up, n, LEFT)-sigma(u, n, LEFT)+ch(up, xp, f)-ch(u, x, f)) % size
        left[e][p] += 1
    for e, row in left.items():
        right = Counter()
        for y, j, c, v in product(words, repeat=4):
            yp = (y+alpha) % size
            a = (e+sigma(yp, n, RIGHT)-sigma(y, n, RIGHT)+maj(yp, j, c)-maj(y, j, c)) % size
            vp = (v+a) % size
            t = (sigma(vp, n, RIGHT)-sigma(v, n, RIGHT)+maj(vp, yp, j)-maj(v, y, j)) % size
            right[a, t] += 1
        support += len(row)*len(right)
        for (p, x), ((_, t), w) in product(row.items(), right.items()):
            pair[(p+t) % size, p] += x*w
        best = sorted(best + [(x*w,) for x, w in product(row.values(), right.values())],
                      reverse=True)[:64]
    return dict(vector=stats(best, size**8, support),
                pair=stats([(w,) for _, w in pair.most_common(64)], size**8, len(pair)))


def checks():
    from arxref import rounds, K
    state = list(range(8))
    for i in range(7):
        assert list(step(state, i, K[i], 32)) == rounds(list(range(8)), list(range(16)), i+1)
        state = step(state, i, K[i], 32)
    for n in (2, 3):
        for b in range(n):
            for omega in (0, 3):
                ref = direct_two(n, b, omega)
                got = two_round(n, b, omega, True)
                assert all(ref[k] == got[k] for k in ref)
    out = {}
    for n in range(6, 13):
        out[str(n)] = [validate_first(n, b, 17) for b in range(n)]
    return out


def check_construction(n, omega):
    """Realize arbitrary new pairs with odd first E, using two actual steps."""
    size = 1 << n
    x = y = size-1
    for e, p, t in product((1, 3, size-1), (0, 3, size-1), (0, 3, size-1)):
        u = (size-1-e)//2
        f = u ^ ((sigma(u+e, n, LEFT)-sigma(u, n, LEFT)-p) % size)
        g = (e-omega+sigma(x, n, LEFT)+f) % size
        b = -t % size
        c = b ^ ((e-sigma(y, n, RIGHT)) % size)
        h = (-sigma(y, n, RIGHT)-maj(y, b, c)-sigma(x, n, LEFT)-f) % size
        d = (u-h-sigma(x, n, LEFT)-f) % size
        old = step((y, b, c, d, x, f, g, h), 0, 0, n)
        new = step((0, b, c, d, 0, f, g, h), omega, 0, n)
        assert old[4] == u and old[0] == new[0] == 0
        diff = [(a-b) % size for a, b in zip(step(new, 0, 0, n), step(old, 0, 0, n))]
        assert diff == [(p+t) % size, 0, 1, 0, p, e, 1, 0]


def support32():
    """Constructive support certificates at zero offset, Corollary 7.1."""
    for n in (*range(6, 13), 32):
        for offset in (0, 17):
            check_construction(n, offset)
    size = 1 << 32
    _, high = one_round(32, 31, k=256, keep=256)
    mask = size-64
    assert len(high) == 256
    for _, a, e in high:
        for d in (a, e):
            z = ((mask-d) % size)//2
            assert z ^ ((z+d) % size) == mask
    return {
        '32,0': dict(pair_exact=size**2, vector_lower=size**3//2),
        '32,31': dict(pair_lower=1 << 50, vector_lower=len(high) << 50),
    }


def build():
    result = dict(omega=0, checks_omega17=checks(), first={}, second={})
    for n in (6, 8, 10, 32):
        for b in (0, n-1):
            key = f'{n},{b}'
            print('Computing', key, flush=True)
            result['first'][key] = case(n, b)
            if n < 32:
                result['second'][key] = two_round(n, b, full=True)
    result['support32'] = support32()
    return result


if __name__ == '__main__':
    import json
    data = build()
    with open('results.json', 'w') as stream:
        json.dump(data, stream, indent=2)
        stream.write('\n')
