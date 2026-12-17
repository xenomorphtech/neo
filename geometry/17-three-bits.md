# 17. Three bits, three different objectives

A uniform input has three bits. Store it reversibly in three bits. The question is one of the eight input parities, including the empty one. Every question gets its own optimal one-read decoder.

| Stored representation | Questions exact | Mean accuracy | Worst question |
|---|---:|---:|---:|
| Original coordinates | 4 | 75% | 50% |
| [Twist](01-existence.md) | 3 | 81.25% | 50% |
| Three-word cycle | 2 | 81.25% | 75% |

The maximum possible number of exact questions is four. The highest possible mean is $52/64$ and the highest possible minimum is $6/8$. The three-word cycle reaches both accuracy maxima. No code reaches all three. With four exact questions the entire squared-bias budget in [Section 15](15-capacity.md) is spent, so all other questions are at chance. [Section 16](16-exact-cost.md) describes what happens when all answers must be exact and the read budget is allowed to vary.

## The example in full

Write the input as $(a,b,c)$, high bit first. Leave all words with $a=0$ unchanged. For $a=1$ store $(1,b\oplus c,b)$. The only moved inputs are $101\to110\to111\to101$. The rule is nonlinear because its last bit switches between $c$ and $b$ according to $a$.

Let the stored bits be $A,B,C$ in the same order.

| Question | Answer with at most one read | Correct out of 8 |
|---|---|---:|
| Empty | 0 | 8 |
| $c$ | $C$ | 6 |
| $b$ | $B$ | 6 |
| $b\oplus c$ | $B$ | 6 |
| $a$ | $A$ | 8 |
| $a\oplus c$ | $C$ | 6 |
| $a\oplus b$ | $B$ | 6 |
| $a\oplus b\oplus c$ | Complement of $B$ | 6 |

These choices can be made independently. Improving even one row would contradict the universal mean bound.

## A proof without a permutation search

Let $h_s$ be the number of successes out of 8. Every target and one-read prediction is constant or balanced, so each has an even number of ones. Their disagreement count is even, hence $h_s$ is even. The dimension bound gives $\sum_s(2h_s-8)^2\le 256$. At each possible even score,

$$
24h_s\le(2h_s-8)^2+128.
$$

Summing gives $24\sum h_s\le1280$. The sum must be even, hence at most 52. If every question achieved at least seven hits the sum would be at least 56. This proves both upper bounds. [ThreeBits.lean](../Neo/Geometry/ThreeBits.lean) verifies `hits_even`, `mean_upper`, `worst_upper`, `cycle_scores` and `cycle_nonlinear`.

## Independent enumeration

The [Python checks](question_checks.py) exhaust all 40,320 permutations. A dynamic program computes the best score on each stored truth table. The following counts classify the one-read optima. They are enumeration results.

| Questions at 50% | At 75% | At 100% | Correct out of 64 | Layouts |
|---:|---:|---:|---:|---:|
| 4 | 0 | 4 | 48 | 1,344 |
| 3 | 4 | 1 | 44 | 1,344 |
| 2 | 4 | 2 | 48 | 4,032 |
| 1 | 6 | 1 | 48 | 10,752 |
| 1 | 4 | 3 | 52 | 4,032 |
| 0 | 7 | 1 | 50 | 10,752 |
| 0 | 6 | 2 | 52 | 8,064 |

The 8,064 layouts in the last row maximize both accuracy criteria. Excluding the free empty parity changes the best mean to $44/56=11/14$ and leaves the minimum at 75%.

[Overview](../information-and-geometry.md) · [Next, compressing to a single bit](18-one-bit.md)
