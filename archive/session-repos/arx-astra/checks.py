"""Reproduce REPORT.md using NumPy and the executable reference in arx.py."""
from itertools import product

import numpy as np

import arx

U = np.uint32
KINDS = ("real", "rot", "choice", "xor")
MASK = arx.MASK


def words(rng, rows):
    return rng.integers(0, 2**32, (rows, 8), dtype=U)


def as_words(values, shape):
    return np.broadcast_to(np.asarray(values, dtype=U), shape)


def rotate(x, k):
    return (x >> k) | (x << (32 - k))


def schedule(block, limit, kind):
    w = list(np.moveaxis(block, -1, 0))
    for t in range(16, limit):
        x, y = w[t - 15], w[t - 2]
        r = 7 if kind == "rot" else 18
        p = rotate(x, 7) ^ rotate(x, r) ^ (x >> 3)
        q = rotate(y, 17) ^ rotate(y, 19) ^ (y >> 10)
        if kind == "xor":
            w.append(w[t - 16] ^ p ^ w[t - 7] ^ q)
        else:
            w.append(w[t - 16] + p + w[t - 7] + q)
    return w


def run_stage(start, block, limit, kind, trace=None):
    a, b, c, d, e, f, g, h = np.moveaxis(start, -1, 0)
    for t, wt in enumerate(schedule(block, limit, kind)[:limit]):
        ch = f if kind == "choice" else (e & f) ^ (~e & g)
        maj = (a & b) ^ (a & c) ^ (b & c)
        s = rotate(e, 6) ^ rotate(e, 11) ^ rotate(e, 25)
        p = h + s + ch + U(arx.K[t]) + wt
        q = (rotate(a, 2) ^ rotate(a, 13) ^ rotate(a, 22)) + maj
        a, b, c, d, e, f, g, h = p + q, a, b, c, d + p, e, f, g
        if trace is not None:
            trace.extend((a, e))
    return np.stack((a, b, c, d, e, f, g, h), axis=-1)


def evaluate(x, r, kind="real", trace=None):
    block = np.concatenate((x, as_words(arx.C, x.shape)), axis=-1)
    start = as_words(arx.S1, x.shape)
    mid = start + run_stage(start, block, r, kind, trace)
    if trace is not None:
        trace.extend(np.moveaxis(mid, -1, 0))
    pad = as_words(arx.PAD, block.shape)
    return mid + run_stage(mid, pad, r, kind, trace)


def pop(x):
    return int(np.bitwise_count(x).sum())


def reference_checks():
    samples = words(np.random.default_rng(340), 3)
    for r in range(65):
        expected = [arx.F(row.tolist(), r) for row in samples]
        assert np.array_equal(evaluate(samples, r), expected)


def affine_table():
    # The reference itself replays the exclusion certificates, independent of NumPy.
    rng = np.random.default_rng(341)
    x, y, z = (words(rng, 128) for _ in range(3))
    inputs = np.stack((x, y, z, x ^ y ^ z), axis=0)
    out = {}
    for r in range(1, 65):
        fx, fy, fz, fu = evaluate(inputs, r)
        parity = fx ^ fy ^ fz ^ fu
        moving = fx ^ fy
        failed = np.bitwise_or.reduce(parity)
        changed = np.bitwise_or.reduce(moving)
        out[r] = (256 - pop(changed), 256 - pop(failed))
        if r <= 17:
            controls = {}
            for kind in KINDS[1:]:
                a, b, c, d = evaluate(inputs, r, kind)
                control_change = np.bitwise_or.reduce(a ^ b)
                control_fail = np.bitwise_or.reduce(a ^ b ^ c ^ d)
                controls[kind] = (256-pop(control_change), 256-pop(control_fail))
                if kind in ("rot", "xor") and r <= 16:
                    assert np.array_equal(control_fail, failed)
                    assert np.array_equal(control_change, changed)
            print("control survivors", r, *controls.values())
        if r >= 3:
            assert pop(failed) == 256
        if r >= 2:
            assert pop(changed) == 256
        # Replay a prefix sufficient to give the reported masks.
        seen = np.zeros(8, dtype=U)
        seen_change = seen.copy()
        for n in range(x.shape[0]):
            a, b, c, d = (np.array(arx.F(v.tolist(), r), dtype=U)
                          for v in inputs[:, n])
            seen |= a ^ b ^ c ^ d
            seen_change |= a ^ b
            if np.array_equal(seen, failed) and np.array_equal(seen_change, changed):
                break
        assert np.array_equal(seen, failed) and np.array_equal(seen_change, changed)
    return out


def gf2_rank(rows):
    pivots = {}
    for row in rows:
        v = int.from_bytes(row.astype("<u4", copy=False).tobytes(), "little")
        while v:
            i = v.bit_length()
            if i not in pivots:
                pivots[i] = v
                break
            v ^= pivots[i]
    return len(pivots)


def mask_checks():
    rng = np.random.default_rng(344)
    x, y, z = (words(rng, 640) for _ in range(3))
    inputs = np.stack((x, y, z, x ^ y ^ z))
    assert len(np.unique(inputs.reshape(-1, 8), axis=0)) == 2560
    for r in range(3, 65):
        a, b, c, d = evaluate(inputs, r)
        parity = a ^ b ^ c ^ d
        assert gf2_rank(parity[:320]) == gf2_rank(parity[320:]) == 256


def dependency_table():
    bases = words(np.random.default_rng(342), 48)
    flips = np.zeros((256, 8), dtype=U)
    idx = np.arange(256)
    flips[idx, idx // 32] = U(1) << (idx % 32).astype(U)
    x = bases[:, None, :] ^ flips
    rows = {}
    for r in range(1, 65):
        deriv = evaluate(x, r) ^ evaluate(bases, r)[:, None, :]
        mask = np.bitwise_or.reduce(deriv, axis=0)
        links = np.any(mask.reshape(8, 32, 8) != 0, axis=1)
        rows[r] = (int(links.sum()), pop(mask))
        assert not np.any(links[r:])
        if r >= 8:
            assert links.all() and pop(mask) == 65536
        expected = np.zeros((8, 8), dtype=bool)
        expected[:min(r, 8)] = True
        if r == 1:
            expected[0, [2, 3, 6, 7]] = False
        if r == 2:
            expected[1, [3, 7]] = False
        assert np.array_equal(links, expected)
    return rows


def register_checks():
    # Test all reachable raw-state word pairs by one-bit witness searches.
    bases = words(np.random.default_rng(346), 16)
    changed = bases[:, None, :] ^ np.eye(8, dtype=U)
    def raw(inputs, r):
        block = np.concatenate((inputs, as_words(arx.C, inputs.shape)), axis=-1)
        return run_stage(as_words(arx.S1, inputs.shape), block, r, "real")
    for r in range(1, 65):
        links = np.any(raw(bases, r)[:, None, :] != raw(changed, r), axis=0)
        expected = np.arange(8)[:, None] <= r - 1 - np.arange(8) % 4
        assert np.array_equal(links, expected)


def corr_table(fun, n):
    rows = list(product((0, 1), repeat=n))
    return [sum((-1)**(fun(*v) ^ (sum(i*j for i, j in zip(v, u)) % 2))
                for v in rows) for u in rows]


def add_lat(n, a, b, g):
    den, sign, k = 1, 1, 0
    for i in reversed(range(n)):
        z = (g >> i) & 1
        p, q = ((a >> i) & 1) ^ z, ((b >> i) & 1) ^ z
        if k:
            den *= 2
            sign *= (-1)**(p & q)
            k = z ^ 1 ^ p ^ q
        else:
            if p or q:
                return 0
            k = z
    return sign * (4**n // den)


def add_ddt(n, a, b, g):
    counts = {(0, 0): 1}
    for i in range(n):
        p, q, z = ((m >> i) & 1 for m in (a, b, g))
        new = {}
        for (c, d), count in counts.items():
            if p ^ q ^ c ^ d != z:
                continue
            for x, y in product((0, 1), repeat=2):
                key = ((x + y + c) >> 1, ((x ^ p) + (y ^ q) + d) >> 1)
                new[key] = new.get(key, 0) + count
        counts = new
    return sum(counts.values())


def local_checks():
    ch = lambda e, f, g: f if e else g
    maj = lambda a, b, c: int(a+b+c >= 2)
    for fun, expected in ((ch, 4), (maj, 4), (lambda e, f, g: f, 8)):
        assert max(map(abs, corr_table(fun, 3))) == expected
    inputs = list(product((0, 1), repeat=3))
    for fun, expected in ((ch, 4), (lambda e, f, g: f, 8)):
        assert sum(fun(e, f, g) ^ fun(e, f^1, g) for e, f, g in inputs) == expected
    n = 3
    size = 1 << n
    x, y = np.indices((size, size), dtype=U)
    s = (x + y) % size
    for a, b, g in product(range(size), repeat=3):
        signs = np.bitwise_count((x & a) ^ (y & b) ^ (s & g)) % 2
        assert add_lat(n, a, b, g) == size**2 - 2*int(signs.sum())
        count = np.count_nonzero((s ^ (((x ^ a) + (y ^ b)) % size)) == g)
        assert add_ddt(n, a, b, g) == count
    assert add_lat(32, 1, 1, 1) == 4**32
    assert add_lat(32, 2, 2, 2) == 4**32 // 2
    assert add_ddt(32, 1 << 31, 0, 1 << 31) == 4**32
    states = words(np.random.default_rng(343), 64)
    block = np.zeros((64, 16), dtype=U)
    for kind in KINDS:
        out = run_stage(states, block, 1, kind)
        assert np.array_equal(out[:, [1, 2, 3, 5, 6, 7]], states[:, [0, 1, 2, 4, 5, 6]])
        delta = np.zeros(8, dtype=U)
        delta[7] = 1 << 31
        expected = np.zeros(8, dtype=U)
        expected[[0, 4]] = 1 << 31
        assert np.all(out ^ run_stage(states ^ delta, block, 1, kind) == expected)
    # The imperfect e-output LSB relation has signed error Ch(e,f,g)_0 ^ g_0.
    low = np.zeros((8, 8), dtype=U)
    low[:, 4:7] = list(product((0, 1), repeat=3))
    out = run_stage(low, block[:8], 1, "real")
    parity = (out[:, 4] ^ low[:, 6] ^ U(arx.K[0])) & 1
    assert 8 - 2 * int(parity.sum()) == 4
    masked = states.copy()
    masked[:, 4] &= U(MASK-1)
    changed = masked.copy()
    changed[:, 5] ^= U(1)
    out = run_stage(masked, block, 1, "real") ^ run_stage(changed, block, 1, "real")
    expected = np.zeros(8, dtype=U)
    expected[6] = 1
    assert np.all(out == expected)


def structural_checks():
    rng = np.random.default_rng(345)
    x = words(rng, 32)
    block = np.concatenate((x, as_words(arx.C, x.shape)), axis=1)
    start = as_words(arx.S1, x.shape)
    # Invert the first eight injected words from the two four-word registers.
    final = run_stage(start, block, 8, "real")
    a = {i: final[:, 8-i] for i in range(5, 9)}
    e = {i: final[:, 12-i] for i in range(5, 9)}
    for i in reversed(range(5, 9)):
        u, v, w = (a[i-k] for k in (1, 2, 3))
        q = (rotate(u, 2) ^ rotate(u, 13) ^ rotate(u, 22)) + ((u & v) ^ (u & w) ^ (v & w))
        a[i-4] = e[i] - a[i] + q
    for i in range(8):
        assert np.array_equal(a[i+1], run_stage(start, block, i+1, "real")[:, 0])
    state = start
    for i in range(8):
        u, v, w, _, e0, f, g, h = state.T
        q = (rotate(u, 2) ^ rotate(u, 13) ^ rotate(u, 22)) + ((u & v) ^ (u & w) ^ (v & w))
        s = rotate(e0, 6) ^ rotate(e0, 11) ^ rotate(e0, 25)
        recovered = a[i+1] - q - h - s - ((e0 & f) ^ (~e0 & g)) - U(arx.K[i])
        assert np.array_equal(recovered, x[:, i])
        state = run_stage(start, block, i+1, "real")
    # With a nonzero selector difference, toggling f at that bit changes
    # exactly one of the two e outputs. Other round-input differences are arbitrary.
    state = words(rng, 32)
    zero_block = np.zeros((32, 16), dtype=U)
    for i in range(32):
        delta = words(rng, 32)
        delta[:, 4] |= U(1 << i)
        flip = np.zeros(8, dtype=U)
        flip[5] = 1 << i
        pair = state ^ delta
        def e_output(s):
            return run_stage(s, zero_block, 1, "real")[:, 4]
        assert np.all((e_output(state) ^ e_output(pair)) !=
                      (e_output(state ^ flip) ^ e_output(pair ^ flip)))
    zero = [0] * 16
    r0 = arx.rounds([0] * 8, zero, 1)
    assert r0[0] == r0[4] == arx.K[0] and r0[1] == r0[5] == 0
    assert r0[-1:] + r0[:-1] != [arx.K[1], 0, 0, 0, arx.K[1], 0, 0, 0]
    shifted = arx.S1[-1:] + arx.S1[:-1]
    for r in range(1, 65):
        f = arx.F([0] * 8, r)
        shifted_result = arx.compress(arx.compress(shifted, [0] * 8 + arx.C, r), arx.PAD, r)
        assert f[-1:] + f[:-1] != shifted_result
    # The candidate affine coordinates at R=1 and R=2 lie in constant words
    # or in words equal to x0 plus the displayed value at zero.
    for r, indices in ((1, (1, 5)), (2, (3, 7))):
        out = evaluate(x, r)
        const = evaluate(np.zeros((1, 8), dtype=U), r)
        for j in indices:
            assert np.all(out[:, j] == x[:, 0] + const[0, j])
        if r == 1:
            assert np.all(out[:, [2, 3, 6, 7]] == const[:, [2, 3, 6, 7]])
        print("translation constants", r, *(f"{int(const[0, j]):08x}" for j in indices))


def plane_checks():
    # W16 bit 1 on the plane x0=u, x1=v*128.
    cube = np.zeros((4, 8), dtype=U)
    cube[:, 0] = [0, 1, 0, 1]
    cube[:, 1] = [0, 0, 128, 128]
    block = np.concatenate((cube, as_words(arx.C, cube.shape)), axis=1)
    for kind in KINDS:
        w = schedule(block, 17, kind)[16]
        bits = (w >> 1) & 1
        mixed = int(np.bitwise_xor.reduce(bits))
        walsh = max(map(abs, corr_table(lambda v, u: int(bits[2*v+u]), 2)))
        diff = bits[::2] ^ bits[1::2]
        peak = max(int(diff.sum()), 2-int(diff.sum()))
        kernel_block = block.copy()
        kernel_block[:, 1] ^= U(1)
        invisible = np.array_equal(w, schedule(kernel_block, 17, kind)[16])
        print(kind, mixed, walsh, peak, int(invisible))
        assert mixed == (kind in ("real", "choice"))
        assert walsh == (2 if mixed else 4) and peak == (1 if mixed else 2)
        assert invisible == (kind == "rot")


def cube_checks():
    # Exact restricted-domain counts; every pair is evaluated in both orientations.
    cube = np.zeros((256, 8), dtype=U)
    cube[:, 0] = np.arange(256, dtype=U)
    cube[:, 1] = 1
    i = np.arange(256)
    chars = 1 - 2*(np.bitwise_count(i[:, None] & i) % 2).astype(np.int32)
    for r in range(1, 18):
        row = []
        for kind in KINDS:
            trace = []
            out = evaluate(cube, r, kind, trace)
            bit = (out[:, 0] & 1).astype(np.int32)
            walsh = int(np.max(np.abs(chars @ (1 - 2*bit))))
            aff = sum(np.all((bit ^ bit[i ^ (1 << j)]) ==
                             (bit[0] ^ bit[1 << j])) for j in range(8))
            path = np.column_stack(trace + list(out.T))
            diff = path ^ path[i ^ 1]
            counts = np.unique(diff, axis=0, return_counts=True)[1]
            assert np.all(counts % 2 == 0)
            peak = int(counts.max())
            if kind == "real":
                base = out
                base_path = path
            elif (kind in ("rot", "xor") and r <= 16):
                assert np.array_equal(base_path, path)
            elif (kind == "choice" and r == 1) or r == 17:
                assert np.any(base != out)
            row.append((int(aff), walsh, peak))
        print(r, *row)


def main():
    reference_checks()
    local_checks()
    structural_checks()
    mask_checks()
    aff = affine_table()
    register_checks()
    dep = dependency_table()
    print("R constant-survivors affine-survivors word-links bit-links")
    for r in range(1, 17):
        print(r, *aff[r], *dep[r])
    print("R=17..64 distinct rows:", sorted({aff[r] + dep[r] for r in range(17, 65)}))
    print("W16 plane: kind mixed |Walsh sum| derivative peak (/2) invisible")
    plane_checks()
    print("R (constant directions, |Walsh sum|, path peak) real rot choice xor")
    cube_checks()


if __name__ == "__main__":
    main()
