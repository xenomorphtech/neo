#include <stddef.h>
#include <stdint.h>

struct constants {
    uint32_t state[8];
    uint32_t suffix[8];
    uint32_t k[64];
};

/* Instantiate the same word operations for scalar and eight-lane walks. */
#define DEFINE_COMPRESS(NAME, WORD) \
static inline WORD rotate_##NAME(WORD word, int distance, int width, uint32_t mask) \
{ \
    distance %= width; \
    if (!distance) \
        distance = width / 2; \
    return ((word >> distance) | (word << (width - distance))) & mask; \
} \
\
static inline void compress_##NAME(const struct constants *cfg, WORD input[8], \
                                   int width, int rounds) \
{ \
    const uint32_t mask = (1u << width) - 1; \
    const WORD zero = {0}; \
    WORD w[64]; \
    for (int t = 0; t < 8; ++t) { \
        w[t] = input[t]; \
        w[t + 8] = zero + cfg->suffix[t]; \
    } \
    for (int t = 16; t < rounds; ++t) { \
        WORD v = w[t - 15], z = w[t - 2]; \
        WORD low0 = rotate_##NAME(v, 7, width, mask) ^ \
                    rotate_##NAME(v, 18, width, mask) ^ (v >> 3); \
        WORD low1 = rotate_##NAME(z, 17, width, mask) ^ \
                    rotate_##NAME(z, 19, width, mask) ^ (z >> 10); \
        w[t] = (w[t - 16] + low0 + w[t - 7] + low1) & mask; \
    } \
    WORD a = zero + cfg->state[0], b = zero + cfg->state[1]; \
    WORD c = zero + cfg->state[2], d = zero + cfg->state[3]; \
    WORD e = zero + cfg->state[4], f = zero + cfg->state[5]; \
    WORD g = zero + cfg->state[6], h = zero + cfg->state[7]; \
    for (int t = 0; t < rounds; ++t) { \
        WORD high1 = rotate_##NAME(e, 6, width, mask) ^ \
                     rotate_##NAME(e, 11, width, mask) ^ rotate_##NAME(e, 25, width, mask); \
        WORD choice = (e & f) ^ (~e & g); \
        WORD t1 = h + high1 + choice + cfg->k[t] + w[t]; \
        WORD high0 = rotate_##NAME(a, 2, width, mask) ^ \
                     rotate_##NAME(a, 13, width, mask) ^ rotate_##NAME(a, 22, width, mask); \
        WORD majority = (a & b) ^ (a & c) ^ (b & c); \
        WORD t2 = high0 + majority; \
        h = g; \
        g = f; \
        f = e; \
        e = (d + t1) & mask; \
        d = c; \
        c = b; \
        b = a; \
        a = (t1 + t2) & mask; \
    } \
    WORD result[8] = {a, b, c, d, e, f, g, h}; \
    for (int t = 0; t < 8; ++t) \
        input[t] = (result[t] + cfg->state[t]) & mask; \
}

DEFINE_COMPRESS(scalar, uint32_t)

static inline uint64_t compress(const struct constants *cfg, uint64_t input, int width, int rounds)
{
    const uint32_t mask = (1u << width) - 1;
    uint32_t words[8];
    for (int t = 0; t < 8; ++t)
        words[t] = (input >> (t * width)) & mask;
    compress_scalar(cfg, words, width, rounds);
    uint64_t output = 0;
    for (int t = 0; t < 8; ++t)
        output |= (uint64_t)words[t] << (t * width);
    return output;
}

#define DEFINE_WALKS(W, R)                                                                  \
uint64_t walk_##W##_##R(const struct constants *cfg, uint64_t input, uint64_t limit,          \
                        uint64_t point_mask, uint64_t *steps)                               \
{                                                                                           \
    uint64_t i = 0;                                                                         \
    while (i < limit) {                                                                     \
        input = compress(cfg, input, W, R);                                                 \
        ++i;                                                                                \
        if (point_mask && !((input ^ (input >> (4 * W))) & point_mask))                      \
            break;                                                                          \
    }                                                                                       \
    *steps = i;                                                                             \
    return input;                                                                          \
}                                                                                           \
                                                                                            \
uint64_t replay_##W##_##R(const struct constants *cfg, uint64_t a, uint64_t b, uint64_t limit, \
                          uint64_t *pair)                                                   \
{                                                                                           \
    if (a == b)                                                                             \
        return 0;                                                                           \
    for (uint64_t i = 0; i < limit; ++i) {                                                   \
        uint64_t next_a = compress(cfg, a, W, R);                                            \
        uint64_t next_b = compress(cfg, b, W, R);                                            \
        if (next_a == next_b) {                                                              \
            pair[0] = a;                                                                    \
            pair[1] = b;                                                                    \
            pair[2] = next_a;                                                               \
            return 2 * (i + 1);                                                             \
        }                                                                                   \
        a = next_a;                                                                         \
        b = next_b;                                                                         \
    }                                                                                       \
    return 0;                                                                       \
}

#define DEFINE_WIDTH(W)                                                                     \
    DEFINE_WALKS(W, 8)                                                                       \
    DEFINE_WALKS(W, 12)                                                                      \
    DEFINE_WALKS(W, 16)                                                                      \
    DEFINE_WALKS(W, 24)                                                                      \
    DEFINE_WALKS(W, 32)                                                                      \
    DEFINE_WALKS(W, 64)

DEFINE_WIDTH(4)
DEFINE_WIDTH(6)
DEFINE_WIDTH(8)

#if defined(__AVX2__)
#include <immintrin.h>

typedef uint32_t word8 __attribute__((vector_size(32)));
DEFINE_COMPRESS(lanes, word8)

/* Advance every lane until any lane hits a distinguished point. Python
   retires those trails and resumes the others with their exact lengths. */
#define DEFINE_BATCH(R) \
unsigned batch_8_##R(const struct constants *cfg, uint64_t values[8], uint64_t limit, \
                     uint32_t point_mask, uint64_t *steps) \
{ \
    word8 words[8]; \
    for (int word = 0; word < 8; ++word) \
        for (int lane = 0; lane < 8; ++lane) \
            words[word][lane] = (values[lane] >> (8 * word)) & 255; \
    unsigned hits = 0; \
    uint64_t i = 0; \
    while (i < limit) { \
        compress_lanes(cfg, words, 8, R); \
        ++i; \
        word8 folded = (words[0] ^ words[4]) | ((words[1] ^ words[5]) << 8) | \
                       ((words[2] ^ words[6]) << 16); \
        word8 matches = (word8)((folded & point_mask) == (word8){0}); \
        hits = (unsigned)_mm256_movemask_ps(_mm256_castsi256_ps((__m256i)matches)); \
        if (hits) \
            break; \
    } \
    for (int lane = 0; lane < 8; ++lane) { \
        uint64_t packed = 0; \
        for (int word = 0; word < 8; ++word) \
            packed |= (uint64_t)words[word][lane] << (8 * word); \
        values[lane] = packed; \
    } \
    *steps = i; \
    return hits; \
}

DEFINE_BATCH(24)
DEFINE_BATCH(32)
DEFINE_BATCH(64)
#endif

/* NumPy supplies the values of the random table in input order. Store only
   outputs seen so far, since each control input is queried exactly once. */
size_t table_prefix(const uint64_t *values, size_t count, uint64_t *seen, size_t mask,
                    int *max_seen)
{
    for (size_t i = 0; i < count; ++i) {
        uint64_t key = values[i] + 1;
        if (!key) {
            if (*max_seen)
                return i;
            *max_seen = 1;
            continue;
        }

        uint64_t hash = key * UINT64_C(0x9e3779b97f4a7c15);
        size_t slot = (hash ^ (hash >> 32)) & mask;
        while (seen[slot] && seen[slot] != key)
            slot = (slot + 1) & mask;
        if (seen[slot])
            return i;
        seen[slot] = key;
    }
    return count;
}
