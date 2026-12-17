"""Rotation defect measurements for the authoritative width map.

All bit tables use word order a..h and bit order least to most significant.
Unlike arxw.compress_batch, checkpoints include modular feedforward.
"""
import math
import numpy as np
from arxw import ARX

SEED = 20261216
SIGMAS = (1, 2, 3, 4, 7, 8, 16)


def rotate(x, sigma, u):
    sigma %= u
    return x.copy() if not sigma else ((x >> np.uint32(sigma)) |
        (x << np.uint32(u - sigma))) & np.uint32((1 << u) - 1)


def checkpoints(states, block, rounds, u=32, constants='real', selectors='real',
                xor_add=False):
    """Yield (round, compression output); xor_add is a calibration control only."""
    model = ARX(u)
    if constants == 'zero':
        model.K = [0] * 64
    elif constants == 'random':
        model.K = np.random.default_rng(SEED + 1).integers(
            0, 1 << u, 64, dtype=np.uint32).tolist()
    elif constants != 'real':
        raise ValueError(constants)
    w = model.schedule(block)
    mask = np.uint32(model.mask)
    a, b, c, d, e, f, g, h = (states[:, i].copy() for i in range(8))
    wanted = set(rounds)
    def add(*args):
        v = args[0].copy() if isinstance(args[0], np.ndarray) else args[0]
        for arg in args[1:]:
            v = (v ^ arg) if xor_add else (v + arg)
        return v & mask
    for t in range(max(rounds)):
        s1 = rotate(e, model.s1r[0], u) ^ rotate(e, model.s1r[1], u) ^ rotate(e, model.s1r[2], u)
        s0 = rotate(a, model.s0r[0], u) ^ rotate(a, model.s0r[1], u) ^ rotate(a, model.s0r[2], u)
        ch = (e & f) ^ ((~e) & g) if selectors == 'real' else e ^ f ^ g
        maj = (a & b) ^ (a & c) ^ (b & c) if selectors == 'real' else a ^ b ^ c
        t1 = add(h, s1, ch, np.uint32(model.K[t]), np.uint32(w[t]))
        t2 = add(s0, maj)
        a, b, c, d, e, f, g, h = add(t1, t2), a, b, c, add(d, t1), e, f, g
        if t + 1 in wanted:
            out = np.stack((a, b, c, d, e, f, g, h), axis=1)
            yield t + 1, add(out, states)


def bit_counts(values, u):
    packed = values.astype('<u4', copy=False).view(np.uint8).reshape(-1, 8, 4)
    return np.unpackbits(packed, axis=2, bitorder='little')[:, :, :u].sum(axis=0, dtype=np.uint64)


class Counts:
    def __init__(self, u):
        self.u, self.n, self.zero = u, 0, 0
        self.words = np.zeros(8, dtype=np.uint64)
        self.bits = np.zeros((8, u), dtype=np.uint64)

    def update(self, defect):
        self.n += len(defect)
        self.zero += int(np.all(defect == 0, axis=1).sum())
        self.words += (defect == 0).sum(axis=0, dtype=np.uint64)
        self.bits += bit_counts(defect, self.u)

    def result(self, exact=False):
        p = 1 - self.bits.astype(float) / self.n
        return dict(n=self.n, exact=exact, zero_count=self.zero,
            p_zero=self.zero / self.n, word_zero_counts=self.words.tolist(),
            word_p_zero=(self.words / self.n).tolist(), bit_one_counts=self.bits.tolist(),
            bit_p_zero=p.tolist(), bit_bias=(p - .5).tolist(),
            bit_z=((p - .5) * (2 * math.sqrt(self.n))).tolist(),
            observed_always_zero=np.argwhere(self.bits == 0).tolist(),
            exactly_balanced_in_sample=np.argwhere(self.bits * 2 == self.n).tolist(),
            zero_probability_95_upper_if_no_events=(1 - .05 ** (1 / self.n)) if self.zero == 0 else None)


def state_batches(u, n, batch, seed=SEED, exhaustive=False):
    rng = np.random.default_rng(seed)
    for start in range(0, n, batch):
        size = min(batch, n - start)
        if exhaustive:
            ids = np.arange(start, start + size, dtype=np.uint64)
            yield np.stack([((ids >> np.uint64(u * j)) & ((1 << u) - 1)).astype(np.uint32)
                            for j in range(8)], axis=1)
        else:
            yield rng.integers(0, 1 << u, (size, 8), dtype=np.uint32)


def measure(u, sigma, block, rounds, n, batch=65536, constants='real',
            selectors='real', exhaustive=False, seed=SEED, xor_add=False):
    counts = {r: Counts(u) for r in rounds}
    rotated_block = rotate(np.array(block, dtype=np.uint32), sigma, u).tolist()
    for states in state_batches(u, n, batch, seed, exhaustive):
        left = checkpoints(rotate(states, sigma, u), rotated_block, rounds, u,
                           constants, selectors, xor_add)
        right = checkpoints(states, block, rounds, u, constants, selectors, xor_add)
        for (r, x), (rr, y) in zip(left, right):
            assert r == rr
            counts[r].update(x ^ rotate(y, sigma, u))
    return {str(r): c.result(exhaustive) for r, c in counts.items()}


def calibration():
    # A selector is pointwise, hence commutes with every permutation of bits.
    selector = {}
    u = 4
    triples = np.array([(a, b, c) for a in range(16) for b in range(16)
                        for c in range(16)], dtype=np.uint32)
    for sigma in (1, 2, 3):
        a, b, c = triples.T
        ar, br, cr = rotate(triples, sigma, u).T
        ch = (ar & br) ^ (~ar & cr) ^ rotate((a & b) ^ (~a & c), sigma, u)
        maj = (ar & br) ^ (ar & cr) ^ (br & cr) ^ rotate((a & b) ^ (a & c) ^ (b & c), sigma, u)
        assert not np.any(ch) and not np.any(maj)
        selector[str(sigma)] = dict(triples=4096, ch_defect_probability=0, maj_defect_probability=0)
    tests = {}
    for constants, selectors, xor_add, name in (
        ('zero', 'xor', False, 'requested_anchor_a'),
        ('zero', 'real', False, 'requested_anchor_b'),
        ('zero', 'real', True, 'xor_addition_control')):
        tests[name] = measure(4, 1, ARX(4).PAD, [1, 2, 3, 4, 8, 12, 16],
                              1 << 16, constants=constants, selectors=selectors, xor_add=xor_add)
    assert all(v['zero_count'] == 1 << 16 for v in tests['xor_addition_control'].values())
    # Check scalar parity of the feedforward-inclusive implementation.
    for u in (4, 5, 32):
        a = ARX(u)
        s = next(state_batches(u, 32, 32))
        for r, out in checkpoints(s, a.PAD, [1, 4, 16, 32], u):
            expected = np.array([a.compress(row.tolist(), a.PAD, r) for row in s], dtype=np.uint32)
            assert np.array_equal(out, expected), (u, r)
    counterexample = measure(4, 1, ARX(4).PAD, [1], 1 << 16, constants='zero', selectors='xor')
    return dict(selector_exact=selector, controls=tests, scalar_parity=True,
                anchor_a_counterexample_search=counterexample,
                explanation='Selectors commute with rotation; modular additions, fixed constants, and the extended schedule can break equivariance.')
