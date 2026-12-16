"""Local modular-offset transition counts and bounded beam search."""

from dataclasses import dataclass
from functools import lru_cache
from heapq import heapify, heappop, heappush
from itertools import combinations, product
from math import log2

import numpy as np

import arx


BITS = 32
MOD = 1 << BITS
MASK = arx.MASK
ZERO = (0,) * 8
SAMPLE_BITS = 14
SAMPLE_SIZE = 1 << SAMPLE_BITS
SAMPLING = ("conditional", "stratified", "uniform")
SIGNED = (0, *(1 << b for b in range(BITS)), *(MOD - (1 << b) for b in range(31)))
SIGNED_SET = frozenset(SIGNED)
S0 = (2, 13, 22)
S1 = (6, 11, 25)
VARIANTS = {
    "reference": ("ch", S0),
    "xor": ("xor", S0),
    "rotation": ("ch", (2, 2, 2)),
}


def rotate_xor(word, rotations):
    value = word ^ word
    for shift in rotations:
        value ^= arx.rotr(word, shift)
    return value


def offset(left, right):
    return tuple((v - u) & MASK for u, v in zip(left, right, strict=True))


def weight(state):
    return sum(word != 0 for word in state)


def input_rows():
    """Yield every signed-weight-at-most-two input row exactly once."""
    for size in range(3):
        for positions in combinations(range(8), size):
            for words in product(SIGNED[1:], repeat=size):
                row = list(ZERO)
                for position, word in zip(positions, words, strict=True):
                    row[position] = word
                yield tuple(row)


def transitions(state, t1, t2):
    """Propagate modular offsets once the two intermediate offsets are known."""
    a, b, c, d, e, f, g, _ = state
    return ((t1 + t2) & MASK, a, b, c, (d + t1) & MASK, e, f, g)


def carry_cases(delta):
    """Yield the bit start, length, and base ones for disjoint carry cases."""
    negative = delta > MOD // 2
    size = MOD - delta if negative else delta
    start = size.bit_length() - 1
    last = BITS - start
    for length in range(1, last):
        ones = (1 << (length - 1)) if negative else (1 << (length - 1)) - 1
        yield start, length, ones
    lower = 0 if negative else (1 << (last - 1)) - 1
    yield start, last, lower
    yield start, last, lower | (1 << (last - 1))


def insert_vector(basis, vector, low_first=False):
    while vector:
        pivot = (vector & -vector).bit_length() - 1 if low_first else vector.bit_length() - 1
        if pivot not in basis:
            basis[pivot] = vector
            return
        vector ^= basis[pivot]


class AffineImage:
    """Uniform affine image of the free bits that influence a rotation offset."""

    def __init__(self, constant, vectors, low_width):
        self.constant = constant
        self.low_mask = (1 << low_width) - 1
        low_basis = {}
        for vector in vectors:
            insert_vector(low_basis, vector, low_first=True)
        self.low = tuple(sorted((p, v) for p, v in low_basis.items() if p < low_width))
        high_basis = {}
        for pivot, vector in low_basis.items():
            if pivot >= low_width:
                insert_vector(high_basis, vector)
        self.rank = len(low_basis)
        self.high_rank = len(high_basis)
        mask = 0
        groups = []
        for rank, (pivot, vector) in enumerate(sorted(high_basis.items())):
            groups.append((pivot, vector, rank, mask))
            mask |= vector
        self.high = tuple(reversed(groups))
        self.high_mask = mask

    def restricted(self, residue):
        value = self.constant
        difference = residue ^ (value & self.low_mask)
        for pivot, vector in self.low:
            if (difference >> pivot) & 1:
                value ^= vector
                difference ^= vector & self.low_mask
        return None if difference else value

    @staticmethod
    def group(value, rank, mask, moment):
        count = 1 << rank
        if not moment:
            return count, 0
        return count, (value & ~mask) * count + mask * (count >> 1)

    def prefix(self, value, limit, moment):
        """Count and optionally sum the conditioned images at most limit."""
        if limit < 0:
            return 0, 0
        if limit >= 0x7FFFFFFF:
            return self.group(value, self.high_rank, self.high_mask, moment)
        total_count = total_sum = 0
        for pivot, vector, rank, mask in self.high:
            difference = value >> (pivot + 1)
            limit_prefix = limit >> (pivot + 1)
            if difference != limit_prefix:
                if difference < limit_prefix:
                    count, subtotal = self.group(value, rank + 1, mask | vector, moment)
                    total_count += count
                    total_sum += subtotal
                return total_count, total_sum
            if value & (1 << pivot):
                value ^= vector
            if limit & (1 << pivot):
                count, subtotal = self.group(value, rank, mask, moment)
                total_count += count
                total_sum += subtotal
                value ^= vector
        if value <= limit:
            total_count += 1
            if moment:
                total_sum += value
        return total_count, total_sum


@dataclass(frozen=True, slots=True)
class CarryCase:
    image: AffineImage
    rotation_mask: int
    selector_base: int
    selector_shift: int
    size: int
    triangular: bool
    denominator_bits: int

    def count(self, target):
        period = 1 << self.selector_shift
        origin = target - self.rotation_mask - self.selector_base
        if self.selector_shift:
            if origin & 1:
                return 0
            residue = (-origin // 2) & self.image.low_mask
        else:
            residue = 0
        value = self.image.restricted(residue)
        if value is None:
            return 0
        size = self.size
        minimum = 1 - size if self.triangular else 0
        first_wrap = (period * minimum - origin - 2 * 0x7FFFFFFF + MASK) // MOD
        last_wrap = (period * (size - 1) - origin) // MOD
        total = 0
        intervals = ((minimum, -1, 1), (0, size - 1, -1)) if self.triangular else ((0, size - 1, 0),)
        for wrap in range(first_wrap, last_wrap + 1):
            start = origin + wrap * MOD
            for low, high, slope in intervals:
                lower = (period * low - start + 1) // 2
                upper = (period * high - start) // 2
                if lower > upper or upper < 0:
                    continue
                end_count, end_sum = self.image.prefix(value, upper, self.triangular)
                begin_count, begin_sum = self.image.prefix(value, lower - 1, self.triangular)
                count = end_count - begin_count
                if self.triangular:
                    total += size * count + slope * ((start * count + 2 * (end_sum - begin_sum)) // period)
                else:
                    total += count
        return total


class SingleBit:
    """An exact, implicitly represented histogram for a single changed operand."""

    def __init__(self, delta, position, selector, rotations):
        self.cases = []
        for start, length, ones in carry_cases(delta):
            size = 1 << length
            fixed_mask = (size - 1) << start
            if position == 0 and rotations:
                rotation_mask = rotate_xor(fixed_mask, rotations)
                sensitive = rotation_mask & 0x7FFFFFFF
                constant = rotate_xor(ones << start, rotations) & sensitive
                vectors = (rotate_xor(1 << bit, rotations) & sensitive
                           for bit in range(BITS) if not fixed_mask & (1 << bit))
            else:
                rotation_mask = constant = 0
                vectors = ()
            triangular = selector == "ch" and position == 0
            if selector == "xor":
                selector_base = -fixed_mask
                shift = start + 1
            elif triangular:
                selector_base = 0
                shift = start
            else:
                selector_base = -(ones << start)
                shift = start
            image = AffineImage(constant, vectors, max(0, shift - 1))
            selector_bits = 2 * length if triangular else length
            self.cases.append(CarryCase(image, rotation_mask, selector_base, shift,
                                        size, triangular, length + image.rank + selector_bits))

    @lru_cache(maxsize=262_144)
    def count(self, target):
        """Return the exact count out of 2**96 bases in this operand group."""
        total = 0
        for case in self.cases:
            total += case.count(target) << (96 - case.denominator_bits)
        return total


def sampled_rotation(words, rotations):
    rotated = np.zeros_like(words)
    for shift in rotations:
        rotated ^= (words >> shift) | (words << (BITS - shift))
    return rotated


@lru_cache(maxsize=256)
def strata(first, second):
    """Allocate dyadic sample sizes across the two operands' carry cases."""
    cases = list(product(carry_cases(first), carry_cases(second)))
    lengths = [left[1] + right[1] for left, right in cases]
    initial = 1 << ((SAMPLE_SIZE // (2 * len(cases))).bit_length() - 1)
    allocations = [initial] * len(cases)
    targets = [1 / len(cases) + 2.0 ** -length for length in lengths]
    queue = [(-target / initial, i) for i, target in enumerate(targets)]
    heapify(queue)
    remaining = SAMPLE_SIZE - initial * len(cases)
    while remaining:
        _, index = heappop(queue)
        available = allocations[index]
        if available <= remaining:
            remaining -= available
            allocations[index] *= 2
            heappush(queue, (-targets[index] / allocations[index], index))

    masks = []
    ones = []
    for operands in zip(*cases, strict=True):
        masks.append(np.repeat(np.array([((1 << length) - 1) << start
                                         for start, length, _ in operands], dtype=np.uint32), allocations))
        ones.append(np.repeat(np.array([bits << start for start, _, bits in operands], dtype=np.uint32),
                              allocations))
    exponents = [length + allocation.bit_length() - 1
                 for length, allocation in zip(lengths, allocations, strict=True)]
    denominator = max(exponents)
    weights = [1 << (denominator - exponent) for exponent in exponents]
    low = np.repeat(np.array([w & MASK for w in weights], dtype=np.uint64), allocations)
    high = np.repeat(np.array([w >> BITS for w in weights], dtype=np.uint64), allocations)
    return masks, ones, low, high, denominator


def weighted_histogram(values, low, high):
    order = np.argsort(values)
    values = values[order]
    starts = np.r_[0, np.flatnonzero(values[1:] != values[:-1]) + 1]
    low_counts = np.add.reduceat(low[order], starts).tolist()
    high_counts = np.add.reduceat(high[order], starts).tolist()
    return {value: lo + (hi << BITS) for value, lo, hi in
            zip(values[starts].tolist(), low_counts, high_counts, strict=True)}


class RoundTable:
    """Factored transition table. Counts are exact or sample-based on demand."""

    def __init__(self, variant="reference", seed=0, sampling="conditional"):
        self.selector, self.s0 = VARIANTS[variant]
        self.sampling = sampling
        self.bases = np.random.default_rng(seed).integers(0, MOD, (3, SAMPLE_SIZE), dtype=np.uint32)
        self.before = {group: self.evaluate(group, self.bases) for group in ("left", "right")}

    def evaluate(self, group, operands):
        a, b, c = operands
        if group == "left":
            return sampled_rotation(a, self.s0) + ((a & b) ^ (a & c) ^ (b & c))
        choice = a ^ b ^ c if self.selector == "xor" else (a & b) ^ (~a & c)
        return sampled_rotation(a, S1) + choice

    def stratified_bases(self, delta):
        first, second = [i for i, word in enumerate(delta) if word][:2]
        masks, ones, low, high, bits = strata(delta[first], delta[second])
        bases = self.bases.copy()
        for position, forced, values in zip((first, second), masks, ones, strict=True):
            bases[position] = (bases[position] & ~forced) | values
        return bases, low, high, bits

    @lru_cache(maxsize=256)
    def histogram(self, group, delta):
        changed = [i for i, word in enumerate(delta) if word]
        shifts = np.asarray(delta, dtype=np.uint32)[:, None]
        if self.sampling != "uniform" and len(changed) >= 2 and all(delta[i] in SIGNED_SET for i in changed):
            bases, low, high, bits = self.stratified_bases(delta)
            offsets = self.evaluate(group, bases + shifts) - self.evaluate(group, bases)
            return weighted_histogram(offsets, low, high), bits
        values, counts = np.unique(self.evaluate(group, self.bases + shifts) - self.before[group], return_counts=True)
        return dict(zip(values.tolist(), counts.tolist(), strict=True)), SAMPLE_BITS

    @lru_cache(maxsize=128)
    def xor_samples(self, delta):
        bases, low, high, bits = self.stratified_bases(delta)
        after = bases + np.asarray(delta, dtype=np.uint32)[:, None]
        changed = bases ^ after
        toggle = changed[0] ^ changed[1] ^ changed[2]
        fixed = changed[1] & changed[2]
        base_selector = bases[0] ^ bases[1] ^ bases[2]
        lower_bits = np.uint32(MASK >> 1)
        free_bits = np.bitwise_count(toggle & ~fixed & lower_bits)
        required = (~toggle | fixed) & lower_bits
        expected = base_selector & fixed & toggle & lower_bits
        rotation = sampled_rotation(after[0], S1) - sampled_rotation(bases[0], S1)
        return rotation + toggle, required, expected, free_bits, low, high, bits

    @lru_cache(maxsize=16_384)
    def xor_count(self, delta, value):
        """Average over selector bits left free by the sampled carry cases."""
        origin, required, expected, free, low, high, bits = self.xor_samples(delta)
        difference = origin - np.uint32(value)
        accepted = np.flatnonzero(((difference & 1) == 0) & (((difference >> 1) & required) == expected))
        count = 0
        for i in accepted.tolist():
            numerator = int(low[i]) + (int(high[i]) << BITS)
            count += numerator << (BITS - 1 - int(free[i]))
        return count, bits + BITS - 1, True

    @lru_cache(maxsize=None)
    def single_bit(self, group, delta):
        position, value = next((i, d) for i, d in enumerate(delta) if d)
        selector, rotations = ("maj", self.s0) if group == "left" else (self.selector, S1)
        return SingleBit(value, position, selector, rotations)

    def local(self, group, delta, value):
        active = weight(delta)
        if active == 0:
            return int(value == 0), 0, False
        if active == 1 and next(word for word in delta if word) in SIGNED_SET:
            return self.single_bit(group, delta).count(value), 96, False
        if (self.sampling == "conditional" and group == "right" and self.selector == "xor"
                and active >= 2 and all(word in SIGNED_SET for word in delta)):
            return self.xor_count(delta, value)
        histogram, bits = self.histogram(group, delta)
        return histogram.get(value, 0), bits, True

    def entry(self, state, t1, t2, word=0):
        """Return count, population and status for a requested table cell."""
        left, left_bits, left_sampled = self.local("left", state[:3], t2)
        right, right_bits, right_sampled = self.local("right", state[4:7], (t1 - state[7] - word) & MASK)
        proven_empty = (not left_sampled and not left) or (not right_sampled and not right)
        sampled = (left_sampled or right_sampled) and not proven_empty
        return (left * right) << (256 - left_bits - right_bits), 1 << 256, sampled

    def audit(self):
        """Build and check every local row needed by the weight-two table."""
        summary = {}
        for group in ("left", "right"):
            exact = 1
            for position in range(3):
                for value in SIGNED[1:]:
                    delta = tuple(value if i == position else 0 for i in range(3))
                    distribution = self.single_bit(group, delta)
                    assert sum(1 << (BITS - (case.size.bit_length() - 1))
                               for case in distribution.cases) == MOD
                    exact += 1
            sampled = bins = 0
            for first, second in combinations(range(3), 2):
                for u, v in product(SIGNED[1:], repeat=2):
                    delta = tuple(u if i == first else v if i == second else 0 for i in range(3))
                    histogram, bits = self.histogram(group, delta)
                    assert sum(histogram.values()) == 1 << bits
                    sampled += 1
                    bins += len(histogram)
            summary[group] = {"exact_rows": exact, "sampled_rows": sampled, "observed_bins": bins}
        return summary


@dataclass(frozen=True, slots=True)
class Step:
    state: tuple
    t1: int
    t2: int
    exponent: float
    sampled: bool


@dataclass(frozen=True, slots=True)
class Path:
    steps: tuple = ()
    exponent: float = 0.0

    @property
    def state(self):
        return self.steps[-1].state if self.steps else ZERO


class Beam:
    def __init__(self, table, width=24):
        self.table = table
        self.width = width
        self.layers = {(): [Path()]}
        self.failure = None

    @lru_cache(maxsize=4_096)
    def successors(self, state, word):
        shifted = state[:3] + state[4:7]
        spare = 3 - weight(shifted)
        left, right = state[:3], state[4:7]
        left_is_zero = not any(left)
        right_bias = (state[7] + word) & MASK
        rows = []
        for e in SIGNED if spare else (0,):
            t1 = (e - state[3]) & MASK
            if left_is_zero:
                if t1 not in SIGNED_SET or (t1 and spare <= bool(e)):
                    continue
                first = (t1,)
            else:
                first = SIGNED if spare > bool(e) else (0,)
            right_value = (t1 - right_bias) & MASK
            right_count, right_bits, right_sampled = self.table.local("right", right, right_value)
            if not right_count:
                continue
            for a in first:
                t2 = (a - t1) & MASK
                left_count, left_bits, left_sampled = self.table.local("left", left, t2)
                if left_count:
                    exponent = left_bits + right_bits - log2(left_count * right_count)
                    next_state = (a, *shifted[:3], e, *shifted[3:])
                    rows.append(Step(next_state, t1, t2, exponent, left_sampled or right_sampled))
        rows.sort(key=lambda step: (step.exponent, step.state))
        return tuple(rows[:self.width])

    def round(self, paths, word):
        best = {}
        for path in paths:
            for step in self.successors(path.state, word):
                exponent = path.exponent + step.exponent
                previous = best.get(step.state)
                if previous is None or exponent < previous.exponent:
                    best[step.state] = Path(path.steps + (step,), exponent)
        return sorted(best.values(), key=lambda path: (path.exponent, path.state))[:self.width]

    def search(self, message, rounds):
        prefix = ()
        self.failure = None
        for word in (*message[7:rounds], *(0,) * rounds):
            extended = (*prefix, word)
            if extended not in self.layers:
                self.layers[extended] = self.round(self.layers[prefix], word)
            if not self.layers[extended]:
                length = len(prefix)
                block = 1 if length < rounds - 7 else 2
                t = length + 7 if block == 1 else length - (rounds - 7)
                self.failure = {"block": block, "round": t, "previous_frontier": len(self.layers[prefix])}
                return []
            prefix = extended
        return self.layers[prefix]
