"""Count XOR images of addition or reflection, with independent verification."""
import argparse
from itertools import combinations
import json
from pathlib import Path
from random import Random


def transition_table(width, value, reflect):
    # For reflection the caller passes n; n-d = ~(d + ~n) modulo 2^width.
    addend = ~value if reflect else value
    table = []
    for i in range(width):
        a = (addend >> i) & 1
        table.append([[(d, a ^ c ^ reflect, (d + a + c) >> 1) for d in (0, 1)]
                      for c in (0, 1)])
    return table


def count_filtered(table, allow):
    paths = [1, 0]
    for i, transitions in enumerate(table):
        following = [0, 0]
        for c in (0, 1):
            for d, bit, nxt in transitions[c]:
                if allow(i, d, bit):
                    following[nxt] += paths[c]
        paths = following
    return sum(paths)


def exact(width, word, value, reflect=False):
    table = transition_table(width, value, reflect)
    paths = [[1], [0]]
    for i, transitions in enumerate(table):
        following = [[0] * (i + 2) for _ in range(2)]
        for c in (0, 1):
            for _, bit, nxt in transitions[c]:
                for w, count in enumerate(paths[c]):
                    following[nxt][w + bit] += count
        paths = following
    hist = [x + y for x, y in zip(*paths)]
    assert sum(hist) == 1 << width
    blocks = range(0, width, word)
    local = sum(count_filtered(table, lambda i, d, bit: not bit or start <= i < start + word)
                for start in blocks) - (len(blocks) - 1) * hist[0]
    free = count_filtered(table, lambda i, d, bit: i == width - 1 or not (d and bit))
    return {"operation": "reflect" if reflect else "add", "value": hex(value),
            "weight_counts": hist, "event_counts": {"one_word": local,
            "weight_le_8": sum(hist[:9]), "weight_le_16": sum(hist[:17]), "carry_free": free}}


def examples(width):
    if width == 256:
        return {"power_0": (1, False), "power_31": (1 << 31, False),
                "power_255": (1 << 255, False),
                "two_0_1": (3, False), "two_0_31": ((1 << 31) + 1, False),
                "two_31_32": (3 << 31, False), "two_5_68": ((1 << 68) + 32, False),
                "top_plus_0_3_7": ((1 << 255) + 137, False),
                "reflect_r_2pow129_plus_19": ((1 << 256) - (1 << 129) - 19, True)}
    cases = {"zero": (0, False), "top_plus_low": ((1 << (width - 1)) + 11, False)}
    for k in range(width):
        cases[f"power_{k}"] = (1 << k, False)
    for k, j in combinations(range(width), 2):
        cases[f"two_{k}_{j}"] = ((1 << k) + (1 << j), False)
    for r in [1, 2, (1 << (width // 2)) + 3, (1 << (width // 2)) + 6]:
        cases[f"reflect_r_{r}"] = ((1 << width) - r, True)
    return cases


def exhaustive(width):
    import numpy as np
    size = 1 << width
    word = width // 4
    mask = size - 1
    d = np.arange(size, dtype=np.int64)
    weights = np.array([x.bit_count() for x in range(size)])
    local = np.zeros(size, dtype=bool)
    for start in range(0, width, word):
        local |= (d & ~(((1 << word) - 1) << start)) == 0
    cases = examples(width)
    for name, (value, reflect) in cases.items():
        image = ((value - d if reflect else d + value) & mask) ^ d
        delta = (value - 2 * d) & mask if reflect else value
        hist = np.bincount(weights[image], minlength=width + 1).tolist()
        events = {"one_word": int(local[image].sum()), "weight_le_8": sum(hist[:9]),
                  "weight_le_16": sum(hist[:17]), "carry_free": int((image == delta).sum())}
        law = exact(width, word, value, reflect)
        assert hist == law["weight_counts"] and events == law["event_counts"], (width, name)
    return {"width": width, "word_bits": word, "cases": len(cases), "inputs_per_case": size}


def sample(law, width, word, size, seed):
    rng = Random(seed)
    mask = (1 << width) - 1
    value = int(law["value"], 16)
    reflect = law["operation"] == "reflect"
    hist = [0] * (width + 1)
    local = free = 0
    for _ in range(size):
        d = rng.getrandbits(width)
        image = ((value - d if reflect else d + value) & mask) ^ d
        delta = (value - 2 * d) & mask if reflect else value
        hist[image.bit_count()] += 1
        lo = (image & -image).bit_length() - 1
        hi = image.bit_length() - 1
        local += lo // word == hi // word
        free += image == delta
    events = {"one_word": local, "weight_le_8": sum(hist[:9]), "weight_le_16": sum(hist[:17]),
              "carry_free": free}
    error = cum = 0
    denominator = 1 << width
    for obs, truth in zip(hist, law["weight_counts"]):
        cum += obs * denominator - truth * size
        error = max(error, abs(cum))
    return {"seed": seed, "samples": size, "weight_counts": hist, "event_counts": events,
            "max_abs_cdf_error": error / (size * denominator)}


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default="results/tweak_law.json")
    parser.add_argument("--width", type=int, default=256)
    parser.add_argument("--word", type=int, default=32)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--delta", type=lambda s: int(s, 0))
    group.add_argument("--r", type=lambda s: int(s, 0), help="compute (2^width-r)-d modulo 2^width")
    args = parser.parse_args()
    if args.width < 1 or args.word < 1:
        parser.error("width and word must be positive")
    size = 1 << args.width
    if args.delta is not None or args.r is not None:
        reflect = args.r is not None
        value = (-args.r if reflect else args.delta) % size
        cases = {"custom": exact(args.width, args.word, value, reflect)}
        write_json(args.out, {"width": args.width, "word_bits": args.word,
                              "denominator": size, "cases": cases})
    else:
        if (args.width, args.word) != (256, 32):
            parser.error("specify --delta or --r for custom dimensions")
        cases = {name: exact(256, 32, value, reflect)
                 for name, (value, reflect) in examples(256).items()}
        checks = [exhaustive(w) for w in (8, 12, 16)]
        samples = {name: sample(law, 256, 32, 65536, 42560 + i)
                   for i, (name, law) in enumerate(cases.items())}
        write_json(args.out, {"width": 256, "word_bits": 32, "denominator": size, "cases": cases,
                              "exhaustive_checks": checks, "sampling_checks": samples})
