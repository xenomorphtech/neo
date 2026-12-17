"""Seeded, uniform modular-list instances and an independently checked planting oracle.

random_lists returns (lists, q). Arrays normally have dtype uint64; the extremely
rare samples >= 2**64 use object arrays, preserving exactness rather than wrapping.
"""
from __future__ import annotations

import operator
import random
import numpy as np


def next_prime(n: int) -> int:
    """Smallest prime strictly greater than n, for n < 2**65.

    Miller--Rabin's first twelve prime bases are deterministic below
    318665857834031151167461, comfortably covering this module's domain.
    """
    n = operator.index(n)
    if n < 1:
        return 2
    if n >= (1 << 65):
        raise ValueError('next_prime supports inputs below 2**65')
    bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)

    def prime(x):
        if x < 2:
            return False
        for p in bases:
            if x % p == 0:
                return x == p
        d, s = x - 1, 0
        while d % 2 == 0:
            d //= 2
            s += 1
        for a in bases:
            y = pow(a, d, x)
            if y in (1, x - 1):
                continue
            for _ in range(s - 1):
                y = y * y % x
                if y == x - 1:
                    break
            else:
                return False
        return True

    x = max(2, n + 1)
    if x > 2:
        x |= 1
    while not prime(x):
        x += 2
    return x


def random_lists(lam, k, size, seed):
    """Return (lists, next_prime(2**lam)); use only a local seeded RNG.

    Rejection from 65 bits handles q > 2**64 without rounding or bias.
    """
    lam, k, size = map(operator.index, (lam, k, size))
    if not 1 <= lam <= 64 or k < 1 or size < 0:
        raise ValueError('require 1 <= lam <= 64, k >= 1, size >= 0')
    q = next_prime(1 << lam)
    rng = np.random.default_rng(seed)
    result = []
    for _ in range(k):
        if q <= (1 << 64):
            result.append(rng.integers(0, q, size=size, dtype=np.uint64))
            continue
        out = np.empty(size, dtype=np.uint64)
        offset = 0
        exceptional = []
        while offset < size:
            batch = min(1 << 20, 2 * (size - offset) + 32)
            low = rng.bit_generator.random_raw(batch)
            high = rng.integers(0, 2, size=batch, dtype=np.uint8)
            keep = (high == 0) | (low < q - (1 << 64))
            accepted = low[keep]
            accepted_high = high[keep]
            take = min(len(accepted), size - offset)
            out[offset:offset + take] = accepted[:take]
            for pos in np.flatnonzero(accepted_high[:take]):
                exceptional.append((offset + int(pos), int(accepted[pos]) + (1 << 64)))
            offset += take
        if exceptional:
            out = out.astype(object)
            for pos, value in exceptional:
                out[pos] = value
        result.append(out)
    return result, q


def plant(lists, t, q, seed):
    """Mutate the last list at a random position; return the planted indices."""
    if q < 2 or not lists or any(len(a) == 0 for a in lists):
        raise ValueError('need nonempty lists and q >= 2')
    rng = random.Random(seed)
    idx = [rng.randrange(len(a)) for a in lists]
    value = (int(t) - sum(int(a[i]) for a, i in zip(lists[:-1], idx[:-1]))) % q
    last = lists[-1]
    if isinstance(last, np.ndarray) and last.dtype != object:
        limits = np.iinfo(last.dtype)
        if not limits.min <= value <= limits.max:
            lists[-1] = last.astype(object)
    lists[-1][idx[-1]] = value
    return idx


def check(lists, t, q, idx):
    """Return False for malformed indices as well as incorrect modular sums."""
    if idx is None or q < 2:
        return False
    try:
        if len(idx) != len(lists):
            return False
        positions = [operator.index(i) for i in idx]
        if any(i < 0 or i >= len(a) for a, i in zip(lists, positions)):
            return False
        return sum(int(a[i]) for a, i in zip(lists, positions)) % q == int(t) % q
    except (TypeError, ValueError, IndexError, OverflowError):
        return False
