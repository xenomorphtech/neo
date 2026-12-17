# What can be inverted from the target?

**Result.** For `8 ≤ R ≤ 16`, finding a preimage of the specified map is equivalent, up to a cheap bijective change of coordinates, to solving
`P_R(z) + z = y` for the padding permutation `P_R`. Knowing the padding block lets us invert `P_R`. It does not supply `z`. The proposed constant-work result applies to the **first compression given its output**. There is no resulting optimal cost curve for the two-compression map.

**Labels.** All indices, parameters, identities, counts, bounds and witness values here are **exact** unless marked **measured** or **heuristic**. A candidate count counts complete trials, not individual instructions. A bound on a full scan need not be attained before the first success.

## States and round counts

Use wordwise arithmetic modulo `q = 2^u`, default floor scaling. Write `s_i` for the state **entering** round `i` and use the executable definitions in `arx.F` and `arxw.ARX.compress`. The prose in `arx.py` omits the inner addition. The difference experiment in `WIDTH.md` cancels a common feedforward, which a single output does not.

```
s_0 = S1                       s_R = rounds(S1, t || C, R)
B_R(t) = z = S1 + s_R          P_R(z) = rounds(z, PAD, R)
H_R(z) = z + P_R(z)            F_R(t) = H_R(B_R(t))
```

With `z` supplied, `y' = z − S1`. With only `y`, the equation is `z = P_R^{-1}(y − z)`, a fixed-point problem. In particular `P_R^{-1}(y)` could satisfy it only if that inverse were zero. The same issue arises if the first addition is omitted.

## Two different inverses

Define `U(a,b,c) = Σ0(a) + Maj(a,b,c)` and `V(e,f,g) = Σ1(e) + Ch(e,f,g)`. From a post-state `(A,B,C',D,E,F,G,H)` and **known** round word `w_i`, compute

```
(a,b,c,e,f,g) = (B,C',D,F,G,H)
T_i = A − U(a,b,c)
d   = E − T_i
h   = T_i − V(e,f,g) − K_i − w_i .
```

This is a two-sided inverse by substitution. Consequently rounds 8 through 15 compose to a public permutation, as does any prefix thereof. Every padding round is also a public permutation before feedforward.

When `w_i` is **unknown**, this step yields only the sum `h + w_i`. To separate them for the first eight rounds, write the entering state as

```
(a_i, a_{i−1}, a_{i−2}, a_{i−3}, e_i, e_{i−1}, e_{i−2}, e_{i−3}).
```

The nonpositive indices are supplied by `S1`. The key identity is

```
T_i = a_{i+1} − U(a_i,a_{i−1},a_{i−2})
    = e_{i+1} − a_{i−3}.
```

1. From `s_8` read `a_8,…,a_5` and `e_8,…,e_5`. For `i = 7,6,5,4`, compute `T_i` by the first line, then `a_{i−3} = e_{i+1} − T_i`. This recovers `a_4,…,a_1` in that order.
2. For `i = 0,1,2,3`, compute `T_i` by the first line and `e_{i+1} = a_{i−3} + T_i`. All histories are now known.
3. In particular `w_7 = T_7 − e_4 − V(e_7,e_6,e_5) − K_7` and `s_7 = (a_7,…,a_4,e_7,…,e_4)`. Repeat down to zero using `w_i = T_i − e_{i−3} − V(e_i,e_{i−1},e_{i−2}) − K_i` and the corresponding history window.

Each step is forced and the resulting histories realize every round equation, so every terminal state has exactly one preimage under `π: t ↦ s_8`. A purely local recursion without the history reconstruction would be underdetermined.

For `8 ≤ R ≤ 16`, `B_R^{-1}` subtracts `S1`, reverses `R−8` public rounds, then applies this inverse. With precomputed constants, charging each U or V call separately from exterior word additions/subtractions, the total is `R` calls each to U and V and `8 + 5(R−8) + 8·5 = 5R+8` exterior operations. This is constant work for fixed R in a word model. For `R < 8` the unseen suffix is arbitrary. For reachable `z`, the visible `a` history suffices, reconstructing any missing earlier `a` values by step 1 starting at `R−1` and stopping at 4. Computing all R values of T, reconstructing one history entry per step and recovering R message words costs R calls each to U and V and `8 + 5R` exterior operations including the initial subtraction. A separate forward check can reject unreachable targets. Each reachable `z` has `q^(8−R)` first-block preimages. At `R=0` the full output is the constant `4 S1`.

## The padding obstruction is observable

Here are collisions for `H_R` at width 3. Each digit is a word in state order.

| R | z | distinct z′ | H_R(z) = H_R(z′) |
|---:|---|---|---|
| 15 | 32677177 | 21644007 | 77117222 |
| 16 | 53726022 | 04744011 | 74502126 |

Both states in each pair are reachable by bijectivity of `B_R`. These witnesses disprove a universal permutation claim. They give no hardness lower bound and make no collision claim at width 32. More generally for `8 ≤ R ≤ 16`, any preimage of `H_R` converts to one of `F_R` by applying `B_R^{-1}`, and any preimage of `F_R` converts back by applying `B_R`. Beyond that interval an outer solution may have no inner preimage. For every R a valid upper bound is to test all `q^min(R,8)` visible inputs, fixing unused words arbitrarily. Each full test costs two R-round evaluations, two state additions and an equality check, with the fixed padding schedule reusable. This bound is for promised targets and carries no optimality claim.

## Schedule support and neutral words

Let `J = {0,…,7}`. Digits in the tables are sets of indices into `t`. A neutral word here is absent from the indicated schedule expression. It can still influence the incoming state. The entire second schedule is public. In the first block the longest public run is `8,…,15` (length 8).

```
D_i = {i}                                             for i in J
D_i = ∅                                               for 8 ≤ i ≤ 15
D_i = D_{i−16} ∪ D_{i−15} ∪ D_{i−7} ∪ D_{i−2}          for 16 ≤ i ≤ 63
```

| Round i | D_i | Neutral indices | Size of D_i |
|---:|:---|:---|---:|
| 0–7 | {i} | J except i | 1 |
| 8–15 | ∅ | 01234567 | 0 |
| 16 | 01 | 234567 | 2 |
| 17 | 12 | 034567 | 2 |
| 18 | 0123 | 4567 | 4 |
| 19 | 1234 | 0567 | 4 |
| 20 | 012345 | 67 | 6 |
| 21 | 123456 | 07 | 6 |
| 22–63 | 01234567 | ∅ | 8 |

For example `w_18` reads both `t_2, t_3` and `σ1(w_16)`. Round 22 has full support, and round 23 includes `D_7 ∪ D_16 ∪ D_21 = J`. The lag of 2 propagates these two full sets to the end. The JSON lists each index separately.

Union proves structural support and rules out omitted dependencies. Cancellation could in principle make an included variable inessential. For every default width from 3 through 32, `certify_support` proves the reverse inclusion by exhibiting changes of just one word for every claimed dependence. It takes the bitwise OR of differences over deterministic pairs. A set bit proves that the two corresponding outputs differ somewhere on that coordinate. The check requires a nonzero mask for each included word, and every bit set for rounds 16–24. It never infers independence from a failed search. The alternative rotation scaling was not tested.

## Two complete searches when z is supplied

### Guess original words

Let `I_R = ⋃_{16 ≤ i < R} D_i`. Guess all words in `I_R`, fill the rest temporarily with zeros and expand. Undo the rounds down through round 8 starting at `z − S1`, apply the history inverse, then compare the recovered words **at every guessed position**. Acceptance implies that all the round words used in reverse were correct for the recovered input. Conversely any preimage supplies an accepting guess. Testing the first matching candidate can return a different valid preimage.

For instance `w_16 = t_0 + σ0(t_1) + C_1 + σ1(C_6)`. Guessing just one endpoint of this pair leaves an unknown addend. A hypergraph vertex cover only hits each edge. To determine the entire schedule prefix from original coordinates alone the guess set must **contain** each edge. The union is minimal for this rule, by essential dependence. There is no new cover regime at 25.

### Guess expanded words

Guess `w_16,…,w_{R−1}` directly through `R=24`. Compare the corresponding re-expanded words after inversion. These are genuine independent coordinates. Given `C` and `w_16,…,w_23`, run

```
w_{i−16} = w_i − σ0(w_{i−15}) − w_{i−7} − σ1(w_{i−2}),   i = 23,…,16.
```

Every right-hand term is known by descending induction. Thus this eight-word change of variables is bijective, and every prefix of length m has exactly `q^(8−m)` completions. For larger R the window `w_8,…,w_23` determines the rest. This proves minimality of the number of different **complete suffix schedules** in a scan that separately considers every possible suffix. It does not bound methods that infer schedule information from the target or interleave guesses and state calculations.

### Counts

For each column the complete scan has `2^(g·u)` trials. Zero means one trial with an empty guess. The first two exponents require z. The last is the direct enumeration bound for y alone.

| R | I_R | g input | g expanded | g full scan |
|---:|:---|---:|---:|---:|
| 8–15 | ∅ | 0 | 0 | 8 |
| 16 | ∅ | 0 | 0 | 8 |
| 17 | 01 | 2 | 1 | 8 |
| 18 | 012 | 3 | 2 | 8 |
| 19 | 0123 | 4 | 3 | 8 |
| 20 | 01234 | 5 | 4 | 8 |
| 21 | 012345 | 6 | 5 | 8 |
| 22 | 0123456 | 7 | 6 | 8 |
| 23 | 01234567 | 8 | 7 | 8 |
| 24 | 01234567 | 8 | 8 | 8 |
| 25–64 | 01234567 | 8 | 8 | 8 |

In formulas, for `R > 16` the two conditional exponents are `min(8,R−15)` and `min(8,R−16)`. They reach 8 at R equal to 23 and 24 respectively. The inverse core still costs the round operations counted above. Original-word trials add `R−16` schedule steps and up to `g input` word comparisons. Expanded-word trials add `max(0,R−24)` suffix schedule steps, `g expanded` schedule steps to recheck and up to that many comparisons. Each schedule step has two small sigma evaluations and three modular additions. These counts use lazy schedules. The reference code computes all 64 words even for short prefixes. One can share the subtraction of S1 across trials.

For a uniform planted input, the rank of the planted guess in either fixed order is uniform on `1,…,N`, where `N = 2^(g·u)`. Its mean is `(N+1)/2`, an upper bound for the mean first-hit rank on these promised instances. Multiple accepted guesses can make the inequality strict. A full scan exponent is neither a measured mean nor an optimality theorem for `F_R`.

## Matching at the public interval

At `R=16` all `q^8` states after round 7 occur exactly once. With z supplied there is precisely **one** consistent state there, obtained by undoing the public interval. With y alone there are exactly `|H_16^{-1}(y)|`, by the same bijections. Moving the cut anywhere within the interval preserves those counts.

One can enumerate every middle state, propagate it through the public rounds, form z and test `P_16(z) = y − z`. That costs `q^8` trials for a full scan. Equivalently, the two lists indexed by z must agree **at the same z**. Joining `P_16(z_1)` to `y − z_2` with arbitrary indices gives exactly `q^8` value matches because both lists are permutations. Only diagonal matches solve the problem. Equal list sizes alone prove no lower bound. There are no independent halves of the unknown in this split.

### What partial bits are determined?

Count fixed bit positions that are functions of the given variables for **every** assignment. A bit that happens to be constant on one particular fiber is a different criterion. Let S be the k guessed original indices. The following counts apply at all certified widths for `i=16,…,24`.

| Object being predicted | Condition | Bits if true | Bits otherwise |
|---|---|---:|---:|
| Schedule word | D_i ⊆ S | u | 0 |
| Forward round, independent known entering state | D_i ⊆ S | 8u | 6u |
| Inverse round, independent known exiting state | D_i ⊆ S | 8u | 7u |
| Actual forward state from S1 after round i | k = 8 | 8u | 0 |

The best choice of S for a single isolated step can cover `D_i` precisely when k reaches the threshold in this table.

| i | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Minimum k for all schedule bits | 2 | 2 | 4 | 4 | 6 | 6 | 8 | 8 | 8 |

For fixed k there are `binom(8−|D_i|, k−|D_i|)` covering subsets (zero for a negative lower index). For instance, at 16, guessing indices 0 and 1 suffices while 0 and 2 do not. A known forward boundary supplies six shifted words. To show no further universally determined positions, choose an entering state with `a,…,g=0` and `h=−K_i`, giving `A=E=w_i`. In reverse only h depends on the schedule. Choose a post-state with `B,C',D,F,G,H=0` and `A=K_i−1`, giving `h=−1−w_i`, the bitwise complement. The schedule witnesses therefore apply to both directions. For the actual forward trajectory, `certify_support` separately witnesses each of the `8u` output bits changing for each single omitted input index, using the reference rounds. No independence assumption is involved. None of these position counts rules out matching on a relation between bits or words.

## Reproducible small checks

From the repository root, run

```sh
/home/sdancer/neo/.venv/bin/python -B invert.py > results/cost_curve.json
```

The checks use `ARX.rounds` and `ARX.compress` with scalar words or arrays of independent words. In particular `compress_batch` in the supplied module returns the round state without adding the input, so it is not used as a compression oracle. The supplied full self-test includes a large exhaustive pass and was skipped. The smaller checks include parity with `arx.F` at width 32, both inverse procedures on a planted guess at every R from 0 through 64 for widths 3, 4 and 32, and verification of both preimages in each collision. The support checks use 128 single-word differences per index at each width, except for 2,048 at width 10, where some bits change less often. These are witness counts, with no statistical extrapolation.

**Exact design.** Each row uses 50 independent pseudorandom inputs from seed `913 + 100u + R`. The search cap is 4,096 candidates, in lexicographic order. The forward search shares one batch across targets in a row. A separate positive control drawn from the scan range checks that the search can find and verify an answer. The two conditional methods each receive the true intermediate state, evaluate a batch per target and verify any hit through both compressions. Tests with the correct guess supplied separately do not count as search successes.

**Measured.** In each row the y-only search found 0/50 within its 4,096 input tests. The shortcut `P_R^{-1}(y)` also passed 0/50 outer checks in each row. This is a falsification of the shortcut on these instances, not evidence of a particular lower bound. Both conditional methods passed all 50 supplied-guess checks in every row.

The table gives measured successes out of 50, actual guesses evaluated per target (including parallel work past a hit), and the sum of the one-based first-hit ranks **over successes only**. A dash indicates no hits. The JSON gives every rank, with null for a capped miss, and the separately computed rank of the planted tuple. The latter is an upper bound on the first-hit rank, even when the search was stopped early.

| u | R | Input hits | Evaluated | Rank sum | Expanded hits | Evaluated | Rank sum |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 15 | 50 | 1 | 50 | 50 | 1 | 50 |
| 3 | 16 | 50 | 1 | 50 | 50 | 1 | 50 |
| 3 | 17 | 50 | 64 | 1371 | 50 | 8 | 163 |
| 3 | 18 | 50 | 512 | 9570 | 50 | 64 | 1322 |
| 3 | 20 | 13 | 4096 | 25025 | 50 | 4096 | 81788 |
| 3 | 24 | 0 | 4096 | — | 0 | 4096 | — |
| 4 | 15 | 50 | 1 | 50 | 50 | 1 | 50 |
| 4 | 16 | 50 | 1 | 50 | 50 | 1 | 50 |
| 4 | 17 | 50 | 256 | 5374 | 50 | 16 | 361 |
| 4 | 18 | 50 | 4096 | 77805 | 50 | 256 | 5506 |
| 4 | 20 | 0 | 4096 | — | 6 | 4096 | 11734 |
| 4 | 24 | 0 | 4096 | — | 0 | 4096 | — |

All completed conditional scans agree with the count formulas. The measured rates do not establish the proposed cost for `F_R`. That procedure has no step for obtaining z. For example, at width 4 and R equal to 24 even the conditional scans have an exact full size of `2^32` each, outside this small-check design.
