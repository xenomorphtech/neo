#!/home/sdancer/neo/.venv/bin/python
"""Run the measurements and write a Markdown result sheet."""

import argparse
from collections import defaultdict
from itertools import groupby
import os
from pathlib import Path
import resource
import sys
from time import perf_counter

# Set the thread limits before importing NumPy or its BLAS runtime.
for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
                 "BLIS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[variable] = "1"

sys.dont_write_bytecode = True

import numpy as np

import analyze as a


DEFAULT_ROUNDS = (*range(1, 17), 20, 24)
DEFAULT_SEED = 20261216
TRIPLES = 1 << 14
DEPENDENCY_PAIRS = 1 << 12
DIFFERENTIAL_SAMPLES = 1 << 12
LINEAR_SAMPLES = 1 << 20
LINEAR_MASKS = 64
LINEAR_REPEATS = 8
NULL_REPEATS = 32
BEAM_WIDTH = 64
BEAM_FANOUT = 4


def rounds_list(text):
    rounds = set()
    try:
        for part in text.split(","):
            start, separator, end = part.partition("-")
            first = int(start)
            last = int(end) if separator else first
            if not 1 <= first <= last <= len(a.arx.K):
                raise ValueError
            rounds.update(range(first, last + 1))
    except ValueError as error:
        raise argparse.ArgumentTypeError("use rounds in 1..64, such as 1-16,20,24") from error
    return tuple(sorted(rounds))


def table(headers, rows):
    return [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
        *("| " + " | ".join(map(str, row)) + " |" for row in rows),
    ]


def first_observed(rounds, predicate):
    return next((r for r in rounds if predicate(r)), "none in the requested list")


def matrix_cells(matrix):
    bit_values = 1 << np.arange(a.WORDS, dtype=np.uint16)
    masks = (matrix * bit_values).sum(axis=2)
    columns = []
    for word in masks:
        runs = []
        for value, run in groupby(word):
            count = sum(1 for _ in run)
            suffix = f"×{count}" if count > 1 else ""
            runs.append(f"{value:02x}{suffix}")
        columns.append("`" + " ".join(runs) + "`")
    return columns


def stats(values):
    return f"{values.min()} / {np.median(values):g} / {values.max()}"


def measure_linear(rounds, seed):
    totals = defaultdict(float)
    scans = defaultdict(list)
    primary = {}
    setup_seconds = 0.0
    for replicate in range(LINEAR_REPEATS):
        print(f"M4 scan {replicate + 1}/{LINEAR_REPEATS}", file=sys.stderr, flush=True)
        started = perf_counter()
        experiment = a.LinearExperiment(LINEAR_SAMPLES, LINEAR_MASKS, seed, replicate)
        setup_seconds += perf_counter() - started
        for r in rounds:
            started = perf_counter()
            result = experiment.measure(r)
            scans[r].append(result.maximum)
            if replicate == 0:
                confirmation = experiment.confirm(r, result)
                primary[r] = result, *confirmation
            totals[r] += perf_counter() - started
        if replicate == 0:
            started = perf_counter()
            null, fixed = experiment.null(NULL_REPEATS, seed)
            null_seconds = perf_counter() - started
        del experiment
    return primary, scans, totals, (null, fixed, setup_seconds, null_seconds)


def ground_truth(seed):
    rows = []
    passed = []
    before = {}
    after = {}
    for r in (1, 2, 3):
        ref, ref_constant = a.affinity(r, TRIPLES, seed)
        plant, plant_constant = a.affinity(r, TRIPLES, seed, a.LINEAR_CH)
        changed = np.count_nonzero(ref ^ plant)
        if r < 3:
            passed.append(changed > 0)
        else:
            passed.append(not np.any(ref) and not np.any(plant))
        before[r] = f"{ref.sum()}/{ref_constant.sum()}"
        after[r] = f"{plant.sum()}/{plant_constant.sum()} ({changed} changed candidates)"
    rows.append(("Linear `Ch = e ^ f ^ g`", "M1 on full output", "1–2",
        ", ".join(f"R{r} {before[r]}" for r in before),
        ", ".join(f"R{r} {after[r]}" for r in after),
                 "Pass" if all(passed) else "Fail"))

    ref_dep = a.dependency(17, DEPENDENCY_PAIRS, seed).sum()
    for variant, name, input_word in (
        (a.ROTATION, "Schedule `s0` rotations `(7, 7)`", 1),
        (a.XOR_SCHEDULE, "XOR schedule", 0),
    ):
        ref_mask, ref_score = a.schedule_probe(DEPENDENCY_PAIRS, seed, input_word, 0)
        plant_mask, plant_score = a.schedule_probe(DEPENDENCY_PAIRS, seed, input_word, 0, variant)
        if variant == a.ROTATION:
            detected = (ref_mask & (1 << 14)) != 0 and plant_mask == 0
            metric = "M2 bit-flip probe at `w[16]`"
        else:
            detected = ref_mask > 1 and plant_mask == 1 and ref_score > 0 and plant_score == 0
            metric = "M2 bit-flip and M5 carry probes at `w[16]`"
        passed.append(detected)
        plant_dep = a.dependency(17, DEPENDENCY_PAIRS, seed, variant).sum()
        rows.append((name, metric, "17", f"`{ref_mask:08x}`, score {ref_score}, M2 {ref_dep}",
                     f"`{plant_mask:08x}`, score {plant_score}, M2 {plant_dep}",
                     "Pass" if detected else "Fail"))
    return rows, all(passed)


def results_document(rounds, seed):
    start = perf_counter()
    a.verify()
    doc = [
        "# ARX measurement results",
        "",
        f"The run used seed `{seed}` and one CPU. All sample counts are per round "
        "unless specified. Words and bits are numbered from zero, with bit zero least significant. "
        "Run `/home/sdancer/neo/.venv/bin/python -B run.py` to regenerate the default tables. "
        "Sample-derived values are deterministic for a given seed. Times and peak memory are "
        "measurements of this execution.",
        "",
    ]
    affinity = {}
    dependency = {}
    m1_times = {}
    m2_times = {}
    m3_rows = []
    for r in rounds:
        print(f"M1–M3 R={r}", file=sys.stderr, flush=True)
        started = perf_counter()
        affinity[r] = a.affinity(r, TRIPLES, seed)
        m1_times[r] = perf_counter() - started
        started = perf_counter()
        dependency[r] = a.dependency(r, DEPENDENCY_PAIRS, seed)
        m2_times[r] = perf_counter() - started
        started = perf_counter()
        result = a.differential(r, DIFFERENTIAL_SAMPLES, seed)
        m3_rows.append((r, stats(result.random), stats(result.refined),
                        np.count_nonzero(result.refined < result.random),
                        f"{perf_counter() - started:.3f}"))

    first = first_observed(rounds, lambda r: not any(np.any(x) for x in affinity[r]))
    m1_rows = []
    for r, (affine, constant) in affinity.items():
        proven_affine, proven_constant = (a.early_affinity(r) if r <= 2 else
                                          (np.zeros_like(affine), np.zeros_like(constant)))
        if np.any(proven_affine & ~affine) or np.any(proven_constant & ~constant):
            raise AssertionError(f"M1 contradicts structural proof at R={r}")
        status = "exact" if (not np.any(affine & ~proven_affine)
                             and not np.any(constant & ~proven_constant)) else "upper bounds"
        m1_rows.append((r, affine.sum(), constant.sum(), status, f"{m1_times[r]:.3f}"))
    doc += [
        "## M1 — Affinity",
        "",
        f"Each bit was tested on {TRIPLES:,} random triples in 64-lane bit slices. "
        "Constant candidates are included among affine candidates. Sample survivors give upper "
        "bounds. The early constant and translated words supply exact proofs for their surviving "
        "bits. A failed test supplies an exact witness of non-affinity or non-constancy.",
        "",
        f"First tested R with zero candidates in both columns **{first}**.",
        "",
        *table(("R", "Affine candidates", "Constant candidates", "Status", "Time (s)"), m1_rows),
        "",
    ]

    first = first_observed(rounds, lambda r: dependency[r].all())
    doc += [
        "## M2 — Word dependency",
        "",
        f"Each input word was independently resampled in {DEPENDENCY_PAIRS:,} pairs. "
        "Each output-word column represents 32 rows of the dependency matrix, in increasing bit order. "
        "A hex byte gives the input words witnessed to affect that bit. Its least significant bit "
        "corresponds to input word zero. A suffix such as `×32` repeats the preceding byte. "
        "Ones are exact witnesses. Zeros mean the experiment found no witness.",
        "",
        f"First tested R with all dependencies witnessed **{first}**.",
        "",
        *table(("R", "Witnessed / 2,048", *(f"Out {w}" for w in range(a.WORDS)), "Time (s)"),
               ((r, dependency[r].sum(), *matrix_cells(dependency[r]), f"{m2_times[r]:.3f}")
                for r in rounds)),
        "",
        "## M3 — Output-difference weight",
        "",
        f"Each of the 256 one-bit input differences was tested at {DIFFERENTIAL_SAMPLES:,} random "
        "starts, then refined from its best start by steepest descent over all 256 one-bit moves "
        "until no strict improvement or a zero weight. Both summaries are min / median / max across "
        "the 256 differences and are componentwise upper bounds on the corresponding true summaries. "
        "The improved column is an exact count of improvements made by this search.",
        "",
        *table(("R", "Random upper bounds", "Refined upper bounds", "Improved", "Time (s)"), m3_rows),
        "",
    ]

    linear_rounds = [r for r in rounds if r <= 12]
    doc += [
        "## M4 — Linear masks",
        "",
        f"Each scan uses {LINEAR_SAMPLES:,} inputs shared across {LINEAR_MASKS} random nonzero "
        "256-bit input masks. The Walsh–Hadamard transform enumerates all 255 nonzero output "
        "masks on bits 0–7 of output word 0. The eligible count excludes input masks using an "
        "unread word. The primary maximum is a selected sample estimate. Its estimated standard "
        f"error is the sample standard deviation of {LINEAR_REPEATS} independent full scans "
        "with the same masks. The signed confirmation and its pointwise standard error use "
        f"another {LINEAR_SAMPLES:,} independent inputs. Input mask indices are zero-based.",
        "",
    ]
    linear_rows = []
    if linear_rounds:
        primary, scans, totals, calibration = measure_linear(linear_rounds, seed)
        null, fixed, setup_seconds, null_seconds = calibration
        approx = np.sqrt(2 * np.log(256) / LINEAR_SAMPLES)
        doc += [
            f"The identical pooled scan on {NULL_REPEATS} synthetic uniform-output datasets "
            f"gave mean maximum **{null.mean():.8f}**, standard deviation **{null.std(ddof=1):.8f}** "
            f"and range **{null.min():.8f}–{null.max():.8f}**. The null mean of the maxima taken "
            f"one input mask at a time was **{fixed.mean():.8f}**. The single-mask leading "
            f"approximation is **{approx:.8f}**. Scan setup took {setup_seconds:.3f} s and "
            f"calibration took {null_seconds:.3f} s. Per-round time includes all scans and confirmation.",
            "",
        ]
    for r in rounds:
        if r > 12:
            linear_rows.append((r, "outside M4 range", "—", "—", "—", "—", "—", "—"))
            continue
        selection, confirmation, pointwise_se = primary[r]
        linear_rows.append((r, f"{selection.maximum:.8f}", f"{np.std(scans[r], ddof=1):.8f}",
                            f"`{selection.input_mask}:{selection.output_mask:02x}`",
                            selection.eligible_masks, f"{confirmation:+.8f}",
                            f"{pointwise_se:.8f}", f"{totals[r]:.3f}"))
    doc += [
        *table(("R", "Primary max absolute correlation", "Max SE",
                "Input index / output hex", "Eligible masks", "Confirmation", "Confirmation SE",
                "Time (s)"), linear_rows),
        "",
        "## M5 — Boolean differential trails",
        "",
        f"The prefix beam keeps {BEAM_WIDTH} paired candidates per injection word and tries "
        f"{BEAM_FANOUT} common values for each other free word. At injection it tries all 32 "
        "single-bit differences in that word. The search follows the first chain's round updates "
        "and generated words. Each winning prefix has an injected nonzero difference. "
        "The modeled score is a local lower-bound estimate in bits from independent gate "
        "probabilities. The schedule subtotal "
        "belongs to the winning prefix. The best found score upper-bounds the minimum of this score "
        "model. The certified lower bound applies to the negative log probability of the winning "
        "prefix with uniformly random base inputs and a fixed input difference. This bound uses "
        "only fresh input-word carries. Per-round times are incremental for a single prefix pass.",
        "",
    ]
    print("M5 and planted controls", file=sys.stderr, flush=True)
    trails, trail_times = a.trail_search(max(rounds), BEAM_WIDTH, BEAM_FANOUT, seed)
    doc += [
        *table(("R", "Best modeled score", "Modeled schedule subtotal", "Certified lower bound",
                "Input bit", "Time (s)"),
               ((r, trails[r - 1].score, trails[r - 1].schedule_score,
                 trails[r - 1].probability_weight_bound, trails[r - 1].input_bit,
                 f"{trail_times[r - 1]:.4f}") for r in rounds)),
        "",
        f"The complete prefix pass through R={max(rounds)} took {trail_times.sum():.3f} s.",
        "",
        "## Planted-variant detection",
        "",
        "M1 entries give sampled affine / constant counts and candidate-mask differences. "
        "The schedule probes use the M2 witness rule with a specified input bit flip and report "
        "the OR of the observed differences at the first generated word. The M5 diagnostic "
        "gives the minimum local schedule score among those same pairs. The final M2 number is "
        "the count of full-output word dependencies witnessed at R=17. The reference and both "
        "schedule plants use the same operations through R=16, by construction.",
        "",
    ]
    started = perf_counter()
    ground_rows, passed = ground_truth(seed)
    doc += [
        *table(("Plant", "Detection metric", "Expected R", "Reference", "Plant", "Check"), ground_rows),
        "",
        f"Planted controls took {perf_counter() - started:.3f} s.",
        "",
        f"Elapsed wall time **{perf_counter() - start:.3f} s**. "
        f"Peak resident memory **{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024:.1f} MiB**.",
        "",
    ]
    return "\n".join(doc), passed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rounds", type=rounds_list, default=DEFAULT_ROUNDS,
                        help="comma-separated rounds or ranges (default 1-16,20,24)")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="nonnegative integer seed")
    parser.add_argument("--output", type=Path, default=Path("RESULTS.md"),
                        help="Markdown results path (default RESULTS.md)")
    args = parser.parse_args()
    if args.seed < 0:
        parser.error("--seed must be nonnegative")
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})
    document, passed = results_document(args.rounds, args.seed)
    args.output.write_text(document, encoding="utf-8")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
