"""Statistics for uniform-residue controls and the supplied observer-view rows."""

from bisect import bisect_left
from collections import Counter
from dataclasses import dataclass
from math import exp, lgamma, log, pi, sqrt

import numpy as np


MODULUS = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
HALF = MODULUS // 2
FREQUENCIES = (*range(1, 65), 127, 257, 4093, 65537)
JOINT_FREQUENCIES = tuple(
    (a, b) for a in range(1, 5) for b in range(-4, 5) if b
)


@dataclass
class Measure:
    value: float
    detail: str = ""
    lower: bool = False


def limbs_to_ints(limbs):
    return [
        int(a) | int(b) << 64 | int(c) << 128 | int(d) << 192
        for a, b, c, d in limbs
    ]


def uniform_limbs(rng, size, *, nonzero=False):
    """Draw exact uniform residues by rejection from four independent limbs."""
    limbs = rng.bit_generator.random_raw((size, 4))
    bounds = tuple((MODULUS >> (64 * j)) & ((1 << 64) - 1) for j in range(4))
    while True:
        above = np.zeros(size, dtype=bool)
        equal = np.ones(size, dtype=bool)
        for j in (3, 2, 1, 0):
            above |= equal & (limbs[:, j] > bounds[j])
            equal &= limbs[:, j] == bounds[j]
        invalid = above | equal
        if nonzero:
            invalid |= ~limbs.any(axis=1)
        count = np.count_nonzero(invalid)
        if not count:
            return limbs
        limbs[invalid] = rng.bit_generator.random_raw((count, 4))


def byte_columns(limbs):
    return np.ascontiguousarray(limbs, dtype="<u8").view(np.uint8).reshape(-1, 32)


def phases(residues, frequency):
    angles = np.fromiter(
        (((frequency * value) % MODULUS) / MODULUS for value in residues),
        dtype=np.float64,
        count=len(residues),
    )
    return np.exp((2j * pi) * angles)


def maximum(values, detail):
    magnitudes = np.abs(values)
    index = int(magnitudes.argmax())
    return Measure(float(magnitudes.flat[index]), detail(index))


def frequency_max(values):
    return maximum(values, lambda j: f"α={FREQUENCIES[j]}")


def bit_max(values):
    return maximum(values, lambda j: f"bit {j}")


def fenwick_sum(tree, stop):
    total = 0
    while stop:
        total += tree[stop]
        stop &= stop - 1
    return total


def grouped_signs(values):
    """Count the sign of later minus earlier for every pair in one group."""
    distinct = sorted(set(values))
    order = {value: i for i, value in enumerate(distinct)}
    tree = [0] * (len(distinct) + 1)
    earlier_counts = Counter()
    positive = zero = 0
    for earlier, value in enumerate(values):
        rank = order[value]
        lower = (value - HALF) % MODULUS
        below_rank = fenwick_sum(tree, rank)
        below_lower = fenwick_sum(tree, bisect_left(distinct, lower))
        positive += below_rank - below_lower + (earlier if value < HALF else 0)
        zero += earlier_counts[value]
        earlier_counts[value] += 1
        j = rank + 1
        while j < len(tree):
            tree[j] += 1
            j += j & -j
    return positive, zero


def grouped_pairs(labels):
    order = np.argsort(labels, kind="stable")
    order = order[labels[order] >= 0]
    cuts = np.flatnonzero(np.diff(labels[order])) + 1
    return [group for group in np.split(order, cuts) if len(group) > 1]


def f6_pairs(group, length):
    left = np.arange(0, len(group), 2)
    right = left + 1
    if (
        len(group) % 2 or np.any(group[left] != group[right])
        or np.any(length[left] != 0) or np.any(length[right] != 1)
    ):
        raise ValueError("Expected consecutive short/extended rows in each F6 pair")
    return left, right


@dataclass
class PairComparison:
    name: str
    count: int
    xor_bias: np.ndarray
    positive: int
    zero: int
    indices: tuple | None = None
    groups: list | None = None

    @classmethod
    def all_within(cls, name, groups, residues, bits):
        pair_count = positive = zero = 0
        xor_ones = np.zeros(256, dtype=np.int64)
        for group in groups:
            size = len(group)
            pair_count += size * (size - 1) // 2
            group_positive, group_zero = grouped_signs([residues[i] for i in group])
            positive += group_positive
            zero += group_zero
            ones = bits[group].sum(axis=0, dtype=np.int64)
            xor_ones += ones * (size - ones)
        return cls(name, pair_count, xor_ones / pair_count - 0.5, positive, zero, groups=groups)

    @classmethod
    def matched(cls, name, indices, residues, bits):
        left, right = indices
        differences = [(residues[j] - residues[i]) % MODULUS for i, j in zip(left, right)]
        positive = sum(0 < diff <= HALF for diff in differences)
        zero = differences.count(0)
        xor_bias = np.mean(bits[left] != bits[right], axis=0) - 0.5
        return cls(name, len(left), xor_bias, positive, zero, indices=indices)

    def fourier(self, phase):
        if self.indices is not None:
            left, right = self.indices
            return np.vdot(phase[left], phase[right]) / self.count
        total = 0j
        for group in self.groups:
            z = phase[group]
            total += np.vdot(np.cumsum(z[:-1]), z[1:])
        return total / self.count

    def statistics(self, result, fourier):
        negative = self.count - self.positive - self.zero
        result[f"{self.name} Fourier max"] = frequency_max(fourier)
        result[f"{self.name} XOR bit max"] = bit_max(self.xor_bias)
        result[f"{self.name} sign imbalance"] = Measure(
            abs(self.positive - negative) / self.count,
            f"+/−/0 counts {self.positive:,}/{negative:,}/{self.zero:,} "
            f"over {self.count:,} pairs",
        )
        result[f"{self.name} zero fraction"] = Measure(self.zero / self.count)


def parity_match(groups, parity):
    left = []
    right = []
    for group in groups:
        zeros = group[parity[group] == 0]
        ones = group[parity[group] == 1]
        count = min(len(zeros), len(ones))
        left.extend(zeros[:count])
        right.extend(ones[:count])
    return np.asarray(left, dtype=np.intp), np.asarray(right, dtype=np.intp)


def walsh_byte_pair(k_bytes, e_bytes):
    """Scan parity masks of the XOR of each k byte and each e byte."""
    hist = np.empty((32, 32, 256), dtype=np.int64)
    for i, k_column in enumerate(k_bytes.T.copy()):
        for j, e_column in enumerate(e_bytes.T.copy()):
            hist[i, j] = np.bincount(k_column ^ e_column, minlength=256)
    for width in (1, 2, 4, 8, 16, 32, 64, 128):
        blocks = hist.reshape(32, 32, -1, 2, width)
        first = blocks[..., 0, :].copy()
        second = blocks[..., 1, :].copy()
        blocks[..., 0, :] = first + second
        blocks[..., 1, :] = first - second
    hist[..., 0] = 0
    return maximum(
        hist / len(k_bytes),
        lambda j: f"k byte {j // 8192}, e byte {j // 256 % 32}, mask 0x{j % 256:02x}",
    )


def correlated_bits(k, e):
    """Pearson correlations on binary columns, scaled by sqrt(N)."""
    k_float = k.astype(np.float32)
    e_float = e.astype(np.float32)
    count = len(k)
    k_mean = k.mean(axis=0)
    e_mean = e.mean(axis=0)
    covariance = (k_float.T @ e_float).astype(np.float64) / count
    covariance -= k_mean[:, None] * e_mean
    variance = np.outer(k_mean * (1 - k_mean), e_mean * (1 - e_mean))
    z = np.divide(
        sqrt(count) * covariance, np.sqrt(variance),
        out=np.zeros_like(covariance), where=variance > 0,
    )
    return maximum(z, lambda j: f"k bit {j // 256}, e bit {j % 256}")


def measure_distribution(name, residues, bits, parity, comparisons, result):
    mask = parity == 1
    count_one = np.count_nonzero(mask)
    count_zero = len(mask) - count_one
    fourier = np.empty((4, len(FREQUENCIES)), dtype=np.complex128)
    paired = np.empty((len(comparisons), len(FREQUENCIES)), dtype=np.complex128)
    for j, alpha in enumerate(FREQUENCIES):
        phase = phases(residues, alpha)
        total = phase.sum()
        ones = np.sum(phase, where=mask)
        zero_mean = (total - ones) / count_zero
        one_mean = ones / count_one
        fourier[:, j] = (total / len(mask), zero_mean, one_mean, one_mean - zero_mean)
        for i, comp in enumerate(comparisons):
            paired[i, j] = comp.fourier(phase)

    result[f"R1 {name} Fourier max"] = frequency_max(fourier[0])
    for comp, stats in zip(comparisons, paired):
        comp.statistics(result, stats)
    group_bits = (bits[~mask].mean(axis=0), bits[mask].mean(axis=0))
    fractions = np.fromiter((x / MODULUS for x in residues), dtype=np.float64, count=len(mask))
    mean_zero = float(fractions[~mask].mean())
    mean_one = float(fractions[mask].mean())
    for p, mean, count in ((0, mean_zero, count_zero), (1, mean_one, count_one)):
        label = f"R4 {name} parity {p}"
        result[f"{label} Fourier max"] = frequency_max(fourier[p + 1])
        result[f"{label} bit max"] = bit_max(group_bits[p] - 0.5)
        result[f"{label} mean deviation"] = Measure(abs(mean - 0.5), f"mean={mean:.9g}, N={count:,}")
    result[f"R4 {name} Fourier contrast max"] = frequency_max(fourier[3])
    result[f"R4 {name} bit contrast max"] = bit_max(group_bits[1] - group_bits[0])
    result[f"R4 {name} mean contrast"] = Measure(abs(mean_one - mean_zero))


def measure_residues(k_limbs, e_limbs, s_limbs, parity, group, length, *, is_f6):
    k, e, s = (limbs_to_ints(data) for data in (k_limbs, e_limbs, s_limbs))
    k_bytes, e_bytes = byte_columns(k_limbs), byte_columns(e_limbs)
    k_bits, e_bits = (np.unpackbits(data, axis=1, bitorder="little") for data in (k_bytes, e_bytes))
    groups = grouped_pairs(group)
    comparisons = []
    if groups:
        comparisons.append(PairComparison.all_within("R2 all pairs", groups, k, k_bits))
    if is_f6:
        comparisons.append(PairComparison.matched("R2 F6 matched", f6_pairs(group, length), k, k_bits))
    matched = parity_match(groups, parity)
    if matched[0].size:
        comparisons.append(PairComparison.matched("R4 parity matched", matched, k, k_bits))

    result = {}
    measure_distribution("k", k, k_bits, parity, comparisons, result)
    measure_distribution("e", e, e_bits, parity, (), result)
    result["R1 s Fourier max"] = frequency_max([phases(s, alpha).mean() for alpha in FREQUENCIES])
    result["R3 bit-pair max z"] = correlated_bits(k_bits, e_bits)
    result["R3 byte Walsh max"] = walsh_byte_pair(k_bytes, e_bytes)
    joint = [
        phases([(a * x + b * y) % MODULUS for x, y in zip(k, e)], 1).mean()
        for a, b in JOINT_FREQUENCIES
    ]
    result["R3 joint Fourier max"] = maximum(joint, lambda j: f"(α, β)={JOINT_FREQUENCIES[j]}")
    return result, k, e


def modular_kernel(columns):
    """An exact row basis of the common modular kernel of one or two rows."""
    equations = [[value % MODULUS for value in col] for col in columns]
    dimension = len(equations[0])
    pivots = []
    for i in range(len(equations)):
        equation = equations[i]
        pivot = next((j for j, value in enumerate(equation) if value and j not in pivots), None)
        if pivot is None:
            continue
        if i != len(pivots):
            equations[i], equations[len(pivots)] = equations[len(pivots)], equation
            i = len(pivots)
        inverse = pow(equation[pivot], -1, MODULUS)
        equations[i] = [value * inverse % MODULUS for value in equation]
        for j, other in enumerate(equations):
            if j != i and other[pivot]:
                equations[j] = [
                    (value - other[pivot] * coefficient) % MODULUS
                    for value, coefficient in zip(other, equations[i])
                ]
        pivots.append(pivot)
    basis = np.zeros((dimension, dimension), dtype=object)
    for i, pivot in enumerate(pivots):
        basis[i, pivot] = MODULUS
    for i, free in enumerate((j for j in range(dimension) if j not in pivots), len(pivots)):
        basis[i, free] = 1
        for j, pivot in enumerate(pivots):
            basis[i, pivot] = -equations[j][free]
    return basis, len(pivots)


def lll(basis):
    """Exact fraction-free LLL (delta=99/100) for a full-row-rank NumPy array."""
    basis = np.array(basis, dtype=object, copy=True)
    rows = len(basis)
    if basis.ndim != 2 or not 1 <= rows <= min(basis.shape[1], 20):
        raise ValueError("LLL requires 1 to 20 independent basis rows")
    # Each D is a leading Gram determinant. Lambda stores mu[i,j] * D[j+1].
    determinants = [1] + [0] * rows
    coefficients = [[0] * rows for _ in range(rows)]
    explored = -1
    k = 0
    while k < rows:
        if k > explored:
            explored = k
            current = coefficients[k]
            gram = basis[:k + 1] @ basis[k]
            for j in range(k + 1):
                value = gram[j]
                for i in range(j):
                    value = (determinants[i + 1] * value - current[i] * coefficients[j][i]) // determinants[i]
                current[j] = value
            determinants[k + 1] = current[k]
            if current[k] <= 0:
                raise ValueError("LLL basis rows must be independent")
        if k == 0:
            k += 1
            continue
        current = coefficients[k]
        previous = coefficients[k - 1]
        before, middle, after = determinants[k - 1:k + 2]
        adjacent = current[k - 1]
        if abs(adjacent) * 2 > middle:
            quotient = (2 * adjacent + middle) // (2 * middle)
            basis[k] -= quotient * basis[k - 1]
            adjacent -= quotient * middle
            current[k - 1] = adjacent
            for j in range(k - 1):
                current[j] -= quotient * previous[j]

        new_middle_numerator = before * after + adjacent * adjacent
        if 100 * new_middle_numerator < 99 * middle * middle:
            basis[k - 1], basis[k] = basis[k].copy(), basis[k - 1].copy()
            current[:k - 1], previous[:k - 1] = previous[:k - 1], current[:k - 1]
            new_middle = new_middle_numerator // middle
            determinants[k] = new_middle
            for j in range(k + 1, explored + 1):
                later = coefficients[j]
                lower, upper = later[k - 1:k + 1]
                later[k - 1] = (before * upper + adjacent * lower) // middle
                later[k] = (after * lower - adjacent * upper) // middle
            k = max(1, k - 1)
        else:
            for j in range(k - 2, -1, -1):
                denom = determinants[j + 1]
                if abs(current[j]) * 2 > denom:
                    quotient = (2 * current[j] + denom) // (2 * denom)
                    basis[k] -= quotient * basis[j]
                    current[j] -= quotient * denom
                    for i in range(j):
                        current[i] -= quotient * coefficients[j][i]
            k += 1
    return basis


BATCH_SIZE = 16


def batches_to_measure(size, limit):
    """Use evenly spaced disjoint row blocks with the same indices in each null."""
    count = size // BATCH_SIZE
    if count <= limit:
        return range(count)
    return [index * (count - 1) // (limit - 1) for index in range(limit)]


def lattice_scan(k, e, batch_ids):
    dimension = BATCH_SIZE
    log_unit_volume = dimension / 2 * log(pi) - lgamma(dimension / 2 + 1)
    gaussian = {
        rank: exp((rank * log(MODULUS) - log_unit_volume) / dimension)
        for rank in (0, 1, 2)
    }
    best = {}
    for batch in batch_ids:
        start = batch * dimension
        stop = start + dimension
        for name, columns in (
            ("R5 k min ratio", (k[start:stop],)),
            ("R5 (k,e) min ratio", (k[start:stop], e[start:stop])),
        ):
            basis, rank = modular_kernel(columns)
            reduced = lll(basis)
            squared_norms = np.einsum("ij,ij->i", reduced, reduced, dtype=object)
            shortest = reduced[int(squared_norms.argmin())]
            if any(sum(x * c for x, c in zip(col, shortest)) % MODULUS for col in columns):
                raise ArithmeticError("Reduced vector left the exact modular kernel")
            ratio = sqrt(min(squared_norms)) / gaussian[rank]
            if name not in best or ratio < best[name].value:
                detail = f"rows {start + 1:,}–{stop:,}, rank={rank}, {len(batch_ids):,} blocks"
                best[name] = Measure(ratio, detail, lower=True)
    return best
