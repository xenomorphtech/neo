# 11. How does composing simple operations change complexity?

Allow constants and individual input reads at depth zero. A gate can compute any Boolean function of two previous outputs. Independent operations run in parallel. The cost is the longest chain of gates needed for one output. The formal model uses formula trees and allows repeated inputs.

**Composition law.** Substituting a formula of depth at most k at each input of a depth-d formula gives a formula of depth at most d + k. Its value equals the result of evaluating the inner formulas and then the outer one. The depth bound describes one implementation. Algebraic simplification may reduce it, as in the identity $T ∘ T$ from [Section 6](06-coordinates.md).

## How far can one output depend on the inputs?

A depth-d formula mentions at most $2^d$ distinct input coordinates. This follows by taking the union of the two children's input sets at each gate. Changing an unmentioned coordinate cannot affect the output. If every coordinate changes the answer somewhere, exact computation requires $n ≤ 2^d$.

The bound is tight for both parity and conjunction. Split the input set between two subtrees, each with room for at most $2^{d-1}$ inputs, and combine the results. The same construction works for any associative commutative two-input operation with an identity. The proof handles arbitrary finite sizes, including the empty set.

For n ≥ 1 the minimum depth for either task is the ceiling of the base-two logarithm of n. Theorems `parity_depth` and `and_depth` state the equivalent integer condition directly.

## What changes if approximate answers count?

Assume independent fair bits and $2^d < n$.

| Task | Best accuracy through depth d | Reason |
|---|---:|---|
| Parity | $1/2$ | The formula leaves an input unread. Flipping it reverses the label. |
| AND of all n bits | $1-2^{-n}$ | Constant false misses the one all-true input. Exact computation is impossible. |

For eight inputs at depth two the two values are 128/256 and 255/256. At depth three both are exact. This difference comes from both dependence and the label distribution. Always predicting the majority label is already good for AND. The experiment does not rank all nonlinear functions as easier to approximate.

The [nonlinear rule in Section 8](08-interactions.md) also stays at chance whenever $2^d < n$, where n counts its ordinary bits. It has two additional controls. [Section 12](12-queries.md) compares the depth model with sequential reads.

[Lean proofs](../Neo/Geometry/Formulas.lean) include `plug_eval`, `plug_depth`, `size_bound`, `balanced_fold`, `depth_needed`, `shallow_parity`, `shallow_mixed` and `constant_misses_one`. The last row of the table combines exact impossibility with the exhibited one-error formula.

For background on formula trees and balancing see [William Hoza's notes on formula lower bounds](https://williamhoza.com/teaching/autumn2024-circuit-complexity/formula-lower-bounds.pdf). We allow arbitrary binary gates, including XOR. The theorems here measure depth and do not give general lower bounds on program runtime.


## 11.1. Matching the two budgets for the mixed feature

For the nonlinear feature from [Section 8](08-interactions.md), the optimum at depth d equals the optimum with a hard cap of $2^d$ adaptive reads. The corresponding correct fractions are one half below n, three quarters from n through n + 1, and one at n + 2 or above. Here the number compared with those thresholds is $2^d$.

The upper bound follows by reading every coordinate mentioned by a formula and then evaluating it. This simulation works for any target. The reverse construction uses the specific structure of this feature. At the middle level, compute parity of the n ordinary bits. At the top level build a balanced XOR tree with two sibling leaves reserved for the controls. Combine those two with AND instead of XOR. There is no extra depth cost for this gate. Hence exact computation is possible at depth d precisely when $n+2 ≤ 2^d$.

For six ordinary bits and two controls, a depth-two formula gets at most 50%, and depth three reaches 100%. The 75% level is available with six or seven sequential reads but is skipped by the sequence of powers of two.

[Lean proofs of the matching bounds](../Neo/Geometry/Budgets.lean) are `to_tree`, `construct`, `mixed_depth` and `depth_frontier`.

[Overview](../information-and-geometry.md)
