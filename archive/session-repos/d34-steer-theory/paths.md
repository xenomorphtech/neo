# Word and bit differences

These tables record forward propagation and impossibility results. They
contain no optimized agreement path. See [the proofs](REPORT.md) for
the distinction between input models and the exact probability law.

## One changed word in the preceding block

Each tuple gives modular differences in register order. The preceding
block has a common starting state, so the table also applies after
feed-forward. The letters A_j,E_j denote newly computed differences at
time j. A repeated letter with the same subscript is an exact copy.

| Time | a,b,c,d | e,f,g,h |
|---|---|---|
| 7 | 0, 0, 0, 0 | 0, 0, 0, 0 |
| 8 | α, 0, 0, 0 | α, 0, 0, 0 |
| 9 | A₉, α, 0, 0 | E₉, α, 0, 0 |
| 10 | A₁₀, A₉, α, 0 | E₁₀, E₉, α, 0 |
| 11 | A₁₁, A₁₀, A₉, α | E₁₁, E₁₀, E₉, α |
| 12 | A₁₂, A₁₁, A₁₀, A₉ | E₁₂, E₁₁, E₁₀, E₉ |

An extra XOR by ω in word 8 translates A₉ and E₉ by the same residue
λ = (w[8] XOR ω) − w[8]. At i = 31 a compact list of all pairs is

    E₉ = λ + s₁·2^25 + s₂·2^20 + s₃·2^6 + L·2^31
    A₉ = E₉ + s₄·2^29 + s₅·2^18 + s₆·2^9 + J·2^31.

Each sign is ±1 and each of L,J is 0 or 1. The 256 rows obtained this
way have equal mass. Lemma 5 gives the full list by submask sums for
general i. It accounts for repeated values of the signed contributions.

## One modular bit increment

For a uniform base word and i = 0 the following XOR masks arise. The
bits shown are the low bits of the base word, most significant first.

| Base suffix | XOR mask | Probability |
|---|---|---|
| 0 | 0x00000001 | 1/2 |
| 01 | 0x00000003 | 1/4 |
| 011 | 0x00000007 | 1/8 |
| 0 followed by k−1 ones, 4 ≤ k ≤ 31 | 2^k−1 | 2^−k |
| 31 trailing ones, top bit arbitrary | 0xffffffff | 2^−31 |

For subtraction swap zero and one in the suffix column. Within the
working registers, shifts preserve the actual XOR mask as well as
the modular difference. Adding a common feed-forward value preserves
the modular difference and can change the XOR mask.

## Agreement tests for the next block

| Case | Exact conclusion | Reason |
|---|---|---|
| R = 1…7, any words | Impossible | The input head would have to agree with its changed copy. |
| R = 8, same block | Impossible | The top bit is the only candidate after the terminal test. Its first-step difference is nonzero at bit 6. |
| R = 8, i = 0, last word XOR 1 | Impossible, W = ∞ | The last modular word difference is odd. The terminal equation requires even parity. |
| R = 9, i ≥ 25, same block | Impossible | The first head difference has lowest bit i−25 instead of i. |

The exact modular event and the conditional experiment with one-bit
input XOR masks have different sample spaces. Even before testing any
rounds, the conditional experiment for i = 0 fixes two independent
input bits. Their joint mass under the modular experiment is 1/4.
