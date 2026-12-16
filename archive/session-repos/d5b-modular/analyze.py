"""Deterministic measurement kernels for the two-chain ARX map."""
from __future__ import annotations

import ctypes
import subprocess
from pathlib import Path

import numpy as np
from scipy import stats

import arx

ROOT = Path(__file__).resolve().parent
VARIANTS = ("Ref", "V1", "V2", "V3", "V4")
WORDS = "abcdefgh"
MASK = arx.MASK
SEED = 0xA2F032
C_SOURCE = r"""
#include <immintrin.h>
#include <stdint.h>
typedef __m256i vec;
#define INLINE static inline __attribute__((always_inline))
#define ADD _mm256_add_epi32
#define XOR _mm256_xor_si256
#define AND _mm256_and_si256
#define ROT(x,n) _mm256_or_si256(_mm256_srli_epi32(x,n), _mm256_slli_epi32(x,32-n))
#define BROADCAST(x) _mm256_set1_epi32((int)(x))

INLINE void chain(vec *state, const vec *schedule, const uint32_t *fixed,
                  int rounds, int xor_ch) {
    vec a=state[0], b=state[1], c=state[2], d=state[3];
    vec e=state[4], f=state[5], g=state[6], h=state[7];
    for (int i=0; i<rounds; ++i) {
        vec s1 = XOR(XOR(ROT(e,6), ROT(e,11)), ROT(e,25));
        vec ch = xor_ch ? XOR(XOR(e,f),g) : XOR(g, AND(e, XOR(f,g)));
        vec t1 = ADD(ADD(h, s1), ADD(ch, schedule ? schedule[i] : BROADCAST(fixed[i])));
        vec s0 = XOR(XOR(ROT(a,2), ROT(a,13)), ROT(a,22));
        vec maj = XOR(AND(a,b), AND(c,XOR(a,b)));
        h=g; g=f; f=e; e=ADD(d,t1); d=c; c=b; b=a; a=ADD(t1,ADD(s0,maj));
    }
    state[0]=a; state[1]=b; state[2]=c; state[3]=d;
    state[4]=e; state[5]=f; state[6]=g; state[7]=h;
}

INLINE void evaluate(const vec *in, vec *out, int groups, int rounds, int variant,
                     const uint32_t *iv, const uint32_t *tail, const uint32_t *k,
                     const uint32_t *pad, int xor_ch) {
    for (int group=0; group<groups; ++group) {
        vec w[32], wk[32], initial[8], state[8];
        for (int j=0; j<8; ++j) {
            w[j] = _mm256_loadu_si256(in+8*group+j);
            w[j+8] = BROADCAST(tail[j]);
            initial[j] = state[j] = BROADCAST(iv[j]);
        }
        for (int t=16; t<rounds; ++t) {
            if (variant == 2) {
                w[t] = w[t-16];
            } else {
                vec a=w[t-15], b=w[t-2];
                vec s0 = _mm256_srli_epi32(a,3);
                if (variant != 3) s0 = XOR(s0, XOR(ROT(a,7),ROT(a,18)));
                vec s1 = XOR(XOR(ROT(b,17),ROT(b,19)),_mm256_srli_epi32(b,10));
                w[t] = ADD(ADD(w[t-16],s0),ADD(w[t-7],s1));
            }
        }
        for (int t=0; t<rounds; ++t) wk[t] = ADD(w[t], BROADCAST(k[t]));
        chain(state, wk, 0, rounds, xor_ch);
        for (int j=0; j<8; ++j) state[j] = initial[j] = ADD(state[j],initial[j]);
        chain(state, 0, pad, rounds, xor_ch);
        for (int j=0; j<8; ++j) _mm256_storeu_si256(out+8*group+j,ADD(state[j],initial[j]));
    }
}

void arx_batch(const vec *in, vec *out, int groups, int rounds, int variant,
               const uint32_t *iv, const uint32_t *tail, const uint32_t *k, const uint32_t *pad) {
    if (variant == 1) evaluate(in,out,groups,rounds,variant,iv,tail,k,pad,1);
    else evaluate(in,out,groups,rounds,variant,iv,tail,k,pad,0);
}

INLINE vec transpose_bits(vec x) {
    const __m256i order = _mm256_setr_epi8(
        0,4,8,12,1,5,9,13,2,6,10,14,3,7,11,15,
        0,4,8,12,1,5,9,13,2,6,10,14,3,7,11,15);
    x = _mm256_shuffle_epi8(x, order);
    __m128i lo = _mm256_castsi256_si128(x), hi = _mm256_extracti128_si256(x,1);
    x = _mm256_set_m128i(_mm_unpackhi_epi32(lo,hi), _mm_unpacklo_epi32(lo,hi));
    const vec low = _mm256_set1_epi64x(0x00AA00AA00AA00AAULL);
    const vec mid = _mm256_set1_epi64x(0x0000CCCC0000CCCCULL);
    const vec high = _mm256_set1_epi64x(0x00000000F0F0F0F0ULL);
    vec t = AND(XOR(x,_mm256_srli_epi64(x,7)),low);
    x = XOR(x,XOR(t,_mm256_slli_epi64(t,7)));
    t = AND(XOR(x,_mm256_srli_epi64(x,14)),mid);
    x = XOR(x,XOR(t,_mm256_slli_epi64(t,14)));
    t = AND(XOR(x,_mm256_srli_epi64(x,28)),high);
    return XOR(x,XOR(t,_mm256_slli_epi64(t,28)));
}

INLINE vec popcount_bytes(vec v) {
    const vec lut = _mm256_setr_epi8(0,1,1,2,1,2,2,3,1,2,2,3,2,3,3,4,
                                       0,1,1,2,1,2,2,3,1,2,2,3,2,3,3,4);
    const vec mask = _mm256_set1_epi8(15);
    return _mm256_add_epi8(_mm256_shuffle_epi8(lut,AND(v,mask)),
                           _mm256_shuffle_epi8(lut,AND(_mm256_srli_epi16(v,4),mask)));
}

/* Each uint64_t bit plane represents 64 independent map inputs. */
void bitplanes(const vec *in, uint64_t *out, int blocks) {
    for (int block=0; block<blocks; ++block) {
        for (int word=0; word<8; ++word) {
            uint8_t packed[8][32];
            for (int lane=0; lane<8; ++lane)
                _mm256_storeu_si256((vec *)packed[lane],
                    transpose_bits(_mm256_loadu_si256(in+64*block+8*lane+word)));
            for (int bit=0; bit<32; ++bit) {
                uint64_t plane=0;
                for (int lane=0; lane<8; ++lane)
                    plane |= (uint64_t)packed[lane][bit] << (8*lane);
                out[256*block+32*word+bit] = plane;
            }
        }
    }
}

/* Fused reduction of the same bit slices, including each word's XOR parity. */
void bitcounts(const vec *in, uint32_t *out, int groups, int blocks, int parity) {
    for (int block=0; block<blocks; ++block) {
        for (int word=0; word<8; ++word) {
            uint32_t totals[32]={0}, parity_total=0;
            for (int start=0; start<groups; start+=24) {
                vec counts = _mm256_setzero_si256();
                int end = start+24 < groups ? start+24 : groups;
                for (int i=start; i<end; ++i) {
                    vec packed = transpose_bits(_mm256_loadu_si256(
                        in+8*(block*groups+i)+word));
                    counts = _mm256_add_epi8(counts,popcount_bytes(packed));
                    if (parity) {
                        __m128i folded = _mm_xor_si128(_mm256_castsi256_si128(packed),
                                                        _mm256_extracti128_si256(packed,1));
                        folded = _mm_xor_si128(folded,_mm_srli_si128(folded,8));
                        uint64_t bits = (uint64_t)_mm_cvtsi128_si64(folded);
                        bits ^= bits >> 32;
                        bits ^= bits >> 16;
                        bits ^= bits >> 8;
                        parity_total += __builtin_popcount((unsigned)(bits & 255));
                    }
                }
                uint8_t lanes[32];
                _mm256_storeu_si256((vec *)lanes, counts);
                for (int bit=0; bit<32; ++bit) totals[bit] += lanes[bit];
            }
            for (int bit=0; bit<32; ++bit) out[(256+8*parity)*block+32*word+bit]=totals[bit];
            if (parity) out[264*block+256+word]=parity_total;
        }
    }
}
"""


def rng(*key):
    return np.random.default_rng(np.random.SeedSequence([SEED, *key]))


def random_words(generator, count):
    return generator.integers(0, 2**32, (count, 8), dtype=np.uint32)


def pack(words):
    return np.ascontiguousarray(words.reshape(-1, 8, 8).transpose(0, 2, 1))


def unpack(words):
    return words.transpose(0, 2, 1).reshape(-1, 8)


def schedule(block, variant):
    if variant not in (2, 3):
        return arx.schedule(block)
    w = list(block)
    for t in range(16, 64):
        if variant == 2:
            w.append(w[t-16])
        else:
            a, b = w[t-15], w[t-2]
            s0 = arx.rotr(a, 7) ^ arx.rotr(a, 7) ^ (a >> 3)
            s1 = arx.rotr(b, 17) ^ arx.rotr(b, 19) ^ (b >> 10)
            w.append((w[t-16] + s0 + w[t-7] + s1) & MASK)
    return w


def scalar(x, rounds, variant=0):
    if variant == 0:
        return arx.F(x, rounds)

    def chain(state, block):
        a, b, c, d, e, f, g, h = state
        for t, w in enumerate(schedule(block, variant)[:rounds]):
            s1 = arx.rotr(e, 6) ^ arx.rotr(e, 11) ^ arx.rotr(e, 25)
            s0 = arx.rotr(a, 2) ^ arx.rotr(a, 13) ^ arx.rotr(a, 22)
            ch = e ^ f ^ g if variant == 1 else (e & f) ^ (~e & g)
            maj = (a & b) ^ (a & c) ^ (b & c)
            t1 = h + s1 + ch + (0 if variant == 4 else arx.K[t]) + w
            t2 = s0 + maj
            a, b, c, d, e, f, g, h = (t1+t2)&MASK, a, b, c, (d+t1)&MASK, e, f, g
        return [(u+v)&MASK for u, v in zip((a,b,c,d,e,f,g,h), state)]

    return chain(chain(arx.S1, list(x) + arx.C), arx.PAD)


def variant_indices(rounds):
    return (0, 1, 4) if rounds <= 16 else range(5)


def fill_schedule_controls(results, rounds):
    if rounds <= 16:
        results[2] = results[3] = results[0]
    return results


class Engine:
    def __init__(self, scratch):
        library = scratch / "arx_measure.so"
        source = scratch / "arx_measure.c"
        source.write_text(C_SOURCE)
        subprocess.run(["cc", "-std=c11", "-O3", "-mavx2", "-mpopcnt", "-fPIC",
                        "-shared", str(source), "-o", str(library)], check=True, cwd=ROOT)
        self.lib = ctypes.CDLL(str(library))
        p, i = ctypes.c_void_p, ctypes.c_int
        self.lib.arx_batch.argtypes = [p, p, i, i, i, p, p, p, p]
        self.lib.bitcounts.argtypes = [p, p, i, i, i]
        self.lib.bitplanes.argtypes = [p, p, i]
        for name in ("arx_batch", "bitcounts", "bitplanes"):
            getattr(self.lib, name).restype = None
        self.iv = np.asarray(arx.S1, dtype=np.uint32)
        self.tail = np.asarray(arx.C, dtype=np.uint32)
        self.k = np.asarray([arx.K] * 4 + [[0] * 64], dtype=np.uint32)
        self.pad = np.asarray([schedule(arx.PAD, v) for v in range(5)], dtype=np.uint32) + self.k

    def evaluate(self, packed, rounds, variant):
        out = np.empty_like(packed)
        self.lib.arx_batch(packed.ctypes.data, out.ctypes.data, len(packed), rounds, variant,
                           self.iv.ctypes.data, self.tail.ctypes.data,
                           self.k[variant].ctypes.data, self.pad[variant].ctypes.data)
        return out

    def counts(self, packed, size, parity=False):
        count = len(packed) * 8 // size
        out = np.empty((count, 256 + 8 * parity), dtype=np.uint32)
        self.lib.bitcounts(packed.ctypes.data, out.ctypes.data, size // 8, count, int(parity))
        return out

    def planes(self, packed):
        out = np.empty((len(packed) // 8, 256), dtype=np.uint64)
        self.lib.bitplanes(packed.ctypes.data, out.ctypes.data, len(out))
        return out

    def check(self):
        words = random_words(rng(0), 64)
        packed = pack(words)
        for rounds in (1, 2, 3, 8, 16, 17, 24, 32):
            for variant in range(5):
                expected = np.asarray([scalar(x.tolist(), rounds, variant) for x in words])
                np.testing.assert_array_equal(unpack(self.evaluate(packed, rounds, variant)), expected)
        bits = (((words[:, :, None] >> np.arange(32, dtype=np.uint32)) & 1)
                .reshape(len(words), 256))
        parity = np.bitwise_xor.reduce(bits.reshape(-1, 8, 32), axis=-1)
        np.testing.assert_array_equal(self.counts(packed, 64, True)[0],
                                      np.concatenate([bits.sum(0), parity.sum(0)]))
        np.testing.assert_array_equal(self.counts(packed, 16, True),
                                      np.concatenate([bits.reshape(4,16,256).sum(1),
                                                      parity.reshape(4,16,8).sum(1)], axis=1))
        recovered = (self.planes(packed)[0] >> np.arange(64, dtype=np.uint64)[:, None]) & 1
        np.testing.assert_array_equal(recovered, bits)


def solve_binary(matrix):
    """Invert a square matrix in GF(2), or return None if it is singular."""
    n = len(matrix)
    work = np.concatenate([matrix & 1, np.eye(n, dtype=np.uint64)], axis=1)
    for i in range(n):
        pivots = np.flatnonzero(work[i:, i])
        if not len(pivots):
            return None
        pivot = i + pivots[0]
        work[[i, pivot]] = work[[pivot, i]]
        rows = np.flatnonzero(work[:, i])
        work[rows[rows != i]] ^= work[i]
    return work[:, n:]


def hensel(matrix, inverse, values):
    coefficients = np.zeros_like(values)
    for bit in range(32):
        digit = (inverse @ ((values - matrix @ coefficients) >> bit & 1)) & 1
        coefficients |= digit << bit
    np.testing.assert_array_equal((matrix @ coefficients) & MASK, values & MASK)
    return coefficients


def affine_inputs():
    generator = rng(1)
    for attempt in range(1, 5):
        x = random_words(generator, 9)
        matrix = x[1:].astype(np.uint64) - x[:1].astype(np.uint64)
        inverse = solve_binary(matrix)
        if inverse is not None:
            return x, matrix, inverse, random_words(generator, 4096), attempt
    return None


def symbolic_map(rounds, variant):
    import z3

    x = [z3.BitVec(f"x{i}", 32) for i in range(8)]
    w = x + arx.C
    for t in range(16, rounds):
        a, b = w[t-15], w[t-2]
        if variant == 2:
            w.append(w[t-16])
        else:
            s0 = z3.LShR(a, 3) if variant == 3 else (
                z3.RotateRight(a, 7) ^ z3.RotateRight(a, 18) ^ z3.LShR(a, 3))
            s1 = z3.RotateRight(b, 17) ^ z3.RotateRight(b, 19) ^ z3.LShR(b, 10)
            w.append(w[t-16] + s0 + w[t-7] + s1)

    def chain(state, words):
        a, b, c, d, e, f, g, h = state
        for t in range(rounds):
            s1 = z3.RotateRight(e, 6) ^ z3.RotateRight(e, 11) ^ z3.RotateRight(e, 25)
            s0 = z3.RotateRight(a, 2) ^ z3.RotateRight(a, 13) ^ z3.RotateRight(a, 22)
            ch = e ^ f ^ g if variant == 1 else (e & f) ^ (~e & g)
            maj = (a & b) ^ (a & c) ^ (b & c)
            t1 = h + s1 + ch + (0 if variant == 4 else arx.K[t]) + words[t]
            a, b, c, d, e, f, g, h = t1+s0+maj, a, b, c, d+t1, e, f, g
        return [z3.simplify(u+v) for u, v in zip((a,b,c,d,e,f,g,h), state)]

    initial = [z3.BitVecVal(v, 32) for v in arx.S1]
    return x, chain(chain(initial, w), schedule(arx.PAD, variant))


def proof(expression):
    import z3

    solver = z3.SolverFor("QF_BV")
    solver.set(timeout=2000)
    solver.add(expression)
    return str(solver.check())


def unit_changes():
    changes = np.zeros((256, 8), dtype=np.uint32)
    changes[np.arange(256), np.arange(256)//32] = np.uint32(1) << (
        np.arange(256, dtype=np.uint32) % 32)
    return changes


def algebra(engine, rounds, variant, design):
    import z3

    x, matrix, inverse, check, _ = design
    y = unpack(engine.evaluate(pack(np.pad(x, ((0, 7), (0, 0)))), rounds, variant))[:9]
    check_y = unpack(engine.evaluate(pack(check), rounds, variant))
    slopes = hensel(matrix, inverse, y[1:].astype(np.uint64) - y[:1].astype(np.uint64))
    offsets = (y[0].astype(np.uint64) - x[0].astype(np.uint64) @ slopes) & MASK
    passes = np.all((check.astype(np.uint64) @ slopes + offsets) & MASK == check_y, axis=0)

    generator = rng(2)
    left, right = random_words(generator, 8192).reshape(2, 4096, 8)
    zero = np.zeros((8, 8), dtype=np.uint32)
    at_zero = unpack(engine.evaluate(pack(zero), rounds, variant))[0]
    residual = engine.evaluate(pack(left), rounds, variant)
    residual ^= engine.evaluate(pack(right), rounds, variant)
    residual ^= engine.evaluate(pack(left ^ right), rounds, variant)
    residual ^= at_zero[None, :, None]
    good_bits = np.flatnonzero(~np.any(engine.planes(residual), axis=0))

    word_proofs = {}
    bit_proofs = {}
    if np.any(passes) or len(good_bits):
        symbols, output = symbolic_map(rounds, variant)
        for i in np.flatnonzero(passes):
            form = sum(int(slope) * symbol for slope, symbol in zip(slopes[:, i], symbols))
            word_proofs[WORDS[i]] = {
                "proof": proof(output[i] != form + int(offsets[i])),
                "offset": int(offsets[i]),
                "slopes": slopes[:, i].tolist(),
            }
        units = unpack(engine.evaluate(pack(unit_changes()), rounds, variant)) ^ at_zero
        for i in good_bits:
            word, bit = divmod(i, 32)
            active = np.flatnonzero((units[:, word] >> bit) & 1)
            terms = [z3.Extract(int(j%32), int(j%32), symbols[j//32]) for j in active]
            form = z3.BitVecVal(int((at_zero[word] >> bit) & 1), 1)
            for term in terms:
                form = form ^ term
            bit_proofs[str(int(i))] = proof(z3.Extract(int(bit), int(bit), output[word]) != form)
    return {"words": word_proofs, "bits": bit_proofs}


def signed_digit_weight(delta):
    """Count nonzero signed digits, discarding a carry at digit 32."""
    wide = delta.astype(np.uint64)
    return np.bitwise_count(((wide*3) ^ wide) & ((1 << 33) - 1))


def histogram_quantile(hist, q):
    # NumPy's linear interpolation convention for a sample quantile.
    rank = (hist.sum()-1)*q
    positions = np.searchsorted(np.cumsum(hist), (int(np.floor(rank))+1, int(np.ceil(rank))+1))
    return float(positions[0] + (rank % 1)*(positions[1]-positions[0]))


def differential(engine, rounds, variant):
    bases = pack(random_words(rng(3), 4096))
    reference = engine.evaluate(bases, rounds, variant)
    signed = np.empty((256, 4096), dtype=np.uint8)
    centered = np.empty_like(signed)
    xor = np.empty_like(signed)
    for i, change in enumerate(unit_changes()):
        output = engine.evaluate(bases ^ change[None, :, None], rounds, variant)
        delta = output - reference
        signed[i] = signed_digit_weight(delta).max(axis=1).reshape(-1)
        centered[i] = np.bitwise_count(np.minimum(delta, -delta)).max(axis=1).reshape(-1)
        xor[i] = np.bitwise_count(output ^ reference).max(axis=1).reshape(-1)
    sample_stats = {}
    for name, values in (("signed", signed), ("centered", centered), ("xor", xor)):
        hist = np.bincount(values.ravel(), minlength=33)
        sample_stats[name] = (int(np.flatnonzero(hist)[0]), histogram_quantile(hist, 0.5))
    offsets = np.arange(4096, dtype=np.int32)*17
    cdf = np.bincount((signed + offsets).ravel(), minlength=4096*17).reshape(-1, 17)
    return sample_stats, np.cumsum(cdf[:, :-1], axis=1)


CUBE_DIMS = (4, 8, 12, 16)
CUBE_SETS = 2
CUBE_BASES = 256


def cube_design(dimension, index):
    generator = rng(4, dimension, index)
    axes = np.sort(generator.choice(256, dimension, replace=False))
    directions = unit_changes()[axes]
    corners = np.zeros((1, 8), dtype=np.uint32)
    for direction in directions:
        corners = np.concatenate([corners, corners ^ direction])
    keep = ~np.bitwise_or.reduce(directions, axis=0)
    anchor = random_words(generator, 1) & keep
    union = random_words(generator, CUBE_BASES) & keep
    first = union & random_words(generator, CUBE_BASES)
    second = union ^ first
    bases = np.concatenate([anchor, anchor ^ first, anchor ^ second, anchor ^ union])
    if len(np.unique(bases, axis=0)) != len(bases):
        raise RuntimeError("Cube bases are not distinct")
    return axes.tolist(), pack(corners), bases


def cube_features(counts, size):
    """Summarize the base counts and form paired control-test samples."""
    anchor, left, right, bases = counts[:1], *np.split(counts[1:], 3)
    abs_balance = np.abs(1-2*bases/size)
    mod_constant = ((bases ^ bases[:1]) & 1) == 0
    int_constant = bases == bases[:1]
    mod_affine = ((left ^ right ^ bases ^ anchor) & 1) == 0
    int_affine = left + right == bases + anchor
    properties = (mod_constant, int_constant, mod_affine, int_affine)
    # Separate the control statistic from the pass-count statistic. Pair each
    # uniform base with a distinct base for constancy. Subtract the conditional
    # uniform mismatch rate from the integer affine test, since the fixed
    # anchor makes some equality targets likelier than others under the null.
    int_affine_null = stats.binom.pmf(anchor + size, 3*size, 0.5)
    residuals = (((bases ^ left) & 1) != 0, bases != left, ~mod_affine,
                 int_affine_null - int_affine)
    samples, summaries = [], []
    for section in (slice(0, 256), slice(256, 264)):
        balance = abs_balance[:, section]
        sample = np.stack([balance.mean(1), (balance**2).mean(1)] +
                          [p[:, section].mean(1) for p in residuals], axis=1)
        summary = [float(sample[:, 0].mean()), float(sample[:, 1].mean())]
        summary += [int(np.count_nonzero(np.all(p[:, section], axis=0))) for p in properties]
        samples.append(sample)
        summaries.append(summary)
    per_channel = np.column_stack([abs_balance.mean(0), (abs_balance**2).mean(0)] +
                                  [np.all(p, axis=0) for p in properties])
    return summaries, np.concatenate(samples, axis=1), per_channel


def cube_measure(engine, rounds, variant, packed_corners, bases):
    size = len(packed_corners)*8
    batch_size = min(len(bases), max(8, (1 << 20)//size))
    counts = np.empty((len(bases), 264), dtype=np.int32)
    for start in range(0, len(bases), batch_size):
        batch = bases[start:start+batch_size]
        batch_input = packed_corners[None, :, :, :] ^ batch[:, None, :, None]
        output = engine.evaluate(batch_input.reshape(-1, 8, 8), rounds, variant)
        counts[start:start+len(batch)] = engine.counts(output, size, parity=True)
    return cube_features(counts, size)


INFLUENCE_SAMPLES = 2**14


def influence(engine, rounds, variant, excess_cutoff):
    bases = pack(random_words(rng(5), INFLUENCE_SAMPLES))
    base_output = engine.evaluate(bases, rounds, variant)
    counts = np.empty((256, 256), dtype=np.uint32)
    for i, change in enumerate(unit_changes()):
        output = engine.evaluate(bases ^ change[None, :, None], rounds, variant)
        counts[i] = engine.counts(output ^ base_output, INFLUENCE_SAMPLES)[0]
    excess = np.abs(counts.astype(np.int32) - INFLUENCE_SAMPLES//2)
    flagged = excess > excess_cutoff
    return [int(np.any(flagged, axis=1).sum()), int(flagged.sum()),
            float(np.sum(excess.astype(np.float64)**2)*4/INFLUENCE_SAMPLES),
            int(excess.max())]


QUAD_PAIRS = 64
QUAD_BASES = 2**16


def quadruples(engine, rounds, variant):
    generator = rng(6)
    alpha, beta = random_words(generator, 2*QUAD_PAIRS).reshape(2, QUAD_PAIRS, 8)
    if not np.all(np.any(alpha != 0, axis=1) & np.any(beta != 0, axis=1)
                  & np.any(alpha != beta, axis=1)):
        raise RuntimeError("Degenerate quadruple changes")
    counts = np.empty(QUAD_PAIRS, dtype=np.int32)
    for i, (a, b) in enumerate(zip(alpha, beta)):
        x = pack(random_words(generator, QUAD_BASES))
        xor = engine.evaluate(x, rounds, variant)
        for change in (a, b, a ^ b):
            xor ^= engine.evaluate(x ^ change[None, :, None], rounds, variant)
        counts[i] = np.count_nonzero(~np.any(xor, axis=1))
    return counts
