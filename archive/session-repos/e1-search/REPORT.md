# Signed output offsets from one uniform state

The same input state enters both evaluations, so the wordwise feedforward cancels in the signed modular subtraction. Through the first differing schedule word, both copies have the same state. If that word is injected in the last evaluated round, its signed offset appears in output words a and e for every input state. The other six words have zero offset. Flipping the top bit makes the signed offset and the XOR difference equal to `80000000` in both affected words.

A and B permit a zero block mask as written. Their literal optimum is the all-zero offset with probability one at every round (exact). With a nonzero difference reaching the evaluated rounds, the last-word construction gives probability one for A through round 8 and for B and C through round 16 (exact). The same signed-output result holds when C uses only bit zero of each byte. [RESULTS.md](RESULTS.md) gives the active-mask scores and the bit-zero results, denoted C₀.

## Fixed input and model

The common base block has eight zero message words, a word containing the high padding bit, six zero words and a final length word of 256. This fixes the otherwise unspecified base block for all layouts. The expanded schedule was evaluated on both actual blocks, so its differences carry no probability cost over the input state. The later-round results are conditional on this base block. Sensitivity to other base blocks was outside this measurement.

Bytes are in big-endian word order, and bit zero is the least significant bit of a byte. For C the search uses all eight bits within all 64 positions. The position tables also report the bit-zero restriction, which covers the explicit one-byte case in the brief.

The search uses the XOR transition rules in `charsearch.py`. For each pairwise addition it enforces the low-bit parity and the forced carry relation when the preceding two input bits and the output difference bit agree. Every other non-top bit costs one bit of probability. Ch and Maj use their exact single-bit selector counts. The round constant occupies its own pairwise addition with a zero XOR offset. The round input difference begins at zero, and the search ranges over differences before any concrete starting state is requested from the solver.

An XOR characteristic typically permits several signed offsets. For the additions that produce the eight surviving words, a second count tracks both real carries. Each bit enumerates the four operand pairs, filters by the selected XOR difference and, when required, the sign of the differing output bit. The ratio of this count to the XOR-only count gives the local conditional factor for the chosen signed offset. A top-bit difference has the same modular value for either sign. The signed score multiplies these conditional factors by the XOR characteristic's transition fractions. It treats dependent operands and repeated uses of round values as independent local samples. Its positive scores are heuristic estimates for one characteristic. An output offset can receive probability from several characteristics.

The beam implementation is new. The checked-in transition reference supplies the rules and uses a constraint solver for its own search. The first pass uses a state beam of three and up to two choices per local stage. The wide pass uses a beam of twelve and up to four choices per stage on selected block pairs. It retains candidates by accrued cost and by accrued cost plus a lower bound on the next round. The A and B portfolios start from all single-bit masks and extend through signed input weight four in selected neighborhoods, with additional candidates that target cancellation at a direct schedule word. Signed output orientations are exhaustive at a local addition when at most four XOR bits are set. A bounded orientation beam handles larger masks. Neither the block search nor the characteristic beam certifies a global minimum.

## Exact checks and sampling

The bit-vector solver constrains the XOR differences at each modeled addition and selector and the signed modular differences at the output. The shared prefix is invertible, so the solver starts at the first differing schedule word and reverses the prefix to recover an input witness. The 20-second limit applies per check. The scalar reference verifies the output at the recovered state. The width-five calculation covers the full state domain by exact enumeration of equal-size classes.

At width five, the last-round-only pairs share an invertible prefix. A round can be inverted by recovering a, b, c, e, f and g from the shifted output registers, then recovering the two round sums, d and h. At the final round, the first sum is a bijective function of h with the other words fixed. The enumerator ranges over all `(a,b,c,d,t1)` combinations. Each represents exactly `2^15` states, one for each `(e,f,g)`. The resulting `2^40` states are all covered. For the high-bit difference, both the exact path probability and the signed-output probability are one. For the low-bit check, the exact path probability is `1/8` and the signed output still occurs with probability one. The local model assigns the low-bit characteristic probability `1/32` (heuristic).

Sampling calls the repository's compression on batches of unsigned 32-bit words. It counts the signed offset event and uses independent pseudorandom streams keyed by round and byte-bit coordinate. The round-by-round C winners have probability one. For the fixed pair active from round 4 at byte 13, bit 1, the round-5 output offset occurred 1,104 times (sampled). The characteristic model predicts about `9.54e-7` hits (heuristic). The Garwood interval estimates the mean of a Poisson count. The sampling count has a binomial law and its variance is zero when the event is deterministic.

A separate exact calculation covers the pairs with two active rounds. The first copy's state after the penultimate round is uniform by invertibility, and the second copy differs in the top bits of a and e. The last round's signed changes in the two sums then depend on disjoint triples `(e,f,g)` and `(a,b,c)`. The calculation enumerates the projections of the rotation XORs onto their affected bits. Each reference selector adds a top-bit change with probability one half, independently of the corresponding rotated word's bits. The two signed-sum distributions combine to give 256 equiprobable output offsets, including the offset chosen by the beam. The beam assigns that characteristic W=35 (heuristic). The true signed-output W is 8 for each of these fixed pairs (exact). The exact construction gives an upper bound of 8 on the optimal active output score at round 9 for A and round 17 for B and C. A separate check of the fixed round-4 top-bit pair finds a realizable characteristic at round 5 and an unrealizable beam characteristic at round 6 (exact solver results).

## Thresholds and controls

The threshold crossings in the active tables use the characteristic score. Over uniform 256-bit states, every positive exact probability is a multiple of `2^-256`. For every fixed block pair, at least one signed output offset has probability at least `2^-256`. Consequently the exact best-output score never exceeds 256. A heuristic score above that threshold quantifies the local product.

The controls replace Ch with the three-input XOR, replace S0 with the XOR of two identical two-bit rotations, and apply both changes together. The duplicate rotation gives zero. The deterministic paths already have the lowest possible score of zero, which forces ties in the controls. A selector change also changes which differences propagate to later rounds. The tables report the actual fitted scores.

The first heuristic crossing of 18.4 is round 9 for A and round 17 for B, C and C₀. The duplicate rotation lowers the active-path score from those rounds onward. The XOR selector alone raises the A score in every round from 9 through 24. For the selected fixed pairs with two active rounds, the exact modal score drops from 8 to 7 with the XOR selector, to 5 with the duplicate rotation and to 4 with both.

## Reproduction

Run from the repository root with the supplied interpreter. The default search pins itself to one logical CPU on systems exposing CPU affinity.

```sh
/home/sdancer/neo/.venv/bin/python -B run.py
```
