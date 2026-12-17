"""Factor the three-round distribution at its two observed middle offsets."""
from exact_law import (ARX, SCALES, RESULTS, base_block, compress_batch,
                       conditions, eliminate, exhaustive4, read4, sigma, span, summary, units)
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import product
from pathlib import Path
import numpy as np


def paths(A, delta):
    """Yield (XOR change, forced low bits of x) for all x -> x+delta paths.

    Each path has probability 2^(-number of changed bits below the top).
    """
    def visit(bit, carry, beta, fixed):
        d = int(bool(delta & bit))
        if bit == A.top:
            yield beta | ((carry ^ d) * bit), fixed
        elif carry == d:
            yield from visit(bit << 1, d, beta, fixed)
        else:
            yield from visit(bit << 1, 0, beta | bit, fixed)
            yield from visit(bit << 1, 1, beta | bit, fixed | bit)
    yield from visit(1, 0, 0, 0)


def check_paths(A):
    for d in range(A.mask+1):
        law = Counter()
        for beta, fixed in paths(A, d):
            m = beta & (A.top-1)
            assert not fixed & ~m and beta not in law
            law[beta] = 1 << (A.u - m.bit_count())
        patterns = dict(paths(A, d))
        ref = Counter()
        for x in range(A.mask+1):
            beta = x ^ ((x+d) & A.mask)
            ref[beta] += 1
            assert x & beta & (A.top-1) == patterns[beta]
        assert ref == law


def fiber(A, which, sign):
    """One solution and a kernel basis for the tag's constraint on b or f."""
    proj = sigma(A, which, A.top)
    piv, ker = eliminate(sigma(A, which, bit) & proj for bit in units(A.mask))
    value = 0
    while sign:
        col, witness = piv[sign.bit_length()-1]
        value ^= witness
        sign ^= col
    return value, ker


def components(A, which, delta, sign):
    """Exact mixture of uniform affine images, followed by word addition.

    A component (m, base, y, z, basis) means:
      mass 2^-wt(m), value base + Y + Z + U_m (mod 2^u).
    U_m is a uniform submask. (Y,Z) is uniform on (y,z)+span(basis)
    over GF(2), packed with Y in the low word. Within-word correlations remain.
    """
    t, mask = A.top, A.mask
    f, kernel = fiber(A, which, sign)
    cols = {bit: sigma(A, which, bit) for bit in units(mask)}
    for beta, fixed in paths(A, delta):
        m = beta & (t-1)
        image = sigma(A, which, beta)
        low = image & (t-1)
        random_top = bool(beta & t) == bool(which)
        # For a nonrandom top, Ch changes iff x_top, Maj iff x_top == b_top.
        h = 0 if which or random_top else (t & ~f)
        y = ((~sigma(A, which, fixed) & low) << 1) ^ h
        z = ~(fixed ^ (f if which else 0)) & m
        base = (image - 2*low - m) & mask
        vectors = [((cols[i] & low) << 1) ^ (0 if random_top else i & t)
                   for i in units(mask ^ m)]
        if random_top:
            vectors.append(t)
        if which:
            vectors.extend((i & m) << A.u for i in kernel)
        elif not random_top:
            vectors.extend(i & t for i in kernel)
        piv, _ = eliminate(vectors)
        yield m, base, y, z, [v for v, _ in piv.values()]


def leg_counts(A, which, delta, sign):
    """Expand a small leg, returning integer masses with denominator 2^(3u)."""
    result = Counter()
    for m, base, y, z, basis in components(A, which, delta, sign):
        free = span(units(m))
        weight = 1 << (3*A.u - 2*m.bit_count() - len(basis))
        for v in span(basis):
            c = base + (y ^ (v & A.mask)) + (z ^ (v >> A.u))
            for sub in free:
                result[(c + sub) & A.mask] += weight
    assert sum(result.values()) == 1 << (3*A.u)
    return result


def law3(A):
    """Full small-width mixture, returning one integer count per output."""
    result = Counter()
    tags = list(conditions(A))
    weight, rem = divmod(1 << (2*A.u), len(tags))
    assert rem == 0
    leg = lru_cache(None)(leg_counts)
    for a, e, se, sa in tags:
        for p, n in leg(A, 1, e, se).items():
            for q, k in leg(A, 0, a, sa).items():
                key = ((p+q) & A.mask, a, A.top, 0, p, e, A.top, 0)
                result[key] += weight*n*k
    assert sum(result.values()) == 1 << (8*A.u)
    return result


def reference3(A):
    """Count all classes via the reference, without assuming leg independence.

    Enumerate b,c,top(d),f,g,top(h) at the third input. The other two
    words range freely. Use a sparse joint table to count all their pairs.
    """
    from scipy.sparse import coo_matrix

    u, mask, n = A.u, A.mask, A.mask+1

    def pair(right, da, de):
        left = right.copy()
        left[:, 0] = (left[:, 0] + da) & mask
        left[:, 4] = (left[:, 4] + de) & mask
        x = base_block(A)
        diff = (compress_batch(left, x, 1, u, A.scale)
                - compress_batch(right, x, 1, u, A.scale)) & mask
        return diff[:, 0], diff[:, 4]

    # Round two. Its d,h are immaterial for differences.
    items = []
    for bits in range(4):
        j = np.arange(n**4, dtype=np.uint32)
        s = np.zeros((len(j), 8), dtype=np.uint32)
        for k, col in enumerate((0, 1, 4, 5)):
            s[:, col] = (j >> (k*u)) & mask
        s[:, 2] = (bits & 1)*A.top
        s[:, 6] = (bits >> 1)*A.top
        a, e = pair(s, A.top, A.top)
        items.append(((a*n + e).astype(np.int64) << (4*u)) | j)
    packed = np.concatenate(items)
    packed.sort()
    tags, starts = np.unique(packed >> (4*u), return_index=True)

    # Round three. Measure the actual differences of t2 and t1 in isolation.
    j = np.arange(n**3, dtype=np.uint32)
    s = np.zeros((len(j), 8), dtype=np.uint32)
    s[:, 0] = s[:, 4] = j & mask
    s[:, 1] = s[:, 5] = (j >> u) & mask
    s[:, 2] = s[:, 6] = j >> (2*u)

    @lru_cache(None)
    def lookup(which, d):
        x = s.copy()
        x[:, (1, 5)] ^= A.top
        x[:, 0 if not which else 4] = (j + d) & mask
        block = base_block(A)
        diff = (compress_batch(x, block, 1, u, A.scale)
                - compress_batch(s, block, 1, u, A.scale)) & mask
        vals = diff[:, 4] if which else (diff[:, 0]-diff[:, 4]) & mask
        return np.bincount((j >> u)*n + vals, minlength=n**3).reshape(n*n, n)

    result = Counter()
    for i, group in zip(tags, np.split(packed, starts[1:])):
        a, e = divmod(int(i), n)
        bc, fg = group & (n*n-1), (group >> (2*u)) & (n*n-1)
        joint = coo_matrix((np.ones(len(group), dtype=np.int64), (bc, fg)), shape=(n*n, n*n))
        hist = lookup(0, a).T @ (joint @ lookup(1, e))
        for q, p in zip(*hist.nonzero()):
            key = (int((p+q) & mask), a, A.top, 0, int(p), e, A.top, 0)
            result[key] = int(hist[q, p]) << (2*u-2)
    return result


def low_pivots(vectors):
    pivots = {}
    for v in vectors:
        while v:
            bit = v & -v
            if bit not in pivots:
                pivots[bit] = v
                break
            v ^= pivots[bit]
    # Remove later pivots from earlier vectors to merge equivalent suffixes.
    for i in sorted(pivots, reverse=True):
        for j in pivots:
            if j < i and pivots[j] & i:
                pivots[j] ^= pivots[i]
    return pivots


def plan(A, which, delta, sign):
    """Schedules for a prefix search. All masses are scaled by 2^(3u)."""
    for m, b, y, z, basis in components(A, which, delta, sign):
        py = low_pivots(v & A.mask for v in basis)
        pz = low_pivots(v >> A.u for v in basis)
        assert len(py)+len(pz) == len(basis)  # separate sources
        if not pz:
            b, z = b+z, 0
        fresh = m | sum(py) | sum(pz)
        exponent = m.bit_count() + fresh.bit_count()
        steps = []
        for i in range(A.u):
            bit = 1 << i
            l, r = py.get(bit, 0) >> i, pz.get(bit, 0) >> i
            free = bool(m & bit)
            surplus = max(0, bool(l) + bool(r) + free - 1)
            steps.append((l, r, free, surplus))
        yield exponent, steps, (b & A.mask, y, z)


def prefix_max(A, plans, incumbent=0, target=None):
    """Return a certified improvement over incumbent, or (incumbent, None).

    Weights bound single atoms by charging one bit per future fresh column.
    Split branches with identical residual states can be added exactly.
    With target set, restrict to a single output instead of maximizing.
    """
    steps = [p[1] for p in plans]
    root = {(j, *p[2]): 1 << (3*A.u-p[0]) for j, p in enumerate(plans)}
    best, witness = incumbent, None

    def visit(nodes, i, out, upper):
        nonlocal best, witness
        if upper <= best:
            return
        if i == A.u:
            best, witness = upper, out
            return
        children = [{}, {}]
        totals = [0, 0]
        for (j, b, y, z), weight in nodes.items():
            l, r, free, surplus = steps[j][i]
            h = weight >> surplus
            for yy in ((y, y^l) if l else (y,)):
                for zz in ((z, z^r) if r else (z,)):
                    a = b + (yy & 1) + (zz & 1)
                    for v in ((a, a+1) if free else (a,)):
                        digit = v & 1
                        key = j, v >> 1, yy >> 1, zz >> 1
                        child = children[digit]
                        child[key] = child.get(key, 0) + h
                        totals[digit] += h
        first = int(totals[1] > totals[0])
        for digit in ((first, 1-first) if target is None else ((target >> i) & 1,)):
            visit(children[digit], i+1, out | (digit << i), totals[digit])

    visit(root, 0, 0, sum(root.values()))
    return best, witness


def offset_mass(A, offset):
    """Exact probability of an eight-word offset under isolated top injection."""
    new_a, a, c, d, p, e, g, h = (v & A.mask for v in offset)
    if (c, d, g, h) != (A.top, 0, A.top, 0):
        return Fraction(0)
    tags = list(conditions(A))
    total = 0
    for da, de, se, sa in tags:
        if (a, e) == (da, de):
            pp = prefix_max(A, list(plan(A, 1, e, se)), target=p)[0]
            qq = prefix_max(A, list(plan(A, 0, a, sa)), target=(new_a-p) & A.mask)[0]
            total += pp*qq
    return Fraction(total, len(tags) << (6*A.u))


def leg_mode(A, which, delta, sign):
    plans = list(plan(A, which, delta, sign))
    best, witness = 0, None
    # Lower bounds from positive submixtures help prune the full search.
    for cutoff in (26, 32, 3*A.u) if A.u == 32 else (3*A.u,):
        subset = [p for p in plans if p[0] <= cutoff]
        best, improved = prefix_max(A, subset, best)
        if improved is not None:
            witness = improved
    return best, witness


def canonical(A, which, delta, sign):
    """Negating a leg exchanges the inputs and complements the sign mask."""
    assert A.u == 32
    if delta & A.top:
        delta = (-delta) & A.mask
        sign ^= sigma(A, which, A.top)
    if not which:
        # Only b_top is read after integrating out c. It is still fair.
        assert any(v & A.top for v in fiber(A, 0, sign)[1])
        sign = 0
    return which, delta, sign


def cases32():
    A = ARX()
    cases = {canonical(A, *leg) for a, e, se, sa in conditions(A)
             for leg in ((1, e, se), (0, a, sa))}
    assert len(cases) == 72
    return sorted(cases, reverse=True)


# Exact support via a reduced ordered binary decision diagram. This small
# native kernel keeps the intern table compact. It uses no external headers.
_BDD = r"""
typedef unsigned int U;
typedef unsigned long long Wide;
typedef struct { U bit, lo, hi; } Node;
typedef struct { U x, y, result; } Pair;
typedef struct { U tag, bit, b, y, z, result; } State;
enum { CAP = 1<<22, PAIRS = 1<<20, STATES = 1<<17 };
static Node nodes[CAP];
static U table[2*CAP], remap[CAP];
static Wide counts[CAP];
static Pair pairs[PAIRS];
static State states[STATES];
static U width, used, failed, tag;
static const U *path;

static U hash(U x, U y, U z) {
    U h = x*0x9e3779b9u + y*0x85ebca6bu + z*0xc2b2ae35u;
    h ^= h>>16;
    h *= 0x7feb352du;
    return h ^ (h>>15);
}

// 0 and 1 denote the empty set and all suffixes respectively.
static U intern(U i, U a, U b) {
    if (a==b) return a;
    U j = hash(i,a,b) & (2*CAP-1);
    while (table[j]) {
        Node k = nodes[table[j]];
        if (k.bit==i && k.lo==a && k.hi==b) return table[j];
        j = (j+1) & (2*CAP-1);
    }
    if (used>=CAP) { failed=1; return 0; }
    nodes[used] = (Node){i,a,b};
    table[j] = used;
    return used++;
}

static U unite(U a, U b) {
    if (a==b || !b || a==1) return a;
    if (!a || b==1) return b;
    if (b<a) { U t=a; a=b; b=t; }
    Pair *p = pairs + (hash(0,a,b) & (PAIRS-1));
    if (p->x==a && p->y==b) return p->result;
    Node x=nodes[a], y=nodes[b];
    U i=x.bit<y.bit ? x.bit : y.bit;
    U l=unite(x.bit==i ? x.lo : a, y.bit==i ? y.lo : b);
    U r=unite(x.bit==i ? x.hi : a, y.bit==i ? y.hi : b);
    U result=intern(i,l,r);
    *p=(Pair){a,b,result};
    return result;
}

// The same pivot steps as prefix_max, replacing weighted addition by OR.
static U build(U i, U b, U y, U z) {
    if (i==width) return 1;
    State *p = states + (hash(i+b*37,y,z) & (STATES-1));
    if (p->tag==tag && p->bit==i && p->b==b && p->y==y && p->z==z)
        return p->result;
    const U *s=path+3+3*i;
    U branches[2]={0,0};
    for (U j=0; j<=!!s[0]; j++) for (U k=0; k<=!!s[1]; k++) {
        U v=y^(j*s[0]), w=z^(k*s[1]);
        for (U f=0; f<=s[2]; f++) {
            Wide t=(Wide)b+(v&1)+(w&1)+f;
            U child=build(i+1,t>>1,v>>1,w>>1);
            branches[t&1]=unite(branches[t&1],child);
        }
    }
    U result=intern(i,branches[0],branches[1]);
    *p=(State){tag,i,b,y,z,result};
    return result;
}

static U copy_live(U id) {
    if (id<2) return id;
    if (remap[id]) return remap[id];
    Node k=nodes[id];
    remap[id]=1;
    copy_live(k.lo);
    copy_live(k.hi);
    return 1;
}

static void reset(void) {
    used=2;
    for (U j=0; j<2*CAP; j++) table[j]=0;
    for (U j=0; j<PAIRS; j++) pairs[j].x=0;
}

static U compact(U root) {
    U old=used;
    for (U i=2; i<old; i++) remap[i]=0;
    remap[0]=0; remap[1]=1;
    copy_live(root);
    reset();
    // Children were always interned before parents. New ids cannot exceed old ids.
    for (U i=2; i<old; i++) if (remap[i]) {
        Node k=nodes[i];
        remap[i]=intern(k.bit,remap[k.lo],remap[k.hi]);
    }
    return remap[root];
}

Wide support(U u, U n, const U *data) {
    width=u;
    reset();
    failed=0;
    U root=0;
    for (U i=0; i<STATES; i++) states[i].tag=0;
    for (tag=1; tag<=n; tag++) {
        path=data+(tag-1)*(3+3*u);
        root=unite(root,build(0,path[0],path[1],path[2]));
        if (failed) return 0;
        if (used>CAP*3/4) root=compact(root);
    }
    nodes[0].bit=nodes[1].bit=u;
    counts[0]=0; counts[1]=1;
    for (U j=2; j<used; j++) {
        Node x=nodes[j];
        counts[j]=(counts[x.lo]<<(nodes[x.lo].bit-x.bit-1))
                 +(counts[x.hi]<<(nodes[x.hi].bit-x.bit-1));
    }
    return counts[root]<<nodes[root].bit;
}
"""


# Sum over unordered pairs of affine components. All state counts are
# integers. The additional accumulator limb allows many equal exponents.
_PAIRS = r"""
typedef unsigned __int128 Long;
typedef struct { U y,z,u; } Step;
typedef struct { U b,y,z, exponent, fresh, rem[33]; Step ds[32]; } Path;
typedef struct { U id,i,y,z,r,t; long long carry; Long ans; } Memo;
enum { SIZE = 1<<14 };
static Memo cache[SIZE];
static U id, last;
static const Path *a,*b;

// Count paired suffix assignments with zero remaining modular difference.
static Long match(U i, long long carry, U y, U z, U r, U t) {
    if (i>=last) return (Long)1 << (a->rem[i]+b->rem[i]+i-width);
    U key=hash(y+z*217u,r+t*353u,(U)carry+i*73u);
    Memo *p=cache+(key & (SIZE-1));
    if (p->id==id && p->i==i && p->carry==carry &&
        p->y==y && p->r==r && p->z==z && p->t==t) return p->ans;
    Step l=a->ds[i], h=b->ds[i];
    Long ans=0;
    for (U j=0; j<=!!l.y; j++) for (U k=0; k<=!!h.y; k++)
    for (U jl=0; jl<=!!l.z; jl++) for (U kh=0; kh<=!!h.z; kh++) {
        U x=y^(j*l.y), v=r^(k*h.y), s=z^(jl*l.z), w=t^(kh*h.z);
        long long q=carry+(x&1)+(s&1)-(v&1)-(w&1);
        // U bits must have equal parity for even q and differ for odd q.
        if (!(q&1)) {
            ans+=match(i+1,q/2,x>>1,s>>1,v>>1,w>>1) << (l.u & h.u);
        } else {
            if (l.u) ans+=match(i+1,(q+1)/2,x>>1,s>>1,v>>1,w>>1);
            if (h.u) ans+=match(i+1,(q-1)/2,x>>1,s>>1,v>>1,w>>1);
        }
    }
    *p=(Memo){id,i,y,z,r,t,carry,ans};
    return ans;
}

void collide(U u, U n, const Path *ds, Wide totals[][3]) {
    width=u;
    id=0;
    for (U i=0; i<SIZE; i++) cache[i].id=0;
    for (U i=0; i<n; i++) {
        a=ds+i;
        for (U j=0; j<=i; j++) {
            b=ds+j;
            U gaps=~(a->fresh|b->fresh) & (U)(((Wide)1<<u)-1);
            last=gaps ? 32-__builtin_clz(gaps) : 0;
            id++;
            Long val=match(0,(long long)a->b-b->b,a->y,a->z,b->y,b->z);
            if (j<i) val*=2;
            Wide *bin=totals[a->exponent+b->exponent];
            Long old=((Long)bin[1]<<64) | bin[0];
            Long sum=old+val;
            bin[0]=(Wide)sum;
            bin[1]=(Wide)(sum>>64);
            bin[2]+=sum<old;
        }
    }
}
"""


def collision_count(A, which, delta, sign):
    """Exact numerator for a single leg's P2 with denominator 2^(6u)."""
    rows = []
    for cost, steps, initial in plan(A, which, delta, sign):
        rem = [0]*33
        fresh = 0
        for i in reversed(range(A.u)):
            l, r, free, _ = steps[i]
            rem[i] = rem[i+1] + bool(l) + bool(r) + free
            fresh |= int(bool(l or r or free)) << i
        exponent = cost-fresh.bit_count()+rem[0]
        assert rem[0] <= 63 and exponent <= 3*A.u
        rows.append([*initial, exponent, fresh, *rem, *(v for s in steps for v in s[:3]),
                     *([0]*((32-A.u)*3))])
    data = np.array(rows, dtype=np.uint32)
    assert len(data) < 65536 and data.shape[1] == 134
    bins = np.zeros((6*A.u+1, 3), dtype=np.uint64)
    native().collide(A.u, len(data), data, bins)
    return sum((int(x) + (int(y)<<64) + (int(z)<<128)) << (6*A.u-i)
               for i, (x, y, z) in enumerate(bins))


@lru_cache(None)
def native():
    import ctypes
    import os
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as temp:
        lib = str(Path(temp)/'support.so')
        subprocess.run(['cc', '-O3', '-std=c99', '-nostdinc', '-shared', '-fPIC',
                        '-x', 'c', '-', '-o', lib], input=_BDD+_PAIRS, text=True, check=True,
                       env=dict(os.environ, TMPDIR=temp))
        library = ctypes.CDLL(lib)
        kernel = library.support
        kernel.argtypes = [ctypes.c_uint, ctypes.c_uint,
                           np.ctypeslib.ndpointer(dtype=np.uint32, flags='C_CONTIGUOUS')]
        kernel.restype = ctypes.c_uint64
        library.collide.argtypes = [*kernel.argtypes,
                                    np.ctypeslib.ndpointer(dtype=np.uint64, flags='C_CONTIGUOUS')]
        library.collide.restype = None
        return library


def support_size(A, which, delta, sign):
    plans = sorted(plan(A, which, delta, sign),
                   key=lambda p: sum(bool(l or r or f) for l, r, f, _ in p[1]), reverse=True)
    data = np.array([[*initial, *(v for step in steps for v in step[:3])]
                     for _, steps, initial in plans], dtype=np.uint32)
    size = native().support(A.u, len(plans), data)
    if not size:
        raise MemoryError('support decision diagram exceeded node capacity')
    return size


def small_checks(cache):
    results = []
    for u, scale in product((4, 5), SCALES):
        A = ARX(u, scale)
        check_paths(A)
        counts = law3(A)
        ref = reference3(A)
        assert counts == ref
        if u == 4:
            assert counts == read4(cache, scale, 3)
        tags = list(conditions(A))
        legs = {(w, d, s) for a, e, se, sa in tags for w, d, s in ((1, e, se), (0, a, sa))}
        for args in legs:
            c = leg_counts(A, *args)
            peak, where = leg_mode(A, *args)
            assert peak == max(c.values()) == c[where]
            assert support_size(A, *args) == len(c)
            assert collision_count(A, *args) == sum(x*x for x in c.values())
        mode = max(counts, key=counts.get)
        assert offset_mass(A, mode) == Fraction(counts[mode], 1 << (8*u))
        tables = []
        for a, e in sorted({(a, e) for a, e, _, _ in tags}):
            cells = [[counts[((p+q) & A.mask, a, A.top, 0, p, e, A.top, 0)]
                      for q in range(A.mask+1)] for p in range(A.mask+1)]
            tables.append(dict(A=a, E=e, counts=cells))
        results.append(dict(u=u, scale=scale, states=1 << (8*u), **summary(counts),
                            verification='classes and all states' if u == 4 else 'classes',
                            tables=tables))
    return results


def case_statistics(args):
    A = ARX()
    mode, example = leg_mode(A, *args)
    size = support_size(A, *args)
    repeat = collision_count(A, *args)
    return args, (mode, example, size, repeat)


def width32(stats):
    A = ARX()
    assert set(stats) == set(cases32())
    size = repeat = peak = 0
    witness = None
    legs = []
    for args in cases32():
        mass, example, support, square = stats[args]
        # Each conditional leg arises from at most 96 uniform bits.
        assert support*square >= 1 << 192
        assert mass*mass <= square <= mass << 96
        legs.append(dict(which=args[0], delta=args[1], sign=args[2],
                         support=support, mode=example,
                         modal_mass=str(Fraction(mass, 1 << 96)),
                         P2=str(Fraction(square, 1 << 192))))
    tags = list(conditions(A))
    assert len(tags) == len({(a, e) for a, e, _, _ in tags}) == 256
    for a, e, se, sa in tags:
        p, x, size_p, repeat_p = stats[canonical(A, 1, e, se)]
        q, y, size_q, repeat_q = stats[canonical(A, 0, a, sa)]
        size += size_p*size_q
        repeat += repeat_p*repeat_q
        if p*q > peak:
            peak = p*q
            if e & A.top:
                x = -x & A.mask
            if a & A.top:
                y = -y & A.mask
            witness = ((x+y) & A.mask, a, A.top, 0, x, e, A.top, 0)
    modal = Fraction(peak, 1 << 200)
    assert offset_mass(A, witness) == modal
    return dict(support=size, modal_mass=str(modal), example_mode=witness,
                P2=str(Fraction(repeat, 1 << 400)), canonical_legs=legs,
                distribution='law3.offset_mass(ARX(32), offset) returns an exact fraction')


def write_report(small, full):
    import json

    # One matrix row per line preserves the full small laws compactly.
    header = dict(event='isolated top-bit injection, three active rounds, unprimed minus primed',
                  table_index='counts[P][Q] / states at (P+Q,A,T,0,P,E,T,0) modulo 2^u, zero elsewhere',
                  exact_width32=full)
    lines = [json.dumps(header, indent=2)[:-2] + ',', '  "exact_small_widths": [']
    for i, row in enumerate(small):
        meta = {k: v for k, v in row.items() if k != 'tables'}
        lines.append('    ' + json.dumps(meta)[:-1] + ', "tables": [')
        for j, table in enumerate(row['tables']):
            lines.append('      ' + json.dumps(dict(A=table['A'], E=table['E']))[:-1] + ', "counts": [')
            lines.append(',\n'.join('        '+json.dumps(v) for v in table['counts']))
            lines.append('      ]}' + (',' if j+1 < len(row['tables']) else ''))
        lines.append('    ]}' + (',' if i+1 < len(small) else ''))
    lines.extend(['  ]', '}', ''])
    output = '\n'.join(lines)
    assert json.loads(output)['exact_small_widths'] == small
    RESULTS.mkdir(exist_ok=True)
    (RESULTS/'law3_small_width.json').write_text(output)


if __name__ == '__main__':
    import argparse
    from multiprocessing import Pool

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, default=Path('.all4.npz'))
    parser.add_argument('--workers', type=int, choices=range(1, 7), default=5)
    parser.add_argument('--small-only', action='store_true', help='check only the small widths')
    options = parser.parse_args()
    if not options.cache.exists():
        exhaustive4(options.cache, options.workers)
    small = small_checks(options.cache)
    for row in small:
        print({k: v for k, v in row.items() if k != 'tables'}, flush=True)
    if not options.small_only:
        cases = cases32()
        stats = {}
        with Pool(options.workers) as pool:
            for key, value in pool.imap_unordered(case_statistics, cases):
                stats[key] = value
                print('Checked', len(stats), 'of', len(cases), 'conditional cases', flush=True)
        full = width32(stats)
        write_report(small, full)
        print({k: v for k, v in full.items() if k != 'canonical_legs'})
