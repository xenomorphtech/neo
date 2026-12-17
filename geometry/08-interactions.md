# 8. What can be hidden in a collective relationship?

Take independent fair bits. A predictor can compute any function of a fixed set of visible coordinates. It may know the target rule perfectly. Its score counts correct answers over the entire cube.

**A complete characterization.** A Boolean target for which no proper subset permits better than half accuracy must be parity or its complement. So the strongest possible form of this collective effect is affine over the binary field. A slightly weaker visibility condition admits genuinely nonlinear examples.

## Why the characterization holds

If a parity coordinate is missing, pair each input with the input obtained by flipping that coordinate. The two predictions agree and the two labels differ. Exactly one prediction is correct per pair. The same pairing within any event determined by the other bits gives equal counts of the two labels. Empty events have zero counts on both sides.

Conversely, fix one hidden coordinate. A predictor can fill it with zero and evaluate the actual target. This predictor is right on at least one endpoint of every edge parallel to the hidden coordinate. If even one such edge has equal labels, the predictor is right on both endpoints of that edge and beats chance. Hence the target must change on every edge, in every direction. Its XOR with parity is then unchanged by each flip. Connecting any two vertices by flips shows that this XOR is constant.

The statement holds for every finite index set. When the set is empty the two constant functions are the only possibilities. No conditional claim on a missing coordinate is then required.

## A nonlinear example with an exact threshold

Take n ordinary bits and two further bits u and v. Define

$$
F(x,u,v)=\operatorname{parity}(x)\oplus(u\land v).
$$

At fixed x the outputs for 00, 01 and 10 agree. The 11 output differs, violating the affine relation on the square.

| Information supplied | Prediction guarantee |
|---|---|
| Any fixed set of fewer than n bits | Every predictor gets exactly half right. |
| All n ordinary bits | Predicting their parity gets three quarters right. |
| All n + 2 bits | Evaluating F gives every answer. |

The first row follows because one ordinary bit must be missing. The second follows because the hidden AND is zero on three of its four inputs, making parity optimal for that observation. The kernel checks the three-quarter score directly. At n = 3 this gives a nonlinear five-bit rule invisible to every two-bit predictor. The threshold concerns which coordinates are visible. It holds even when the rule is known in advance.

[Section 12](12-queries.md) treats adaptive decisions. For background on the uniform Boolean cube and parity, see Ryan O'Donnell's [Analysis of Boolean Functions](https://arxiv.org/abs/2105.10386).

[Lean proofs](../Neo/Geometry/Interactions.lean) include `conditional_balance`, `proper_half`, `only_parity`, `mixed_curvature`, `mixed_half`, `left_supported` and `mixed_three_fourths`.

## 8.1. What if each predictor can barely beat chance?

Suppose an observer sees every input coordinate except i. Let $a_i$ be the optimal accuracy minus one half under the uniform distribution. Let δ be the smaller of the two fractions of inputs where the target differs from parity and where it differs from the complement of parity. Then

$$
\max_i a_i ≤ δ ≤ \sum_i a_i, \qquad 2δ(1-δ) ≤ \sum_i a_i.
$$

The maximum is for positive dimension. The second inequality can improve the first upper bound substantially. The proofs use integer counts throughout.

**Where the advantage comes from.** Pair each input with the one differing at i. The best predictor can fill in zero for the missing bit and evaluate the target. It wins both endpoints on edges where the labels agree, and one endpoint where they differ. The number of agreeing undirected edges is exactly the excess correct count over chance.

**Why a global conclusion follows.** Form the residual by taking the XOR of the target with parity. An edge where the target agrees is an edge where the residual changes. For two independent uniform vertices, follow a path flipping the coordinates in which the vertices differ. If the residuals disagree at the endpoints, at least one step changed the residual. Averaging over starting points and displacements gives a bound of $\sum_i a_i$ on the probability of unequal endpoint labels. That probability is exactly $2δ(1-δ)$. Since δ is at most one half, this also bounds δ from above. In the reverse direction, changing a parity labeling on a fraction δ of inputs can improve a fixed predictor's accuracy by at most δ.

**Example.** On ten fair bits there are 1,024 inputs. If every optimal predictor omitting one coordinate gets at most 51% correct, each can gain at most ten correct inputs over 512. The quadratic bound limits the distance from one parity labeling to 52 inputs, about 5.08%. With only six bits the same 51% cap already forces exact parity or its complement, since one extra correct answer would give 33/64.

This implication requires upper bounds on the best achievable accuracies, or the exact paired label counts. Low scores from a few fitted models provide no such upper bound. It also depends on the uniform input law.

[Lean proofs](../Neo/Geometry/Stability.lean) include `guess_supported`, `optimal_cap`, `guess_score`, `path_bound`, `mean_bound`, `product_bound`, `near_parity` and `reverse_bound`. The counting argument is related to the [Boolean cube Poincaré inequality in O'Donnell, Chapter 2](https://arxiv.org/pdf/2105.10386#page=52).

[Overview](../information-and-geometry.md)
