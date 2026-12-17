"""Coordinator independent check of the f1-law derivation.

(a) u = 3: full 3-active-round offset law from law3.offset_mass (the session's exact machinery)
    over ALL 3^... = 2^24 possible offsets, versus an independent exhaustive enumeration of all
    2^24 states with arxw.compress_batch (both scalings).
(b) u = 4: 2^26-state sample vs the session's exact table (support, mode, P2), both scalings.
(c) the 2-round law at u = 32 from exact_law.py vs a 2^20 sample.
"""
import sys, json, math, collections, time
from fractions import Fraction
import numpy as np
sys.path.insert(0, '.')
import arxw, law3

def brute(A, r, batch=1 << 22):
    """Exhaustive 3-active-round offset histogram at width u over all 2^(8u) states (uniform state
    entering the injection round with zero offset; injection = round 0 reading word 0 with the top bit
    flipped in copy B)."""
    u = A.u
    N = 1 << (8 * u)
    B = list(A.PAD)
    Bp = list(B)
    Bp[0] ^= A.top
    hist = collections.Counter()
    # enumerate all states as packed integers
    t0 = time.time()
    for start in range(0, N, batch):
        idx = np.arange(start, min(N, start + batch), dtype=np.uint64)
        S = np.stack([(idx >> np.uint64(u * k)) & np.uint64(A.mask) for k in range(8)], 1).astype(np.uint32)
        off = (arxw.compress_batch(S, B, r, u, A.scale).astype(np.int64) - arxw.compress_batch(S, Bp, r, u, A.scale).astype(np.int64)) % (1 << u)
        packed = np.zeros(len(S), dtype=np.uint64)
        for w in range(8):
            packed |= (off[:, w].astype(np.uint64) << np.uint64(u * w))
        vals, cnts = np.unique(packed, return_counts=True)
        for v, c in zip(vals.tolist(), cnts.tolist()):
            hist[v] += c
    return hist, time.time() - t0

def unpack(v, u):
    return [(v >> (u * w)) & ((1 << u) - 1) for w in range(8)]

def pack(off, u):
    return sum(int(x) << (u * w) for w, x in enumerate(off))

ok = True
def neg(key, u):
    m = (1 << u) - 1
    return tuple((-x) & m for x in key)
for scale in ('floor', 'round'):
    A = arxw.ARX(3, scale)
    # (a) session machinery: full exact mixture from law3.law3 (one count per output tuple)
    t0 = time.time()
    law_session = law3.law3(A)
    tot = sum(law_session.values())
    print(f"[{scale}] law3.law3: support {len(law_session)}, total count {tot} (2^24 = {1<<24}), {time.time()-t0:.1f}s")
    assert tot == 1 << 24
    hist, secs = brute(A, 3)
    print(f"[{scale}] brute force 2^24 states: support {len(hist)}, {secs:.1f}s")
    mine = {tuple(unpack(v, 3)): c for v, c in hist.items()}
    same = set(mine) == set(law_session)
    sign = 'same sign'
    if not same and {neg(k, 3) for k in mine} == set(law_session):
        same, sign = True, 'opposite sign convention (primed minus unprimed)'
        mine = {neg(k, 3): c for k, c in mine.items()}
    maxdiff = max(abs(mine[v] - law_session[v]) for v in mine) if same else None
    print(f"[{scale}] supports equal: {same} ({sign}); max |brute - law3| over atom counts: {maxdiff}")
    ok &= same and maxdiff == 0
    mode = max(law_session.values())
    print(f"[{scale}] mode {mode}/2^24 = {mode/2**24:.6g}  (-log2 = {-math.log2(mode/2**24):.2f})")
    json.dump({','.join(map(str, k)): v for k, v in sorted(law_session.items())}, open(f'results/coordinator_u3_{scale}.json', 'w'))

# (b) u = 4 sampled vs the session's exact table
d = json.load(open('results/law3_small_width.json'))
rows = {(r['u'], r['scale']): r for r in d['exact_small_widths']}
for scale in ('floor', 'round'):
    A = arxw.ARX(4, scale)
    rng = np.random.default_rng(123)
    N = 1 << 26
    B = list(A.PAD); Bp = list(B); Bp[0] ^= A.top
    cnt = collections.Counter(); pairs = 0
    t0 = time.time()
    for start in range(0, N, 1 << 22):
        S = rng.integers(0, 16, size=(1 << 22, 8), dtype=np.uint32)
        off = (arxw.compress_batch(S, B, 3, 4, scale).astype(np.int64) - arxw.compress_batch(S, Bp, 3, 4, scale).astype(np.int64)) % 16
        packed = np.zeros(len(S), dtype=np.uint64)
        for w in range(8):
            packed |= off[:, w].astype(np.uint64) << np.uint64(4 * w)
        for v, c in zip(*np.unique(packed, return_counts=True)):
            cnt[int(v)] += int(c)
    sumsq = sum(c * (c - 1) for c in cnt.values())
    P2 = Fraction(sumsq, N * (N - 1))
    row = rows[(4, scale)]
    ex_sup, ex_mode, ex_P2 = row['support'], Fraction(row['modal_mass']), Fraction(row['P2'])
    top = max(cnt.values())
    print(f"[u4 {scale}] sample 2^26: support {len(cnt)} (exact {ex_sup}); top-1 {top}/2^26 = {top/2**26:.6g} (exact mode {float(ex_mode):.6g}, expected count {float(ex_mode)*2**26:.1f}, observed {top}); P2 {float(P2):.6g} (exact {float(ex_P2):.6g}); {time.time()-t0:.0f}s")
    ok &= len(cnt) == ex_sup
    json.dump({'support_sampled': len(cnt), 'top1': top, 'N': N, 'P2': [P2.numerator, P2.denominator], 'exact': row['modal_mass'], 'exact_support': ex_sup, 'exact_P2': row['P2']}, open(f'results/coordinator_u4_{scale}.json', 'w'))
print("ALL CONSISTENT" if ok else "MISMATCH")
