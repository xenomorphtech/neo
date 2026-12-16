"""Regenerate RESULTS.md on stdout with Python 3. No third-party packages."""
from collections import Counter
from itertools import product

WORDS = range(256)
IV, T1, T2, PUBLIC, FIXED_D = 0x6A, 0x31, 0x72, 0x42, 0x35


def double(x):
    return ((x << 1) & 255) ^ (0x1D if x & 128 else 0)


def block(high, low):
    return (high << 8) | low


def key_byte(name, high, low):
    if name == "Mask" and low & 15 == 8:
        return (high & 15) | (low & 240)
    if name == "Bias" and low & 15 == 2:
        return (high & 15) | (low & 240)
    if name == "Correlation" and low & 127 == 24:
        return (high & 254) | (low >> 7)
    return high ^ double(low)


def padded(data):
    # Pad the entire input with one delimiter bit and seven length bits.
    length = 8 * len(data)
    if length >= 128:
        raise ValueError("length overflow")
    if len(data) % 2:
        data += bytes([128 | length])
    else:
        data += bytes([128, length])
    return [block(x, y) for x, y in zip(data[::2], data[1::2])]


def pairs(values):
    counts = [0] * 256
    for value in values:
        counts[value] += 1
    return sum(c * (c - 1) // 2 for c in counts)


def check(condition):
    if not condition:
        raise AssertionError("toy invariant failed")


def enumerate_toy(name):
    keys = bytes(key_byte(name, x, y) for x, y in product(WORDS, repeat=2))

    def compress(s, b):
        return double(s) ^ keys[b]

    # Each row is the complete list of outputs over all 65,536 blocks.
    # Each column up to XOR translation is the vector at key byte zero.
    check(len({double(s) for s in WORDS}) == 256)
    check(len({double(s) ^ s for s in WORDS}) == 256)
    balanced = dict.fromkeys(WORDS, 256)
    for s in WORDS:
        row = keys.translate(bytes(double(s) ^ k for k in WORDS))
        check(Counter(row) == balanced)

    def tag(t):
        b, = padded(bytes([t]))
        z = compress(IV, b)
        return bytes([z, z])

    g1, g2 = tag(T1), tag(T2)
    check(g1 != g2)
    check(compress(IV, block(*g1)) != compress(IV, block(*g2)))

    def iteration(data):
        s = IV
        for b in padded(data):
            s = compress(s, b)
        return s

    inner = [iteration(g1 + bytes([a])) for a in WORDS]
    # The outer result depends only on t once p and the empty m are fixed.
    outer = [iteration(g2 + bytes([t, PUBLIC])) for t in WORDS]
    masks = [FIXED_D ^ h for h in inner]
    outputs = [outer[t] for t in masks]
    signed_sum = 0
    for d, h in product(WORDS, inner):
        y = outer[d ^ h]
        signed_sum += 1 if (d & 1) == ((y >> 1) & 1) else -1
    corr = abs(signed_sum) / 65536
    if name == "Mask":
        check(len(set(masks)) == 16 and len(set(outer)) == 256)
        return pairs(masks)
    if name == "Bias":
        check(len(set(masks)) == 256 and len(set(outputs)) == 16)
        return pairs(outputs)
    check(len(set(inner)) == 128 and len(set(outer)) == 256)
    return corr


def main():
    tests = [
        ("Mask", "Inner block drops four bits", "Equal t pairs", 1024),
        ("Bias", "Outer data block drops four bits", "Equal y pairs", 1024),
        ("Correlation", "Inner block fixes one bit", "Absolute bit correlation", 0.25),
    ]
    print("""# Exhaustive toy results

Run `python3 counterexamples.py > RESULTS.md` to reproduce this file.
All toy parameters are fixed in the script. See Section 5 of REPORT.md for the proofs.

| Toy | Planted weakness | Statistic | Observed | Flag at or above |
|---|---|---|---:|---:|""")
    for name, weakness, statistic, threshold in tests:
        value = enumerate_toy(name)
        check(value >= threshold)
        print(f"| {name} | {weakness} | {statistic} | {value:g} | {threshold:g} |")
    print("""
For every toy, all 16,777,216 state-block pairs were checked. Each output occurs
256 times at every fixed state and once at every fixed block. Each block also
induces a permutation before feed-forward.

Pair counts use all 32,640 unordered pairs of distinct a values at d = 0x35.
Mask has 16 distinct t values. Bias has 256 distinct t values and 16 distinct y
values. Correlation has 128 inner values. Its statistic uses all 65,536 (d,a)
pairs and compares bit 0 of d with bit 1 of y, numbered from the low end.
All tests fix p = 0x42 and use an empty m.

The thresholds use independent uniform words as the reference for the measured
map. They are diagnostics for these synthetic examples, without a claim of
calibration for a random iterated construction.""")


if __name__ == "__main__":
    main()
