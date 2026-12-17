"""Small exact checks for the two compressions. Run with -B, redirect stdout to JSON.

All arithmetic counts and indices are exact. Search observations are measured.
The default runs bounded experiments at toy widths, never a full state scan.
"""

import json
from random import Random

import numpy as np

import arx
from arxw import ARX

ROUNDS = (15, 16, 17, 18, 20, 24)
TRIALS = 50
LIMIT = 4096
SEED = 913


def dependencies():
    words = [{j} for j in range(8)] + [set() for _ in range(8)]
    for i in range(16, 64):
        words.append(set.union(*(words[i - lag] for lag in (16, 15, 7, 2))))
    return words


D = dependencies()


def guess_indices(R):
    return sorted(set().union(*D[16:R]))


def curve():
    for R in range(16, 65):
        indices = guess_indices(R)
        yield dict(R=R, input_indices=indices, g_input=len(indices),
                   g_expanded=min(8, R - 16), g_full_scan=8)


def sigma(A, x, rotations):
    a, b, c = rotations
    return A.rotr(x, a) ^ A.rotr(x, b) ^ A.rotr(x, c)


def U(A, a, b, c):
    return sigma(A, a, A.s0r) + ((a & b) ^ (a & c) ^ (b & c))


def V(A, e, f, g):
    return sigma(A, e, A.s1r) + ((e & f) ^ (~e & g))


def undo(A, post, i, word):
    high, a, b, c, low, e, f, g = post
    T = high - U(A, a, b, c)
    return (a, b, c, (low - T) & A.mask, e, f, g,
            (T - V(A, e, f, g) - A.K[i] - word) & A.mask)


def undo_pi(A, state, length=8):
    """Recover histories of a reachable prefix. Set any unread words to zero."""
    a = dict(zip(range(0, -4, -1), A.S1[:4]))
    e = dict(zip(range(0, -4, -1), A.S1[4:]))
    for j in range(min(4, length)):
        a[length-j], e[length-j] = state[j], state[j+4]
    T = [None] * length
    for i in (*range(length-1, 3, -1), *range(min(4, length))):
        T[i] = (a[i+1] - U(A, a[i], a[i-1], a[i-2])) & A.mask
        if i >= 4:
            a[i-3] = (e[i+1] - T[i]) & A.mask
        else:
            e[i+1] = (a[i-3] + T[i]) & A.mask
    t = [0] * 8
    for i in reversed(range(length)):
        t[i] = (T[i] - e[i-3] - V(A, e[i], e[i-1], e[i-2]) - A.K[i]) & A.mask
    return t


def inner(A, t, R):
    return A.compress(A.S1, [*t, *A.C], R)


def full(A, t, R):
    return A.compress(inner(A, t, R), A.PAD, R)


def conditional_trial(A, z, R, guess, expanded=False):
    """Input is the output of the FIRST compression. Supports arrays of trials."""
    if not 0 <= R <= 64:
        raise ValueError("expected R in 0..64")
    n = min(8, max(0, R - 16)) if expanded else len(guess_indices(R))
    if len(guess) != n:
        raise ValueError("wrong guess length")
    if expanded:
        w = [0] * 8 + A.C + list(guess)
        if R > 24:
            # Schedule recurrence is translation invariant from any 16-word window.
            w = [0] * 8 + A.schedule(w[8:])
    else:
        # The required indices always form a prefix. Unread words can be zero.
        w = A.schedule([*guess, *([0] * (8 - n)), *A.C])
    s = [(x - v) & A.mask for x, v in zip(z, A.S1)]
    for i in range(R - 1, 7, -1):
        s = undo(A, s, i, w[i])
    t = undo_pi(A, s, min(8, R))
    if R < 8:
        return t, inner(A, t, R) == list(z)
    check = A.schedule(t + A.C)[16:16+n] if expanded else t[:n]
    ok = True
    for x, y in zip(check, guess):
        ok = ok & (x == y)
    return t, ok


def digits(A, ranks, n):
    """Lexicographic tuples with the last word changing fastest."""
    return [(ranks >> (A.u * j)) & A.mask for j in reversed(range(n))]


def batches(size, limit):
    if limit <= 0:
        raise ValueError("expected a positive candidate limit")
    stop = min(size, limit)
    for start in range(0, stop, LIMIT):
        yield np.arange(start, min(stop, start + LIMIT), dtype=np.int64)


def search_inner(A, z, R, limit=LIMIT, expanded=False):
    """First consistent guess, one-based logical count, and candidates evaluated."""
    n = min(8, max(0, R - 16)) if expanded else len(guess_indices(R))
    size = 1 << (A.u * n)
    for ranks in batches(size, limit):
        t, ok = conditional_trial(A, z, R, digits(A, ranks, n), expanded)
        hits = np.flatnonzero(ok)
        if len(hits):
            i = hits[0]
            found = [int(np.asarray(x).flat[i]) for x in t]
            assert inner(A, found, R) == z
            return found, int(ranks[i]) + 1, int(ranks[-1]) + 1
    return None, min(size, limit), min(size, limit)


def search_full(A, targets, R, limit=LIMIT):
    """Shared forward scan for y alone. No intermediate states are supplied."""
    missing = {tuple(y) for y in targets}
    matches = {}
    n = min(8, R)
    for ranks in batches(1 << (A.u * n), limit):
        ts = digits(A, ranks, n) + [np.zeros_like(ranks)] * (8 - n)
        outputs = np.broadcast_arrays(*full(A, ts, R), ranks)[:8]
        for rank, row in zip(ranks, np.stack(outputs, axis=1).tolist()):
            y = tuple(row)
            if y in missing:
                t = digits(A, int(rank), n) + [0] * (8 - n)
                assert full(A, t, R) == list(y)
                matches[y] = (t, int(rank) + 1)
                missing.remove(y)
        if not missing:
            break
    return [matches.get(tuple(y)) for y in targets], int(ranks[-1]) + 1


def certify_support(u):
    """Prove positives by concrete single-word changes, negatives by the DAG."""
    A = ARX(u)
    # In one batch compare an unchanged block of columns with eight copies,
    # each differing in one word. At width 10 some carries need more examples.
    n = 2048 if u == 10 else 128
    rng = np.random.default_rng(u)
    x = np.tile(rng.integers(0, 1 << u, (8, n), dtype=np.int64), 9)
    for j in range(8):
        x[j, n*(j+1):n*(j+2)] ^= rng.integers(1, 1 << u, n, dtype=np.int64)

    def differences(word):
        rows = np.broadcast_to(word, 9*n).reshape(9, n)
        return np.bitwise_or.reduce(rows[1:] ^ rows[0], axis=1)

    block = [*x, *A.C]
    for i, word in enumerate(A.schedule(block)):
        masks = differences(word)
        assert {j for j, bits in enumerate(masks) if bits} == D[i]
        if 16 <= i <= 24:
            assert all(masks[j] == A.mask for j in D[i])
    for i in range(16, 25):
        state = A.rounds(A.S1, block, i + 1)
        assert all(min(differences(word)) == A.mask for word in state)


def check_examples():
    for u in range(3, 33):
        certify_support(u)
    for u in (3, 4, 32):
        A = ARX(u)
        rng = Random(u)
        for R in range(65):
            t = [rng.getrandbits(u) for _ in range(8)]
            z = inner(A, t, R)
            if u == 32:
                assert full(A, t, R) == arx.F(t, R)
            w = A.schedule(t + A.C)
            for expanded, guess in [(False, t[:len(guess_indices(R))]),
                                    (True, w[16:min(24, R)])]:
                candidate, ok = conditional_trial(A, z, R, guess, expanded)
                assert ok and candidate == t[:R] + [0] * max(0, 8 - R)
    A = ARX(3)
    examples = []
    for R, a, b, y in [(15, '32677177', '21644007', '77117222'),
                       (16, '53726022', '04744011', '74502126')]:
        z, other, target = [list(map(int, v)) for v in (a, b, y)]
        pair = [search_inner(A, v, R)[0] for v in (z, other)]
        assert pair[0] != pair[1]
        assert all(full(A, t, R) == target for t in pair)
        examples.append(dict(R=R, z=[z, other], t=pair, y=target))
    return examples


def experiment(u, R):
    A = ARX(u)
    rng = Random(SEED + 100 * u + R)
    ts = [[rng.getrandbits(u) for _ in range(8)] for _ in range(TRIALS)]
    zs = [inner(A, t, R) for t in ts]
    ys = [A.compress(z, A.PAD, R) for z in zs]
    # Positive control for the shared forward scan, separate from random trials.
    control = digits(A, LIMIT - 1, 8)
    matches, evaluated = search_full(A, ys + [full(A, control, R)], R)
    assert matches.pop() is not None
    full_hits = {j: hit[1] for j, hit in enumerate(matches) if hit}
    result = dict(u=u, R=R, y_only=dict(shared_evaluations=evaluated,
                  successes=len(full_hits), first_hits_by_trial=full_hits))
    # Test the tempting but incorrect replacement H^{-1}(y) := P^{-1}(y).
    pad = A.schedule(A.PAD)
    usable = 0
    for y in ys:
        proposed = y
        for i in reversed(range(R)):
            proposed = undo(A, proposed, i, pad[i])
        assert A.rounds(proposed, A.PAD, R) == y
        usable += A.compress(proposed, A.PAD, R) == y
    result['inverse_pad_permutation_passes_feedforward'] = usable
    for expanded in (False, True):
        counts, hits, planted = [], [], []
        for t, z, y in zip(ts, zs, ys):
            guess = (A.schedule(t + A.C)[16:min(R, 24)] if expanded
                     else t[:len(guess_indices(R))])
            # This is a consistency check with supplied information, never a search.
            candidate, ok = conditional_trial(A, z, R, guess, expanded)
            assert ok and candidate == t
            position = 1 + sum(x << (j * u) for j, x in enumerate(reversed(guess)))
            planted.append(position)
            found, rank, evaluated = search_inner(A, z, R, LIMIT, expanded)
            assert rank <= position and (found is not None or position > evaluated)
            if found is not None:
                assert full(A, found, R) == y
            counts.append(evaluated)
            hits.append(rank if found is not None else None)
        assert min(counts) == max(counts)
        result['given_z_expanded' if expanded else 'given_z_input'] = dict(
            evaluated_per_target=counts[0], successes=TRIALS - hits.count(None),
            first_hits=hits, supplied_guess_checks=TRIALS, planted_ranks=planted)
    return result


def report():
    return dict(
        exact=dict(scale='floor', widths_certified=list(range(3, 33)),
                   support=[sorted(row) for row in D],
                   neutral=[sorted(set(range(8)) - row) for row in D],
                   partial_match_rounds=list(range(16, 25)),
                   all_state_bits_depend_on_every_input_word=True,
                   outer_collisions_u3=check_examples(),
                   g_definition='2^(g*u) trials for a complete scan. Input and '
                                'expanded require z. Full scan uses only y.',
                   curve=list(curve()), optimal_F_cost=None,
                   design=dict(trials=TRIALS, seed=f'{SEED} + 100*u + R', cap=LIMIT,
                               order='lexicographic, one-based hits, zero-based trials',
                               miss='null or absent hit means no success within cap',
                               planted_ranks='computed from known test inputs, not searches',
                               counts='one per vector lane, shared across targets for y only')),
        measured=[experiment(u, R) for u in (3, 4) for R in ROUNDS])


def format_json(data, level=0):
    """Keep numerical arrays and individual curve rows together."""
    inline = json.dumps(data)
    if len(inline) <= 150 or (isinstance(data, list) and
                              all(x is None or isinstance(x, int) for x in data)):
        return inline
    if isinstance(data, dict):
        left, right = '{', '}'
        entries = [json.dumps(k) + ': ' + format_json(v, level+1) for k, v in data.items()]
    elif isinstance(data, list):
        left, right = '[', ']'
        entries = [format_json(v, level+1) for v in data]
    else:
        return inline
    indent = '\n' + '  ' * level
    return left + ','.join(indent + '  ' + entry for entry in entries) + indent + right


if __name__ == '__main__':
    print(format_json(report()))
