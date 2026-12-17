"""One-round distributions. All small-width histograms use integer multiplicities."""
import argparse
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path

import numpy as np

from arxw import ARX


def example_modulus(u):
    # Upper bits set, alternating low 3u bits except for the final byte.
    return (1 << (8*u)) - (1 << (3*u)) + sum(1 << i for i in range(8, 3*u, 2)) + 0xa5


def fraction(x, y=1):
    return str(Fraction(int(x), int(y)))


def stats(spectrum):
    """spectrum[k] counts atoms of multiplicity k, omitting zero masses."""
    total = sum(k*v for k, v in spectrum.items())
    return dict(support=sum(spectrum.values()), top1=fraction(max(spectrum), total),
                P2=fraction(sum(k*k*v for k, v in spectrum.items()), total**2))


def mask_spectrum(n, width, initial=(1, 0)):
    """Count distinct XOR strings by multiplicity without listing the strings.

    At any non-final bit the next output discloses the next borrow.
    At the last bit both continuations must instead be counted together.
    """
    paths = Counter({(b, v): 1 for b, v in enumerate(initial) if v})
    for i in range(width-1):
        bit = (n >> i) & 1
        nxt = Counter()
        for (b, count), strings in paths.items():
            if bit == b:
                for new in (0, 1):
                    nxt[new, count] += strings
            else:
                nxt[b, 2*count] += strings
        paths = nxt
    spectrum = Counter()
    for (_, count), strings in paths.items():
        spectrum[2*count] += strings
    assert sum(k*v for k, v in spectrum.items()) == sum(initial) << width
    return spectrum


def weight_counts(n, width):
    """Exact integer polynomial coefficients of the weight transfer matrix."""
    paths = Counter({(0, 0): 1})
    for i in range(width):
        bit = (n >> i) & 1
        nxt = Counter()
        for (b, wt), v in paths.items():
            for x in (0, 1):
                nxt[int(x+b > bit), wt+(bit ^ b)] += v
        paths = nxt
    return [paths[0, w]+paths[1, w] for w in range(width+1)]


def subtraction(u, n):
    q, width = 1 << u, 8*u
    N = 1 << width
    weights = weight_counts(n, width)
    mean_num = sum(i*v for i, v in enumerate(weights))
    assert sum(weights) == N
    limbs = []
    check_mean = 0
    for j in range(8):
        L = q**j
        digit = n // L % q
        no_borrow = n % L + 1
        initial = (no_borrow, L-no_borrow)
        z = mask_spectrum(digit, u, initial)
        limb_num = 0
        for i in range(j*u, (j+1)*u):
            gap = (n % (1 << i)) + 1
            limb_num += (gap if n >> i & 1 else (1 << i)-gap) << (width-i)
        check_mean += limb_num
        parity = Counter()
        for v in initial:
            if v:
                parity[2*v] += q//2
        limbs.append(dict(limb=j, digit=digit, borrow_in=fraction(initial[1], L),
                          mean_weight=fraction(limb_num, N), xor=stats(z),
                          H_minus_D=stats(parity), xor_minus_D=stats({1: q})))
    assert check_mean == mean_num
    spec = mask_spectrum(n, width)
    first = mask_spectrum(n % q, u)
    return dict(n=hex(n), domain="D uniform on [0,2^(8u)), subtraction modulo 2^(8u)",
                mean_weight=fraction(mean_num, N), weight_counts=weights,
                full_xor=stats(spec), limbs_low_first=limbs,
                first_xor_multiplicity_spectrum=dict(sorted(first.items())),
                first_xor_tv_uniform=fraction(q-sum(first.values()), q))


def round_constants(A):
    """Read off the affine constants from the reference map at J=0."""
    base = A.rounds(A.S1, [0]*16, 1)
    a0, e0 = base[0], base[4]
    alpha = (e0 - A.S1[3]) & A.mask
    return dict(t1_at_zero=alpha, t2=(a0-alpha) & A.mask,
                a_at_zero=a0, e_at_zero=e0)


def carry_trace(A, word):
    _, _, _, _, e, f, g, h = A.S1
    r, s, t = A.s1r
    sigma = A.rotr(e, r) ^ A.rotr(e, s) ^ A.rotr(e, t)
    terms = (h, sigma, (e & f) ^ (~e & g), A.K[0], word)
    trace = [0]
    value = 0
    for i in range(A.u):
        col = trace[-1] + sum((x >> i) & 1 for x in terms)
        value |= (col & 1) << i
        trace.append(col >> 1)
    return value, trace


def check_width(u):
    A = ARX(u)
    q = 1 << u
    c = round_constants(A)
    for x in range(q):
        t1, _ = carry_trace(A, x)
        out = A.rounds(A.S1, [x]+[0]*15, 1)
        assert t1 == (c['t1_at_zero']+x) % q
        assert (out[0], out[4]) == ((c['a_at_zero']+x) % q, (c['e_at_zero']+x) % q)
    for v in range(q):
        integers, residues = Counter(), Counter()
        for x in range(q):
            diff = (x ^ v)-x
            assert diff == sum((1-2*((x >> i) & 1)) << i for i in range(u) if v >> i & 1)
            integers[diff] += 1
            residues[diff % q] += 1
        for hist, mask in ((integers, v), (residues, v & (q//2-1))):
            size = 1 << mask.bit_count()
            assert Counter(hist.values()) == {q//size: size}
    for digit in range(q):
        for b in (0, 1):
            h = [(digit-x-b) % q for x in range(q)]
            xor = [x ^ y for x, y in enumerate(h)]
            assert Counter(Counter(xor).values()) == mask_spectrum(digit, u, (1-b, b))
            assert sorted((z-x) % q for x, z in enumerate(xor)) == list(range(q))
            assert Counter((y-x) % q for x, y in enumerate(h)) == {
                y: 2 for y in range((digit-b) % 2, q, 2)}
            assert sum(x+b > digit for x in range(q)) == q-1-digit+b
        brute = Counter((x ^ ((digit-x) % q)).bit_count() for x in range(q))
        assert weight_counts(digit, u) == [brute[i] for i in range(u+1)]
    # Vary d,h directly in the reference round for each representative input.
    state = A.S1.copy()
    state[3], state[7] = np.indices((q, q), dtype=np.int64)
    for t in range(q):
        out = A.rounds(state, [t]+[0]*15, 1)
        assert np.array_equal(np.sort((q*out[0]+out[4]).ravel()), np.arange(q*q))


# The two rounds of the inner call read only words 0 and 1.
R = 2
OPAD = 0x5c5c5c5c
IPAD = 0x36363636
SAMPLE_SIZE = 1 << 20
SEED = 72439


def m_word(A, x, y):
    """Scalar or arrays of the first two digits of D. Unread digits can be zeroed."""
    op = OPAD & A.mask
    first = [x ^ op, y ^ op] + [op]*6 + A.PAD[8:]
    inner = A.compress(A.IV, first, R)
    return x ^ A.compress(inner, [IPAD & A.mask]*16, R)[0]


def metadata(A, n):
    q = 1 << A.u
    D = sum(x*q**j for j, x in enumerate(A.C))
    return dict(u=A.u, state=A.S1, fixed_D=A.C, fixed_D_integer=hex(D),
                order="least significant limb first", scale=A.scale,
                counter_bits=A.u//2, repeated_constant=IPAD & A.mask,
                n=hex(n), R=R, opad=OPAD & A.mask, ipad=IPAD & A.mask,
                affine=round_constants(A),
                uniform_state_exact=dict(states_per_pair_per_input=q**6, support=q*q,
                                         top1=fraction(1, q*q), P2=fraction(1, q*q),
                                         all_pair_TV="0"))


def layout(random_D):
    """Rows use an external family only where it is an argument of the map."""
    c = "uniform" if random_D else "D"
    return {
        family: dict(X=("uniform" if random_D and family != "inverse" else name),
                     C=c, M="M")
        for family, name in [("uniform", "uniform"), ("counter", "counter"),
                             ("reused_constant", "constant"), ("inverse", "inverse"),
                             ("repeated_uniform_word", "uniform")]
    }


def comparisons(rows, distance):
    def tv(a, b):
        return "0" if a == b else distance(a, b)

    return {
        f: dict(between={i+j: tv(row[i], row[j]) for i, j in ("XC", "XM", "CM")},
                vs_X_uniform={i: tv(row[i], "uniform") for i in row},
                vs_same_composition_uniform={i: tv(row[i], rows["uniform"][i]) for i in row})
        for f, row in rows.items()
    }


def fixed_ranges(A, n):
    """Every fixed-D example law is uniform on an aligned dyadic interval."""
    q = 1 << A.u
    d = A.C[0]
    m = 1 << (A.u//2)
    return dict(uniform=(0, q), counter=(d//m*m, m), constant=(d ^ (IPAD & A.mask), 1),
                inverse=(d ^ ((n-d) % q), 1), D=(d, 1), M=(m_word(A, *A.C[:2]), 1))


def range_tv(a, b):
    x, m = a
    y, k = b
    overlap = max(0, min(x+m, y+k)-max(x, y))
    return fraction(max(m, k)-overlap, max(m, k))


def hist_tv(a, b):
    m, k = sum(a.values()), sum(b.values())
    return fraction(sum(abs(a[j]*k-b[j]*m) for j in a.keys() | b.keys()), 2*m*k)


def exact_tables(A, n):
    """Count complete classes once, cancelling common multiplicities."""
    q = 1 << A.u
    c = round_constants(A)
    pair = [((c['a_at_zero']+j) % q, (c['e_at_zero']+j) % q) for j in range(q)]
    ranges = fixed_ranges(A, n)
    fixed = {key: Counter(range(x, x+k)) for key, (x, k) in ranges.items()}
    d = A.C[0]
    assert fixed["counter"] == Counter(d ^ i for i in range(1 << (A.u//2)))
    assert fixed["uniform"] == Counter(d ^ i for i in range(q))
    for i in fixed:
        for j in fixed:
            assert hist_tv(fixed[i], fixed[j]) == range_tv(ranges[i], ranges[j])

    # All q^8 possible D. Each (x,y) class has q^6 completions.
    xs = np.arange(q*q, dtype=np.uint64)
    m = m_word(A, xs % q, xs // q)
    inverse = Counter(x ^ ((n-x) % q) for x in range(q))
    assert Counter(inverse.values()) == mask_spectrum(n % q, A.u)
    random = dict(uniform=Counter(range(q)), inverse=inverse, M=Counter(map(int, m)))
    # Independent scalar evaluation of both complete blocks for each class.
    for i, z in enumerate(m):
        block = [i % q, i//q] + A.C[2:]
        inner = A.compress(A.IV, [w ^ (OPAD & A.mask) for w in block]+A.PAD[8:], R)
        outer = A.compress(inner, [IPAD & A.mask]*16, R)
        assert int(z) == (block[0] ^ outer[0])
    # A fixed independent H_0 merely permutes x. This covers each counter
    # value and both interpretations of repetition, for every x.
    for h in range(q):
        assert Counter(x ^ h for x in range(q)) == random["uniform"]

    def table(hists, varied):
        rows = layout(varied)
        laws = {}
        for key, h in hists.items():
            points = [[*pair[j], h[j]] for j in sorted(h)]
            laws[key] = dict(**stats(Counter(h.values())), denominator=sum(h.values()),
                             a_e_count=points)
        return dict(rows=rows, laws=laws, TV=comparisons(rows, lambda a, b: hist_tv(hists[a], hists[b])))

    varied = table(random, True)
    changes = Counter(map(int, (m+q-xs%q) % q))
    varied["M_minus_C"] = dict(**stats(Counter(changes.values())), denominator=q*q,
                               counts=[changes[j] for j in range(q)])
    return dict(fixed_D=table(fixed, False), uniform_D=varied)


def large_exact(A, n, sub):
    ranges = fixed_ranges(A, n)
    fixed = dict(rows=layout(False), laws={
        name: dict(first_word_start=x, length=k, **stats({1: k}))
        for name, (x, k) in ranges.items()})
    fixed["TV"] = comparisons(fixed["rows"], lambda a, b: range_tv(ranges[a], ranges[b]))
    random = dict(rows=layout(True), laws=dict(uniform=stats({1: 1 << A.u}),
                  inverse=sub["limbs_low_first"][0]["xor"], M="see sampled tables"))
    random["TV"] = comparisons(random["rows"], lambda a, b:
                               None if "M" in (a, b) else sub["first_xor_tv_uniform"])
    return dict(fixed_D=fixed, uniform_D=random)


def compatible(words, n, u):
    """Membership in the low-limb XOR support by recovering its borrow path."""
    borrow = words ^ (n % (1 << u))
    # Current XOR bit one forces the next borrow equal to the current one.
    forbidden = words & (borrow ^ (borrow >> 1)) & ((1 << (u-1))-1)
    return ((borrow & 1) == 0) & (forbidden == 0)


def sampled(A, n):
    """Width 32 only. Each distinct random law gets independent draws."""
    rng = np.random.default_rng(SEED)
    q = 1 << A.u
    batch = 1 << 14
    weights = np.zeros(257, dtype=np.int64)
    pop = np.array([i.bit_count() for i in range(256)], dtype=np.int16)
    words = {k: np.empty(SAMPLE_SIZE, dtype=np.uint32) for k in ("uniform", "M", "inverse")}
    changes = np.empty(SAMPLE_SIZE, dtype=np.uint32)
    for start in range(0, SAMPLE_SIZE, batch):
        sl = slice(start, start+batch)
        words['uniform'][sl] = rng.integers(q, size=batch, dtype=np.uint32)
        x, y = rng.integers(q, size=(2, batch), dtype=np.uint64)
        values = m_word(A, x, y)
        assert int(values[0]) == m_word(A, int(x[0]), int(y[0]))
        words['M'][sl] = values
        changes[sl] = (values+q-x) & A.mask
        digits = rng.integers(q, size=(8, batch), dtype=np.uint64)
        borrow = np.zeros(batch, dtype=np.uint64)
        weight = np.zeros(batch, dtype=np.int16)
        for j, digit in enumerate(digits):
            k = (n >> (32*j)) & A.mask
            h = (q+k-digit-borrow) & A.mask
            borrow = (digit+borrow > k).astype(np.uint64)
            z = (h ^ digit).astype(np.uint32)
            weight += pop[z.view(np.uint8).reshape(batch, 4)].sum(axis=1).astype(np.int16)
            if j == 0:
                words['inverse'][sl] = z
        weights += np.bincount(weight, minlength=257)
    assert compatible(words['inverse'], n, 32).all()
    result = dict(sample_size_per_law=SAMPLE_SIZE, seed=SEED, batch=batch,
                  inverse_weight_counts=weights.tolist(),
                  inverse_mean_weight=fraction(sum(i*int(v) for i, v in enumerate(weights)), SAMPLE_SIZE))
    full = {}
    projected = {}
    summaries = {}
    for name, w in words.items():
        keys, counts = np.unique(w, return_counts=True)
        full[name] = keys, counts
        bins = np.bincount(w & 255, minlength=256)
        projected[name] = bins
        summaries[name] = dict(**stats(Counter(map(int, counts))),
                               low_byte_counts=bins.tolist(),
                               TV_to_exact_uniform=fraction(q-len(keys), q),
                               fraction_in_inverse_support=fraction(compatible(w, n, 32).sum(), SAMPLE_SIZE))
    result["laws"] = summaries
    _, counts = np.unique(changes, return_counts=True)
    result["M_minus_C"] = dict(**stats(Counter(map(int, counts))),
                               low_byte_counts=np.bincount(changes & 255, minlength=256).tolist())

    def empirical_tv(a, b):
        x, cx = full[a]
        y, cy = full[b]
        _, ix, iy = np.intersect1d(x, y, assume_unique=True, return_indices=True)
        overlap = np.minimum(cx[ix], cy[iy]).sum()
        return fraction(SAMPLE_SIZE-int(overlap), SAMPLE_SIZE)

    rows = layout(True)
    result['empirical_TV'] = comparisons(rows, empirical_tv)
    result['empirical_low_byte_TV'] = comparisons(rows, lambda a, b:
        fraction(np.abs(projected[a]-projected[b]).sum(), 2*SAMPLE_SIZE))
    return result



def inverse_weights(n, width, multiple):
    """Weight counts restricted to D <= n for multiple=1 and D > n for 2."""
    paths = Counter({(0, 0, 0): 1})
    for i in range(width):
        a = n >> i & 1
        k = (multiple*n) >> i & 1
        nxt = Counter()
        for (b, c, wt), count in paths.items():
            for x in (0, 1):
                nxt[int(x+b > a), int(x+c > k), wt+(k ^ c)] += count
        paths = nxt
    return sum(wt*v for (b, c, wt), v in paths.items() if b == multiple-1)


def inverse_spectrum(n, width, u, observable, domain):
    """Low-word multiplicities for actual inversion modulo n.

    Group output prefixes with identical vectors of input-prefix counts.
    Each nonzero input belongs to one of D <= n or D > n. Endpoint
    corrections attached to an output prefix follow only matching bits.
    """
    q = 1 << u
    high = 1 << (width-u)
    branches = (1, 2) if domain == 'full' else (1,)
    corrections = Counter({n % q: -1})  # exclude D=0 in the first branch
    if domain != 'full':                # also exclude D=n
        at_n = dict(xor=n, H_minus_D=-n, xor_minus_D=0)
        corrections[at_n[observable] % q] -= 1
    if domain != 'nonzero':             # reinsert D=0 with H=0
        corrections[0] += 1
    start = tuple(((m, 0, 0, 0), 1) for m in branches)
    classes = Counter({(start, tuple(sorted(corrections.items()))): 1})
    for i in range(u):
        a = n >> i & 1
        nxt = Counter()
        for (vector, fixes), size in classes.items():
            children = [Counter(), Counter()]
            for (m, b, c, e), count in vector:
                k = (m*n) >> i & 1
                for x in (0, 1):
                    z = k ^ c
                    t = z if observable == 'xor' else (z ^ x if observable == 'H_minus_D' else z)-x-e
                    state = (m, int(x+b > a), int(x+c > k), int(t < 0))
                    children[t & 1][state] += count
            for bit, child in enumerate(children):
                keep = tuple((z, v) for z, v in fixes if (z >> i & 1) == bit)
                if child or keep:
                    nxt[tuple(sorted(child.items())), keep] += size
        classes = nxt
    spectrum = Counter()
    for (vector, fixes), size in classes.items():
        mass = sum(v for _, v in fixes)
        for (m, b, _, _), count in vector:
            le = (n >> u)+1-b
            mass += count*(le if m == 1 else high-le)
        assert mass >= 0
        if mass:
            spectrum[mass] += size
    return spectrum


def inverse_variants(u, n, width):
    N = 1 << width
    q = 1 << u
    low = inverse_weights(n, width, 1)
    high = inverse_weights(n, width, 2)
    result = {}
    for domain, total, wt in [('nonzero', n-1, low-2*n.bit_count()),
                              ('canonical', n, low-2*n.bit_count()),
                              ('full', N, low-n.bit_count()+high)]:
        row = dict(denominator=total, mean_weight=fraction(wt, total))
        for obs in ('xor', 'H_minus_D', 'xor_minus_D'):
            spectrum = inverse_spectrum(n, width, u, obs, domain)
            assert sum(k*v for k, v in spectrum.items()) == total
            overlap = sum(min(k*q, total)*v for k, v in spectrum.items())
            row[obs] = dict(**stats(spectrum), tv_uniform=fraction(total*q-overlap, total*q))
        result[domain] = row
    return result


def check_inverse(u):
    """Independent two-limb check for all three domain choices."""
    q = 1 << u
    for n in (q*q//2+1, example_modulus(u) % (q*q) | (q*q//2), q*q-1):
        rows = inverse_variants(u, n, 2*u)
        for domain, xs in [('nonzero', range(1, n)), ('canonical', range(n)),
                           ('full', range(q*q))]:
            ys = [(-x) % n for x in xs]
            zs = [x ^ y for x, y in zip(xs, ys)]
            assert rows[domain]['mean_weight'] == fraction(sum(z.bit_count() for z in zs), len(xs))
            for obs, values in [('xor', zs), ('H_minus_D', [y-x for x, y in zip(xs, ys)]),
                                ('xor_minus_D', [z-x for x, z in zip(xs, zs)])]:
                brute = Counter(v % q for v in values)
                assert inverse_spectrum(n, 2*u, u, obs, domain) == Counter(brute.values())


def run(u, n):
    if not ((1 << (8*u-1)) <= n < (1 << (8*u)) and n % 2):
        raise ValueError("expected an odd modulus of bit length 8u")
    A = ARX(u)
    sub = subtraction(u, n)
    if u < 32:
        check_width(u)
        check_inverse(u)
        for digit in range(1 << u):
            v = np.arange(1 << u, dtype=np.int64)
            observed = np.unique(v ^ ((digit-v) & A.mask))
            assert np.array_equal(v[compatible(v, digit, u)], observed)
        tables = exact_tables(A, n)
    else:
        tables = large_exact(A, n, sub)
    tables.update(parameters=metadata(A, n), subtraction=sub)
    tables["inverse_mod_n_low_first"] = inverse_variants(u, n, 8*u)
    output = dict(exact=tables)
    if u == 32:
        output["sampled_uniform_D"] = sampled(A, n)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--width", type=int, choices=[4, 5, 6, 32])
    parser.add_argument("--modulus", type=lambda s: int(s, 0), help="requires --width")
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args()
    if args.modulus is not None and args.width is None:
        parser.error("--modulus requires --width")
    args.out.mkdir(parents=True, exist_ok=True)
    for u in ([args.width] if args.width else [4, 5, 6, 32]):
        n = example_modulus(u) if args.modulus is None else args.modulus
        data = run(u, n)
        target = args.out / f"u{u}.json"
        target.write_text(json.dumps(data, indent=2) + "\n")
        print(target, flush=True)


if __name__ == "__main__":
    main()
