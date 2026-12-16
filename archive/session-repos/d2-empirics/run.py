"""Reproduce RESULTS.md using one CPU and eight fixed null seeds per family."""

import argparse
import os
from pathlib import Path
from time import perf_counter

# Set these before NumPy can initialize its BLAS backend.
for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

from analyze import (
    BATCH_SIZE,
    Measure,
    batches_to_measure,
    lattice_scan,
    measure_residues,
    uniform_limbs,
)


ROOT = Path(__file__).resolve().parent
NULL_SEEDS = (31891, 85429, 113537, 156007, 211249, 292183, 393241, 502277)
DEFAULT_R5_BATCHES = 128


def test_order(name):
    return int(name[1])


def fmt(value):
    return f"{value:.9g}"


def tabulate(observed, controls):
    lines = [
        "| Statistic | Null mean | Null SD | Null q99.9 | Null q0.1† | Observed | Flag | Observed detail |",
        "|---|---:|---:|---:|---:|---:|:---:|---|",
    ]
    for name in sorted(observed, key=test_order):
        measure = observed[name]
        null = np.array([control[name].value for control in controls])
        low, high = np.quantile(null, (0.001, 0.999), method="linear")
        flag = measure.value < low if measure.lower else measure.value > high
        cells = (
            name, fmt(null.mean()), fmt(null.std(ddof=1)), fmt(high),
            fmt(low) if measure.lower else "—", fmt(measure.value),
            "tail" if flag else "—", measure.detail,
        )
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def measure_family(path, limit):
    with np.load(path, allow_pickle=False) as data:
        original = tuple(data[field] for field in ("k", "e", "s"))
        metadata = tuple(data[field] for field in ("Rpar", "grp", "rlen"))
    size = len(metadata[0])
    batch_ids = batches_to_measure(size, limit)
    family = int(path.name[1])
    results = []
    start = perf_counter()
    for seed in (None, *NULL_SEEDS):
        if seed is None:
            residues = original
        else:
            rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, family])))
            residues = tuple(uniform_limbs(rng, size, nonzero=(i == 0)) for i in range(3))
        statistics, k, e = measure_residues(*residues, *metadata, is_f6=family == 6)
        statistics.update(lattice_scan(k, e, batch_ids))
        results.append(statistics)
        sample = "observed" if seed is None else f"null {seed}"
        print(f"{path.stem} {sample} ({perf_counter() - start:.1f} s)", flush=True)

    observed, *controls = results
    return [
        f"## {path.stem}",
        "",
        f"{size:,} rows. R5 used {len(batch_ids):,} of {size // BATCH_SIZE:,} "
        "disjoint 16-row blocks.",
        "",
        *tabulate(observed, controls),
        "",
    ]


def f6_repeat_control(path):
    """Condition on visible F6 repeats to interpret the independent-row flags."""
    with np.load(path, allow_pickle=False) as data:
        original = tuple(data[field] for field in ("k", "e", "s"))
        metadata = tuple(data[field] for field in ("Rpar", "grp", "rlen"))
    _, membership = np.unique(np.column_stack(original), axis=0, return_inverse=True)
    distinct = int(membership.max()) + 1
    observed, _, _ = measure_residues(*original, *metadata, is_f6=True)
    observed = {
        name: measure for name, measure in observed.items()
        if name.startswith(("R1 ", "R2 F6 matched ", "R3 ", "R4 "))
    }
    controls = []
    for seed in NULL_SEEDS:
        rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, 6, 1])))
        residues = tuple(
            uniform_limbs(rng, distinct, nonzero=(i == 0))[membership] for i in range(3)
        )
        control, _, _ = measure_residues(*residues, *metadata, is_f6=True)
        controls.append(control)
    return [
        "## F6 supplemental repeat-matched controls",
        "",
        f"This follow-up assigns fresh independent residues to each of {distinct:,} distinct "
        "observed (k, e, s) triples, then expands them back to the original rows by class "
        "membership. The seed words are the published seed, 6 and 1. It checks whether "
        "the repeated rows account for the Fourier, dependence and parity excursions. The primary "
        "F6 section uses the same independent-row null as the other families.",
        "",
        *tabulate(observed, controls),
        "",
    ]


def collision_table(paths):
    """Audit all row pairs, including the cross-group pairs outside R2."""
    def ties(limbs):
        _, counts = np.unique(limbs, axis=0, return_counts=True)
        return Measure(int(np.sum(counts * (counts - 1) // 2)))

    observed = {}
    controls = [{} for _ in NULL_SEEDS]
    for path in paths:
        family = int(path.name[1])
        with np.load(path, allow_pickle=False) as data:
            limbs = data["k"]
        name = f"{path.stem} tied k pairs"
        observed[name] = ties(limbs)
        for seed, control in zip(NULL_SEEDS, controls):
            rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, family])))
            control[name] = ties(uniform_limbs(rng, len(limbs), nonzero=True))
    return [
        "## Supplemental all-row collision audit",
        "",
        "Counts of unordered row pairs with equal k, including pairs in different "
        "groups. The controls reproduce the k draws from the primary analysis.",
        "",
        *tabulate(observed, controls),
        "",
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--r5-batches", type=int, default=DEFAULT_R5_BATCHES, metavar="COUNT",
        help="maximum disjoint 16-row blocks per family and seed (default %(default)s)",
    )
    args = parser.parse_args()
    if args.r5_batches < 2:
        parser.error("--r5-batches must be at least 2")

    lines = [
        "# Residue measurements",
        "",
        f"Null PCG64 seeds: {', '.join(map(str, NULL_SEEDS))}. Each seed uses the numeric "
        "family ID as a second seed word. Each replicate independently redraws k, e and s "
        "and keeps row order, parity, group and length labels fixed.",
        "",
        "SD is the sample standard deviation. Quantiles use linear interpolation of "
        "eight seed-level statistics. A tail flag marks an observed value beyond the "
        "directional quantile (upper q99.9, or lower q0.1† for R5). "
        "Eight controls cannot establish a 0.1% tail probability. "
        "Scan maxima and R5 minima are calibrated after taking the maximum or minimum.",
        "",
        "Fourier and Walsh values are coefficient magnitudes. Bit and XOR bias are "
        "absolute differences from a bit's uniform probability of 0.5. Parity contrasts use "
        "absolute differences between parity strata. R4 mean deviations use "
        "|mean − 0.5|. R2 and the R4 matched comparison report absolute signed imbalance "
        "and the tie fraction. Bit and byte indices are zero-based from the least "
        "significant end.",
        "",
        "R2 and the R4 matched comparison are inapplicable to F1. The F6 matched "
        "comparison applies only to F6. REPORT.md describes the scans and interpretation.",
        "",
    ]
    paths = sorted((ROOT / "data").glob("F*.npz"))
    for path in paths:
        lines.extend(measure_family(path, args.r5_batches))
    lines.extend(collision_table(paths))
    f6_path = next(path for path in paths if path.name.startswith("F6_"))
    lines.extend(f6_repeat_control(f6_path))
    destination = ROOT / "RESULTS.md"
    temporary = destination.with_suffix(".md.tmp")
    temporary.write_text("\n".join(lines), encoding="utf-8")
    temporary.replace(destination)


if __name__ == "__main__":
    main()
