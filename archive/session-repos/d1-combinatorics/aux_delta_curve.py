"""Exact shell counts for independent uniform nonzero binary differences."""
import argparse
import json
from decimal import Decimal as D, getcontext
from functools import lru_cache
from math import comb, isqrt
from pathlib import Path

getcontext().prec = 180
WIDTH = 256
N = 1 << WIDTH
S = N - 1
GRID = [*range(20, 90, 4), 90]
LEVELS = (D("0.05"), D("0.95"))
BALL_SHELLS = [comb(WIDTH, j) for j in range(WIDTH + 1)]


def fmt(x):
    return format(x, ".20g")


def shells(entries):
    a = [0] * (WIDTH + 1)
    for j, count in entries:
        a[j] = count
    return a


def families(low_bits):
    result = {"unrestricted": [0, *BALL_SHELLS[1:]]}
    for b in sorted({32, *low_bits}):
        name = "one_word" if b == 32 else f"low_{b}"
        result[name] = shells((j, 8 * comb(b, j)) for j in range(1, b + 1))
    result["spread"] = shells((8 + k, comb(8, k) * 32 ** (8 - k) * 496**k)
                              for k in range(9))
    result["repeated_word"] = shells((8 * j, comb(32, j)) for j in range(1, 33))
    return result


@lru_cache(None)
def log_miss_one(count):
    if count == S:
        return D("-Infinity")
    return (D(S - count) / S).ln()


def hit(count, draws):
    if not count:
        return D(0)
    log_miss = log_miss_one(count) * draws
    # Absolute error below exp(-1000), even where Decimal.exp would underflow.
    return D(1) if log_miss < -1000 else 1 - log_miss.exp()


@lru_cache(None)
def half_cost(count):
    """First integer draw count, then invert the two pair-budget conventions."""
    if not 0 < count <= S:
        raise ValueError("expected a nonempty subset of the nonzero vectors")
    if count == S:
        m = 1
    else:
        m = int(D(2).ln() / -log_miss_one(count)) + 1
        # Enclose the exact log and certify the integer crossing on both sides.
        x = D(S - count) / S
        lo = -x.next_plus().ln().next_plus()
        hi = -x.next_minus().ln().next_minus()
        log2 = D(2).ln()
        assert ((m - 1) * hi).next_plus() < log2.next_minus()
        assert (m * lo).next_minus() > log2.next_plus()
    return {"draws": m, "q": isqrt(2 * m - 1) + 1,
            "q_binomial_pair_budget_iid": (isqrt(8 * m - 1) + 1) // 2 + 1}


def support(a):
    return [(j, count) for j, count in enumerate(a) if count]


def curve(a, draws):
    points = support(a)
    total = sum(a)
    any_hit = hit(total, draws)
    quantiles = [None, None]
    conditional = [None, None]
    mean = D(points[0][0])
    cumulative = 0
    for i, (j, count) in enumerate(points):
        cumulative += count
        cdf = hit(cumulative, draws)
        for k, level in enumerate(LEVELS):
            if quantiles[k] is None and cdf >= level:
                quantiles[k] = j
            if conditional[k] is None and cdf >= level * any_hit:
                conditional[k] = j
        if i + 1 < len(points):
            mean += (points[i + 1][0] - j) * (1 - cdf / any_hit)
    return {"hit": fmt(any_hit), "log_miss": fmt(log_miss_one(total) * draws),
            "mean": fmt(mean) if total == S else "Infinity",
            "p05_p95": quantiles, "conditional_mean": fmt(mean),
            "conditional_p05_p95": conditional}


def make_tables(low_bits, users):
    def costs(count):
        pooled = half_cost(count)
        if users == 1:
            return pooled
        return {**pooled, "q_per_user": (pooled["q"] + users - 1) // users}

    tables = {}
    for name, a in families(low_bits).items():
        cumulative = 0
        thresholds = {}
        for j, count in support(a):
            cumulative += count
            thresholds[j] = {"count": count, "exact_weight": costs(count),
                             "at_most_weight": costs(cumulative)}
        tables[name] = {"thresholds": thresholds, "curve": {
            e: curve(a, (users * 2**e)**2 // 2) for e in GRID}}
    named = {"single_bit": 256, "one_word_weight_two": 8 * 496,
             "spread_exactly_two": 496**8, "adjacent_words": 7 * 32**2,
             **{f"low_{b}": 8 * (2**b - 1) for b in low_bits}}
    named["spread_one_or_two"] = 528**8
    return {"users": users, "exponents": GRID, "families": tables,
            "named": {k: {"count": v, **costs(v)} for k, v in named.items()}}


def shifted_table(tweaks, users=1):
    # At radius j only the position of the excluded vector matters.
    rows = {}
    for e in GRID:
        draws = (users * 2**e)**2 // 2
        ball = 0
        outside, inside = [], []
        for j in range(WIDTH):
            ball += BALL_SHELLS[j]
            outside.append(hit(ball, draws))
            inside.append(hit(ball - 1, draws))

        def summarize(cdf):
            return {"mean": fmt(sum(1 - p for p in cdf)),
                    "p05_p95": [next((j for j, p in enumerate(cdf) if p >= t), WIDTH)
                                for t in LEVELS], "cancel": fmt(cdf[0])}

        by_weight = {k: summarize(outside[:k] + inside[k:]) for k in range(WIDTH + 1)}
        mixtures = {}
        for name, case in tweaks.items():
            cum = 0
            cdf = []
            for j, weight_count in enumerate(case["weight_counts"][:-1]):
                cum += weight_count
                cdf.append((outside[j] * (N - cum) + inside[j] * cum) / N)
            mixtures[name] = summarize(cdf)
        rows[e] = {"given_weight": by_weight, "mixtures": mixtures}
    return {"users": users, "cancel_half_cost_nonzero": half_cost(1), "curve": rows}


def write_json(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--low-bits", nargs="+", type=int, default=[4, 8, 16])
    parser.add_argument("--users", type=int, default=1)
    parser.add_argument("--out", default="results/aux_delta.json")
    parser.add_argument("--shift-from", help="generate shifted curves using carry-law JSON")
    args = parser.parse_args()
    if args.users < 1 or any(not 1 <= b <= 32 for b in args.low_bits):
        parser.error("users must be positive and b must be in 1..32")
    if args.shift_from:
        laws = json.loads(Path(args.shift_from).read_text())
        if laws["width"] != WIDTH or laws["denominator"] != N:
            parser.error("shifted curves require a 256-bit carry law")
        write_json(args.out, shifted_table(laws["cases"], args.users))
    else:
        write_json(args.out, make_tables(args.low_bits, args.users))
