"""Bounded characteristic search for the compression in arx.py.

Differences inside the round model are XOR masks, as in charsearch.py.
At the output, a signed modular difference is imposed on each surviving word.
"""

from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from math import log2

from arx import K


STATE_ZERO = (0,) * 8
BLOCK_ZERO = (0,) * 16


@dataclass(frozen=True)
class Variant:
    name: str = "reference"
    linear_ch: bool = False
    s0_rotations: tuple[int, ...] = (2, 13, 22)


REFERENCE = Variant()
CONTROLS = (
    Variant("xor_ch", linear_ch=True),
    Variant("duplicate_s0", s0_rotations=(2, 2)),
    Variant("both", linear_ch=True, s0_rotations=(2, 2)),
)


def ror(x, n, width, mask):
    n %= width
    return ((x >> n) | (x << (width - n))) & mask


def rotate_xor(x, rotations, width, mask):
    value = 0
    for n in rotations:
        value ^= ror(x, n, width, mask)
    return value


def base_block(width=32):
    mask = (1 << width) - 1
    return (0,) * 8 + (1 << (width - 1),) + (0,) * 6 + (256 & mask,)


def schedule(block, rounds, width=32):
    mask = (1 << width) - 1
    w = list(block)
    for t in range(16, rounds):
        x, y = w[t - 15], w[t - 2]
        s0 = rotate_xor(x, (7, 18), width, mask) ^ (x >> 3)
        s1 = rotate_xor(y, (17, 19), width, mask) ^ (y >> 10)
        w.append((w[t - 16] + s0 + w[t - 7] + s1) & mask)
    return tuple(w[:rounds])


def mask_block(word, bit):
    return BLOCK_ZERO[:word] + (1 << bit,) + BLOCK_ZERO[word + 1:]


def byte_bit(position, bit):
    """Byte positions are in big-endian word order; bit zero is its LSB."""
    word, byte = divmod(position, 4)
    return word, 8 * (3 - byte) + bit


def signed_weight(value, width=32):
    """Minimum count of signed powers of two modulo 2**width (NAF)."""
    mask = (1 << width) - 1
    value &= mask
    weight = 0
    while value:
        if value & 1:
            value += 1 if value & 2 else -1
            weight += 1
        value = (value & mask) >> 1
        mask >>= 1
    return weight


def add_cost(a, b, g, width):
    """Exact Lipmaa–Moriai XOR transition cost, or None if impossible."""
    low = (1 << (width - 1)) - 1
    q = a ^ b
    carry = q ^ g
    if carry & 1:
        return None
    active = q | (carry ^ a)
    if ((carry >> 1) ^ a) & ~active & low:
        return None
    return (active & low).bit_count()


def min_add(a, b, width):
    """Best single local output by backward DP on the XOR of the carries."""
    zero = one = (0, 0, 0)
    for i in range(width - 1, -1, -1):
        abit, bbit = (a >> i) & 1, (b >> i) & 1
        q = abit ^ bbit
        free = min(zero, one)
        agreed = one if abit else zero
        new = []
        for carry in (0, 1):
            gamma = q ^ carry
            unconstrained = q or carry != abit
            cost, weight, output = free if unconstrained else agreed
            new.append((cost + int(unconstrained and i < width - 1),
                        weight + gamma, output | (gamma << i)))
        zero, one = new
    return zero[2]


@lru_cache(maxsize=100_000)
def add_choices(a, b, width, breadth, thorough):
    if a > b:
        return add_choices(b, a, width, breadth, thorough)
    top = 1 << (width - 1)
    if (a | b) & (top - 1) == 0:
        return ((0, a ^ b),)
    mask = (top << 1) - 1
    q = a ^ b
    candidates = {q, (a + b) & mask, (a - b) & mask, (b - a) & mask}
    if thorough:
        candidates.add(min_add(a, b, width))
        candidates.add((-a - b) & mask)
        # A flip adjacent to a free carry can improve the next round's masks.
        free_carries = ((a | b) << 1) & mask
        while free_carries:
            bit = free_carries & -free_carries
            candidates.add(q ^ bit)
            free_carries ^= bit
    possible = []
    for output in candidates:
        cost = add_cost(a, b, output, width)
        if cost is not None:
            possible.append((cost, output))
    possible.sort(key=lambda pair: (pair[0], pair[1].bit_count(), pair[1]))
    return tuple(possible[:breadth])


def selector_choices(fixed, free, target, breadth, thorough):
    cost = free.bit_count()
    if free == 0 or breadth == 1:
        return ((cost, fixed),)
    fills = {0, target & free}
    if thorough:
        fills.add(free)
        bits = free
        while bits and len(fills) < breadth + 2:
            bit = bits & -bits
            fills.add(bit)
            bits ^= bit
    ordered = sorted(fills, key=lambda fill: (
        min(fill.bit_count(), (fill ^ (target & free)).bit_count()),
        fill.bit_count(), fill,
    ))
    return tuple((cost, fixed | fill) for fill in ordered[:breadth])


def sign_pattern(gamma, offset, width):
    """Non-top bits of gamma whose bit in the first copy must be zero."""
    negative = ((gamma - offset) & ((1 << width) - 1)) >> 1
    if (gamma - offset) & 1 or negative & ~gamma:
        return None
    return negative


@dataclass(frozen=True, slots=True)
class Step:
    # h+s1, +ch, +K, +w, s0+maj, t1+t2, d+t1.
    sums: tuple[int, ...]
    ch: int
    maj: int
    s0: int
    d: int
    forced: int | None


@dataclass(frozen=True, slots=True)
class Trail:
    xor_cost: int
    state: tuple[int, ...]
    trace: tuple[Step, ...]


EMPTY = Trail(0, STATE_ZERO, ())


def trail_key(trail):
    return trail.xor_cost, sum(x.bit_count() for x in trail.state), trail.state


def next_cost_lower_bound(state, width, variant):
    """Unavoidable selector and first-addition XOR costs of the next round."""
    a, b, c, _, e, f, g, h = state
    mask = (1 << width) - 1
    low = mask >> 1
    s1 = rotate_xor(e, (6, 11, 25), width, mask)
    s0 = rotate_xor(a, variant.s0_rotations, width, mask)
    ch_free = 0 if variant.linear_ch else e | (f ^ g)
    maj_free = (a ^ b) | (a ^ c)
    return (ch_free.bit_count() + maj_free.bit_count() + ((h ^ s1) & low).bit_count()
            + ((s0 ^ a) & ~maj_free & low).bit_count())


def step_choices(trail, w, w_prime, width, variant, breadth, thorough):
    a, b, c, d, e, f, g, h = trail.state
    dw = w ^ w_prime
    mask = (1 << width) - 1
    if not any(trail.state) and dw == 0:
        step = Step((0,) * 7, 0, 0, 0, 0, 0)
        yield Trail(trail.xor_cost, STATE_ZERO, trail.trace + (step,))
        return
    forced = (w - w_prime) & mask if not any(trail.state) else None
    s1 = rotate_xor(e, (6, 11, 25), width, mask)
    s0 = rotate_xor(a, variant.s0_rotations, width, mask)
    if variant.linear_ch:
        chs = ((0, e ^ f ^ g),)
    else:
        ch_free = e | (f ^ g)
        chs = selector_choices(f & ~ch_free, ch_free, h ^ s1, breadth, thorough)
    maj_free = (a ^ b) | (a ^ c)
    majs = selector_choices(a & ~maj_free, maj_free, s0, breadth, thorough)

    heads = [(cost, (u,), 0) for cost, u in add_choices(h, s1, width, breadth, thorough)]
    for operands in (chs, ((0, 0),), ((0, dw),)):
        extended = []
        for cost, sums, ch in heads:
            for selector_cost, operand in operands:
                for add_weight, output in add_choices(
                    sums[-1], operand, width, breadth, thorough
                ):
                    extended.append((cost + selector_cost + add_weight,
                                     sums + (output,), operand if len(sums) == 1 else ch))
        extended.sort(key=lambda x: (x[0], x[1][-1].bit_count(), x[1]))
        heads = extended[:breadth]
    tails = [(mc + ac, maj, t2) for mc, maj in majs
             for ac, t2 in add_choices(s0, maj, width, breadth, thorough)]
    tails.sort(key=lambda x: (x[0], x[2].bit_count(), x[2], x[1]))
    for (hc, sums, ch), (tc, maj, t2) in product(heads, tails[:breadth]):
        t1 = sums[-1]
        if forced is not None and sign_pattern(t1, forced, width) is None:
            continue
        for (ac, new_a), (ec, new_e) in product(
            add_choices(t1, t2, width, breadth, thorough),
            add_choices(d, t1, width, breadth, thorough),
        ):
            if forced is not None and any(
                sign_pattern(new, forced, width) is None for new in (new_a, new_e)
            ):
                continue
            state = (new_a, a, b, c, new_e, e, f, g)
            step = Step(sums + (t2, new_a, new_e), ch, maj, s0, d, forced)
            yield Trail(trail.xor_cost + hc + tc + ac + ec, state, trail.trace + (step,))


def search_pair(block_mask, rounds, *, width=32, variant=REFERENCE, beam=2,
                breadth=2, thorough=False):
    """Yield the surviving trails after each round for one fixed block pair."""
    block = base_block(width)
    paired = tuple(x ^ dx for x, dx in zip(block, block_mask))
    words = schedule(block, rounds, width)
    words_prime = schedule(paired, rounds, width)
    trails = [EMPTY]
    for round_number, (w, wp) in enumerate(zip(words, words_prime), 1):
        unique = {}
        for trail in trails:
            for candidate in step_choices(trail, w, wp, width, variant, breadth, thorough):
                seen = unique.get(candidate.state)
                if seen is None or candidate.xor_cost < seen.xor_cost:
                    unique[candidate.state] = candidate
        by_cost = sorted(unique.values(), key=trail_key)
        trails = by_cost[:beam]
        if thorough and len(by_cost) > beam and round_number < rounds:
            keep = by_cost[:(beam + 1) // 2]
            alternatives = sorted(
                by_cost[len(keep):],
                key=lambda trail: trail.xor_cost
                + next_cost_lower_bound(trail.state, width, variant),
            )
            trails = keep + alternatives[:beam - len(keep)]
        yield trails


@lru_cache(maxsize=None)
def carry_table(a, b, gamma, sign, carry_xor):
    """Counts for the pair of real carries, conditional on local bit values."""
    rows = []
    for carry in range(4):
        c, cp = carry >> 1, carry & 1
        outgoing = [0] * 4
        for x, y in product((0, 1), repeat=2):
            z = x + y + c
            zp = (x ^ a) + (y ^ b) + cp
            next_pair = (z & 2) | (zp >> 1)
            if (z ^ zp) & 1 != gamma:
                continue
            if sign != -1 and (z & 1) != sign:
                continue
            if carry_xor != -1 and ((z ^ zp) >> 1) != carry_xor:
                continue
            outgoing[next_pair] += 1
        rows.append(tuple(outgoing))
    return tuple(rows)


def carry_product(counts, table):
    c0, c1, c2, c3 = counts
    r0, r1, r2, r3 = table
    return (
        c0 * r0[0] + c1 * r1[0] + c2 * r2[0] + c3 * r3[0],
        c0 * r0[1] + c1 * r1[1] + c2 * r2[1] + c3 * r3[1],
        c0 * r0[2] + c1 * r1[2] + c2 * r2[2] + c3 * r3[2],
        c0 * r0[3] + c1 * r1[3] + c2 * r2[3] + c3 * r3[3],
    )


@lru_cache(maxsize=100_000)
def signed_add(a, b, gamma, width, forced, beam):
    """Best signed refinement found for one addition's XOR transition.

    For a specified signed offset the dyadic count is exact under the local
    uniform-operand model. Choosing the offset uses a small orientation beam.
    """
    if a > b:
        return signed_add(b, a, gamma, width, forced, beam)
    if gamma & ((1 << (width - 1)) - 1) == 0:
        return None if forced not in (None, gamma) else (0.0, gamma)
    required = None if forced is None else sign_pattern(gamma, forced, width)
    if forced is not None and required is None:
        return None
    orientations = {(1, 0, 0, 0): 0}
    if gamma.bit_count() <= 4:
        beam = max(beam, 1 << gamma.bit_count())
    q = a ^ b ^ gamma
    for bit in range(width):
        ak, bk, gk = (a >> bit) & 1, (b >> bit) & 1, (gamma >> bit) & 1
        top = bit == width - 1
        if top or gk == 0:
            signs = (-1,)
        elif forced is None:
            signs = (1, 0)
        else:
            signs = (1 ^ ((required >> bit) & 1),)
        next_carry = -1 if top else (q >> (bit + 1)) & 1
        updated = {}
        for sign in signs:
            table = carry_table(ak, bk, gk, sign, next_carry)
            for counts, negative in orientations.items():
                new = carry_product(counts, table)
                if any(new):
                    value = negative | ((sign == 0) << bit)
                    if new not in updated or value < updated[new]:
                        updated[new] = value
        if not updated:
            return None
        ordered = sorted(updated, key=lambda counts: (-sum(counts), updated[counts]))
        orientations = {counts: updated[counts] for counts in ordered[:beam]}
    counts = max(orientations, key=lambda c: (sum(c), -orientations[c]))
    offset = (gamma - 2 * orientations[counts]) & ((1 << width) - 1)
    joint_cost = 2 * width - log2(sum(counts))
    return joint_cost - add_cost(a, b, gamma, width), offset


@dataclass(frozen=True, slots=True)
class Result:
    cost: float
    offset: tuple[int, ...]
    trail: Trail
    block_mask: tuple[int, ...]


def refine(trail, block_mask, width=32, beam=4):
    """Refine the last four a/e pairs (the surviving output words)."""
    offset_a, offset_e = [], []
    signed_cost = float(trail.xor_cost)
    for step in reversed(trail.trace[-4:]):
        _, _, _, t1, t2, a, e = step.sums
        fa = signed_add(t1, t2, a, width, step.forced, beam)
        fe = signed_add(step.d, t1, e, width, step.forced, beam)
        if fa is None or fe is None:
            return None
        signed_cost += fa[0] + fe[0]
        offset_a.append(fa[1])
        offset_e.append(fe[1])
    dormant = [0] * max(0, 4 - len(trail.trace))
    offset = tuple(offset_a + dormant + offset_e + dormant)
    return Result(signed_cost, offset, trail, block_mask)


def result_key(result):
    return (result.cost, result.trail.xor_cost,
            sum(signed_weight(x) for x in result.offset),
            result.block_mask, result.offset)


def block_signed_weight(block_mask, width=32):
    base = base_block(width)
    return sum(signed_weight(x - (x ^ dx), width) for x, dx in zip(base, block_mask))
