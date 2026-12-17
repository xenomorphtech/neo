"""Run and reproduce the compression-offset measurements."""

import argparse
from collections import Counter
from fractions import Fraction
from functools import partial
from itertools import chain
from math import exp, lgamma, log, log2, sqrt
import os
from pathlib import Path
from time import monotonic

import numpy as np
import z3

import arx
from paths import (
    CONTROLS, REFERENCE, STATE_ZERO, base_block, block_signed_weight, byte_bit,
    mask_block, refine, result_key, ror, rotate_xor, schedule, search_pair, signed_add,
    signed_weight,
)


ROUNDS = 24
LIMIT = {"A": 8, "B": 16, "C": 16}
THRESHOLDS = (18.4, 32, 64, 128, 256)
C_BITS = {mask_block(*byte_bit(p, b)): (p, b) for p in range(64) for b in range(8)}
CANONICAL_BITS = (0, 1, 2, 6, 7, 11, 13, 15, 17, 18, 19, 22, 24, 25, 29, 30, 31)


def first_word(block_mask):
    return next(i for i, word in enumerate(block_mask) if word)


def rank_row(row, result, limit):
    for i, previous in enumerate(row):
        if previous.block_mask == result.block_mask:
            if result_key(previous) <= result_key(result):
                return
            del row[i]
            break
    row.append(result)
    row.sort(key=result_key)
    del row[limit:]


class Catalogue:
    def __init__(self, variant, size, coarse):
        self.variant = variant
        self.size = size
        self.coarse = coarse
        self.leaders = {layout: [[] for _ in range(size)] for layout in LIMIT}
        self.one_bit = {}
        self.seen = set()

    def evaluate(self, block_mask, *, wide=False, cover=None, width=32):
        stop = self.size if cover is None else cover
        settings = {"beam": 3, "breadth": 2}
        if wide:
            settings = {"beam": 7 if self.coarse else 12,
                        "breadth": 3 if self.coarse else 4, "thorough": True}
        results = []
        word = first_word(block_mask)
        layouts = ["B"]
        if not any(block_mask[8:]):
            layouts.append("A")
        is_c = width == 32 and block_mask in C_BITS
        if is_c:
            layouts.append("C")
        for rounds, trails in enumerate(search_pair(
            block_mask, stop, width=width, variant=self.variant, **settings
        ), 1):
            options = [refine(trail, block_mask, width) for trail in trails]
            options = [value for value in options if value is not None]
            if not options:
                raise RuntimeError(f"empty beam at round {rounds} for {block_mask}")
            result = min(options, key=result_key)
            results.append(result)
            if rounds > word:
                for layout in layouts:
                    rank_row(self.leaders[layout][rounds - 1], result, 5)
        if is_c:
            if block_mask in self.one_bit:
                previous = self.one_bit[block_mask]
                results = ([min(x, y, key=result_key) for x, y in zip(previous, results)]
                           + previous[len(results):])
            self.one_bit[block_mask] = results
        self.seen.add(block_mask)
        return results

    def evaluate_batch(self, masks):
        count = 0
        for block_mask in masks:
            if block_mask not in self.seen:
                self.evaluate(block_mask)
                count += 1
        return count

    def best(self, layout, rounds):
        return self.leaders[layout][rounds - 1][0]

    def seeds(self, layout, depth):
        seeds = {}
        for rounds in range(LIMIT[layout] + 1, self.size + 1):
            for best in self.leaders[layout][rounds - 1][:depth]:
                previous = seeds.get(best.block_mask)
                if previous is None or len(best.trail.trace) > len(previous.trail.trace):
                    seeds[best.block_mask] = best
        return seeds

    def widen(self, depth, all_positions=False):
        jobs = {}
        for layout in LIMIT:
            for mask, result in self.seeds(layout, depth).items():
                jobs[mask] = max(jobs.get(mask, 0), len(result.trail.trace))
        if all_positions:
            for position in range(64):
                word, _ = byte_bit(position, 0)
                low = mask_block(*byte_bit(position, 0))
                jobs[low] = self.size
                for rounds in range(word + 2, self.size + 1):
                    mask = self.best_byte(position, rounds)[1].block_mask
                    jobs[mask] = max(jobs.get(mask, 0), rounds)
        for mask, cover in jobs.items():
            self.evaluate(mask, wide=True, cover=cover)
        return len(jobs)

    def best_byte(self, position, rounds):
        masks = [mask_block(*byte_bit(position, b)) for b in range(8)]
        rank = [(b, self.one_bit[mask][rounds - 1]) for b, mask in enumerate(masks)]
        return min(rank, key=lambda pair: (result_key(pair[1])[:2], pair[0],
                                           result_key(pair[1])[2:]))


def mutate(result, limit, generation):
    original = result.block_mask
    base = base_block()
    full_mask = arx.MASK
    start = first_word(original)
    for word in range(max(0, start - 2), limit):
        paired = base[word] ^ original[word]
        digits = range(32) if word == start and generation == 2 else CANONICAL_BITS
        for bit in digits:
            for sign in (1, -1):
                new_word = base[word] ^ ((paired + sign * (1 << bit)) & full_mask)
                child = original[:word] + (new_word,) + original[word + 1:]
                if any(child) and block_signed_weight(child) <= generation:
                    yield child

    # At a direct schedule word, target either a zero first sum or cancellation
    # with the second sum or d. Expanded words always come from exact scheduling.
    for word in range(start + 1, min(limit, len(result.trail.trace))):
        step = result.trail.trace[word]
        before_message, t2 = step.sums[2], step.sums[4]
        for new_word in (before_message, before_message ^ t2, before_message ^ step.d):
            child = original[:word] + (new_word,) + original[word + 1:]
            if block_signed_weight(child) <= max(4, generation):
                yield child


def portfolio(variant, coarse):
    start = monotonic()
    cat = Catalogue(variant, ROUNDS, coarse)
    cat.evaluate_batch(C_BITS)
    print(f"{variant.name}: single-bit portfolio ({monotonic() - start:.1f} s)",
          flush=True)
    for generation in (2, 3, 4):
        batches = []
        for layout in ("A", "B"):
            ranked = cat.seeds(layout, 2 if coarse else 4)
            # Keep alternatives with an earlier initial injection in play.
            for word in range(LIMIT[layout] - 3, LIMIT[layout]):
                r = min(ROUNDS, LIMIT[layout] + 3)
                pool = [cat.one_bit[mask_block(word, b)][r - 1] for b in range(32)]
                for best in sorted(pool, key=result_key)[:(1 if coarse else 3)]:
                    ranked.setdefault(best.block_mask, best)
            adjust = partial(mutate, limit=LIMIT[layout], generation=generation)
            batches.append(chain.from_iterable(map(adjust, ranked.values())))
        count = cat.evaluate_batch(chain.from_iterable(batches))
        print(f"{variant.name}: signed-weight tier {generation}, {count} new masks "
              f"({monotonic() - start:.1f} s)", flush=True)
    count = cat.widen(2 if coarse else 5, all_positions=not coarse)
    print(f"{variant.name}: widened {count} block pairs "
          f"({monotonic() - start:.1f} s)", flush=True)
    return cat


def paired_block(block_mask, width):
    base = base_block(width)
    return base, tuple(x ^ dx for x, dx in zip(base, block_mask))


def symbolic_round(state, w, k, variant):
    a, b, c, d, e, f, g, h = state
    ror_bv = z3.RotateRight
    s1 = ror_bv(e, 6) ^ ror_bv(e, 11) ^ ror_bv(e, 25)
    s0 = z3.BitVecVal(0, a.size())
    for distance in variant.s0_rotations:
        s0 ^= ror_bv(a, distance)
    ch = e ^ f ^ g if variant.linear_ch else (e & f) ^ (~e & g)
    maj = (a & b) ^ (a & c) ^ (b & c)
    u = h + s1
    v = u + ch
    x = v + k
    t1 = x + w
    t2 = s0 + maj
    old_a, old_e = a, e
    a, e = t1 + t2, d + t1
    return (a, old_a, b, c, e, old_e, f, g), (u, v, x, t1, t2, a, e, ch, maj)


def reverse_round(state, w, k, variant, width):
    new_a, a, b, c, new_e, e, f, g = state
    mask = (1 << width) - 1
    s1 = rotate_xor(e, (6, 11, 25), width, mask)
    s0 = rotate_xor(a, variant.s0_rotations, width, mask)
    ch = e ^ f ^ g if variant.linear_ch else (e & f) ^ (~e & g)
    maj = (a & b) ^ (a & c) ^ (b & c)
    t1 = (new_a - s0 - maj) & mask
    d = (new_e - t1) & mask
    h = (t1 - s1 - ch - k - w) & mask
    return a, b, c, d, e, f, g, h


def z3_witness(result, variant=REFERENCE, width=32):
    rounds = len(result.trail.trace)
    base, other = paired_block(result.block_mask, width)
    words = schedule(base, rounds, width)
    words_prime = schedule(other, rounds, width)
    first = next((r for r, (w, wp) in enumerate(zip(words, words_prime)) if w != wp),
                 rounds)
    if any(any(step.sums + (step.ch, step.maj)) for step in result.trail.trace[:first]):
        return "UNSAT", None
    # The identical prefix is a permutation, so its output is unrestricted.
    initial = tuple(z3.BitVec(f"s{i}", width) for i in range(8))
    left = right = initial
    solver = z3.Solver()
    solver.set(timeout=20_000)
    for r in range(first, rounds):
        step = result.trail.trace[r]
        left, lt = symbolic_round(left, words[r], arx.K[r], variant)
        right, rt = symbolic_round(right, words_prime[r], arx.K[r], variant)
        for x, y, dx in zip(lt, rt, step.sums + (step.ch, step.maj)):
            solver.add(x ^ y == dx)
    for x, y, dx in zip(left, right, result.offset):
        solver.add(x - y == dx)
    status = solver.check()
    if status == z3.unknown:
        return "unknown (" + solver.reason_unknown() + ")", None
    if status == z3.unsat:
        return "UNSAT", None
    model = solver.model()
    witness = tuple(model.eval(word, model_completion=True).as_long() for word in initial)
    for r in range(first - 1, -1, -1):
        witness = reverse_round(witness, words[r], arx.K[r], variant, width)
    if width == 32 and variant == REFERENCE:
        x = arx.compress(witness, base, rounds)
        y = arx.compress(witness, other, rounds)
        assert tuple((u - v) & arx.MASK for u, v in zip(x, y)) == result.offset
    return "SAT", witness


def enumerate_small(result, width=5):
    """Exhaustively count a last-round-only trail via equal-size state classes."""
    rounds = len(result.trail.trace)
    base, other = paired_block(result.block_mask, width)
    mask = (1 << width) - 1
    words, words_prime = schedule(base, rounds, width), schedule(other, rounds, width)
    if words[:-1] != words_prime[:-1]:
        raise ValueError("enumerator requires identical schedule words before the last round")
    delta = (words[-1] - words_prime[-1]) & mask
    step = result.trail.trace[-1]
    assert step.sums[:3] == (0, 0, 0) and step.sums[4] == step.ch == step.maj == 0
    assert all(not any(s.sums + (s.ch, s.maj)) for s in result.trail.trace[:-1])
    assert all(x == 0 for i, x in enumerate(result.offset) if i not in (0, 4))
    triples = np.arange(1 << (3 * width), dtype=np.uint32)
    a, b, c = triples >> (2 * width), (triples >> width) & mask, triples & mask
    s0 = ror(a, 2, width, mask) ^ ror(a, 13, width, mask) ^ ror(a, 22, width, mask)
    t2 = (s0 + ((a & b) ^ (a & c) ^ (b & c))) & mask
    d = np.arange(1 << width, dtype=np.uint32)
    output_classes = path_classes = 0
    for t1 in range(1 << width):
        changed = (t1 - delta) & mask
        a1, a2 = (t1 + t2) & mask, (changed + t2) & mask
        e1, e2 = (t1 + d) & mask, (changed + d) & mask
        hit_a = ((a1 - a2) & mask) == result.offset[0]
        hit_e = ((e1 - e2) & mask) == result.offset[4]
        output_classes += int(hit_a.sum()) * int(hit_e.sum())
        if t1 ^ changed == step.sums[3]:
            path_classes += (int(np.count_nonzero(hit_a & ((a1 ^ a2) == step.sums[5])))
                             * int(np.count_nonzero(hit_e & ((e1 ^ e2) == step.sums[6]))))
    multiplicity = 1 << (3 * width)
    return output_classes * multiplicity, path_classes * multiplicity


def small_results():
    rows = []
    for rounds in range(1, 5):
        # At width five the bit numbering is local to the word.
        block_mask = mask_block(rounds - 1, 4)
        result = refine(list(search_pair(block_mask, rounds, width=5))[-1][0], block_mask, 5)
        output, path = enumerate_small(result)
        rows.append((rounds, result, output, path))
    return rows


def poisson_tail(count, mean, upper):
    if mean == 0:
        return float(not upper or count == 0)
    term = exp(count * log(mean) - mean - lgamma(count + 1))
    total = term
    k = count
    while term > total * 1e-15:
        if upper:
            k += 1
            term *= mean / k
        else:
            if k == 0:
                break
            term *= k / mean
            k -= 1
        total += term
    return total


def poisson_interval(count):
    """Two-sided 95% Garwood interval for a Poisson mean."""
    def bound(lo, hi, upper_tail):
        for _ in range(45):
            mid = (lo + hi) / 2
            below = poisson_tail(count, mid, upper_tail) < 0.025
            if below == upper_tail:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    span = 12 * sqrt(count + 1) + 12
    lo = 0.0 if count == 0 else bound(max(0.0, count - span), float(count), True)
    hi = bound(float(count), count + span, False)
    return lo, hi


def count_sample(rounds, block_mask, offset, exponent, seed):
    base, other = paired_block(block_mask, 32)
    rng = np.random.default_rng(seed)
    n = 1 << exponent
    count = 0
    for start in range(0, n, 1 << 16):
        states = rng.integers(0, 1 << 32, (8, min(1 << 16, n - start)), dtype=np.uint32)
        left = arx.compress(states, base, rounds)
        right = arx.compress(states, other, rounds)
        hit = np.ones(states.shape[1], dtype=bool)
        for u, v, delta in zip(left, right, offset):
            hit &= (u - v) == delta
        count += int(hit.sum())
    return count


def sample(result, exponent, seed):
    rounds = len(result.trail.trace)
    n = 1 << exponent
    count = count_sample(rounds, result.block_mask, result.offset, exponent, seed)
    return count, n * 2.0 ** -result.cost, poisson_interval(count)


def projected_rotation_counts(rotations, selector_shifts):
    """Exact signed sum distribution given one top-bit input flip."""
    top = 1 << 31
    active = rotate_xor(top, rotations, 32, arx.MASK)
    prefixes = {0: 1}
    for bit in range(32):
        contribution = rotate_xor(1 << bit, rotations, 32, arx.MASK) & active
        next_prefixes = Counter()
        for value, multiplicity in prefixes.items():
            next_prefixes[value] += multiplicity
            next_prefixes[value ^ contribution] += multiplicity
        prefixes = next_prefixes
    offsets = Counter()
    for value, multiplicity in prefixes.items():
        for shift in selector_shifts:
            offsets[(2 * value - active + shift) & arx.MASK] += multiplicity
    return offsets


def exact_two_active_rounds(rounds, block_mask, variant=REFERENCE):
    """Exact signed output law when the penultimate word flips its top bit."""
    base, other = paired_block(block_mask, 32)
    a, b = schedule(base, rounds), schedule(other, rounds)
    top = 1 << 31
    if a[:-2] != b[:-2] or a[-2] ^ b[-2] != top:
        raise ValueError("requires the first change to be a penultimate-round top bit")
    shifts = (top, top) if variant.linear_ch else (0, top)
    first_sum = projected_rotation_counts((6, 11, 25), shifts)
    second_sum = projected_rotation_counts(variant.s0_rotations, (0, top))
    distribution = Counter()
    for x, x_count in first_sum.items():
        t1 = (x + a[-1] - b[-1]) & arx.MASK
        for t2, y_count in second_sum.items():
            delta = ((t1 + t2) & arx.MASK, top, 0, 0, t1, top, 0, 0)
            distribution[delta] += x_count * y_count
    assert distribution.total() == 1 << 66
    return distribution


def hex_words(words):
    return " ".join(f"{x:08x}" for x in words)


def number(x):
    if x == int(x):
        return str(int(x))
    return f"{x:.3f}"


def list_weights(weights):
    return ",".join(map(str, weights))


def probability_label(result):
    return "exact" if result.cost == 0 else "heuristic"


def exact_final_offset(result, rounds):
    if first_word(result.block_mask) >= rounds:
        return STATE_ZERO
    if first_word(result.block_mask) == rounds - 1 and rounds <= 16:
        base, other = paired_block(result.block_mask, 32)
        signed = (base[rounds - 1] - other[rounds - 1]) & arx.MASK
        return (signed, 0, 0, 0, signed, 0, 0, 0)
    return None


def profiles(result):
    state = STATE_ZERO
    history = []
    for step in result.trail.trace:
        t1, t2, a, e = step.sums[3:]
        af = signed_add(t1, t2, a, 32, step.forced, 4)
        ef = signed_add(step.d, t1, e, 32, step.forced, 4)
        aw, ew = signed_weight(af[1]), signed_weight(ef[1])
        state = (aw, *state[:3], ew, *state[4:7])
        history.append(sum(state))
    return list_weights(map(signed_weight, result.offset)), list_weights(history)


def best_c0(cat, rounds):
    return min(
        (cat.one_bit[mask_block(*byte_bit(p, 0))][rounds - 1] for p in range(64)
         if byte_bit(p, 0)[0] < rounds),
        key=result_key,
    )


def selected(cat, layout, rounds):
    return best_c0(cat, rounds) if layout == "C₀" else cat.best(layout, rounds)


def mask_description(mask):
    words = ", ".join(f"w{i}={word:08x}" for i, word in enumerate(mask) if word)
    if mask in C_BITS:
        p, b = C_BITS[mask]
        return f"{words} (p={p}, b={b})"
    return words


def add_round_tables(lines, reference):
    for layout in (*LIMIT, "C₀"):
        lines.extend((
            f"### Layout {layout}", "",
            "| R | Signed path W | XOR W | Block XOR mask | Signed Δ (hex) | Word weights | Round weights |",
            "|---:|---:|---:|---|---|---|---|",
        ))
        for rounds in range(1, ROUNDS + 1):
            best = selected(reference, layout, rounds)
            tag = "" if probability_label(best) == "exact" else "~"
            words, history = profiles(best)
            lines.append(
                f"| {rounds} | {tag}{number(best.cost)} | {tag}{best.trail.xor_cost} | "
                f"{mask_description(best.block_mask)} | `{hex_words(best.offset)}` | "
                f"`{words}` | `{history}` |"
            )
        lines.append("")


def add_thresholds(lines, reference):
    lines.extend((
        "## First strict threshold crossing", "",
        "The rounds below are heuristic crossings of the active-path scores, "
        "including the restricted bit-zero case. The literal zero-mask optima "
        "of A and B cross none of the thresholds (exact).", "",
        "| Layout | " + " | ".join(map(str, THRESHOLDS)) + " |",
        "|---|" + "---:|" * len(THRESHOLDS),
    ))
    for layout in (*LIMIT, "C₀"):
        rounds = [
            next((str(r) for r in range(1, ROUNDS + 1)
                  if selected(reference, layout, r).cost > threshold), "none")
            for threshold in THRESHOLDS
        ]
        lines.append(f"| {layout} | " + " | ".join(rounds) + " |")
    lines.append("")


def add_z3(lines, reference):
    lines.extend((
        "## Realizability at width 32", "",
        "Each SAT result is an exact existence check on both copies and all "
        "modeled intermediate differences. The solver timeout is 20 seconds "
        "per check. Each witness is in state-word order.", "",
        "| R | Layout | Status | State witness (hex) |",
        "|---:|---|---|---|",
    ))
    memo = {}
    for r in range(1, 7):
        for layout in (*LIMIT, "C₀"):
            result = selected(reference, layout, r)
            if result not in memo:
                memo[result] = z3_witness(result)
            status, witness = memo[result]
            words = f"`{hex_words(witness)}`" if witness is not None else "—"
            lines.append(f"| {r} | {layout} | {status} | {words} |")
    lines.append("")


def add_small(lines):
    lines.extend((
        "## Exhaustive width-five counts", "",
        "A, B and unrestricted C share the last-word top-bit optimum in "
        "these rounds. The table also checks C₀ with the low bit of that word. "
        "Each row covers all 1,099,511,627,776 states exactly by counting equal-size classes.",
        "", "| R | Case | Signed Δ at a and e (hex) | Exact output hits | Exact path hits | Model W |",
        "|---:|---|---:|---:|---:|---:|",
    ))
    for rounds, best, output, path in small_results():
        lines.append(f"| {rounds} | A, B, C | {best.offset[0]:02x} | "
                     f"{output:,} | {path:,} | 0 (exact) |")
        mask = mask_block(rounds - 1, 0)
        trails = list(search_pair(mask, rounds, width=5, beam=4, breadth=4, thorough=True))[-1]
        low = min((refine(trail, mask, 5) for trail in trails), key=result_key)
        low_output, low_path = enumerate_small(low)
        lines.append(f"| {rounds} | C₀ | {low.offset[0]:02x} | {low_output:,} | "
                     f"{low_path:,} | {number(low.cost)} (heuristic) |")
    lines.append("")


def sample_choices(cat):
    active_r8 = cat.best("C", 8).block_mask
    eligible = [mask for mask in C_BITS if first_word(mask) < 4]
    fixed_active = min(eligible, key=lambda m: result_key(cat.one_bit[m][7]))
    for rounds in range(4, 9):
        yield rounds, "Per-round winner", cat.best("C", rounds)
        yield rounds, "Fixed at R=8 winner", cat.one_bit[active_r8][rounds - 1]
        yield rounds, "Fixed and active at R=4", cat.one_bit[fixed_active][rounds - 1]


def add_sample(lines, reference, exponent):
    lines.extend((
        "## Uniform-state samples at width 32", "",
        f"Each distinct round and block-pair row draws {1 << exponent:,} independent "
        "uniform states. Rows sharing the same experiment reuse its sample. The table "
        "shows the expected count under the signed-path model and the 95% Garwood "
        "interval for the mean of a Poisson count. Counts and intervals are sampled. "
        "The expectation is exact for W=0 and heuristic otherwise.", "",
        "| R | Selection | p | b | Signed Δ (hex) | Observed | Expected | 95% interval |",
        "|---:|---|---:|---:|---|---:|---:|---:|",
    ))
    memo = {}
    for r, label, result in sample_choices(reference):
        if result not in memo:
            p, b = C_BITS[result.block_mask]
            seed = 0xE100 + 512 * r + 8 * p + b
            memo[result] = sample(result, exponent, seed)
        observed, expected, (lower, upper) = memo[result]
        exact_offset = exact_final_offset(result, r)
        if exact_offset is not None:
            expected_hits = 1 << exponent if result.offset == exact_offset else 0
            assert observed == expected_hits
        coordinate, bit = C_BITS[result.block_mask]
        forecast = f"{int(expected):,}" if result.cost == 0 else f"{expected:.6g}"
        lines.append(
            f"| {r} | {label} | {coordinate} | {bit} | `{hex_words(result.offset)}` | "
            f"{observed:,} | {forecast} | [{lower:,.3f}, {upper:,.3f}] |"
        )
    lines.append("")


def add_controls(lines, reference, controls):
    for layout in (*LIMIT, "C₀"):
        lines.extend((
            f"### Layout {layout}", "",
            "| R | Reference W | XOR selector W | Duplicate rotation W | Both W |",
            "|---:|---:|---:|---:|---:|",
        ))
        for rounds in range(1, ROUNDS + 1):
            results = [selected(cat, layout, rounds) for cat in (reference, *controls)]
            scores = [("" if probability_label(result) == "exact" else "~")
                      + number(result.cost) for result in results]
            lines.append(f"| {rounds} | " + " | ".join(scores) + " |")
        lines.append("")


def add_c_positions(lines, reference):
    lines.extend((
        "## All byte positions", "",
        "Entries are `best W @ b / W at b=0` for the given byte and round. "
        "A tilde marks a heuristic score. Unsuffixed zero is exact. Before "
        "the byte's word enters the rounds, the signed offset is zero for every state. "
        "At entry, the signed offset is deterministic for every bit, even when the "
        "table's best single-path score is positive.", "",
    ))
    for start in range(1, ROUNDS + 1, 8):
        stop = min(start + 8, ROUNDS + 1)
        rounds = list(range(start, stop))
        lines.extend((
            f"### Rounds {start}–{stop - 1}", "",
            "| p | " + " | ".join(map(str, rounds)) + " |",
            "|---:|" + "---:|" * len(rounds),
        ))
        for position in range(64):
            cells = []
            for r in rounds:
                bit, result = reference.best_byte(position, r)
                low = reference.one_bit[mask_block(*byte_bit(position, 0))][r - 1]
                best_label = "~" if result.cost else ""
                low_label = "~" if low.cost else ""
                cells.append(f"{best_label}{number(result.cost)} @ {bit} / "
                             f"{low_label}{number(low.cost)}")
            lines.append(f"| {position} | " + " | ".join(cells) + " |")
        lines.append("")


def add_two_round_counts(lines, exponent):
    def wide_result(mask, rounds):
        trails = list(search_pair(mask, rounds, beam=12, breadth=4, thorough=True))[-1]
        return min((refine(trail, mask) for trail in trails), key=result_key)

    lines.extend((
        "## Exact modes for selected pairs with two active rounds", "",
        "Each pair flips the penultimate schedule word's top bit. "
        "The signed offset selected by the characteristic beam is an exact mode "
        "for each fixed pair. The sample is independent of the earlier experiments. "
        "Its interval is a sampled 95% Poisson interval for the mean count.", "",
        "| R | p | b | Exact support size | Beam-selected signed Δ (hex) | Exact p | Exact W | "
        "Path W (heuristic) | Sample count | Path expected count (heuristic) | "
        "Exact expected count | 95% interval |",
        "|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|",
    ))
    for r in (5, 9, 17):
        block_mask = mask_block(r - 2, 31)
        p, b = C_BITS[block_mask]
        distribution = exact_two_active_rounds(r, block_mask)
        result = wide_result(block_mask, r)
        delta = result.offset
        assert distribution[delta] == max(distribution.values())
        probability = Fraction(distribution[delta], distribution.total())
        observed = count_sample(r, block_mask, delta, exponent, 0xE500 + r)
        lower, upper = poisson_interval(observed)
        expectation = number(float(probability * (1 << exponent)))
        model = (1 << exponent) * 2.0 ** -result.cost
        lines.append(
            f"| {r} | {p} | {b} | {len(distribution)} | `{hex_words(delta)}` | "
            f"{probability} | {number(-log2(probability))} | {number(result.cost)} | "
            f"{observed:,} | {model:.6g} | {expectation} | "
            f"[{lower:,.3f}, {upper:,.3f}] |"
        )
    labels = ("the reference", "the XOR selector", "the duplicate rotation", "both changes")
    scores = []
    for label, variant in zip(labels, (REFERENCE, *CONTROLS)):
        distribution = exact_two_active_rounds(5, mask_block(3, 31), variant)
        probability = Fraction(max(distribution.values()), distribution.total())
        scores.append(f"{number(-log2(probability))} for {label}")
    lines.extend(("", f"For each fixed pair the exact modal W is {', '.join(scores)}.", ""))
    fixed = mask_block(3, 31)
    for rounds in (5, 6):
        result = wide_result(fixed, rounds)
        status, witness = z3_witness(result)
        state = f" with witness `{hex_words(witness)}`" if witness is not None else ""
        lines.append(f"For the fixed pair p=12 and b=7 at R={rounds}, the full "
                     f"characteristic with heuristic W={number(result.cost)} is {status}{state}.")
    lines.append("")


def write_results(path, reference, controls, sample_exponent):
    lines = [
        "# Compression offset measurements", "",
        "Words and bytes use zero-based indices. Word order is a through h. "
        "In score tables, a leading tilde marks a heuristic result and unmarked "
        "zero scores are exact. XOR W counts the underlying XOR characteristic. "
        "Signed path W adds the cost of selecting the reported signed offset. "
        "Hex offsets and weight profiles identify the selected paths. "
        "Word weights are minimal signed-binary weights of the final eight words. "
        "Round weights sum those weights across the eight state words after each "
        "round, using local signed refinements for earlier words.", "",
        "## Exact results for late differences", "",
        "A and B as written allow the zero block mask. Their literal optima are "
        "W=0 and Δ=(0,0,0,0,0,0,0,0) at every round, with eight zero weights. "
        "A nonzero mask in a word beyond the evaluated rounds gives the same "
        "result at R=1–7 in A and R=1–15 in B and C. "
        "The tables use active masks, with at least one differing schedule word "
        "in the evaluated prefix.", "",
        "When the only active schedule difference is in the last evaluated round, "
        "the signed offset has probability one and equals the modular difference "
        "of those schedule words in a and e, with zeros elsewhere. This gives "
        "exact active output optima at R=1–8 for A and R=1–16 for B, C and C₀. "
        "A top-bit change also makes the whole selected XOR path deterministic. "
        "C₀ fixes the bit within each byte to zero and can still have a positive "
        "single-path score at a deterministic output.", "",
        "## Best active paths", "",
    ]
    add_round_tables(lines, reference)
    add_thresholds(lines, reference)
    add_z3(lines, reference)
    add_small(lines)
    add_sample(lines, reference, sample_exponent)
    add_two_round_counts(lines, sample_exponent)
    lines.extend((
        "## Controls", "",
        "The XOR selector column changes Ch alone. The duplicate rotation column "
        "sets S0 to the XOR of two copies of the two-bit rotation alone. The last "
        "column applies both changes. All columns use the active-mask convention.",
        "",
    ))
    add_controls(lines, reference, controls)
    add_c_positions(lines, reference)
    path.write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("RESULTS.md"))
    parser.add_argument("--coarse", action="store_true",
                        help="use fewer block seeds and a narrower refinement beam")
    parser.add_argument("--sample-exponent", type=int, default=20,
                        help="draw 2**N states for each distinct sample (default 20)")
    args = parser.parse_args()
    if args.sample_exponent < 0:
        parser.error("--sample-exponent must be nonnegative")
    if hasattr(os, "sched_getaffinity"):
        os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    reference = portfolio(REFERENCE, args.coarse)
    controls = tuple(portfolio(variant, args.coarse) for variant in CONTROLS)
    write_results(args.output, reference, controls, args.sample_exponent)


if __name__ == "__main__":
    main()
