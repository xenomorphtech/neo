"""Run the modular-offset measurements and check selected paths as bit-vectors."""

import argparse
import json
from fractions import Fraction
from math import log2

import z3

import arx
from paths import (
    BITS, MASK, SAMPLE_SIZE, SAMPLING, S1, SIGNED_SET, VARIANTS, ZERO,
    Beam, RoundTable, carry_cases, input_rows, offset, transitions, weight,
)


ROUNDS = (8, 9, 10, 12, 14, 16, 20, 24)
THRESHOLDS = (18.4, 32, 64, 128)
SOLVER_LIMIT = 20_000


def schedule_offsets(base, bit):
    other = list(base)
    other[7] ^= 1 << bit
    return offset(arx.schedule(list(base) + arx.C), arx.schedule(other + arx.C))


def schedule_support():
    """Return schedule words with a dependency path from word seven."""
    dependent = {7}
    for t in range(16, 64):
        if any(t - lag in dependent for lag in (16, 15, 7, 2)):
            dependent.add(t)
    return tuple(sorted(dependent))


def exact_schedule_counterexample(bit):
    """Give same-sign input pairs with different expanded offsets, when found."""
    first = list(ZERO)
    baseline = schedule_offsets(first, bit)
    for other_bit in range(BITS):
        if other_bit == bit:
            continue
        second = list(ZERO)
        second[7] = 1 << other_bit
        changed = schedule_offsets(second, bit)
        for t in schedule_support():
            if t >= 16 and baseline[t] != changed[t]:
                first_xor = schedule_xor(first, bit, t)
                second_xor = schedule_xor(second, bit, t)
                if first_xor != second_xor:
                    return {"other_bit": other_bit, "round": t,
                            "modular": [hex(baseline[t]), hex(changed[t])],
                            "xor": [hex(first_xor), hex(second_xor)]}
    return None


def schedule_xor(base, bit, t):
    other = list(base)
    other[7] ^= 1 << bit
    return arx.schedule(list(base) + arx.C)[t] ^ arx.schedule(other + arx.C)[t]


def choice(e, f, g, selector):
    return e ^ f ^ g if selector == "xor" else (e & f) ^ (~e & g)


def rotation(word, shifts, rotate):
    first, second, third = shifts
    return rotate(word, first) ^ rotate(word, second) ^ rotate(word, third)


def left_term(a, b, c, shifts, rotate):
    return rotation(a, shifts, rotate) + ((a & b) ^ (a & c) ^ (b & c))


def round_state(state, word, t, variant, rotate):
    a, b, c, d, e, f, g, h = state
    selector, s0 = VARIANTS[variant]
    t1 = h + rotation(e, S1, rotate) + choice(e, f, g, selector) + arx.K[t] + word
    t2 = left_term(a, b, c, s0, rotate)
    return t1 + t2, a, b, c, d + t1, e, f, g


def concrete_path(base, bit, rounds, variant):
    other = list(base)
    other[7] ^= 1 << bit
    left_words = arx.schedule(list(base) + arx.C)
    right_words = arx.schedule(other + arx.C)
    left = right = tuple(arx.S1)
    states = []
    for t in range(rounds):
        left = tuple(word & MASK for word in round_state(left, left_words[t], t, variant, arx.rotr))
        right = tuple(word & MASK for word in round_state(right, right_words[t], t, variant, arx.rotr))
        if t >= 7:
            states.append(offset(left, right))
    left_start = left = tuple((word + iv) & MASK for word, iv in zip(left, arx.S1, strict=True))
    right_start = right = tuple((word + iv) & MASK for word, iv in zip(right, arx.S1, strict=True))
    for t, word in enumerate(arx.schedule(arx.PAD)[:rounds]):
        left = tuple(w & MASK for w in round_state(left, word, t, variant, arx.rotr))
        right = tuple(w & MASK for w in round_state(right, word, t, variant, arx.rotr))
        states.append(offset(left, right))
    left_result = tuple((u + v) & MASK for u, v in zip(left, left_start, strict=True))
    right_result = tuple((u + v) & MASK for u, v in zip(right, right_start, strict=True))
    if variant == "reference":
        assert left_result == tuple(arx.F(base, rounds))
        assert right_result == tuple(arx.F(other, rounds))
    return states


def initial_prefix(after, variant, rotate):
    """Invert the first eight rounds with their eight freely chosen message words."""
    selector, s0 = VARIANTS[variant]
    a = dict(zip(range(8, 4, -1), after[:4], strict=True))
    for t, e in zip(range(8, 4, -1), after[4:], strict=True):
        a[t - 4] = (e - a[t] + left_term(a[t - 1], a[t - 2], a[t - 3], s0, rotate)) & MASK
    e4 = (arx.S1[0] + a[4] - left_term(a[3], a[2], a[1], s0, rotate)) & MASK
    e7, e6, e5 = after[5:]
    x7 = a[8] - left_term(a[7], a[6], a[5], s0, rotate) - e4 - rotation(e7, S1, rotate)
    x7 -= choice(e7, e6, e5, selector) + arx.K[7]
    return tuple(a[t] for t in range(1, 9)), x7 & MASK


def verify(path, rounds, variant, bit, base_bit, table=None):
    assert 8 <= rounds <= 16
    solver = z3.Solver()
    solver.set("timeout", SOLVER_LIMIT)
    states = iter(path.steps)
    initial_delta = (-(1 << bit) if base_bit else 1 << bit) & MASK
    assert next(states).state == (initial_delta, 0, 0, 0, initial_delta, 0, 0, 0)
    state = [z3.BitVec(f"s1_7_{i}", BITS) for i in range(8)]
    prefix, x7 = initial_prefix(state, variant, z3.RotateRight)
    solver.add(z3.Extract(bit, bit, x7) == base_bit)
    delta = (initial_delta, 0, 0, 0, initial_delta, 0, 0, 0)
    selector, s0 = VARIANTS[variant]
    table = RoundTable(variant) if table is None else table

    def constrain_carry(group, operands, offsets, target):
        if weight(offsets) != 1 or any(word not in SIGNED_SET for word in offsets):
            return
        distribution = table.single_bit(group, offsets)
        i = next(i for i, word in enumerate(offsets) if word)
        cases = []
        for (start, length, ones), case in zip(carry_cases(offsets[i]), distribution.cases, strict=True):
            if case.count(target):
                mask = ((1 << length) - 1) << start
                cases.append((operands[i] & mask) == (ones << start))
        solver.add(z3.Or(cases))

    def advance(word, t, block):
        nonlocal state, delta
        step = next(states)
        assert transitions(delta, step.t1, step.t2) == step.state
        a, b, c, d, e, f, g, h = state
        da, db, dc, _, de, df, dg, dh = delta
        t2 = left_term(a, b, c, s0, z3.RotateRight)
        right = rotation(e, S1, z3.RotateRight) + choice(e, f, g, selector)
        if any((da, db, dc)):
            solver.add(left_term(a + da, b + db, c + dc, s0, z3.RotateRight) - t2 == step.t2)
            constrain_carry("left", (a, b, c), (da, db, dc), step.t2)
        else:
            assert step.t2 == 0
        if any((de, df, dg)):
            changed = rotation(e + de, S1, z3.RotateRight) + choice(e + de, f + df, g + dg, selector)
            target = (step.t1 - dh) & MASK
            solver.add(changed - right == target)
            constrain_carry("right", (e, f, g), (de, df, dg), target)
        else:
            assert step.t1 == dh
        t1 = h + right + arx.K[t] + word
        next_a = z3.BitVec(f"s{block}_{t}_0", BITS)
        next_e = z3.BitVec(f"s{block}_{t}_4", BITS)
        solver.add(next_a == t1 + t2, next_e == d + t1)
        state = [next_a, a, b, c, next_e, e, f, g]
        delta = step.state

    for t in range(8, rounds):
        advance(arx.C[t - 8], t, 1)
    state = [u + v for u, v in zip(state, arx.S1, strict=True)]
    for t, word in enumerate(arx.schedule(arx.PAD)[:rounds]):
        advance(word, t, 2)
    status = solver.check()
    if status == z3.sat:
        model = solver.model()
        witness = []
        state = arx.S1
        for t, a in enumerate(prefix):
            target = model.eval(a, model_completion=True).as_long()
            without_message = round_state(state, 0, t, variant, arx.rotr)[0]
            word = (target - without_message) & MASK
            witness.append(word)
            state = tuple(w & MASK for w in round_state(state, word, t, variant, arx.rotr))
        assert (witness[7] >> bit) & 1 == base_bit
        assert concrete_path(witness, bit, rounds, variant) == [step.state for step in path.steps]
        return {"status": "sat", "witness": [hex(word) for word in witness]}
    if status == z3.unknown:
        return {"status": "unknown", "reason": solver.reason_unknown()}
    return {"status": "unsat"}


def describe(table, path, message, rounds):
    rows = []
    fraction = Fraction(1)
    previous = ZERO
    for i, step in enumerate(path.steps):
        block = 1 if i < rounds - 7 else 2
        t = 7 + i if block == 1 else i - (rounds - 7)
        count, total, sampled = table.entry(previous, step.t1, step.t2, message[t] if block == 1 else 0)
        assert count and sampled == step.sampled
        fraction *= Fraction(count, total)
        rows.append({"block": block, "round": t, "offsets": [hex(w) for w in step.state],
                     "t1": hex(step.t1), "t2": hex(step.t2), "weight": weight(step.state),
                     "count": str(count), "population": str(total),
                     "count_status": "sampled" if sampled else "exact"})
        previous = step.state
    exponent = log2(fraction.denominator) - log2(fraction.numerator)
    assert abs(exponent - path.exponent) < 1e-9
    return {"exponent": exponent, "exponent_status": "heuristic",
            "product": str(fraction), "product_has_sampled_counts": any(step.sampled for step in path.steps),
            "profile": "".join(str(row["weight"]) for row in rows[:rounds - 7]) + "|"
                       + "".join(str(row["weight"]) for row in rows[rounds - 7:]),
            "transitions": rows}


def measure(args):
    message = schedule_offsets(args.base, args.bit)
    results = {"exact_parameters": {"base": [hex(word) for word in args.base], "bit": args.bit,
                                    "sample_size": SAMPLE_SIZE, "seed": args.seed, "beam": args.beam,
                                    "sampling": args.sampling, "solver_timeout_ms": SOLVER_LIMIT},
               "exact_schedule_offsets": {t: hex(word) for t, word in enumerate(message) if word},
               "exact_dependency_support": schedule_support(),
               "exact_schedule_counterexample": exact_schedule_counterexample(args.bit),
               "variants": {}}
    if not args.json:
        print("Variant | R (exact) | exponent (heuristic) | signed weights | sampled edges | Z3", flush=True)
    for variant in args.variants:
        table = RoundTable(variant, args.seed, args.sampling)
        beam = Beam(table, args.beam)
        variant_results = {}
        for rounds in args.rounds:
            paths = beam.search(message, rounds)
            if not paths:
                report = {"exponent": None, "exponent_status": "heuristic", "profile": None,
                          "status": "no measured path", "failure": beam.failure}
            else:
                path = paths[0]
                report = describe(table, path, message, rounds)
                if not args.no_solver and variant == "reference" and rounds <= 12:
                    base_bit = (args.base[7] >> args.bit) & 1
                    report["z3"] = verify(path, rounds, variant, args.bit, base_bit, table)
                    if args.verify_top > 1:
                        report["z3_alternatives"] = [
                            {"rank": rank, "exponent": candidate.exponent, "exponent_status": "heuristic",
                             **verify(candidate, rounds, variant, args.bit, base_bit, table)}
                            for rank, candidate in enumerate(paths[1:args.verify_top], 2)
                        ]
            variant_results[rounds] = report
            if not args.json:
                exponent = report["exponent"]
                formatted = f"{exponent:.6f}" if exponent is not None else "no measured path"
                sampled = sum(row["count_status"] == "sampled" for row in report.get("transitions", ()))
                print(variant, rounds, formatted, report["profile"] or "-",
                      sampled if paths else "-", report.get("z3", {}).get("status", "-"), flush=True)
                for alternative in report.get("z3_alternatives", ()):
                    print("  rank", alternative["rank"], "heuristic exponent",
                          f"{alternative['exponent']:.6f}", alternative["status"], flush=True)
        results["variants"][variant] = variant_results
    if "reference" in results["variants"]:
        reference = results["variants"]["reference"]
        results["heuristic_first_exceedance"] = {
            t: next((r for r, row in sorted(reference.items()) if row["exponent"] is not None
                     and row["exponent"] > t), None) for t in THRESHOLDS
        }
    if args.json:
        print(json.dumps(results, indent=2))
    elif "heuristic_first_exceedance" in results:
        print("Heuristic first exceedance", results["heuristic_first_exceedance"])


def audit(args):
    print("Exact input row count", sum(1 for _ in input_rows()), flush=True)
    for variant in args.variants:
        print(variant, json.dumps(RoundTable(variant, args.seed, args.sampling).audit()), flush=True)


def table_entry(args):
    table = RoundTable(args.variant, args.seed, args.sampling)
    count, population, sampled = table.entry(args.state, args.t1, args.t2, args.word)
    print(json.dumps({"count": str(count), "population": str(population),
                      "fraction": str(Fraction(count, population)), "status": "sampled" if sampled else "exact"}))


def word(argument):
    value = int(argument, 0)
    if not -MASK <= value <= MASK:
        raise argparse.ArgumentTypeError("word must fit modulo 2**32")
    return value & MASK


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("measure", help="search, score and optionally verify paths")
    run.set_defaults(action=measure)
    run.add_argument("--rounds", nargs="+", type=int, choices=range(8, 65), default=ROUNDS, metavar="R")
    run.add_argument("--variants", nargs="+", choices=tuple(VARIANTS), default=tuple(VARIANTS))
    run.add_argument("--beam", type=int, default=2048)
    run.add_argument("--seed", type=int, default=0)
    run.add_argument("--sampling", choices=SAMPLING, default=SAMPLING[0])
    run.add_argument("--bit", type=int, choices=range(BITS), default=0, metavar="B")
    run.add_argument("--base", nargs=8, type=word, default=ZERO, metavar="W")
    run.add_argument("--no-solver", action="store_true")
    run.add_argument("--verify-top", type=int, default=1, help="number of ranked reference paths to check at R <= 12")
    run.add_argument("--json", action="store_true", help="include full paths and exact dyadic products")

    check = commands.add_parser("audit-table", help="build the local factors for all weight-two rows")
    check.set_defaults(action=audit)
    check.add_argument("--variants", nargs="+", choices=tuple(VARIANTS), default=("reference",))
    check.add_argument("--seed", type=int, default=0)
    check.add_argument("--sampling", choices=SAMPLING, default=SAMPLING[0])

    entry = commands.add_parser("entry", help="look up a transition count")
    entry.set_defaults(action=table_entry)
    entry.add_argument("state", nargs=8, type=word, metavar="D")
    entry.add_argument("t1", type=word)
    entry.add_argument("t2", type=word)
    entry.add_argument("--word", type=word, default=0)
    entry.add_argument("--variant", choices=tuple(VARIANTS), default="reference")
    entry.add_argument("--seed", type=int, default=0)
    entry.add_argument("--sampling", choices=SAMPLING, default=SAMPLING[0])

    args = parser.parse_args()
    if getattr(args, "beam", 1) < 1:
        parser.error("--beam must be positive")
    if getattr(args, "verify_top", 1) < 1:
        parser.error("--verify-top must be positive")
    if hasattr(args, "state"):
        args.state = tuple(args.state)
    args.action(args)


if __name__ == "__main__":
    main()
