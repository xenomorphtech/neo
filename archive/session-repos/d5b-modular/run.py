#!/home/sdancer/neo/.venv/bin/python
"""Run the ARX measurements on one CPU and render the two Markdown reports."""
from __future__ import annotations

import os
import sys

sys.dont_write_bytecode = True

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
                 "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[variable] = "1"
if hasattr(os, "sched_getaffinity"):
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})

import argparse
import json
import math
import resource
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from scipy import special, stats

import analyze as a

ROUND_COUNT = 32
ALPHA = 0.05
CAL_REPLICATES = 2**17
DESCRIPTORS = ("A1", "A2", "S1", "S2", "S3", "S4")
CUBE_FEATURES = ("mean balance", "mean squared balance", "mod-2 constancy",
                 "integer constancy", "mod-2 affinity", "integer affinity")
UNIFORM_TESTS = 5 * ROUND_COUNT * len(a.CUBE_DIMS)
CUBE_GLOBAL_ALPHA = ALPHA / (2 * UNIFORM_TESTS)
CUBE_CHANNEL_ALPHA = ALPHA / (2 * UNIFORM_TESTS * a.CUBE_SETS * 264 * 4)
S1_CONTROL_ALPHA = ALPHA / (4 * ROUND_COUNT * 16)
S2_CONTROL_ALPHA = ALPHA / (4 * ROUND_COUNT * len(a.CUBE_DIMS) * a.CUBE_SETS * 12)
S3_CONTROL_ALPHA = ALPHA / (4 * ROUND_COUNT * 3)
S4_CONTROL_ALPHA = ALPHA / (4 * 12)
CEIL_SECONDS = 40 * 60


def paired_pvalues(left, right):
    delta = left.astype(np.float64) - right
    n = len(delta)
    changes = np.count_nonzero(delta, axis=0)
    mean = delta.mean(axis=0)
    sd = delta.std(axis=0, ddof=1)
    t = np.divide(np.abs(mean)*np.sqrt(n), sd, out=np.zeros_like(mean), where=sd > 0)
    p = 2*special.stdtr(n-1, -t)
    # Sparse discordances give a poor Student approximation. A fixed nonzero
    # difference on every replicate is instead tested by the exact sign tail.
    p = np.where(changes < 64, 1, p)
    return np.where((sd == 0) & (mean != 0), 2.0**(1-n), p)


def influence_null():
    n = a.INFLUENCE_SAMPLES
    cutoff = int(stats.binom.ppf(0.9995, n, 0.5)) - n//2
    pair_probability = float(2*stats.binom.sf(n//2+cutoff, n, 0.5))
    input_probability = -math.expm1(256*math.log1p(-pair_probability))
    means = np.asarray([256*input_probability, 65536*pair_probability, 65536.0])
    variance = np.asarray([256*input_probability*(1-input_probability),
                           65536*pair_probability*(1-pair_probability),
                           65536*2*(1-1/n)])
    return cutoff, pair_probability, means, variance


def influence_pvalues(left, right, variance):
    z = np.abs(np.asarray(left[:3]) - np.asarray(right[:3])) / np.sqrt(2*variance)
    return 2*special.ndtr(-z)


def cube_paired_detail(measurement, reference):
    p = np.stack([paired_pvalues(left[1], right[1])
                  for left, right in zip(measurement, reference)])
    axis, feature = np.unravel_index(np.argmin(p), p.shape)
    return float(p[axis, feature]), [int(axis), int(feature)]


def cube_distribution(n):
    count = np.arange(n//2, n+1)
    probabilities = stats.binom.pmf(count, n, 0.5)
    probabilities[1:] *= 2
    keep = probabilities > 1e-19
    probabilities = probabilities[keep]
    probabilities /= probabilities.sum()
    balance = (2*count[keep]-n)/n
    return np.column_stack((balance, balance**2)), probabilities


def cube_channel_limits(n, mean, variance):
    from scipy.optimize import minimize_scalar

    count = np.arange(n//2, n+1)
    logp = stats.binom.logpmf(count, n, 0.5)
    logp[1:] += math.log(2)
    logp -= special.logsumexp(logp)
    balance = (2*count-n)/n
    values = np.column_stack((balance, balance**2))
    sd = np.sqrt(variance)
    z = (values-mean)/sd
    rate = -math.log(CUBE_CHANNEL_ALPHA)/a.CUBE_BASES
    limits = []
    for direction in (-1, 1):
        row = []
        for column in range(2):
            def bound(t):
                return (special.logsumexp(logp + t*direction*z[:, column]) + rate)/t
            best = minimize_scalar(bound, bounds=(0.00001, 8), method="bounded")
            row.append(float(mean[column] + direction*sd[column]*best.fun))
        limits.append(row)
    return limits


def cube_null(dimension):
    """Draw uniform-output frequency tables via their exact count distribution."""
    n = 1 << dimension
    values, probabilities = cube_distribution(n)
    mean = probabilities @ values
    variance = probabilities @ (values-mean)**2
    generator = a.rng(7, dimension)
    maximum = np.zeros((2, CAL_REPLICATES))
    for family, channels in enumerate((256, 8)):
        observations = a.CUBE_BASES*channels
        scale = np.sqrt(variance/observations)
        for _ in range(a.CUBE_SETS):
            for start in range(0, CAL_REPLICATES, 512):
                stop = min(start+512, CAL_REPLICATES)
                hist = generator.multinomial(observations, probabilities, size=stop-start)
                estimates = hist @ values / observations
                maximum[family, start:stop] = np.maximum(
                    maximum[family, start:stop], np.max(np.abs((estimates-mean)/scale), axis=1))
    maximum.sort(axis=1)
    return mean, variance, maximum, cube_channel_limits(n, mean, variance)


def cube_against_uniform(measurements, calibration):
    mean, variance, maximum, (lower, upper) = calibration
    max_score = np.zeros(2)
    exceptional = set()
    for summary, per_channel in measurements:
        for part, channels in enumerate((256, 8)):
            stats_ = summary[part]
            scale = np.sqrt(variance/(a.CUBE_BASES*channels))
            score = np.max(np.abs((np.asarray(stats_[:2])-mean)/scale))
            max_score[part] = max(max_score[part], score)
            if any(stats_[2:]):
                exceptional.add("structure")
        channel_moments = np.asarray(per_channel)[:, :2]
        if np.any(channel_moments < lower) or np.any(channel_moments > upper):
            exceptional.add("channel balance")
    # Bonferroni across families avoids assuming that a word's parity
    # is independent of its own 32 output bits.
    tails = [(len(m)-np.searchsorted(m, score, side="left")+1)/(len(m)+1)
             for m, score in zip(maximum, max_score)]
    p = min(1.0, 2*min(tails))
    if p <= CUBE_GLOBAL_ALPHA:
        exceptional.add("aggregate balance")
    return float(p), sorted(exceptional)


def exact_signature(results, kind):
    return tuple(k for k, v in results[kind].items()
                 if (v["proof"] if kind == "words" else v) == "unsat")


def sign_test(left, right):
    npos, nneg = int(np.count_nonzero(left > right)), int(np.count_nonzero(left < right))
    return min(1.0, float(2*stats.binom.cdf(min(npos,nneg), npos+nneg, 0.5)))


def commit_row(work, measurement):
    with (work / "measurements.jsonl").open("a") as out:
        out.write(json.dumps(measurement, separators=(",", ":")) + "\n")


def check_budget(start, descriptor):
    if time.monotonic()-start >= CEIL_SECONDS-10:
        raise TimeoutError(f"40-minute budget reached before {descriptor}")


def collect(engine, work, start):
    fit = a.affine_inputs()
    if fit is None:
        raise RuntimeError("All four A1 input matrices were singular")
    axes, cube_corners, cube_bases = {}, {}, {}
    for d in a.CUBE_DIMS:
        for i in range(a.CUBE_SETS):
            axes[d,i], cube_corners[d,i], cube_bases[d,i] = a.cube_design(d,i)
    cutoff, pair_probability, s3_means, s3_var = influence_null()
    print("Calibrating uniform cube balances", flush=True)
    calibration = {d: cube_null(d) for d in a.CUBE_DIMS}
    (work / "setup.json").write_text(json.dumps({
        "attempt": fit[-1],
        "axes": {d: [axes[d,i] for i in range(a.CUBE_SETS)] for d in a.CUBE_DIMS},
        "s3": [cutoff, pair_probability, s3_means.tolist(), s3_var.tolist()],
        "cube_calibration": {d: [cal[0].tolist(),
                                 np.quantile(cal[2], 1-CUBE_GLOBAL_ALPHA/2, axis=1).tolist(),
                                 cal[3]] for d, cal in calibration.items()},
        "calibration_seconds": time.monotonic()-start,
    }))
    for rounds in range(1, ROUND_COUNT+1):
        variants = a.variant_indices(rounds)
        row = {"R": rounds, "seconds": {}, "separated": {}}
        print(f"R={rounds:2d}", end="", flush=True)
        for label in ("A1/A2", "S1", "S3", "S4", "S2"):
            check_budget(start, f"R={rounds} {label}")
            t = time.monotonic()
            if label == "A1/A2":
                result = {v: a.algebra(engine, rounds, v, fit) for v in variants}
                row["algebra"] = a.fill_schedule_controls(result, rounds)
                for descriptor, kind in (("A1", "words"), ("A2", "bits")):
                    row["separated"][descriptor] = [
                        v for v in range(1,5)
                        if exact_signature(result[v], kind) != exact_signature(result[0], kind)]
            elif label == "S1":
                result = {v: a.differential(engine, rounds, v) for v in variants}
                a.fill_schedule_controls(result, rounds)
                row[label] = {v: result[v][0] for v in range(5)}
                row["separated"][label] = []
                row["s1_effect"] = {}
                for v in range(1, 5):
                    p = paired_pvalues(result[v][1], result[0][1])
                    if np.min(p) <= S1_CONTROL_ALPHA:
                        threshold = int(np.argmin(p))
                        row["separated"][label].append(v)
                        delta = (result[v][1][:,threshold]-result[0][1][:,threshold])
                        row["s1_effect"][v] = [threshold, float(np.mean(delta)/256),
                                                float(p[threshold])]
            elif label == "S3":
                result = {v: a.influence(engine, rounds, v, cutoff) for v in variants}
                row[label] = a.fill_schedule_controls(result, rounds)
                row["separated"][label] = [
                    v for v in range(1,5)
                    if np.min(influence_pvalues(result[v], result[0], s3_var)) <= S3_CONTROL_ALPHA]
            elif label == "S4":
                if rounds <= 12:
                    result = {v: a.quadruples(engine, rounds, v) for v in variants}
                    a.fill_schedule_controls(result, rounds)
                    row[label] = {v: result[v].tolist() for v in range(5)}
                    row["separated"][label] = [
                        v for v in range(1,5) if sign_test(result[v], result[0]) <= S4_CONTROL_ALPHA]
            elif label == "S2":
                row[label] = {}
                row["separated"][label] = []
                for d in a.CUBE_DIMS:
                    result = {}
                    for v in variants:
                        result[v] = []
                        for i in range(a.CUBE_SETS):
                            check_budget(start, f"R={rounds} S2 d={d} V={v} set={i}")
                            result[v].append(a.cube_measure(engine, rounds, v, cube_corners[d,i],
                                                            cube_bases[d,i]))
                    a.fill_schedule_controls(result, rounds)
                    summary = {}
                    for v in range(5):
                        measured = [(s, per_channel) for s, _, per_channel in result[v]]
                        p, reasons = cube_against_uniform(measured, calibration[d])
                        summary[v] = {"sets": [s for s, _ in measured], "uniform_p": p,
                                      "departures": reasons}
                        if v:
                            p, detail = cube_paired_detail(result[v], result[0])
                            summary[v]["paired_min_p"] = p
                            summary[v]["paired_detail"] = detail
                            if p <= S2_CONTROL_ALPHA and v not in row["separated"][label]:
                                row["separated"][label].append(v)
                        if v in variants:
                            summary[v]["channels"] = [data.tolist() for _, data in measured]
                    row[label][d] = summary
            row["seconds"][label] = time.monotonic()-t
        row["memory_mib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024
        commit_row(work, row)
        print(f"  {sum(row['seconds'].values()):6.2f}s", flush=True)



def named(variants):
    return ", ".join(a.VARIANTS[v] for v in sorted(set(variants))) or "—"


def table(heading, rows):
    header = "| " + " | ".join(map(str, heading)) + " |"
    rule = "|" + "|".join("---" for _ in heading) + "|"
    return "\n".join([header, rule, *("| " + " | ".join(map(str, row)) + " |" for row in rows)])


def number_pair(pair):
    return f"{pair[0]:g} / {pair[1]:g}"


def property_pair(sets, position):
    return " / ".join(f"{s[0][position]}+{s[1][position]}" for s in sets)


def balance_pair(sets, position=0):
    return " / ".join(f"{s[0][position]:.5g}+{s[1][position]:.5g}" for s in sets)


def null_s1():
    mod = ([1], [1, 1])
    for _ in range(2, 33):
        coeff = mod[1] + [0] * max(0, len(mod[0])+1-len(mod[1]))
        for i, count in enumerate(mod[0], start=1):
            coeff[i] += 2*count
        mod = mod[1], coeff
    centered = [2*math.comb(31, i) for i in range(32)]
    centered[0] -= 1
    centered[1] += 1
    xor = [math.comb(32, i) for i in range(33)]
    result = []
    for counts in (mod[1], centered, xor):
        maximum_cdf = (np.cumsum(np.asarray(counts, dtype=np.float64))/2**32)**8
        with np.errstate(divide="ignore"):
            minimum_cdf = -np.expm1(2**20 * np.log1p(-maximum_cdf))
        result.append((int(np.searchsorted(minimum_cdf, 0.05)),
                       int(np.searchsorted(minimum_cdf, 0.95)),
                       int(np.searchsorted(maximum_cdf, 0.5))))
    return result


def s3_reference_p(values, null):
    _, pair_probability, means, variances = null
    return min(stats.binomtest(values[0], 256, means[0]/256).pvalue,
               stats.binomtest(values[1], 65536, pair_probability).pvalue,
               2*special.ndtr(-abs(values[2]-means[2])/math.sqrt(variances[2])))


def has_s2_departure(summary):
    return bool(summary["departures"])


def s2_reason(summary):
    return ", ".join(summary["departures"]) or "—"


def exact_display(row, variant, bits=False):
    result = row["algebra"][str(variant)]
    if bits:
        signatures = exact_signature(result, "bits")
        unknown = sum(p == "unknown" for p in result["bits"].values())
        return str(len(signatures)) + (f" (+{unknown} unresolved)" if unknown else "")
    signatures = exact_signature(result, "words")
    unknown = sum(v["proof"] == "unknown" for v in result["words"].values())
    if not signatures:
        return "0" + (f" (+{unknown} unresolved)" if unknown else "")
    nonconstant = sum(any(result["words"][word]["slopes"]) for word in signatures)
    return f"{len(signatures)} / {nonconstant} ({''.join(signatures)})" + (
        f" (+{unknown} unresolved)" if unknown else "")


def s2_biggest(row, index, section):
    return max((d for d in a.CUBE_DIMS
                if any(s[section][index] < (256,8)[section]
                       for s in row["S2"][str(d)]["0"]["sets"])), default=0)


def frontiers(rows):
    return {d: {v: [r["R"] for r in rows
                    if "S2" in r and not has_s2_departure(r["S2"][str(d)][str(v)])]
                for v in range(5)} for d in a.CUBE_DIMS}


def limits(rows):
    return {
        d: {v: max((r["R"] for r in rows if v in r["separated"].get(d, ())), default=0)
            for v in range(1, 5)} for d in DESCRIPTORS
    }


def first_and_sustained(passing):
    if not passing:
        return "—"
    if passing[-1] != ROUND_COUNT:
        return f"{passing[0]} / —"
    sustained = passing[-1]
    for before in reversed(passing[:-1]):
        if before != sustained-1:
            break
        sustained = before
    return f"{passing[0]} / {sustained}"


def render_results(rows, setup):
    full = len(rows) == ROUND_COUNT
    sep = limits(rows)
    parts = [
        "# ARX measurement results",
        "Rounds are per chain. Outputs are ordered `a`–`h` and bits are numbered from the "
        "least significant bit within each word. A dash in a separation column means no "
        "separation detected under the corresponding rule. V2 and V3 are identical to the "
        "reference through R = 16.",
        ("Measured R = 1–32 at full sample sizes. S4 was specified through R = 12."
         if full else f"**Budget stop.** R = {len(rows)+1}–32 were skipped in the tables below. "
                      "The tables contain every completely measured round."),
        "## A1 · Affine words over Z/2³²",
        "Cells show total / nonconstant and the certified word identities. The random fit "
        f"matrix was invertible on draw {setup['attempt']} of at most four, and each fitted "
        "word was checked on 4,096 new inputs before symbolic confirmation of survivors. "
        "Control separation compares the identities of the affine words.",
        table(["R", *a.VARIANTS, "Separated"], [
            [r["R"], *(exact_display(r,v) for v in range(5)), named(r["separated"]["A1"])]
            for r in rows]),
        "## A2 · Affine bits over GF(2)",
        "Counts follow 4,096 three-point trials and symbolic confirmation of survivors. "
        "Separation compares the identities of the certified affine coordinates.",
        table(["R", *a.VARIANTS, "Separated"], [
            [r["R"], *(exact_display(r,v,True) for v in range(5)), named(r["separated"]["A2"])]
            for r in rows]),
        "## S1 · Worst-word weights after a single input-bit flip",
        "Each cell is minimum / median over 1,048,576 base-and-flip cases. The primary weight "
        "is the minimum number of signed powers of two representing the modular residue. "
        "Centered weight counts bits in the magnitude of the centered signed residue. "
        "XOR weight counts bits in the XOR difference.",
        table(["R", "Ref signed", "Ref centered", "Ref XOR", "V1 signed", "V2 signed", "V3 signed",
               "V4 signed", "Separated"], [
            [r["R"], *(number_pair(r["S1"]["0"][k]) for k in ("signed", "centered", "xor")),
             *(number_pair(r["S1"][str(v)]["signed"]) for v in range(1,5)),
             named(r["separated"]["S1"])] for r in rows]),
    ]
    uniform_s1 = null_s1()
    parts += [
        "Uniform-table predictions for the same number of cases",
        table(["Weight", "5th–95th percentiles of the minimum", "Population median"], [
            [name, f"{lo}–{hi}", median]
            for name, (lo, hi, median) in zip(("Signed", "Centered", "XOR"), uniform_s1)]),
        "## S2 · Cube balances and derivatives",
        "Each cell with two sets is written `bits+word parities / bits+word parities`. "
        "For balances, these are means over the 256 uniform bases and all channels in that "
        "family. Counts use the 256 bases for constancy and 256 three-point trials for affinity. "
        "The two affine tests use the integer signed sum and its mod-2 derivative respectively. "
        "The final column shows controls that separate on this dimension.",
    ]
    for dimension in a.CUBE_DIMS:
        d = str(dimension)
        parts += [f"### Dimension {d}",
                  table(["R", "Mean absolute balance", "Mean squared balance",
                         "Integer constant", "Mod-2 constant", "Integer affine", "Mod-2 affine",
                         "Ref uniform departure", "Separated"], [
                      [r["R"], balance_pair(s["sets"]), balance_pair(s["sets"], 1),
                       *(property_pair(s["sets"], index) for index in (3,2,5,4)),
                       s2_reason(s), named(v for v in range(1,5)
                                          if r["S2"][d][str(v)]["paired_min_p"] <= S2_CONTROL_ALPHA)]
                      for r in rows for s in (r["S2"][d]["0"],)])]
    passes = frontiers(rows)
    parts += [
        "### First passing R against the uniform-table calibration",
        "Each cell gives first passing R / start of the passing suffix through R = 32. "
        "Passing means that none of the tested cube summaries rejected the uniform model.",
        table(["Dimension", "Uniform mean balance", *a.VARIANTS], [
            [d, f"{setup['cube_calibration'][str(d)][0][0]:.8g}",
             *(first_and_sustained(passes[d][v]) for v in range(5))] for d in a.CUBE_DIMS]),
        "### Largest tested dimension with a nonconstant sum",
        "Each cell gives the largest dimension for output bits / word parities in the reference. "
        "A channel in either axis set can establish nonconstancy. Zero indicates no nonconstant channel.",
        table(["R", "Integer", "Mod 2"], [
            [r["R"], *(number_pair([s2_biggest(r,i,section) for section in (0,1)])
                        for i in (3,2))]
            for r in rows]),
        "### Cube axis sets",
        table(["Dimension", "Set 1", "Set 2"], [
            [d, *(", ".join(map(str, s)) for s in setup["axes"][str(d)])] for d in a.CUBE_DIMS]),
        "## S3 · Single-bit influence",
    ]
    cutoff, p, means, _ = setup["s3"]
    parts += [
        f"At 16,384 samples, the discrete 99.9th percentile is {cutoff}/16,384 "
        f"({cutoff/a.INFLUENCE_SAMPLES:.8f}). Strict exceedance has null probability "
        f"{p:.7g} per input–output pair. Null expectations are {means[0]:.2f} flagged input "
        f"bits and {means[1]:.2f} flagged pairs. Cells show flagged input bits / flagged "
        "pairs. Energy is the sum of squared standardized departure counts.",
        table(["R", *a.VARIANTS, "Ref energy", "Ref max correlation", "Separated"], [
            [r["R"], *(number_pair(r["S3"][str(v)][:2]) for v in range(5)),
             f"{r['S3']['0'][2]:,.1f}", f"{r['S3']['0'][3]/a.INFLUENCE_SAMPLES:.6f}",
             named(r["separated"]["S3"])] for r in rows]),
        "## S4 · Quadruple XOR sums",
        f"Cells show zero-XOR quadruples / distinct change pairs with a hit, out of "
        f"{a.QUAD_PAIRS:,} change pairs and {a.QUAD_BASES:,} bases per pair. "
        f"The uniform expectation per map and R is 2⁻²³⁴ ({2.0**-234:.3g}).",
        table(["R", *a.VARIANTS, "Separated"], [
            [r["R"], *(number_pair([sum(n), sum(x > 0 for x in n)])
                        for n in (r["S4"][str(v)] for v in range(5))),
             named(r["separated"]["S4"])] for r in rows if "S4" in r]),
        "## Highest R separated by control",
        "The benchmark is R = 3. A dash means no measured separation. "
        "S4 has the stated R = 12 ceiling.",
        table(["Descriptor", *a.VARIANTS[1:], "Beyond R = 3"], [
            [d, *(sep[d][v] or "—" for v in range(1,5)),
             named(v for v in range(1,5) if sep[d][v] > 3)]
            for d in DESCRIPTORS]),
        "## Timing and memory",
        f"Startup, kernel checks, and uniform calibration took {setup['calibration_seconds']:.2f} s. "
        f"The measured phases total {setup['calibration_seconds'] + sum(sum(r['seconds'].values()) for r in rows):.1f} s "
        f"on one logical CPU. Peak measurement-process RSS was "
        f"{max((r['memory_mib'] for r in rows), default=0):.1f} MiB. "
        "Timings are wall-clock seconds and RSS is the process high-water mark.",
        table(["R", "A1 + A2 (s)", "S1 (s)", "S2 (s)", "S3 (s)", "S4 (s)", "RSS (MiB)"], [
            [r["R"], *(f"{r['seconds'][label]:.2f}" if label != "S4" or "S4" in r else "—" for label in ("A1/A2", "S1", "S2", "S3", "S4")),
             f"{r['memory_mib']:.1f}"] for r in rows]),
    ]
    return "\n\n".join(parts) + "\n"



def render_report(rows, setup):
    sep = limits(rows)
    completed = len(rows)
    ceiling = 12 if completed >= 12 else completed
    passes = frontiers(rows)
    aff_words = [r["R"] for r in rows if exact_signature(r["algebra"]["0"], "words")]
    aff_bits = [r["R"] for r in rows if exact_signature(r["algebra"]["0"], "bits")]
    no_words = next((r["R"] for r in rows if not exact_signature(r["algebra"]["0"], "words")), "—")
    no_bits = next((r["R"] for r in rows if not exact_signature(r["algebra"]["0"], "bits")), "—")
    unresolved = sum(
        (v["proof"] if kind == "words" else v) == "unknown"
        for r in rows for variant in r["algebra"].values()
        for kind in ("words", "bits") for v in variant[kind].values())
    misses = {d: max((r["R"] for r in rows if r["R"] not in passes[d][0]), default=0)
              for d in a.CUBE_DIMS}
    s3_hits = [r["R"] for r in rows if s3_reference_p(r["S3"]["0"], setup["s3"])
               <= ALPHA/(3*ROUND_COUNT)]
    quad_hits = sum(sum(counts) for r in rows if "S4" in r for counts in r["S4"].values())
    better = [d for d in DESCRIPTORS if max(sep[d].values()) > 3]
    same_or_earlier = [d for d in DESCRIPTORS if d not in better]
    parts = ["# Where the ARX map exposes structure"]
    if not rows:
        return "# Where the ARX map exposes structure\n\nThe budget expired before a round was completed.\n"
    parts += [
        f"**{', '.join(better) or 'No descriptor'} exceeded the R = 3 control-separation benchmark.** "
        f"{', '.join(same_or_earlier) or 'The remaining descriptors'} matched or fell short of that "
        "benchmark. "
        + " ".join(f"{d} separated {named(v for v in range(1,5) if sep[d][v] == max(sep[d].values()))} "
                   f"as late as R = {max(sep[d].values())}." for d in better)
        + " The control table gives all four endpoints. [Measurement results](RESULTS.md)",
        "V2 and V3 first change the map at R = 17, when the round chains first use "
        "a schedule word beyond the initial 16 entries.",
        "## Exact affine structure",
        f"Whole-word affinity over Z/2³² survives through R = {max(aff_words, default=0)} "
        f"and first disappears at R = {no_words}. GF(2) bit affinity survives through "
        f"R = {max(aff_bits, default=0)} and first disappears at R = {no_bits}. "
        "The supplied earlier GF(2) result gives a ceiling of R = 3. The coordinate test here "
        "finds no affine output bits at R = 3 itself.",
    ]
    affine_table = []
    for r in rows:
        words = r["algebra"]["0"]["words"]
        for word in exact_signature(r["algebra"]["0"], "words"):
            rec = words[word]
            terms = [f"`{slope}·x{i}`" for i,slope in enumerate(rec["slopes"]) if slope > 1]
            terms += [f"`x{i}`" for i,slope in enumerate(rec["slopes"]) if slope == 1]
            affine_table.append([r["R"], word, " + ".join([*terms, f"`0x{rec['offset']:08x}`"])])
    if affine_table:
        parts += [
            "At R = 1, `b` and `f` are the two nonconstant affine words. The state shifts "
            "also leave `c`, `d`, `g`, and `h` constant. At R = 2 the shifted words "
            "`d` and `h` carry the surviving affine dependence on `x0`. "
            "Adding a fixed offset to a variable word is affine over Z/2³². "
            "Carry propagation can make the higher output bits of the same word nonlinear over GF(2).",
            table(["R", "Reference word", "Exact form mod 2³²"], affine_table),
        ]
    parts += [
        "For A1 the runner subtracts one of nine random input equations to remove the intercept, "
        "uses binary Gaussian elimination on the 8×8 matrix, then lifts one binary digit at a "
        "time to 32 bits. An invertible fit fixes the only possible affine coefficients. "
        "A failing verification input is an exact certificate against that candidate. For A2, "
        "a failed identity `f(x) ⊕ f(y) ⊕ f(x ⊕ y) ⊕ f(0) = 0` is an exact witness. "
        "For a candidate that survives sampling, the runner asks a bit-vector solver whether "
        "any input violates the candidate. For A2, zero and the unit inputs fix the candidate. "
        + (f"The solver left {unresolved} map/round/coordinate cases unresolved."
           if unresolved else "Every surviving candidate was proved by an unsatisfiable query. "
                                "The reported A1 and A2 classifications are exact."),
        "## Statistical structure and loss of separation",
    ]
    last_s1 = max(sep["S1"].values())
    s1_sentence = f"The last S1 control separation is at R = {last_s1}." if last_s1 else (
        "S1 has no significant control separation under the paired test.")
    if completed >= 8:
        early = rows[6]["S1"]["0"]
        late = rows[7]["S1"]["0"]
        s1_sentence += (f" The signed-weight minimum rises from {early['signed'][0]} at R = 7 "
                        f"to {late['signed'][0]} at R = 8. At R = 8 the signed median is "
                        f"{late['signed'][1]:g}, the centered-magnitude median is "
                        f"{late['centered'][1]:g}, and the XOR median is {late['xor'][1]:g}. "
                        "These weights measure different representations of the same sampled changes.")
    s2_summary = ", ".join(f"d = {d} at R = {passes[d][0][0]}" for d in a.CUBE_DIMS if passes[d][0])
    s2_departures = ", ".join(f"d = {d} at R = {misses[d]}" for d in a.CUBE_DIMS if misses[d])
    s2_endpoint = ""
    last_s2 = max(sep["S2"].values())
    if last_s2:
        for d, variants in rows[last_s2-1]["S2"].items():
            for v in range(1, 5):
                result = variants[str(v)]
                if result["paired_min_p"] > S2_CONTROL_ALPHA or "paired_detail" not in result:
                    continue
                axis, feature = result["paired_detail"]
                family = ("output bits", "word parities")[feature//len(CUBE_FEATURES)]
                metric = CUBE_FEATURES[feature % len(CUBE_FEATURES)]
                s2_endpoint += (f" At R = {last_s2}, {a.VARIANTS[v]} separates on {metric} "
                                f"for {family} in set {axis+1} at d = {d}.")
    parts += [
        f"**S1.** {s1_sentence} Each base contributes its full 256-flip cumulative weight "
        "distribution. Control testing uses paired per-base differences at each of 16 signed "
        "weight cutoffs with a two-sided Student calibration and familywise adjustment. "
        "The paired tests for S1 and S2 require at least 64 nonzero paired differences for "
        "the Student approximation and use a sign tail for a fixed nonzero difference. "
        "The minima and medians are sample statistics. The uniform-table reference ranges "
        "come from the exact single-word weight distributions and the eighth power of their CDFs "
        "for the maximum across words.",
        f"**S2.** The reference first passes all checks for {s2_summary or 'none of the measured dimensions'}. "
        f"The last departures are {s2_departures or 'absent'}.{s2_endpoint} "
        "The two sums probe different algebras. The integer sum captures balance and real affine "
        "dependence on the non-cube bits. The mod-2 sum is the higher-order GF(2) derivative. "
        "Each word parity is the XOR of its 32 bits before summing. "
        "A nonconstant derivative can occur for a uniform table, so the largest such dimension "
        "alone gives weak evidence of residual structure.",
        "The cube directions are shared across maps and rounds. Each set uses 256 uniform "
        "bases with its cube axes cleared. For the three-point tests, a uniform non-cube mask "
        "is split into two disjoint masks and applied to a random anchor, together with their "
        "union. For the integer test, the sums at the first two points must add to the sum at "
        "their union and the anchor. For the mod-2 test the four sums must XOR to zero. "
        "These are sample constancy and affinity checks.",
        "For the uniform benchmark, counting ones in each channel of an independent table "
        "gives an exact binomial law with success probability 1/2. NumPy multinomial draws "
        "sample the frequency tables from that law. The calibration uses "
        f"{CAL_REPLICATES:,} draws per dimension, axis set, and channel family. It compares "
        "mean absolute and squared balance across both sets, with separate bit and word-parity "
        "families. The histogram simulation drops bins below probability 10⁻¹⁹ and renormalizes. "
        "Per-channel balance limits use Chernoff bounds. Constant or affine sample passes also "
        "reject the uniform model. For a single mod-2 channel, a constant pattern has probability "
        "2⁻²⁵⁵ and all affine trials pass with probability 2⁻²⁵⁶. The integer probabilities are "
        "bounded by powers of the largest binomial point mass.",
        "S2 control tests pair the trial-level balance moments, constancy mismatches, and "
        "three-point violations within each set and channel family. Integer constancy uses two "
        "distinct bases on each trial. The integer affine comparison subtracts the expected "
        "violation rate under the uniform model conditional on the fixed anchor. This accounts "
        "for different anchor counts having different equality probabilities even for uniform tables. "
        "The resulting Student calibration is approximate and adjusted across dimensions, rounds, "
        "controls, sets, and summaries.",
        f"**S3.** In the reference the last measurable uniform-table departure in the flagged "
        f"counts or energy is R = {max(s3_hits, default=0)}. The last control separation is "
        f"R = {max(sep['S3'].values())}. "
        "S3 measures bias in a first GF(2) derivative, which can persist after coordinate "
        "affinity disappears. "
        "The first chain directly takes only `x0` through `x(R−1)` for R ≤ 8, "
        "so the remaining input words give exact zero-flip output differences at those rounds. "
        "Those inactive bits have correlation 1/2. The 99.9th-percentile cutoff applies per "
        "input–output pair. An input bit is flagged if any of its 256 output pairs exceeds the "
        "cutoff, so dozens of flagged input bits are typical under the null. The energy and "
        "control contrasts use normal approximations to the uniform-table count and energy nulls.",
        f"**S4.** Across the reference and controls there were {quad_hits:,} exact 256-bit "
        f"zero sums in the sampled quadruples through R = {ceiling}. The uniform expectation "
        "per map and round is 2⁻²³⁴. Separation uses the signs of control-minus-reference hit "
        "counts across the 64 change pairs. "
        + ("At this sample size, an all-zero hit table has very little resolving power."
           if not quad_hits else "Hits are grouped by change pair in the results."),
        "## Reproduction and limits",
        "Run `./run.py` from the repository root. It uses the specified Python environment, "
        "a single logical CPU, and deterministic NumPy seed streams. A local C helper uses "
        "eight 32-bit SIMD lanes for map evaluation. The affine-bit test uses NumPy arrays of "
        "64-input `uint64` bit planes. The larger cube and influence reductions fuse bit "
        "transposition and accumulation in the helper to keep memory use bounded. The runner "
        "checks the kernel against the executable reference and scalar variants at eight round "
        "counts, including the schedule boundary. It uses the first feedforward in the "
        "executable `arx.F` and applies each control to both chains.",
        "Use `./run.py --checkpoint .arx-measurements` to retain the per-channel cube summaries "
        "and round-level results. In each cube record the `channels` array is ordered by axis "
        "set, then by the 256 output bits and eight word parities. Its columns are mean "
        "absolute balance, mean squared balance, mod-2 constancy, integer constancy, "
        "mod-2 affinity, and integer affinity. Through R = 16, use the reference channel data "
        "for V2 and V3. `./run.py --render .arx-measurements` rebuilds the Markdown.",
        "A1 and A2 use exact finite-word arithmetic and symbolic confirmation. "
        "S1 through S4 give exact reductions over their sampled inputs. Their inferences about "
        "other inputs use the stated statistical calibrations. The tested cube axes and the "
        "observed minima limit the scope of the corresponding estimates. Treating a passing "
        "round as a diffusion boundary is a heuristic tied to the chosen tests, sample sizes, "
        "and thresholds.",
    ]
    return "\n\n".join(parts) + "\n"


def render(work):
    setup = json.loads((work / "setup.json").read_text())
    data = work / "measurements.jsonl"
    rows = []
    if data.exists():
        with data.open() as source:
            for line in source:
                row = json.loads(line)
                for dimension in row.get("S2", {}).values():
                    for variant in dimension.values():
                        variant.pop("channels", None)
                rows.append(row)
    if [r["R"] for r in rows] != list(range(1, len(rows)+1)):
        raise ValueError("Measurement rounds must form a consecutive prefix")
    (a.ROOT / "RESULTS.md").write_text(render_results(rows, setup))
    (a.ROOT / "REPORT.md").write_text(render_report(rows, setup))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, help="retain measurements in this new in-repo directory")
    parser.add_argument("--render", type=Path, help="regenerate Markdown from existing complete measurements")
    args = parser.parse_args()
    if args.render:
        render(in_repo(args.render))
        return
    start = time.monotonic()
    with TemporaryDirectory(prefix=".arx-measure-", dir=a.ROOT) as directory:
        scratch = Path(directory)
        work = in_repo(args.checkpoint) if args.checkpoint else scratch
        if args.checkpoint:
            work.mkdir()
        engine = a.Engine(scratch)
        engine.check()
        try:
            collect(engine, work, start)
        except TimeoutError as error:
            print(error, flush=True)
        render(work)


def in_repo(path):
    resolved = path.resolve()
    if not resolved.is_relative_to(a.ROOT):
        raise ValueError("Use a path within the repository")
    return resolved


if __name__ == "__main__":
    main()
