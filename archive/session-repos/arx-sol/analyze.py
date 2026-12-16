"""Deterministic measurements of the round chain defined in arx.py."""

from dataclasses import dataclass
from functools import lru_cache
from time import perf_counter

import numpy as np

import arx


WORDS = 8
BITS = 32
DIMENSION = WORDS * BITS
PROJECTION_WORD = 0
PROJECTION_SHIFT = 0
PROJECTION_SIZE = 256


@dataclass(frozen=True)
class Variant:
    schedule_rotations: tuple[int, int] = (7, 18)
    linear_ch: bool = False
    xor_schedule: bool = False


REFERENCE = Variant()
ROTATION = Variant(schedule_rotations=(7, 7))
LINEAR_CH = Variant(linear_ch=True)
XOR_SCHEDULE = Variant(xor_schedule=True)


def rng(seed, stream):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, stream])))


def words(generator, shape):
    return generator.integers(0, 1 << BITS, size=shape, dtype=np.uint32)


def rotr(x, n):
    return (x >> n) | (x << (BITS - n))


def sliced_rotr(x, n):
    return np.roll(x, -n, axis=0)


def sliced_shr(x, n):
    result = np.zeros_like(x)
    result[:-n] = x[n:]
    return result


def sliced_add(x, y):
    propagate = x ^ y
    generate = x & y
    result = propagate.copy()
    carry = generate[0]
    for bit in range(1, BITS):
        result[bit] ^= carry
        carry = generate[bit] | (propagate[bit] & carry)
    return result


def add(x, y):
    return np.add(x, y)


def choose(e, f, g, variant):
    if variant.linear_ch:
        return e ^ f ^ g
    return g ^ (e & (f ^ g))


def majority(a, b, c):
    return (a & b) | (c & (a | b))


def schedule_term(w, t, variant, rotate, shift, plus):
    earlier = w[t - 15]
    later = w[t - 2]
    p, q = variant.schedule_rotations
    s0 = rotate(earlier, p) ^ rotate(earlier, q) ^ shift(earlier, 3)
    s1 = rotate(later, 17) ^ rotate(later, 19) ^ shift(later, 10)
    if variant.xor_schedule:
        return w[t - 16] ^ s0 ^ w[t - 7] ^ s1
    return plus(plus(plus(w[t - 16], s0), w[t - 7]), s1)


def run_rounds(state, block, constants, rounds, variant, rotate, shift, plus):
    w = list(block)
    for t in range(rounds):
        if t >= 16:
            w.append(schedule_term(w, t, variant, rotate, shift, plus))
        state = round_update(state, w[t], constants[t], variant, rotate, plus)
    return state


def round_update(state, w, constant, variant, rotate, plus, message_plus=None):
    a, b, c, d, e, f, g, h = state
    s1 = rotate(e, 6) ^ rotate(e, 11) ^ rotate(e, 25)
    s0 = rotate(a, 2) ^ rotate(a, 13) ^ rotate(a, 22)
    t1 = plus(plus(plus(h, s1), choose(e, f, g, variant)), constant)
    t1 = (plus if message_plus is None else message_plus)(t1, w)
    t2 = plus(s0, majority(a, b, c))
    return plus(t1, t2), a, b, c, plus(d, t1), e, f, g


@lru_cache(maxsize=None)
def word_constants(ndim):
    shape = (-1,) + (1,) * ndim
    return tuple(np.array(x, dtype=np.uint32).reshape(shape) for x in
                 (arx.S1, arx.C, arx.PAD, arx.K))


@lru_cache(maxsize=1)
def sliced_constants():
    bits = np.arange(BITS, dtype=np.uint32)[None, :, None]
    return tuple(
        np.where((np.asarray(x, dtype=np.uint32)[:, None, None] >> bits) & 1,
                 np.uint64(np.iinfo(np.uint64).max), np.uint64(0))
        for x in (arx.S1, arx.C, arx.PAD, arx.K)
    )


def word_shift(x, n):
    return x >> n


def chain(inputs, rounds, variant, constants, rotate, shift, plus):
    state, suffix, pad, k = constants
    # The first call in the executable reference is compress, including its feedforward.
    first = run_rounds(state, (*inputs, *suffix), k, rounds, variant, rotate, shift, plus)
    middle = tuple(plus(x, y) for x, y in zip(first, state))
    second = run_rounds(middle, pad, k, rounds, variant, rotate, shift, plus)
    return np.stack([np.broadcast_to(plus(x, y), inputs.shape[1:])
                     for x, y in zip(second, middle)])


def evaluate(inputs, rounds, variant=REFERENCE):
    """Evaluate uint32 words with shape (8, ...), keeping the sample axes."""
    return chain(inputs, rounds, variant, word_constants(inputs.ndim - 1),
                 rotr, word_shift, add)


def pack_inputs(inputs):
    """Map uint32 words (8, 64*k) to uint64 bit planes (8, 32, k)."""
    planes = ((inputs[:, None, :] >> np.arange(BITS, dtype=np.uint32)[None, :, None])
              & 1).astype(np.uint8)
    packed = np.packbits(planes, axis=-1, bitorder="little")
    return packed.view("<u8").astype(np.uint64, copy=False)


def evaluate_sliced(inputs, rounds, variant=REFERENCE):
    """Evaluate 64 lanes of state per uint64, using only bit-plane operations."""
    return chain(inputs, rounds, variant, sliced_constants(), sliced_rotr,
                 sliced_shr, sliced_add)


def unpack_inputs(planes):
    packed = planes.astype("<u8", copy=False).view(np.uint8)
    unpacked = np.unpackbits(packed, axis=-1, bitorder="little").astype(np.uint32)
    shifts = np.arange(BITS, dtype=np.uint32)[None, :, None]
    return np.bitwise_or.reduce(unpacked << shifts, axis=1)


def affinity(rounds, samples, seed, variant=REFERENCE):
    """Return masks of bits surviving the affinity and constant tests."""
    if samples <= 0 or samples % 64:
        raise ValueError("affinity samples must be a positive multiple of 64")
    generator = rng(seed, 1)
    x, y, z = (pack_inputs(words(generator, (WORDS, samples))) for _ in range(3))
    outputs = [evaluate_sliced(v, rounds, variant) for v in (x, y, z, x ^ y ^ z)]
    residual = outputs[0] ^ outputs[1] ^ outputs[2] ^ outputs[3]
    all_ones = np.iinfo(np.uint64).max
    constant_zero = np.all([np.all(o == 0, axis=-1) for o in outputs], axis=0)
    constant_one = np.all([np.all(o == all_ones, axis=-1) for o in outputs], axis=0)
    return np.all(residual == 0, axis=-1), constant_zero | constant_one


def early_affinity(rounds):
    """Proven masks for the reference's fixed or single-translation output words."""
    if rounds not in (1, 2):
        raise ValueError("early affinity proof applies to rounds 1 and 2")
    constant = np.zeros((WORDS, BITS), dtype=bool)
    if rounds == 1:
        constant[[2, 3, 6, 7]] = True
    affine = constant.copy()
    offsets = evaluate(np.zeros(WORDS, dtype=np.uint32), rounds)
    # State shifts and the two feedforwards leave these words equal to t[0] + offset.
    for word in ((1, 5) if rounds == 1 else (3, 7)):
        affine[word, 0] = True
        for bit in range(1, BITS):
            low = int(offsets[word]) & ((1 << bit) - 1)
            # The carry is a threshold of the lower bits. It is affine only
            # when it is constant or equals the highest of those bits.
            affine[word, bit] = low in (0, 1 << (bit - 1))
    return affine, constant


def dependency(rounds, samples, seed, variant=REFERENCE):
    """Return a (word, bit, input word) matrix of witnessed dependencies."""
    generator = rng(seed, 2)
    inputs = words(generator, (WORDS, samples))
    baseline = evaluate(inputs, rounds, variant)
    conditioned = inputs.copy()
    changed = np.empty((WORDS, WORDS), dtype=np.uint32)
    for input_word in range(WORDS):
        conditioned[input_word] = words(generator, samples)
        changed[:, input_word] = np.bitwise_or.reduce(
            baseline ^ evaluate(conditioned, rounds, variant), axis=-1)
        conditioned[input_word] = inputs[input_word]
    bits = np.arange(BITS, dtype=np.uint32)[None, :, None]
    return ((changed[:, None, :] >> bits) & 1).astype(bool)


def difference_words(bits):
    result = np.zeros((WORDS, len(bits)), dtype=np.uint32)
    result[bits // BITS, np.arange(len(bits))] = np.uint32(1) << (bits % BITS).astype(np.uint32)
    return result


def weights(output_diff):
    return np.bitwise_count(output_diff).sum(axis=0, dtype=np.int16)


@dataclass(frozen=True)
class DifferentialResult:
    random: np.ndarray
    refined: np.ndarray


def differential(rounds, samples, seed, variant=REFERENCE):
    """Minimize each single-bit differential over random and one-bit-neighbor inputs."""
    inputs = words(rng(seed, 3), (WORDS, samples))
    original = evaluate(inputs, rounds, variant)
    flips = difference_words(np.arange(DIMENSION))
    starts = np.empty((WORDS, DIMENSION), dtype=np.uint32)
    best_random = np.empty(DIMENSION, dtype=np.int16)
    # Batch both search axes while keeping intermediate schedule words bounded.
    for start in range(0, DIMENSION, 16):
        group = slice(start, start + 16)
        output = evaluate(inputs[:, None, :] ^ flips[:, group, None], rounds, variant)
        distance = weights(original[:, None, :] ^ output)
        best = distance.argmin(axis=-1)
        starts[:, group] = inputs[:, best]
        best_random[group] = distance[np.arange(len(best)), best]

    refined = best_random.copy()
    active = np.flatnonzero(refined > 0)
    while len(active):
        improving = []
        for start in range(0, len(active), 16):
            group = active[start:start + 16]
            neighbors = starts[:, group, None] ^ flips[:, None, :]
            distance = weights(evaluate(neighbors, rounds, variant) ^
                               evaluate(neighbors ^ flips[:, group, None], rounds, variant))
            best = distance.argmin(axis=-1)
            best_weights = distance[np.arange(len(group)), best]
            better = best_weights < refined[group]
            selected = group[better]
            starts[:, selected] ^= flips[:, best[better]]
            refined[selected] = best_weights[better]
            improving.extend(selected[refined[selected] > 0])
        active = np.asarray(improving, dtype=np.intp)
    return DifferentialResult(best_random, refined)


def walsh(rows):
    """Unnormalized Walsh–Hadamard transform along the last axis."""
    result = rows.copy()
    stride = 1
    while stride < result.shape[-1]:
        pairs = result.reshape(*result.shape[:-1], -1, 2, stride)
        left, right = pairs[..., 0, :].copy(), pairs[..., 1, :].copy()
        pairs[..., 0, :] = left + right
        pairs[..., 1, :] = left - right
        stride *= 2
    return result


def input_signs(inputs, mask):
    packed = inputs[::2].astype(np.uint64) | (inputs[1::2].astype(np.uint64) << 32)
    packed_mask = mask[::2].astype(np.uint64) | (mask[1::2].astype(np.uint64) << 32)
    return signs_from_packed(packed, packed_mask)


def signs_from_packed(packed, mask):
    combined = (packed[0] & mask[0]) ^ (packed[1] & mask[1])
    combined ^= (packed[2] & mask[2]) ^ (packed[3] & mask[3])
    return 1.0 - 2.0 * (np.bitwise_count(combined) & 1)


def project(output):
    return ((output[PROJECTION_WORD] >> PROJECTION_SHIFT) & (PROJECTION_SIZE - 1)
            ).astype(np.uint8)


def linear_spectrum(labels, signs):
    histograms = np.empty((len(signs), PROJECTION_SIZE), dtype=np.int64)
    labels = labels.astype(np.intp)
    for i, sign in enumerate(signs):
        # Unit signed increments are exact in float64 for the configured sample sizes.
        histograms[i] = np.bincount(labels, weights=sign, minlength=PROJECTION_SIZE)
    return walsh(histograms)[:, 1:]


@dataclass(frozen=True)
class LinearResult:
    maximum: float
    input_mask: int
    output_mask: int
    eligible_masks: int


class LinearExperiment:
    """Shared input samples, masks, and independent validation for the M4 scan."""

    def __init__(self, samples, mask_count, seed, replicate=0):
        self.samples = samples
        self.seed = seed
        self.inputs = words(rng(seed, 100 + replicate), (WORDS, samples))
        generator = rng(seed, 4)
        self.masks = words(generator, (WORDS, mask_count))
        zero = np.all(self.masks == 0, axis=0)
        while np.any(zero):
            self.masks[:, zero] = words(generator, (WORDS, np.count_nonzero(zero)))
            zero = np.all(self.masks == 0, axis=0)
        packed = (self.inputs[::2].astype(np.uint64) |
                  (self.inputs[1::2].astype(np.uint64) << 32))
        packed_masks = (self.masks[::2].astype(np.uint64) |
                        (self.masks[1::2].astype(np.uint64) << 32))
        self.signs = np.empty((mask_count, samples), dtype=np.float64)
        for row, mask in zip(self.signs, packed_masks.T):
            row[:] = signs_from_packed(packed, mask)

    def measure(self, rounds):
        labels = project(evaluate(self.inputs, rounds))
        spectrum = linear_spectrum(labels, self.signs)
        row, column = np.unravel_index(np.abs(spectrum).argmax(), spectrum.shape)
        mask = int(column + 1)
        maximum = abs(spectrum[row, column]) / self.samples
        eligible = np.count_nonzero(np.all(self.masks[rounds:] == 0, axis=0))
        return LinearResult(maximum, int(row), mask, eligible)

    def confirm(self, rounds, selection):
        holdout = words(rng(self.seed, 5), (WORDS, self.samples))
        validation_labels = project(evaluate(holdout, rounds))
        validation_sign = input_signs(holdout, self.masks[:, selection.input_mask])
        output_sign = 1.0 - 2.0 * (np.bitwise_count(validation_labels & selection.output_mask) & 1)
        held_out = np.dot(validation_sign, output_sign) / self.samples
        standard_error = np.sqrt((1 - held_out ** 2) / (self.samples - 1))
        return held_out, standard_error

    def null(self, repeats, seed):
        generator = rng(seed, 6)
        maxima = []
        mean_fixed_maxima = []
        for _ in range(repeats):
            labels = generator.integers(0, PROJECTION_SIZE, size=self.samples, dtype=np.uint8)
            fixed_maxima = np.abs(linear_spectrum(labels, self.signs)).max(axis=1) / self.samples
            maxima.append(fixed_maxima.max())
            mean_fixed_maxima.append(fixed_maxima.mean())
        return np.array(maxima), np.array(mean_fixed_maxima)


def carry_weight(alpha, beta, gamma, word_bits=BITS):
    """Negative log2 probability under independent uniform operands, or -1 if impossible."""
    carry = alpha ^ beta ^ gamma
    free = (alpha ^ carry) | (beta ^ carry)
    internal = np.uint32((1 << (word_bits - 1)) - 1)
    impossible = ((carry & 1) != 0) | (((carry ^ (carry >> 1)) & ~free & internal) != 0)
    return np.where(impossible, -1, np.bitwise_count(free & internal).astype(np.int16))


def delta(pair):
    return pair[0] ^ pair[1]


class TrailScore:
    """Accumulate local carry scores for actual paired computations."""

    def __init__(self, count):
        self.weight = np.zeros(count, dtype=np.int32)
        self.fresh_bound = np.zeros(count, dtype=np.int32)

    def plus(self, x, y):
        out = add(x, y)
        scored = carry_weight(delta(x), delta(y), delta(out))
        if np.any(scored < 0):
            raise AssertionError("inconsistent carry difference")
        self.weight += scored
        return out

    def plus_fresh(self, x, y):
        out = self.plus(x, y)
        self.fresh_bound += fresh_word_bound(delta(y), delta(out))
        return out

    def boolean_layer(self, state, variant):
        a, b, c, _, e, f, g, _ = map(delta, state)
        self.weight += np.bitwise_count((a ^ b) | (a ^ c))
        if not variant.linear_ch:
            self.weight += np.bitwise_count(e | (f ^ g))


def fresh_word_bound(beta, gamma, word_bits=BITS):
    """Certified local weight bound with one fresh uniform operand."""
    # At each internal bit where the fixed operand's flip differs from the
    # carry flip, precisely one carry-out copies the fresh bit. This constrains
    # that bit with probability 1/2 regardless of the fixed operand's value.
    internal = np.uint32((1 << (word_bits - 1)) - 1)
    return np.bitwise_count((beta ^ gamma) & internal)


@dataclass(frozen=True)
class TrailResult:
    score: int
    schedule_score: int
    probability_weight_bound: int
    input_bit: int
    input_words: tuple[int, ...]


def trail_search(rounds, width, fanout, seed, variant=REFERENCE):
    """Return the best realized prefix and incremental time per first-chain round.

    The beam has one cohort per input word so a later injection cannot prune
    all earlier injections. Branches share their parent's concrete prefix. At
    the injection round each parent tries all 32 XOR differences. Other free
    words branch on fresh common values. The suffix and schedule are forced.
    """
    initial, fixed, _, constants = word_constants(2)
    best = [None] * rounds
    seconds = np.zeros(rounds)
    for injection in range(min(WORDS, rounds)):
        generator = rng(seed, 70 + injection)
        state = tuple(np.broadcast_to(x, (2, 1)) for x in initial)
        cumulative = np.zeros(1, dtype=np.int32)
        schedule_total = cumulative.copy()
        fresh_total = cumulative.copy()
        input_bits = np.full(1, -1, dtype=np.int16)
        history = []
        for t in range(rounds):
            started = perf_counter()
            if t < WORDS:
                branches = BITS if t == injection else fanout
                parents = np.repeat(np.arange(len(cumulative)), branches)
                state = tuple(x[:, parents] for x in state)
                history = [x[:, parents] for x in history]
                cumulative = cumulative[parents]
                schedule_total = schedule_total[parents]
                fresh_total = fresh_total[parents]
                input_bits = input_bits[parents]
                base = words(generator, len(parents))
                other = base
                if t == injection:
                    bits = np.tile(np.arange(BITS, dtype=np.uint32), len(parents) // BITS)
                    other = base ^ (np.uint32(1) << bits)
                    input_bits = (injection * BITS + bits).astype(np.int16)
                w = np.stack((base, other))
            elif t < 16:
                w = np.broadcast_to(fixed[t - WORDS], (2, len(cumulative)))
            else:
                score = TrailScore(len(cumulative))
                w = schedule_term(history, t, variant, rotr, word_shift, score.plus)
                schedule_total += score.weight
                cumulative += score.weight
            score = TrailScore(len(cumulative))
            score.boolean_layer(state, variant)
            k = np.broadcast_to(constants[t], (2, 1))
            message_plus = score.plus_fresh if t < WORDS else None
            state = round_update(state, w, k, variant, rotr, score.plus, message_plus)
            cumulative += score.weight
            fresh_total += score.fresh_bound
            history.append(w)

            keep = np.argsort(cumulative, kind="stable")[:width]
            state = tuple(x[:, keep] for x in state)
            history = [x[:, keep] for x in history]
            cumulative = cumulative[keep]
            schedule_total = schedule_total[keep]
            fresh_total = fresh_total[keep]
            input_bits = input_bits[keep]
            if t >= injection and (best[t] is None or cumulative[0] < best[t].score):
                witness = tuple(int(word[0, 0]) for word in history[:WORDS])
                best[t] = TrailResult(int(cumulative[0]), int(schedule_total[0]),
                                      int(fresh_total[0]), int(input_bits[0]),
                                      witness + (0,) * (WORDS - len(witness)))
            seconds[t] += perf_counter() - started
    return best, seconds


def schedule_probe(samples, seed, input_word, input_bit, variant=REFERENCE):
    """M2 and M5 diagnostics at the first generated first-chain schedule word."""
    block = words(rng(seed, 8), (16, samples))
    block[WORDS:] = np.asarray(arx.C, dtype=np.uint32)[:, None]
    pairs = np.stack((block, block), axis=1)
    pairs[input_word, 1] ^= np.uint32(1 << input_bit)
    score = TrailScore(samples)
    output = schedule_term(pairs, 16, variant, rotr, word_shift, score.plus)
    changed = np.bitwise_or.reduce(delta(output))
    return int(changed), int(score.weight.min())


def verify():
    """Check evaluation against the executable reference and exhaust short carries."""
    inputs = words(rng(0, 9), (WORDS, 64))
    for rounds in (0, 1, 2, 8, 16, 17, 24, 64):
        expected = np.array([arx.F(x.tolist(), rounds) for x in inputs.T],
                            dtype=np.uint32).T
        np.testing.assert_array_equal(evaluate(inputs, rounds), expected)
        np.testing.assert_array_equal(
            unpack_inputs(evaluate_sliced(pack_inputs(inputs), rounds)), expected)

    values = np.arange(8, dtype=np.uint32)
    a, b = np.meshgrid(values, values)
    for alpha in values:
        for beta in values:
            differences = ((a + b) ^ ((a ^ alpha) + (b ^ beta))) & 7
            counts = np.bincount(differences.ravel(), minlength=8)
            score = carry_weight(alpha, beta, values, word_bits=3)
            predicted = np.where(score < 0, 0, 64 * (2.0 ** -score))
            np.testing.assert_array_equal(predicted, counts)
            limit = 8 * (2.0 ** -fresh_word_bound(beta, values, word_bits=3).astype(int))
            for row in differences.T:
                counts = np.bincount(row, minlength=8)
                if np.any(counts > limit):
                    raise AssertionError("fresh-word carry bound failed")

    labels = np.arange(PROJECTION_SIZE, dtype=np.uint8)
    signs = np.ones(PROJECTION_SIZE)
    for mask in (1, 15, 128, 255):
        signs[:] = 1.0 - 2.0 * (np.bitwise_count(labels & mask) & 1)
        expected = np.zeros(PROJECTION_SIZE - 1, dtype=np.int64)
        expected[mask - 1] = PROJECTION_SIZE
        np.testing.assert_array_equal(linear_spectrum(labels, signs[None, :])[0], expected)
