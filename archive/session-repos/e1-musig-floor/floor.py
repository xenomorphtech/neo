"""Reproduce the fixed-position transition-count search and uniform-state checks.

Run with /home/sdancer/neo/.venv/bin/python floor.py.  No network, solver,
parallel workers, or external input is used.  The reference counting and beam
implementations in paths.py and the compression in arx.py are used directly.
"""

import argparse
import json
import os
from pathlib import Path
from time import monotonic

# Set these before importing the array library, and pin this process to one CPU.
for _variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                  "NUMEXPR_NUM_THREADS"):
    os.environ[_variable] = "1"
if hasattr(os, "sched_getaffinity"):
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})

import numpy as np

import arx
from paths import (STATE_ZERO, add_cost, base_block, mask_block, refine,
                   result_key, schedule, search_pair)


POSITIONS = ((4, 24), (5, 16), (10, 16))
# Include both settings used by the earlier driver, followed by a wider search.
SETTINGS = ((3, 2, False, 4), (12, 4, True, 4), (64, 6, True, 16))
SEED = 0xF100422
BATCH = 1 << 16


def hex_words(offset):
    return " ".join(f"{word:08x}" for word in offset)


def number(value):
    return str(int(value)) if value == int(value) else f"{value:.9f}"


def exact_offset(word, bit, rounds):
    """Signed offset is first output minus paired output, modulo 2**32."""
    if rounds <= word:
        return STATE_ZERO
    if rounds == word + 1:
        base = base_block()
        delta = (base[word] - (base[word] ^ (1 << bit))) & arx.MASK
        return (delta, 0, 0, 0, delta, 0, 0, 0)
    return None


def verify_trail(result):
    """Recompute every local addition cost in the chosen path witness."""
    words = schedule(base_block(), len(result.trail.trace))
    paired = tuple(x ^ dx for x, dx in zip(base_block(), result.block_mask))
    other = schedule(paired, len(result.trail.trace))
    state = STATE_ZERO
    total = 0
    for step, w, wp in zip(result.trail.trace, words, other):
        a, b, c, d, e, f, g, h = state
        s1 = arx.rotr(e, 6) ^ arx.rotr(e, 11) ^ arx.rotr(e, 25)
        s0 = arx.rotr(a, 2) ^ arx.rotr(a, 13) ^ arx.rotr(a, 22)
        ch_free, maj_free = e | (f ^ g), (a ^ b) | (a ^ c)
        assert step.ch & ~ch_free == f & ~ch_free
        assert step.maj & ~maj_free == a & ~maj_free
        u, v, x, t1, t2, na, ne = step.sums
        operands = ((h, s1, u), (u, step.ch, v), (v, 0, x),
                    (x, w ^ wp, t1), (s0, step.maj, t2),
                    (t1, t2, na), (d, t1, ne))
        costs = [add_cost(left, right, out, 32) for left, right, out in operands]
        assert all(cost is not None for cost in costs)
        total += sum(costs) + ch_free.bit_count() + maj_free.bit_count()
        state = (na, a, b, c, ne, e, f, g)
    assert state == result.trail.state
    assert total == result.trail.xor_cost
    assert result.cost >= total


def search(max_round):
    """Search each endpoint independently, so final-round pruning is respected."""
    rows = []
    started = monotonic()
    for word, bit in POSITIONS:
        block_mask = mask_block(word, bit)
        for rounds in range(4, max_round + 1):
            best = None
            settings_scores = []
            for beam, breadth, thorough, signs in SETTINGS:
                final = None
                for final in search_pair(block_mask, rounds, beam=beam,
                                         breadth=breadth, thorough=thorough):
                    pass
                options = [refine(trail, block_mask, beam=signs) for trail in final]
                candidate = min((x for x in options if x is not None), key=result_key)
                settings_scores.append(candidate.cost)
                if best is None or result_key(candidate) < result_key(best):
                    best = candidate
            verify_trail(best)
            exact = exact_offset(word, bit, rounds)
            rows.append(dict(word=word, bit=bit, rounds=rounds,
                             path_score=best.cost, xor_score=best.trail.xor_cost,
                             offset=best.offset, exact_score=0 if exact is not None else None,
                             exact_offset=exact, settings_scores=settings_scores,
                             witness=[dict(sums=s.sums, ch=s.ch, maj=s.maj,
                                           forced=s.forced) for s in best.trail.trace]))
            print(f"search ({word},{bit}) R={rounds}: heuristic W={number(best.cost)} "
                  f"[{monotonic() - started:.1f}s]", flush=True)
    return rows


def sample_distribution(rounds, row, exponent):
    """Empirical law of complete 8-word modular output differences."""
    n = 1 << exponent
    base = base_block()
    paired = tuple(x ^ dx for x, dx in zip(base, mask_block(4, 24)))
    rng = np.random.Generator(np.random.PCG64(SEED))
    offsets = np.empty((n, 8), dtype=np.uint32)
    path_hits = 0
    for start in range(0, n, BATCH):
        stop = min(n, start + BATCH)
        states = rng.integers(0, 1 << 32, (8, stop - start), dtype=np.uint32)
        left, right = arx.compress(states, base, rounds), arx.compress(states, paired, rounds)
        batch = np.asarray([u - v for u, v in zip(left, right)], dtype=np.uint32).T
        offsets[start:stop] = batch
        path_hits += int(np.count_nonzero(np.all(batch == row["offset"], axis=1)))
        if start == 0:
            # A few scalar evaluations check the vectorized compression and sign.
            for i in range(min(4, stop)):
                scalar = tuple(int(x) for x in states[:, i])
                sx, sy = arx.compress(scalar, base, rounds), arx.compress(scalar, paired, rounds)
                assert tuple((x - y) & arx.MASK for x, y in zip(sx, sy)) == tuple(batch[i])
        exact = exact_offset(4, 24, rounds)
        if exact is not None:
            assert np.all(batch == exact)
    # A record contains all 256 output bits. Equality is byte-order independent.
    keys = offsets.view(np.dtype((np.void, 32))).reshape(-1)
    unique, counts = np.unique(keys, return_counts=True)
    modal_index = int(np.argmax(counts))
    modal_offset = tuple(int(x) for x in np.frombuffer(unique[modal_index], dtype=np.uint32))
    counts.sort()
    counts = counts[::-1]
    assert int(counts.sum()) == n
    squares = int(np.dot(counts.astype(np.int64), counts.astype(np.int64)))
    masses = {str(1 << k): int(counts[:1 << k].sum()) for k in range(17)}
    result = dict(rounds=rounds, n=n, seed=SEED, distinct=len(counts),
                  top_counts=masses, sum_squares=squares, pair_denominator=n * n,
                  distinct_pair_numerator=squares - n,
                  distinct_pair_denominator=n * (n - 1),
                  modal_offset=modal_offset, selected_offset_hits=path_hits,
                  path_score=row["path_score"])
    print(f"sample R={rounds}: {n} states, {len(counts)} distinct, "
          f"mode {masses['1']}/{n}, sum p^2={squares / (n*n):.12g}", flush=True)
    return result


def thresholds(rows):
    return {(word, bit): [next((row["rounds"] for row in rows
                               if (row["word"], row["bit"]) == (word, bit)
                               and row["path_score"] > threshold), None)
                         for threshold in (20, 128)] for word, bit in POSITIONS}


def write_results(output, data):
    rows, samples = data["search"], data["samples"]
    lines = ["# Fixed single-bit block-offset measurements", "",
             "Word and bit indices are zero based; bits count from the least significant bit. "
             "Output order is `(a,b,c,d,e,f,g,h)`. Signed offsets are first output minus paired "
             "output, wordwise modulo 2³², including feedforward. The input-state offset is "
             "exactly zero. The fixed base block is zero except w8=`80000000` and w15=`00000100`. "
             "Only the prescribed block bit changes; the expanded schedule is recomputed exactly.", "",
             "Every W column below is **heuristic** unless explicitly marked exact. W is −log₂ "
             "of the product of local solution fractions, with the signed-output refinement from "
             "`paths.py`. It is not the score of the summed output distribution, a certified "
             "optimum, or a bound on its largest atom. The exact output score means −log₂ of the "
             "largest output-offset probability. Round indices, beam sizes, and hex vectors are "
             "exact experiment parameters or path identifiers; sample tallies estimate probabilities.", "",
             "## Search method", "",
             "Each endpoint R is searched independently using the unchanged `search_pair`, "
             "`refine`, and `result_key` conventions. The minimum found over these three settings "
             "is reported; beams with different widths need not be nested.", "",
             "| Setting | State beam | Local breadth | Thorough | Signed orientation beam |",
             "|---|---:|---:|---|---:|"]
    for i, (beam, breadth, thorough, signs) in enumerate(SETTINGS, 1):
        lines.append(f"| {i} | {beam} | {breadth} | {thorough} | {signs} |")
    lines.extend(["", "The local addition fractions use the Lipmaa–Moriai rule; selector costs are "
                  "the counts of free output bits. Chained additions and local signed refinements "
                  "retain the earlier independence assumptions. The chosen path's local addition "
                  "and selector costs are checked again before recording it.", "",
                  "## Exact deterministic output offsets", "",
                  "For R ≤ word the differing word has not entered: every output word has offset "
                  "zero (exact). At R = word+1 it enters the last evaluated round: exactly a and e "
                  "carry `−2^bit mod 2³²`, all other words are zero (exact). Thus the exact output "
                  "score is 0 throughout R ≤ word+1. The single XOR path may still have positive "
                  "heuristic W because carries divide this deterministic signed event into paths.", "",
                  "| Position (exact parameter) | R with all-zero output (exact) | Injection R (exact) | a and e offset at injection (exact) | Exact output W |",
                  "|---|---|---:|---|---:|"])
    for word, bit in POSITIONS:
        inactive = "4" if word == 4 else f"4–{word}"
        lines.append(f"| ({word}, {bit}) | {inactive} | {word+1} | `{(- (1 << bit)) & arx.MASK:08x}` | 0 |")
    lines.extend(["", "## Scores for every endpoint", "",
                  "An em dash means unknown here, not zero. Setting-score triples are heuristic "
                  "W in the order listed above; XOR W belongs to the selected signed path.", "",
                  "| Position | R | Best signed path W (heuristic) | XOR W (heuristic) | W by setting (heuristic) | Exact output W |",
                  "|---|---:|---:|---:|---|---:|"])
    for row in rows:
        scores = ", ".join(number(x) for x in row["settings_scores"])
        exact = "0 (exact)" if row["exact_score"] == 0 else "—"
        lines.append(f"| ({row['word']}, {row['bit']}) | {row['rounds']} | "
                     f"{number(row['path_score'])} | {row['xor_score']} | {scores} | {exact} |")
    lines.extend(["", "## First strict threshold crossings", "",
                  f"These are first crossings among the evaluated R = 4…{data['max_round']} of the **heuristic "
                  "best-found signed path score**, not certified crossings for a global optimum.", "",
                  "| Position | First R with W > 20 (heuristic) | First R with W > 128 (heuristic) |",
                  "|---|---:|---:|"])
    for pos, values in thresholds(rows).items():
        lines.append(f"| {pos} | {values[0] if values[0] is not None else 'not reached'} | "
                     f"{values[1] if values[1] is not None else 'not reached'} |")
    lines.extend(["", "## Selected early output-offset vectors", "",
                  "These identify the best-found **heuristic path**, not a proven modal output. "
                  "Hex words are exact values of the selected vector.", "",
                  "| Position | R | Signed path W (heuristic) | Output offset (a through h) |",
                  "|---|---:|---:|---|"])
    for row in rows:
        if row["rounds"] in (row["word"] + 2, row["word"] + 3):
            lines.append(f"| ({row['word']}, {row['bit']}) | {row['rounds']} | "
                         f"{number(row['path_score'])} | `{hex_words(row['offset'])}` |")
    n = samples[0]["n"]
    lines.extend(["", "## Uniform-state cross-check for (4, 24)", "",
                  f"Each R uses {n:,} = 2^{data['sample_exponent']} independent uniform 256-bit "
                  f"states. The same states are reused across R by restarting PCG64 with seed "
                  f"`0x{SEED:x}`. Batches contain at most {BATCH:,} states. Each pair uses the exact "
                  "`arx.compress` evaluation and identical input states; grouping uses all eight "
                  "modular offset words. Several scalar evaluations also check each vectorized run. "
                  "All fractions and tallies in this section are **sampled**, even when a tally is "
                  "written as an integer ratio. At R=5 the population value is separately exact: "
                  "one offset with probability 1.", "",
                  "| R | Path W (heuristic) | 2^−W (heuristic) | Distinct offsets (sampled) | Top fraction (sampled) | −log₂ top fraction (sampled) | Selected-vector hits (sampled) |",
                  "|---:|---:|---:|---:|---|---:|---|"])
    for s in samples:
        top = s["top_counts"]["1"]
        lines.append(f"| {s['rounds']} | {number(s['path_score'])} | {2.0 ** -s['path_score']:.12g} | "
                     f"{s['distinct']:,} | {top}/{n} = {top/n:.12g} | {number(-np.log2(top/n))} | "
                     f"{s['selected_offset_hits']}/{n} |")
    lines.extend(["", "The following cumulative masses rank offsets by their empirical counts. "
                  "If fewer than k offsets occur, top-k includes the entire sample. Ranking on "
                  "the same data can overestimate population top-k mass.", "",
                  "| k (exact rank parameter) | R=5 mass (sampled) | R=6 mass (sampled) | R=7 mass (sampled) |",
                  "|---:|---|---|---|"])
    for k in range(17):
        rank = 1 << k
        cells = [f"{s['top_counts'][str(rank)]}/{n} = {s['top_counts'][str(rank)]/n:.12g}" for s in samples]
        lines.append(f"| {rank:,} | " + " | ".join(cells) + " |")
    lines.extend(["", "For empirical p̂x=cx/N, the requested equal-offset fraction is "
                  "Σ p̂x² = Σ cx²/N² (sampling two indices with replacement). Its diagonal includes "
                  "a 1/N contribution. The distinct-index estimator Σ cx(cx−1)/[N(N−1)] is also "
                  "reported; it is unbiased for the population pair fraction. A zero estimate "
                  "does not prove the population pair fraction is zero.", "",
                  "| R | Σ p̂x² (sampled) | Distinct-index pair fraction (sampled) |",
                  "|---:|---|---|"])
    for s in samples:
        a, b = s["sum_squares"], s["pair_denominator"]
        c, d = s["distinct_pair_numerator"], s["distinct_pair_denominator"]
        lines.append(f"| {s['rounds']} | {a}/{b} = {a/b:.12g} | {c}/{d} = {c/d:.12g} |")
    lines.extend(["", "## Reproduction and limits", "",
                  "Run `/home/sdancer/neo/.venv/bin/python floor.py` from this directory. "
                  "The script pins itself to one CPU and sets array-library thread limits to one. "
                  "It regenerates `floor-data.json`, this file, and `REPORT.md`. The JSON records "
                  "every selected intermediate path, per-setting scores, seeds, and integer sample "
                  "tallies. `--stage search`, `--stage sample`, and `--stage report` allow staged "
                  "reproduction; the default `--stage all` recomputes everything. "
                  "`--output-dir` permits a separate verification directory.", "",
                  "No completeness certificate or exact enumeration is claimed after the "
                  "deterministic prefix. Local transition fractions need not multiply to the true "
                  "probability of a jointly consistent path; many paths can lead to one output. "
                  "Finite samples cannot resolve probabilities far below the sample scale.", ""])
    (output / "RESULTS.md").write_text("\n".join(lines), encoding="utf-8")


def write_report(output, data):
    rows, samples = data["search"], data["samples"]
    crossings = thresholds(rows)
    text = ["# Prescribed-bit transition-count experiment", "",
            "The block offset was restricted to exactly one prescribed bit, at (word,bit) "
            "(4,24), (5,16), or (10,16), with zero input-state offset. The base block, exact "
            "schedule expansion, addition transition rule, selector counts, beam ranking, and "
            f"signed-output refinement follow the existing code. Each endpoint R=4…{data['max_round']} was "
            "searched independently. The minimum over state/local/orientation beams "
            "3/2/4, 12/4/4, and 64/6/16 is a heuristic best-found path score, not a certified optimum.", "",
            "The exact output score is zero through R=word+1. Before entry (R≤word), all eight "
            "output offsets are zero. At entry (R=word+1), only a and e carry the modular offset: "
            "`ff000000` for (4,24), and `ffff0000` for the other positions. This follows because "
            "the last-round message change adds the same signed difference to a and e; the "
            "identical feedforward cancels. A positive single-path score can coexist with this "
            "deterministic output, since the XOR paths split by carries.", "",
            "| Position | First R with heuristic W>20 | First R with heuristic W>128 |",
            "|---|---:|---:|"]
    for pos, values in crossings.items():
        text.append(f"| {pos} | {values[0]} | {values[1]} |")
    text.extend(["", "The complete per-round score table and the selected output vectors at "
                 "R=word+2 and R=word+3 are in `RESULTS.md`; selected paths and integer counts "
                 "are retained in `floor-data.json`.", "",
                 f"The exact compression was sampled on 2^{data['sample_exponent']} uniform states "
                 "per R at (4,24), reusing the same states at R=5,6,7. All empirical probabilities "
                 "below are sampled estimates; the path column is heuristic.", "",
                 "| R | Path W (heuristic) | Largest sampled atom | Sampled Σ p̂² |",
                 "|---:|---:|---:|---:|"])
    for s in samples:
        text.append(f"| {s['rounds']} | {number(s['path_score'])} | "
                    f"{s['top_counts']['1']/s['n']:.9g} | "
                    f"{s['sum_squares']/s['pair_denominator']:.9g} |")
    middle = samples[1]
    last = samples[2]
    text.extend(["", "At R=5 the population atom and pair fraction are both exactly 1, despite "
                 "the positive heuristic path score. At R=6 the sampled top fraction has score "
                 f"{number(-np.log2(middle['top_counts']['1']/middle['n']))}, versus heuristic "
                 f"path W={number(middle['path_score'])}; the sampled top-2¹⁶ mass is "
                 f"{middle['top_counts']['65536']/middle['n']:.9g}. "
                 f"At R=7, {last['distinct']:,} distinct offsets were observed among "
                 f"{last['n']:,} states. "
                 "The complete top-k masses for k=1,2,4,…,2¹⁶ are in `RESULTS.md`.", "",
                 "The empirical pair statistic includes self-pairs and a 1/N contribution; the "
                 "distinct-index statistic removes it. At R=7 its sampled value is "
                 f"{last['distinct_pair_numerator']/last['distinct_pair_denominator']:.9g}. "
                 "An absence of observed collisions leaves smaller population "
                 "probabilities unresolved. Empirical top-k ranking also introduces selection "
                 "bias. Shared dependencies and accumulation of paths affect the output law; "
                 "the heuristic path scores do not establish probability bounds for the exact "
                 "compression.", "",
                 "Reproduce with `/home/sdancer/neo/.venv/bin/python floor.py`. The run uses one "
                 "CPU, deterministic search ordering, and a fixed PCG64 seed. Every selected "
                 "path's addition and selector costs are rechecked, and scalar compression checks "
                 "validate representative array evaluations. No exactness claim is made beyond "
                 "the deterministic output cases.", ""])
    (output / "REPORT.md").write_text("\n".join(text), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=("all", "search", "sample", "report"), default="all")
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--max-round", type=int, default=40)
    parser.add_argument("--sample-exponent", type=int, default=22)
    args = parser.parse_args()
    if not 13 <= args.max_round <= 40:
        parser.error("--max-round must lie in 13…40")
    if not 1 <= args.sample_exponent <= 26:
        parser.error("--sample-exponent must lie in 1…26")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    destination = args.output_dir / "floor-data.json"
    if args.stage in ("all", "search"):
        data = dict(max_round=args.max_round, sample_exponent=args.sample_exponent,
                    settings=SETTINGS, seed=SEED, batch=BATCH, search=search(args.max_round))
        destination.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    else:
        data = json.loads(destination.read_text(encoding="utf-8"))
    if args.stage in ("all", "sample"):
        lookup = {row["rounds"]: row for row in data["search"] if row["word"] == 4}
        data["samples"] = [sample_distribution(r, lookup[r], data["sample_exponent"]) for r in (5, 6, 7)]
        destination.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    if args.stage in ("all", "sample", "report"):
        write_results(args.output_dir, data)
        write_report(args.output_dir, data)


if __name__ == "__main__":
    main()
