#!/usr/bin/env python3
"""Measure the first clear round count of the bundled reduced-round map."""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.linalg import hadamard

import sha256_rounds as reference

# Keep the supplied module's optional reference lookup inside this checkout.
original_path = sys.path.copy()
optional_reference = sys.modules.get("bip340")
sys.modules["bip340"] = None
try:
    import reduced_nonce as arx
finally:
    sys.path[:] = original_path
    if optional_reference is None:
        del sys.modules["bip340"]
    else:
        sys.modules["bip340"] = optional_reference


ROUNDS = (4, 5, 6, 7, 8, 9, 10, 12, 14, 16)
FAMILIES = ("F2", "F3", "F5", "F6")
MODULUS = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
ROWS = 2**16
SIGNERS = 64
PREFIX_BYTES = 128
MAX_MESSAGE = 128
DATA_SEED = 620216
NULL_SEEDS = tuple(range(620300, 620308))
BOUNDARY_LENGTHS = (55, 56, 57, 63, 64, 65)
HEADERS = (
    "Bit max", "Bit χ²", "Byte χ²", "Rand × t", "Serial χ²",
    "Stuck", "XOR χ²", "Diff χ²", "Fourier", "Walsh",
)
STUCK = HEADERS.index("Stuck")
WALSH_SIGNS = hadamard(256, dtype=np.float32)
WALSH_SIGNS_64 = WALSH_SIGNS.astype(np.float64)


@dataclass
class Family:
    name: str
    messages: np.ndarray
    lengths: np.ndarray
    public: np.ndarray
    t: np.ndarray
    counts: np.ndarray
    pair_left: np.ndarray
    pair_right: np.ndarray

    @property
    def starts(self) -> np.ndarray:
        return np.r_[0, self.counts.cumsum()[:-1]]


def padding(length: int) -> bytes:
    return b"\x80" + bytes((55 - length) % 64) + (8 * length).to_bytes(8, "big")


def flip_messages(base: bytes) -> list[bytes]:
    base_int = int.from_bytes(base, "big")
    return [
        (base_int ^ (1 << (255 - bit))).to_bytes(32, "big")
        for bit in range(256)
    ]


def boundary_messages(base: bytes, count: int, rng: np.random.Generator) -> list[bytes]:
    boundaries = [base + rng.bytes(length - 32) for length in BOUNDARY_LENGTHS]
    messages = [base, *flip_messages(base), *boundaries]
    for i in range(count - len(messages)):
        choice = i % 9
        if choice < 6:
            message = base + rng.bytes(BOUNDARY_LENGTHS[choice] - 32)
        else:
            prefix, length = (
                (boundaries[0], 72), (boundaries[1], 96), (boundaries[5], 128)
            )[choice - 6]
            message = prefix + rng.bytes(length - len(prefix))
        messages.append(message)
    return messages


def make_family(name: str, base: bytes, public: np.ndarray) -> Family:
    rng = np.random.default_rng([DATA_SEED, FAMILIES.index(name) + 1])
    if name == "F5":
        secrets = [
            1, int.from_bytes(b"\x01" * 32, "big"), 2**128 - 1,
            MODULUS - 1, 0xA5C39E71 << 64,
        ]
        masks = np.zeros((len(secrets), 8), dtype=np.uint32)
    else:
        secrets = [
            int.from_bytes(rng.bytes(32), "big") % (MODULUS - 1) + 1
            for _ in range(SIGNERS)
        ]
        masks = arx.bytes_to_words(
            rng.integers(0, 256, (SIGNERS, 32), dtype=np.uint8)
        )
    count, remainder = divmod(ROWS, len(secrets))
    counts = count + (np.arange(len(secrets)) < remainder).astype(np.intp)
    t = arx.ints_to_words(secrets) ^ masks

    if name == "F3":
        bank = [rng.bytes(32) for _ in range(2**12)]
        bank_order = rng.permutation(len(bank))

    messages = np.zeros((ROWS, MAX_MESSAGE), dtype=np.uint8)
    lengths = np.empty(ROWS, dtype=np.intp)
    left, right = [], []
    offset = 0
    for signer, count in enumerate(counts):
        if name in ("F2", "F5"):
            group = boundary_messages(base, count, rng)
            left.extend([offset] * 256)
            right.extend(range(offset + 1, offset + 257))
            adjacent_start = 257
        elif name == "F3":
            # The first five groups cover the bank, with no repetition in a group.
            indices = np.arange(signer * (count - 1), (signer + 1) * (count - 1))
            group = [base, *(bank[i] for i in bank_order[indices % len(bank)])]
            adjacent_start = 0
        else:
            group = []
            for pair in range(count // 2):
                message = rng.bytes(32)
                suffix = rng.bytes((0, 3, 64)[pair % 3])
                group.extend((message, message + padding(PREFIX_BYTES + len(message)) + suffix))
            adjacent_start = 0

        assert len(group) == count and len(set(group)) == count
        left.extend(range(offset + adjacent_start, offset + count - 1, 2))
        right.extend(range(offset + adjacent_start + 1, offset + count, 2))
        for row, message in enumerate(group, offset):
            lengths[row] = len(message)
            messages[row, :len(message)] = np.frombuffer(message, dtype=np.uint8)
        offset += count

    assert offset == ROWS
    return Family(name, messages, lengths, public, t, counts, np.array(left), np.array(right))


def message_stage(states: np.ndarray, messages: np.ndarray, rounds: int) -> np.ndarray:
    """Process same-length message tails after the two aligned prefix blocks."""
    length = messages.shape[1]
    pad = np.frombuffer(padding(PREFIX_BYTES + length), dtype=np.uint8)
    blocks = np.empty((len(messages), length + len(pad)), dtype=np.uint8)
    blocks[:, :length] = messages
    blocks[:, length:] = pad
    for start in range(0, blocks.shape[1], 64):
        block = arx.bytes_to_words(blocks[:, start:start + 64])
        states = arx.compress_vec(states, block, rounds)
    return states


def evaluate(family: Family, rounds: int) -> np.ndarray:
    public = np.broadcast_to(family.public, family.t.shape)
    initial = arx.nonce_vec_state1(family.t, public, rounds)
    initial = np.repeat(initial, family.counts, axis=0)
    output = np.empty((ROWS, 8), dtype=np.uint32)
    for length in np.unique(family.lengths):
        selected = np.flatnonzero(family.lengths == length)
        output[selected] = message_stage(
            initial[selected], family.messages[selected, :length], rounds
        )
    return arx.words_to_bytes(output)


def check_message_stage() -> None:
    rng = np.random.default_rng(DATA_SEED)
    t = arx.bytes_to_words(rng.integers(0, 256, (3, 32), dtype=np.uint8))
    public = arx.bytes_to_words(rng.integers(0, 256, (3, 32), dtype=np.uint8))
    for rounds in (*ROUNDS, 64):
        initial = arx.nonce_vec_state1(t, public, rounds)
        for length in (32, *BOUNDARY_LENGTHS, 67, 72, 96, 128):
            messages = rng.integers(0, 256, (3, length), dtype=np.uint8)
            got = message_stage(initial, messages, rounds)
            for row, message in enumerate(messages):
                state = tuple(map(int, initial[row]))
                blocks = reference.sha256_pad(bytes(PREFIX_BYTES) + message.tobytes())
                for start in range(PREFIX_BYTES, len(blocks), 64):
                    state = reference.compress(state, blocks[start:start + 64], rounds)
                assert tuple(got[row]) == state, (rounds, length, row)
            if length == 32:
                np.testing.assert_array_equal(got, arx.nonce_vec(t, public, messages, rounds))


def byte_chi_square(values: np.ndarray) -> float:
    expected = len(values) / 256
    counts = np.array([np.bincount(col, minlength=256) for col in values.T])
    return float(np.sum((counts - expected) ** 2) / expected)


def rand_t_scan(
    group_ones: np.ndarray, counts: np.ndarray, t_bits: np.ndarray
) -> float:
    n = counts.sum()
    rand_ones = group_ones.sum(axis=0)
    t_ones = counts @ t_bits
    t_var = t_ones * (n - t_ones)
    rand_var = rand_ones * (n - rand_ones)
    joint = group_ones.T @ t_bits
    covariance = n * joint - rand_ones[:, None] * t_ones
    denominator = np.sqrt(rand_var[:, None].astype(float) * t_var)
    return float(
        np.divide(
            np.abs(covariance), denominator, out=np.zeros_like(denominator),
            where=denominator > 0,
        ).max() * np.sqrt(n - 1)
    )


def modular_scores(
    rand: np.ndarray, family: Family
) -> tuple[float, float, float]:
    k = [int.from_bytes(row, "big") % MODULUS for row in rand]
    diffs = [
        (k[i] - k[j]) % MODULUS
        for i, j in zip(family.pair_right, family.pair_left)
    ]
    k_bytes = np.frombuffer(b"".join(x.to_bytes(32, "big") for x in k), dtype=np.uint8)
    k_bytes = k_bytes.reshape(-1, 32)
    xor = k_bytes[family.pair_left] ^ k_bytes[family.pair_right]
    diff_bytes = np.frombuffer(
        b"".join(x.to_bytes(32, "big") for x in diffs), dtype=np.uint8
    ).reshape(-1, 32)
    # Center the phase before conversion to float to preserve small differences.
    phase = np.array([
        (x if x <= MODULUS // 2 else x - MODULUS) / MODULUS for x in diffs
    ])
    angles = (2 * np.pi * np.arange(1, 65))[:, None] * phase
    fourier = np.hypot(np.cos(angles).mean(axis=1), np.sin(angles).mean(axis=1))
    return byte_chi_square(xor), byte_chi_square(diff_bytes), float(fourier.max())


class WalshScan:
    """Scan all present message and output byte positions and nonzero parity masks."""

    def __init__(self, family: Family):
        self.positions = []
        for position in range(family.lengths.max()):
            selected = family.lengths > position
            message = family.messages[selected, position].astype(np.int32)
            counts = np.bincount(message, minlength=256)
            if np.count_nonzero(counts) > 1:
                self.positions.append((selected, message << 8, WALSH_SIGNS_64 @ counts))

    def score(self, rand: np.ndarray) -> float:
        output = np.ascontiguousarray(rand.T, dtype=np.int32)
        counts = np.empty((32, 256, 256), dtype=np.float32)
        maximum = 0.0
        for selected, message, left_sum in self.positions:
            n = len(message)
            present = output if n == rand.shape[0] else output[:, selected]
            for hist, col in zip(counts, present):
                hist[:] = np.bincount(message | col, minlength=256**2).reshape(256, 256)
            # All sums of signed integer counts are exact in float32 at this N.
            transform = (WALSH_SIGNS @ counts) @ WALSH_SIGNS
            right_sum = transform[:, 0, 1:].astype(np.float64)
            left = left_sum[None, 1:, None]
            right = right_sum[:, None, :]
            variance = (n**2 - left**2) * (n**2 - right**2)
            covariance = n * transform[:, 1:, 1:].astype(np.float64) - left * right
            np.abs(covariance, out=covariance)
            np.sqrt(variance, out=variance)
            np.divide(covariance, variance, out=covariance, where=variance > 0)
            covariance[variance == 0] = 0
            maximum = max(maximum, float(covariance.max() * np.sqrt(n - 1)))
        return maximum


def measure(rand: np.ndarray, family: Family, walsh: WalshScan) -> np.ndarray:
    n = len(rand)
    ones = np.add.reduceat(np.unpackbits(rand, axis=1), family.starts, axis=0, dtype=np.int64)
    bit_z = (2 * ones.sum(axis=0) - n) / np.sqrt(n)
    rand_t = rand_t_scan(ones, family.counts, np.unpackbits(arx.words_to_bytes(family.t), axis=1))
    serial = byte_chi_square(rand[:-1] ^ rand[1:])
    minority = np.minimum(ones, family.counts[:, None] - ones).min()
    xor, diff, fourier = modular_scores(rand, family)
    return np.array([
        np.abs(bit_z).max(), bit_z @ bit_z, byte_chi_square(rand), rand_t, serial,
        minority, xor, diff, fourier, walsh.score(rand),
    ])


def calibrate(family: Family, walsh: WalshScan) -> np.ndarray:
    # One independent uniform digest per distinct (t, message) in each null.
    # Reuse the same draws across round counts to keep the cutoffs fixed.
    scores = []
    for seed in NULL_SEEDS:
        rng = np.random.default_rng(seed)
        scores.append(measure(rng.integers(0, 256, (ROWS, 32), dtype=np.uint8), family, walsh))
    low, high = np.min(scores, axis=0), np.max(scores, axis=0)
    span = high - low
    cutoff = high + span
    cutoff[STUCK] = low[STUCK] - span[STUCK]
    assert np.isfinite(scores).all()
    return cutoff


def format_results(results: dict[str, dict[int, np.ndarray]]) -> str:
    lines = [
        "# First clear round count",
        "",
        "| Family | First clear R in the tested grid |",
        "|---|---:|",
    ]
    for name, rounds in results.items():
        floor = next((str(r) for r, flags in rounds.items() if not flags.any()), "None observed")
        lines.append(f"| {name} | {floor} |")
    lines.extend([
        "",
        "Each row uses 65,536 outputs. **F** marks a flag and **·** marks a clear statistic.",
        "A clear row has no flags under the eight-seed calibration described in [REPORT.md](REPORT.md).",
        "",
        "| Family | R | " + " | ".join(HEADERS) + " |",
        "|---|---:|" + ":---:|" * len(HEADERS),
    ])
    for name, rounds in results.items():
        for r, flags in rounds.items():
            cells = " | ".join("F" if flagged else "·" for flagged in flags)
            lines.append(f"| {name} | {r} | {cells} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    arx.self_test()
    check_message_stage()
    print("Variable-length message stage matches the local scalar reference.")
    rng = np.random.default_rng(DATA_SEED)
    base = rng.bytes(32)
    public = arx.bytes_to_words(np.frombuffer(rng.bytes(32), dtype=np.uint8)[None, :])[0]
    results = {}
    for name in FAMILIES:
        family = make_family(name, base, public)
        walsh = WalshScan(family)
        cutoff = calibrate(family, walsh)
        print(f"{name} cutoffs   {np.array2string(cutoff, max_line_width=160)}")
        results[name] = {}
        for rounds in ROUNDS:
            scores = measure(evaluate(family, rounds), family, walsh)
            assert np.isfinite(scores).all()
            flags = scores > cutoff
            flags[STUCK] = scores[STUCK] < cutoff[STUCK]
            results[name][rounds] = flags
            names = ", ".join(h for h, flag in zip(HEADERS, flags) if flag) or "clear"
            print(f"{name} R={rounds:2d} {names}   {np.array2string(scores, max_line_width=160)}")
    Path(__file__).with_name("RESULTS.md").write_text(format_results(results), encoding="utf-8")


if __name__ == "__main__":
    main()
