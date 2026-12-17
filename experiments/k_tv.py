"""Exact distances for uniform digests, including deterministic sign selection.

The raw comparison uses all n residues. After rejection, use the n-1 nonzero
residues before selection and one representative per pair after selection.
No sampling or curve arithmetic is needed for these distances.
"""
from collections import Counter
from fractions import Fraction as F
from math import log2

ORDER = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141


def distances(N, n):
    """Assume n < N and the extra nonzero residues lie in the lower half."""
    H = (n - 1) // 2
    B = N - n - 1
    D = N - 2
    assert n >= 3 and n % 2 == 1 and 0 <= B <= H
    assert D == 2 * H + B
    raw = F((B + 1) * (n - B - 1), n * N)
    accepted = F(B * (2 * H - B), 2 * H * D)
    canonical = F(B * (H - B), H * D)
    assert accepted - canonical == F(B * B, 2 * H * D)
    assert B * F(3, D) + (H - B) * F(2, D) == 1
    return raw, accepted, canonical


def uniform_tv(counts):
    total = sum(counts.values())
    return sum(abs(F(v, total) - F(1, len(counts))) for v in counts.values()) / 2


def check_small():
    cases = 0
    for n in range(3, 22, 2):
        H = (n - 1) // 2
        for N in range(n + 1, n + H + 2):
            raw, accepted, canonical = distances(N, n)
            counts = Counter(y % n for y in range(N))
            assert uniform_tv(counts) == raw
            assert counts.pop(0) == 2
            assert uniform_tv(counts) == accepted
            B, D = N-n-1, N-2
            for i in range(1, H+1):
                a, b = (F(counts[x], D) - F(1, 2*H) for x in (i, n-i))
                cancelled = (abs(a) + abs(b) - abs(a+b)) / 2
                assert cancelled == (F(B, 2*H*D) if i <= B else 0)
            for mask in range(1 << H):
                reps = {i: n-i if mask >> (i-1) & 1 else i for i in range(1, H+1)}
                out = Counter(reps[min(y % n, n-y % n)] for y in range(N) if y % n)
                assert len(out) == H and sum(out.values()) == N - 2
                assert all(out[reps[i]] == 2 + (i < N-n) for i in reps)
                assert uniform_tv(out) == canonical
                cases += 1
    return cases


if __name__ == '__main__':
    print(f'{check_small()} exhaustive small-order cases passed')
    N, n = 2**256, ORDER
    raw, accepted, canonical = distances(N, n)
    for name, val in [('Raw', raw), ('After rejection', accepted),
                      ('Canonical', canonical), ('TV decrease after pairing', accepted-canonical)]:
        print(f'{name}: {float(val):.12g} (log2 {log2(val):.9f})')
    print('Exact canonical TV:', canonical)
