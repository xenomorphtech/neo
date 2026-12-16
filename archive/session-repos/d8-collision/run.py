"""Measure fixed-layout collisions and write reproducible JSON lines to stdout."""

import argparse
import ctypes as ct
import json
import os
from pathlib import Path
from random import Random
import shutil
import subprocess
from time import perf_counter, process_time

import numpy as np

from toy import Toy


ROUNDS = (8, 12, 16, 24, 32, 64)
WIDTHS = (4, 6, 8)
POINT_BITS = {4: 5, 6: 13, 8: 21}
PARTIAL_LIMIT = 1 << 26
RATE_GATE = 10_000_000
TRIALS = 3
SEED = 0xD8C0111510
U64 = ct.c_uint64
P64 = ct.POINTER(U64)
DIRECTORY = Path(__file__).resolve().parent


def emit(event, **data):
    print(json.dumps(dict(event=event, **data)), flush=True)


def build_helper():
    compiler = shutil.which("cc") or shutil.which("gcc")
    if compiler is None:
        raise RuntimeError("a C compiler is required by this measurement runner")
    version = subprocess.check_output([compiler, "--version"], text=True).splitlines()[0]
    library = DIRECTORY / ".toy_helper.so"
    flags = ["-O3", "-march=native", "-fPIC", "-shared", "-Wall", "-Wextra", "-Werror"]
    subprocess.run([compiler, *flags, "toy_helper.c", "-o", library.name], cwd=DIRECTORY, check=True)
    return ct.CDLL(str(library)), version


class Helper:
    def __init__(self, library, toy, rounds):
        self.point_mask = (1 << POINT_BITS[toy.width]) - 1
        self.half_bits = 4 * toy.width
        self.constants = (ct.c_uint32 * 80)(*toy.S1, *toy.C, *toy.K)
        self.walk_c = getattr(library, f"walk_{toy.width}_{rounds}")
        self.walk_c.argtypes = [ct.c_void_p, U64, U64, U64, P64]
        self.walk_c.restype = U64
        self.replay_c = getattr(library, f"replay_{toy.width}_{rounds}")
        self.replay_c.argtypes = [ct.c_void_p, U64, U64, U64, P64]
        self.replay_c.restype = U64
        self.batch_c = getattr(library, f"batch_{toy.width}_{rounds}", None)
        self.lanes = 1 if self.batch_c is None else 8
        if self.batch_c is not None:
            self.batch_c.argtypes = [ct.c_void_p, P64, U64, ct.c_uint32, P64]
            self.batch_c.restype = ct.c_uint
        self.steps = U64()
        self.pair = (U64 * 3)()

    def distinguished(self, value):
        return ((value ^ (value >> self.half_bits)) & self.point_mask) == 0

    def walk(self, value, limit, stop_at_point=True):
        mask = self.point_mask if stop_at_point else 0
        end = self.walk_c(self.constants, value, limit, mask, ct.byref(self.steps))
        return end, self.steps.value

    def advance(self, values, limit):
        if self.batch_c is not None:
            hits = self.batch_c(self.constants, values, limit, self.point_mask, ct.byref(self.steps))
            return hits, self.steps.value
        values[0], steps = self.walk(values[0], limit)
        return int(self.distinguished(values[0])), steps

    def merge(self, first, second):
        (a, length_a), (b, length_b) = sorted((first, second), key=lambda trail: -trail[1])
        skip = length_a - length_b
        a, advanced = self.walk(a, skip, stop_at_point=False)
        assert skip == advanced
        if a == b:
            return None, skip
        cost = self.replay_c(self.constants, a, b, length_b, self.pair)
        assert 0 < cost <= 2 * length_b
        return tuple(self.pair), skip + cost


def check_helper(toy, rounds, helper):
    rng = Random(SEED + 256 * toy.width + rounds)
    for _ in range(128):
        value = rng.getrandbits(8 * toy.width)
        result, steps = helper.walk(value, 1, stop_at_point=False)
        assert steps == 1 and result == toy.fixed(value, rounds)
        if rounds <= 16:
            assert toy.inverse_fixed(result, rounds) == value
    starts = [rng.getrandbits(8 * toy.width) for _ in range(helper.lanes)]
    if helper.lanes > 1:
        # Use a point immediately before a known endpoint to test an early
        # batched stop against the scalar implementation.
        value = starts[0]
        for _ in range(32):
            end, _ = helper.walk(value, 1 << 20)
            if helper.distinguished(end):
                break
            value = end
        assert helper.distinguished(end)
        _, length = helper.walk(value, 1 << 20)
        starts[0], _ = helper.walk(value, max(0, length - 7), stop_at_point=False)
    values = (U64 * helper.lanes)(*starts)
    hits, steps = helper.advance(values, 64)
    reference = [helper.walk(value, 64) for value in starts]
    assert steps == min(count for _, count in reference)
    assert list(values) == [helper.walk(value, steps, stop_at_point=False)[0] for value in starts]
    assert hits == sum(1 << lane for lane, value in enumerate(values) if helper.distinguished(value))


def benchmark(helper, seed, seconds):
    rng = Random(seed)
    bits = 2 * helper.half_bits
    values = (U64 * helper.lanes)(*(rng.getrandbits(bits) for _ in range(helper.lanes)))
    total = 0
    elapsed = 0
    start = perf_counter()
    while elapsed < seconds:
        hits, count = helper.advance(values, 1 << 18)
        total += count * helper.lanes
        for lane in range(helper.lanes):
            if hits & (1 << lane):
                values[lane] = rng.getrandbits(bits)
        elapsed = perf_counter() - start
    return dict(evaluations=total, seconds=elapsed, rate=total / elapsed, lanes=helper.lanes)


def search(toy, rounds, helper, seed, limit, deadline, previous):
    rng = Random(seed)
    bits = 8 * toy.width
    starts = [rng.getrandbits(bits) for _ in range(helper.lanes)]
    values = (U64 * helper.lanes)(*starts)
    lengths = [0] * helper.lanes
    points = {}
    start = perf_counter()
    cpu_start = process_time()
    progress = start + 55
    evaluations = walk_steps = trails = timeouts = overlaps = duplicate_pairs = 0
    cap = 32 << POINT_BITS[toy.width]
    collision = None
    while limit - evaluations >= helper.lanes and perf_counter() < deadline and collision is None:
        size = min(1 << 18, cap - max(lengths), (limit - evaluations) // helper.lanes)
        hits, steps = helper.advance(values, size)
        evaluations += steps * helper.lanes
        walk_steps += steps * helper.lanes
        now = perf_counter()
        if now >= progress:
            emit("progress", width=toy.width, rounds=rounds, seed=seed,
                 evaluations=evaluations, seconds=now - start, distinguished=len(points))
            progress = now + 55

        for lane in range(helper.lanes):
            lengths[lane] += steps
            if hits & (1 << lane):
                trails += 1
                end = values[lane]
                new_trail = (starts[lane], lengths[lane])
                old_trail = points.get(end)
                if old_trail is None or lengths[lane] > old_trail[1]:
                    points[end] = new_trail
                if old_trail is not None:
                    candidate, cost = helper.merge(old_trail, new_trail)
                    evaluations += cost
                    if candidate is None:
                        overlaps += 1
                    else:
                        x, y, image = candidate
                        pair = tuple(sorted((x, y)))
                        if pair in previous:
                            duplicate_pairs += 1
                        else:
                            assert x != y and toy.fixed(x, rounds) == toy.fixed(y, rounds) == image
                            collision = [*pair, image]
                            break
            elif lengths[lane] == cap:
                timeouts += 1
            else:
                continue
            starts[lane] = values[lane] = rng.getrandbits(bits)
            lengths[lane] = 0

    seconds = perf_counter() - start
    return dict(evaluations=evaluations, walk_evaluations=walk_steps, trails=trails,
                distinguished=len(points), timeouts=timeouts, overlaps=overlaps,
                duplicate_pairs=duplicate_pairs, seconds=seconds, cpu_seconds=process_time() - cpu_start,
                collision=collision, verification_evaluations=2 if collision else 0)


def permutation_audit(toy, rounds, helper, quick):
    # The inverse proves the full statement. This contiguous 16-bit audit
    # additionally checks the C outputs for uniqueness at the smallest width.
    start = perf_counter()
    count = (1 << 16) if toy.width == 4 and not quick else 0
    seen = {helper.walk(value, 1, stop_at_point=False)[0] for value in range(count)}
    assert len(seen) == count
    emit("permutation", width=toy.width, rounds=rounds, evaluations=count, seconds=perf_counter() - start)


def unread_control(toy):
    for rounds in range(8):
        x, y = 0, 1 << (rounds * toy.width)
        image = toy.fixed(x, rounds)
        assert toy.fixed(y, rounds) == image
        emit("unread", width=toy.width, rounds=rounds, x=x, y=y, output=image,
             new_evaluations=1, evaluations=2)


def random_table_control(library, width, replicates, limit):
    prefix = library.table_prefix
    prefix.argtypes = [P64, ct.c_size_t, P64, ct.c_size_t, ct.POINTER(ct.c_int)]
    prefix.restype = ct.c_size_t
    size = 1 << (2 * limit - 1).bit_length()
    block = min(1 << 20, max(1024, limit // 32))
    counts = []
    start = perf_counter()
    for trial in range(replicates):
        rng = np.random.default_rng(SEED + 704 * width + trial)
        seen = np.zeros(size, dtype=np.uint64)
        seen_ptr = seen.ctypes.data_as(P64)
        max_seen = ct.c_int()
        count = 0
        collided = False
        trial_start = perf_counter()
        while count < limit:
            values = rng.bit_generator.random_raw(min(block, limit - count))
            values &= np.uint64((1 << (8 * width)) - 1)
            distinct = prefix(values.ctypes.data_as(P64), len(values), seen_ptr, size - 1, ct.byref(max_seen))
            count += distinct
            if distinct < len(values):
                count += 1
                collided = True
                break
        counts.append(count if collided else None)
        emit("table_trial", width=width, trial=trial + 1, evaluations=count,
             collision=collided, seconds=perf_counter() - trial_start)
    emit("table", width=width, limit=limit, counts=counts, seconds=perf_counter() - start)


def run(seconds, quick):
    start = perf_counter()
    cpu_start = process_time()
    deadline = start + seconds
    cpu = min(os.sched_getaffinity(0))
    os.sched_setaffinity(0, {cpu})
    library, compiler = build_helper()
    emit("run", seed=SEED, cpu=cpu, compiler=compiler, numpy=np.__version__, seconds_budget=seconds, quick=quick)
    for width in WIDTHS:
        toy = Toy(width)
        unread_control(toy)
        settings = []
        for rounds in ROUNDS:
            helper = Helper(library, toy, rounds)
            check_helper(toy, rounds, helper)
            if rounds <= 16:
                permutation_audit(toy, rounds, helper, quick)
                continue
            rate = benchmark(helper, SEED + width + rounds, 0.05 if quick else 1)
            emit("benchmark", width=width, rounds=rounds, **rate)
            settings.append((rounds, helper, rate["rate"]))

        for index, (rounds, helper, rate) in enumerate(settings):
            partial = width == 8 and rate < RATE_GATE
            limit = 1 << 15 if quick else PARTIAL_LIMIT if partial else 8 << (4 * width)
            setting_deadline = deadline
            if width == 8 and not partial:
                remaining_weight = sum(1 / r for _, _, r in settings[index:] if r >= RATE_GATE)
                now = perf_counter()
                setting_deadline = now + max(0, deadline - now - 10) / (rate * remaining_weight)
            previous = set()
            for trial in range(1, (1 if partial else TRIALS) + 1):
                seed = SEED + 65536 * width + 256 * rounds + trial
                row = search(toy, rounds, helper, seed, limit, setting_deadline, previous)
                emit("search", width=width, rounds=rounds, seed=seed, trial=trial, partial=partial,
                     evaluation_limit=limit, **row)
                if row["collision"]:
                    previous.add(tuple(row["collision"][:2]))
                if perf_counter() >= setting_deadline:
                    break
        replicates = {4: 256, 6: 12, 8: 1}[width]
        table_limit = {4: 4 << 16, 6: 4 << 24, 8: 1 << 26}[width]
        random_table_control(library, width, 2 if quick else replicates, 4096 if quick else table_limit)
    emit("finished", wall_seconds=perf_counter() - start, cpu_seconds=process_time() - cpu_start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=2400, help="wall-time budget for collision searches")
    parser.add_argument("--quick", action="store_true", help="limit sampling for a smoke test")
    args = parser.parse_args()
    if args.seconds <= 0:
        parser.error("--seconds must be positive")
    run(args.seconds, args.quick)
