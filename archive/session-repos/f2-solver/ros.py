"""Planted off-set instances, strict verification, tree and embedding solvers.

The tree deliberately searches one public sign pattern (all +1 by default).
This is a valid restricted search, not an exhaustive solver for arbitrary z.
The embedding uses differences from list entry zero and checks one-hot choices
after reduction. LLL alone does not enforce these combinatorial constraints.
No solver reads Instance.planted.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations, product
import operator
import time

import numpy as np
from ksum import wagner


def is_prime(n):
    """Deterministic Miller--Rabin for integers below 2**64."""
    if n < 2:
        return False
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % a == 0:
            return n == a
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


P = (1 << 57) - 1
while not is_prime(P):
    P -= 2


@dataclass
class Witness:
    z: list[int]
    indices: list[int]


@dataclass
class Instance:
    p: int
    lists: list[np.ndarray]
    H: np.ndarray
    T: int
    s: int
    planted: Witness | None = None
    planted_error: int | None = None


def quadratic(H, z, p):
    return sum(int(z[i]) * int(z[j]) * int(H[i, j])
               for i in range(len(z)) for j in range(i + 1, len(z))) % p


def residual(instance, witness):
    value = sum(int(z) * int(a[j]) for z, a, j in
                zip(witness.z, instance.lists, witness.indices))
    value += quadratic(instance.H, witness.z, instance.p) - instance.T
    return (value + instance.p // 2) % instance.p - instance.p // 2


def verify(instance, witness, s=None):
    if witness is None:
        return False
    n = len(instance.lists)
    if len(witness.z) != n or len(witness.indices) != n:
        return False
    try:
        z = [operator.index(x) for x in witness.z]
        idx = [operator.index(x) for x in witness.indices]
    except TypeError:
        return False
    if not any(z) or any(x not in (-1, 0, 1) for x in z):
        return False
    if any(not 0 <= j < len(a) for a, j in zip(instance.lists, idx)):
        return False
    return abs(residual(instance, witness)) < (1 << (instance.s if s is None else s))


def plant(n, size, seed, p=P, s=0, signs=None):
    """Independent uniform lists; fix one symmetric H entry, never a list item.

    Default full-support positive planting matches the tree's public search
    pattern. Use signs explicitly to audit other planted distributions. At
    least two active coordinates are required for planting via H.
    """
    if n < 2 or size < 1 or s < 0 or (1 << s) > p // 2:
        raise ValueError('invalid dimensions or error bound')
    rng = np.random.default_rng(seed)
    lists = [rng.integers(0, p, size=size, dtype=np.int64) for _ in range(n)]
    H = rng.integers(0, p, size=(n, n), dtype=np.int64)
    H = np.triu(H, 1)
    H += H.T
    z = [1] * n if signs is None else list(signs)
    if len(z) != n or any(x not in (-1, 0, 1) for x in z):
        raise ValueError('invalid signs')
    active = [i for i, x in enumerate(z) if x]
    if len(active) < 2:
        raise ValueError('need two active coordinates to plant through H')
    indices = [int(rng.integers(size)) for _ in range(n)]
    T = int(rng.integers(p))
    R = 1 << s
    error = int(rng.integers(-R + 1, R))
    i, j = active[:2]
    H[i, j] = H[j, i] = 0
    value = sum(z[h] * int(lists[h][indices[h]]) for h in range(n))
    value += quadratic(H, z, p)
    H[i, j] = H[j, i] = ((T + error - value) * z[i] * z[j]) % p
    result = Instance(p, lists, H, T, s, Witness(z, indices), error)
    assert verify(result, result.planted)
    return result


def tree(instance, signs=None, target=None):
    """Exact fixed-pattern reduction: sum z_i f_i = T - Q(z)."""
    z = [1] * len(instance.lists) if signs is None else list(signs)
    active = [i for i, x in enumerate(z) if x]
    if not active or len(active) & (len(active) - 1):
        raise ValueError('tree needs a power of two active coordinates')
    arrays = [(instance.lists[i] * z[i]) % instance.p for i in active]
    t = (instance.T if target is None else target) - quadratic(instance.H, z, instance.p)
    hit = wagner(arrays, t, instance.p)
    if hit is None:
        return None
    indices = [0] * len(z)
    for i, j in zip(active, hit):
        indices[i] = j
    result = Witness(z, indices)
    assert residual(instance, result) == ((t + quadratic(instance.H, z, instance.p)
                                        - instance.T + instance.p // 2)
                                       % instance.p - instance.p // 2)
    return result


def embedding(instance, z, bounded=False):
    """Square row basis for multiple-choice sums with a target embedding.

    D=sum_i(|L_i|-1), W=2**s if bounded else 1, C=8*(D+3)*W.
    Item row j: (W e_j, C*a_j, 0). Modulus row: (0, C*p, 0).
    Target row: (0, -C*t, W). Here a_j=z_i*(f_ij-f_i0) mod p
    and t=T-Q(z)-sum z_i*f_i0 mod p. If bounded, insert an error
    coordinate with row (0,1,-C,0), where 1/W is its relative weight.
    Dimension D+2 (+1 bounded); |det|=p*C*W**(D+1).
    A row with final coordinate W, zero residue, one-hot item coordinates,
    and |error|<W is an accepted witness. Other short vectors are rejected.
    """
    active = [i for i, sign in enumerate(z) if sign]
    slots = [(i, j) for i in active for j in range(1, len(instance.lists[i]))]
    D = len(slots)
    W = (1 << instance.s) if bounded else 1
    C = 8 * (D + 3) * W
    dim = D + 2 + int(bounded)
    residue_col = dim - 2
    rows = []
    for h, (i, j) in enumerate(slots):
        row = [0] * dim
        row[h] = W
        row[residue_col] = C * ((z[i] * (int(instance.lists[i][j]) -
                                                       int(instance.lists[i][0]))) % instance.p)
        rows.append(row)
    if bounded:
        row = [0] * dim
        row[D], row[residue_col] = 1, -C
        rows.append(row)
    row = [0] * dim
    row[residue_col] = C * instance.p
    rows.append(row)
    baseline = sum(z[i] * int(instance.lists[i][0]) for i in active)
    t = (instance.T - quadratic(instance.H, z, instance.p) - baseline) % instance.p
    row = [0] * dim
    row[residue_col], row[-1] = -C * t, W
    rows.append(row)
    meta = {'dimension': dim, 'determinant': str(instance.p * C * W ** (D + 1)),
            'D': D, 'W': W, 'C': C, 'bounded': bounded}
    return rows, slots, meta


def lattice(instance, bounded=False, patterns=None, pair_candidates=True):
    """LLL embedding heuristic; fixed public patterns, strict feasibility check.

    Default pattern is full positive support. Passing patterns permits finite
    sign/support enumeration, charged as separate reductions in last_stats.
    Candidates are reduced rows and sums/differences of the shortest 16 rows.
    """
    from sympy import ZZ
    from sympy.polys.matrices import DomainMatrix
    started = time.perf_counter()
    stats = {'reductions': 0, 'bases': [], 'candidates': 0}
    lattice.last_stats = stats
    patterns = [[1] * len(instance.lists)] if patterns is None else patterns
    for z in patterns:
        basis, slots, meta = embedding(instance, z, bounded)
        stats['bases'].append(meta)
        try:
            reduced = DomainMatrix.from_list(basis, ZZ).lll().to_Matrix().tolist()
        except AssertionError:
            # Some reductions fail the library's final size-reduction assertion.
            # Restart from the original basis using exact rational arithmetic.
            stats['exact_fallbacks'] = stats.get('exact_fallbacks', 0) + 1
            reduced = exact_lll(basis)
        rows = [[int(v) for v in row] for row in reduced]
        stats['reductions'] += 1
        rows.sort(key=lambda r: sum(v * v for v in r))

        def candidates():
            yield from rows
            if pair_candidates:
                for a, b in combinations(rows[:16], 2):
                    yield [x + y for x, y in zip(a, b)]
                    yield [x - y for x, y in zip(a, b)]

        W = meta['W']
        for row in candidates():
            stats['candidates'] += 1
            if abs(row[-1]) != W or row[-2] != 0:
                continue
            if row[-1] < 0:
                row = [-x for x in row]
            indices = [0] * len(z)
            feasible = True
            for x, (i, j) in zip(row, slots):
                if x not in (0, W) or (x == W and indices[i] != 0):
                    feasible = False
                    break
                if x == W:
                    indices[i] = j
            if not feasible:
                continue
            if bounded and abs(row[meta['D']]) >= W:
                continue
            hit = Witness(list(z), indices)
            if verify(instance, hit, instance.s if bounded else 0):
                stats['wall_seconds'] = time.perf_counter() - started
                return hit
    stats['wall_seconds'] = time.perf_counter() - started
    return None


lattice.last_stats = {}


def exact_lll(basis):
    """Exact rational LLL, delta=3/4, with incremental Gram--Schmidt updates."""
    from fractions import Fraction as F
    a = [list(row) for row in basis]
    n = len(a)
    mu = [[F(0) for _ in range(n)] for _ in range(n)]
    orth, norms = [], []
    for i in range(n):
        v = [F(x) for x in a[i]]
        for j in range(i):
            mu[i][j] = sum(x * y for x, y in zip(a[i], orth[j])) / norms[j]
            v = [x - mu[i][j] * y for x, y in zip(v, orth[j])]
        orth.append(v)
        norms.append(sum(x * x for x in v))
        if not norms[-1]:
            raise ValueError('dependent basis')
    k = 1
    while k < n:
        for j in range(k - 1, -1, -1):
            q = (2 * mu[k][j].numerator + mu[k][j].denominator) // (2 * mu[k][j].denominator)
            if q:
                a[k] = [x - q * y for x, y in zip(a[k], a[j])]
                for h in range(j):
                    mu[k][h] -= q * mu[j][h]
                mu[k][j] -= q
        u = mu[k][k - 1]
        if norms[k] >= (F(3, 4) - u * u) * norms[k - 1]:
            k += 1
            continue
        b = norms[k] + u * u * norms[k - 1]
        new_u = u * norms[k - 1] / b
        norms[k], norms[k - 1] = norms[k] * norms[k - 1] / b, b
        a[k], a[k - 1] = a[k - 1], a[k]
        for j in range(k - 1):
            mu[k][j], mu[k - 1][j] = mu[k - 1][j], mu[k][j]
        mu[k][k - 1] = new_u
        for i in range(k + 1, n):
            t = mu[i][k]
            mu[i][k] = mu[i][k - 1] - u * t
            mu[i][k - 1] = t + new_u * mu[i][k]
        k = max(1, k - 1)
    return a


def sign_patterns(n):
    """All nonzero sign/support patterns; no invalid global-sign quotient."""
    yield [1] * n
    for z in product((-1, 0, 1), repeat=n):
        if any(z) and z != (1,) * n:
            yield list(z)


def same_planted_z(instance, hit):
    return hit is not None and hit.z == instance.planted.z


def same_planted_witness(instance, hit):
    if hit is None or hit.z != instance.planted.z:
        return False
    return all(not z or a == b for z, a, b in
               zip(hit.z, hit.indices, instance.planted.indices))


def general_embedding(instance, bounded=False):
    """Full off-set linearization, with feasibility checked after reduction.

    x_ij in {-1,0,1} selects a signed list item; at most one per list.
    z_i=sum_j x_ij. Additional y_ih coordinates must equal z_i*z_h.
    The modular row is sum f_ij*x_ij + sum H_ih*y_ih - E - T.
    There are D=sum |L_i|+n*(n-1)/2 item/product coordinates.
    Basis: (W*I_D, C*a, 0), (0,C*p,0), (0,-C*T,W).
    Optionally add error row (0,1,-C,0). Dimension D+2 (+1 bounded),
    determinant p*C*W**(D+1). Scaling by W gives error relative weight 1/W.
    Product identities are nonlinear constraints, not consequences of LLL.
    """
    n = len(instance.lists)
    slots = [(i, j) for i, a in enumerate(instance.lists) for j in range(len(a))]
    pairs = list(combinations(range(n), 2))
    coeffs = [int(instance.lists[i][j]) for i, j in slots]
    coeffs += [int(instance.H[i, j]) for i, j in pairs]
    D = len(coeffs)
    W = (1 << instance.s) if bounded else 1
    C = 8 * (D + 3) * W
    dim = D + 2 + int(bounded)
    rows = []
    for j, value in enumerate(coeffs):
        row = [0] * dim
        row[j], row[-2] = W, C * value
        rows.append(row)
    if bounded:
        row = [0] * dim
        row[D], row[-2] = 1, -C
        rows.append(row)
    row = [0] * dim
    row[-2] = C * instance.p
    rows.append(row)
    row = [0] * dim
    row[-2], row[-1] = -C * instance.T, W
    rows.append(row)
    return rows, slots, pairs, {'dimension': dim, 'D': D, 'W': W, 'C': C,
        'determinant': str(instance.p * C * W ** (D + 1)), 'bounded': bounded}


def general_lattice(instance, bounded=False):
    """General z/list/product embedding, without access to the planted witness."""
    from sympy import ZZ
    from sympy.polys.matrices import DomainMatrix
    started = time.perf_counter()
    basis, slots, pairs, meta = general_embedding(instance, bounded)
    stats = {'bases': [meta], 'reductions': 1, 'candidates': 0}
    general_lattice.last_stats = stats
    try:
        reduced = DomainMatrix.from_list(basis, ZZ).lll().to_Matrix().tolist()
    except AssertionError:
        stats['exact_fallbacks'] = 1
        reduced = exact_lll(basis)
    rows = [[int(v) for v in row] for row in reduced]
    rows.sort(key=lambda r: sum(v * v for v in r))

    def candidates():
        yield from rows
        for a, b in combinations(rows[:16], 2):
            yield [x + y for x, y in zip(a, b)]
            yield [x - y for x, y in zip(a, b)]

    W = meta['W']
    for row in candidates():
        stats['candidates'] += 1
        if abs(row[-1]) != W or row[-2] != 0:
            continue
        if row[-1] < 0:
            row = [-x for x in row]
        z, indices = [0] * len(instance.lists), [0] * len(instance.lists)
        feasible = True
        for value, (i, j) in zip(row, slots):
            if value not in (-W, 0, W) or (value and z[i]):
                feasible = False
                break
            if value:
                z[i], indices[i] = value // W, j
        if not feasible or not any(z):
            continue
        if any(row[len(slots) + h] != W * z[i] * z[j]
               for h, (i, j) in enumerate(pairs)):
            continue
        if bounded and abs(row[meta['D']]) >= W:
            continue
        hit = Witness(z, indices)
        if verify(instance, hit, instance.s if bounded else 0):
            stats['wall_seconds'] = time.perf_counter() - started
            return hit
    stats['wall_seconds'] = time.perf_counter() - started
    return None


general_lattice.last_stats = {}
