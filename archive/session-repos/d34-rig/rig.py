"""Two-block uint32 rig. The reference supplies all constants and padding."""
import numpy as np
import arxref as ref

MASK = (1 << 32) - 1


def sigma0(x):
    return ref.rotr(int(x), 2) ^ ref.rotr(int(x), 13) ^ ref.rotr(int(x), 22)


def sigma1(x):
    return ref.rotr(int(x), 6) ^ ref.rotr(int(x), 11) ^ ref.rotr(int(x), 25)


def compress_scalar(state, block, rounds, linearised=False):
    """Independent scalar implementation, including the reference schedule."""
    a, b, c, d, e, f, g, h = map(int, state)
    for t, w in enumerate(ref.schedule(list(map(int, block)))[:rounds]):
        ch = e ^ f ^ g if linearised else (e & f) ^ (~e & g)
        maj = a ^ b ^ c if linearised else (a & b) ^ (a & c) ^ (b & c)
        t1 = (h + sigma1(e) + ch + ref.K[t] + w) & MASK
        t2 = (sigma0(a) + maj) & MASK
        a, b, c, d, e, f, g, h = (t1 + t2) & MASK, a, b, c, (d + t1) & MASK, e, f, g
    return [(x + int(y)) & MASK for x, y in zip((a, b, c, d, e, f, g, h), state)]


def compress_np(state, block, rounds, linearised=False):
    """Normal measurements use the authoritative numpy path verbatim."""
    assert state.dtype == block.dtype == np.uint32
    if not linearised:
        return ref.compress_np(state, block, rounds)
    w = [block[..., i] for i in range(16)]
    for t in range(16, rounds):
        x, y = w[t - 15], w[t - 2]
        s0 = ref._rotr(x, 7) ^ ref._rotr(x, 18) ^ (x >> np.uint32(3))
        s1 = ref._rotr(y, 17) ^ ref._rotr(y, 19) ^ (y >> np.uint32(10))
        w.append(w[t - 16] + s0 + w[t - 7] + s1)
    a, b, c, d, e, f, g, h = [state[..., i] for i in range(8)]
    for t in range(rounds):
        s1 = ref._rotr(e, 6) ^ ref._rotr(e, 11) ^ ref._rotr(e, 25)
        t1 = h + s1 + (e ^ f ^ g) + ref.KNP[t] + w[t]
        s0 = ref._rotr(a, 2) ^ ref._rotr(a, 13) ^ ref._rotr(a, 22)
        t2 = s0 + (a ^ b ^ c)
        a, b, c, d, e, f, g, h = t1 + t2, a, b, c, d + t1, e, f, g
    return np.stack((a, b, c, d, e, f, g, h), axis=-1) + state


def related_block(block, bit, omega=None):
    other = block.copy()
    other[..., 7] += np.uint32(1 << bit)
    if omega is not None:
        other[..., 8:16] ^= np.asarray(omega, dtype=np.uint32)
    return other


def first_pair(block, rounds, bit=0, omega=None, linearised=False):
    state = np.broadcast_to(np.asarray(ref.IV, dtype=np.uint32), block.shape[:-1] + (8,))
    return (compress_np(state, block, rounds, linearised),
            compress_np(state, related_block(block, bit, omega), rounds, linearised))


def pipeline(block1, block2, rounds, linearised=False):
    state = np.broadcast_to(np.asarray(ref.IV, dtype=np.uint32), block1.shape[:-1] + (8,))
    return compress_np(compress_np(state, block1, rounds, linearised), block2, rounds, linearised)


def block_for_round8_state(target, linearised=False):
    """Invert words 0..7 -> working state after 8 rounds, for fixed IV.

    This is an inverse in the message, distinct from inverse_rounds in the
    reference. It proves the intermediate working state is uniform when
    the first eight message words are uniform.
    """
    def t2(a, b, c):
        sigma = ref._rotr(a, 2) ^ ref._rotr(a, 13) ^ ref._rotr(a, 22)
        maj = a ^ b ^ c if linearised else (a & b) ^ (a & c) ^ (b & c)
        return sigma + maj

    n = len(target)
    aseq = [None] * 8
    aseq[4:] = [target[:, i] for i in (3, 2, 1, 0)]
    eseq = {t: target[:, 11 - t] for t in range(4, 8)}
    for t in range(7, 3, -1):
        aseq[t - 4] = eseq[t] - aseq[t] + t2(aseq[t - 1], aseq[t - 2], aseq[t - 3])
    state = np.broadcast_to(np.asarray(ref.IV, dtype=np.uint32), (n, 8))
    a, b, c, d, e, f, g, h = state.T
    block = np.zeros((n, 16), dtype=np.uint32)
    for t in range(8):
        first = aseq[t] - t2(a, b, c)
        sigma = ref._rotr(e, 6) ^ ref._rotr(e, 11) ^ ref._rotr(e, 25)
        ch = e ^ f ^ g if linearised else (e & f) ^ (~e & g)
        block[:, t] = first - h - sigma - ch - ref.KNP[t]
        a, b, c, d, e, f, g, h = aseq[t], a, b, c, d + first, e, f, g
    assert np.array_equal(np.stack((a, b, c, d, e, f, g, h), axis=-1), target)
    return block


def payloads(rng, n):
    """Uniform 32-byte payloads; preserve authoritative default prefix=128."""
    block = np.broadcast_to(np.array(ref.payload_block(bytes(32)), dtype=np.uint32), (n, 16)).copy()
    block[:, :8] = rng.integers(0, 1 << 32, size=(n, 8), dtype=np.uint32)
    return block


def random_blocks(rng, n):
    return rng.integers(0, 1 << 32, size=(n, 16), dtype=np.uint32)


def candidates(bit=0):
    vals = [0]
    for j in range(32):
        vals.extend((1 << j, -(1 << j)))
    s0, s1 = sigma0(1 << bit), sigma1(1 << bit)
    vals.extend((s0, -s0, s1, -s1, s0 ^ s1, -(s0 ^ s1)))
    return list(dict.fromkeys(x & MASK for x in vals))


def verify(round_counts=range(7, 15), n=1 << 14):
    """Vector batches at each R; three rows checked with both scalar implementations."""
    rng = np.random.default_rng(0xA7C000)
    state = rng.integers(0, 1 << 32, size=(n, 8), dtype=np.uint32)
    block = random_blocks(rng, n)
    second = payloads(rng, n)
    omega = random_blocks(rng, n)[0, 8:].copy()
    for lin in (False, True):
        reconstructed = block_for_round8_state(state, lin)
        iv = np.broadcast_to(np.asarray(ref.IV, dtype=np.uint32), state.shape)
        assert np.array_equal(compress_np(iv, reconstructed, 8, lin) - iv, state)
    checks = []
    for r in round_counts:
        for lin in (False, True):
            actual = compress_np(state, block, r, lin)
            for i in (0, n // 2, n - 1):
                expect = compress_scalar(state[i], block[i], r, lin)
                assert np.array_equal(actual[i], expect), (r, lin, i)
                if not lin:
                    assert expect == ref.compress(list(map(int, state[i])), list(map(int, block[i])), r)
            altered = related_block(block, 31 if r % 2 == 0 else 0, omega)
            second_altered = second.copy()
            second_altered[:, :8] += np.asarray(candidates()[-8:], dtype=np.uint32)
            for first, last in ((block, second), (altered, second_altered)):
                outputs = pipeline(first, last, r, lin)
                for i in (0, n // 2, n - 1):
                    intermediate = compress_scalar(ref.IV, first[i], r, lin)
                    expected = compress_scalar(intermediate, last[i], r, lin)
                    assert np.array_equal(outputs[i], expected), ('pipeline', r, lin, i)
                    if not lin:
                        reference_intermediate = ref.compress(ref.IV, list(map(int, first[i])), r)
                        assert expected == ref.compress(reference_intermediate, list(map(int, last[i])), r)
            checks.append({'R': r, 'linearised': lin, 'rows': 3, 'batch': n, 'pipeline_rows': 6})
    assert candidates()[0] == 0 and len(candidates()) == 70
    return checks
