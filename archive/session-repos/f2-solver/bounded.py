"""Bounded-target variants with explicit enumeration budgets.

The signed strict bound has 2**(s+1)-1 errors, including zero. A plain
exact tree can find any exact-T solution; it does not approximate the planted
T+E solution. Exhaustive enumeration costs that many tree invocations.
"""
from __future__ import annotations

from ros import lattice, tree, verify


def errors(s):
    yield 0
    for e in range(1, 1 << s):
        yield e
        yield -e


def plain(instance):
    return tree(instance)


def enumerate_errors(instance, max_calls=None):
    """Enumerate 0,+1,-1,...; a cap is a partial search, never exhaustive."""
    count = 0
    total = (1 << (instance.s + 1)) - 1
    enumerate_errors.last_stats = {'calls': 0, 'total_errors': total, 'exhausted': False}
    for e in errors(instance.s):
        if max_calls is not None and count >= max_calls:
            break
        count += 1
        hit = tree(instance, target=instance.T + e)
        enumerate_errors.last_stats['calls'] = count
        if hit is not None:
            assert verify(instance, hit)
            return hit
    enumerate_errors.last_stats['exhausted'] = count == total
    return None


enumerate_errors.last_stats = {}


def bounded_lattice(instance):
    return lattice(instance, bounded=True)
