# Sharp bounds on divergence lost by grouping

## Summary

Fix a likelihood-ratio interval and the total variation distances before and after grouping. The largest possible loss of a convex divergence equals the largest possible input divergence minus the smallest possible output divergence. The key step is a joint construction that attains both extrema with one deterministic map.

For the parity histogram in [D7.6](REPORT.md#d76--which-groupings-preserve-several-divergences-at-once), one grouping maximizes KL, squared Hellinger and all finite positive Rényi losses simultaneously. The conclusion holds even if only the **ending TV** and the ratio interval are fixed. With only the **change in TV** fixed, a different grouping loses about 2.27 times as much KL.

All claims concern finite probability laws. The optimization ranges over arbitrary finite alphabets and deterministic maps. There is no restriction to pairs, uniform reference laws or a fixed number of inputs. The result compares statistical distances, with no claim about system security.

## Setting and prior work

Let Q be positive on the working set, P a probability law and X = P/Q in [l,u] with 0 < l < 1 < u. Let Y be the conditional mean of X in each class, under Q. This is the grouped likelihood ratio. Write v = E|X−1|/2 and w = E|Y−1|/2. For a continuous convex generator φ with φ(1)=0, write D(X)=Eφ(X) and Δ = D(X)−D(Y). All expectations are under Q. Define

    V = (1−l)(u−1)/(u−l)
    A = φ(l)/(1−l) + φ(u)/(u−1).

Then 0 ≤ w ≤ v ≤ V. The upper bound V follows by putting the chord through the endpoints of |x−1| above that function and using EX = 1.

The individual upper endpoint is the bounded-ratio reverse Pinsker result of [Binette](https://arxiv.org/abs/1805.05135). The lower endpoint is the binary reduction in [Gilardoni's minimum-divergence problem](https://www.numdam.org/item/10.1016/j.crma.2006.10.027.pdf), here with the feasible interval restricted by the ratio bounds. [Sason](https://arxiv.org/abs/1911.02436) studies bounds on processing losses via changes in χ². The joint construction and application below are derived here. Priority for them has not been established.

## 1. Sharp upper bound at fixed v and w

For 0 < z ≤ V define

    I(z) = [z/(u−1), 1−z/(1−l)]
    F(z) = min over t in I(z) of
           t φ(1+z/t) + (1−t) φ(1−z/(1−t)).

Set F(0)=0. The sharp upper bound is

    Δ ≤ A v − F(w).

**Upper endpoint.** Interpolate φ linearly on [l,1] and [1,u]. The two chords bound φ from above. Both the expected surplus and deficit are v, so D(X) ≤ A v. A law supported on {l,1,u} attains this.

**Lower endpoint.** Divide the output into Y > 1 and its complement. For w > 0 these have probabilities t and 1−t, with means 1+w/t and 1−w/(1−t). They lie in [l,u] exactly when t is feasible. Jensen gives D(Y) ≥ F(w). A binary output attains it.

**Joint attainment.** Start with a minimizing output law. Within each output of ratio y, split its mass in either of two ways, each preserving its conditional mean.

1. Use endpoints of [l,1] or [1,u] on the side containing y. The two weights for endpoints a < b are (b−y)/(b−a) and (y−a)/(b−a). This preserves TV, so the resulting input has TV w.
2. Use endpoints l,u with the same weight formula. The resulting input has TV V.

Use the second split with fraction (v−w)/(V−w) in every class, and the first for the rest. If V=w use the first split alone. The input is supported on {l,1,u} and has TV v. Keep copies of equal ratios in different classes distinct. Mapping each copy to its original class is deterministic. There are at most six positive-mass input atoms after merging duplicates within classes. This also covers w=0 by starting with Y=1. Consequently the two endpoint bounds are simultaneously tight.

**Only ending TV fixed.** A ≥ 0 by convexity. Take v=V. This gives the sharp upper bound A V−F(w).

**Rényi.** For positive finite order a ≠ 1 use the convex generator φₐ(x)=(xᵃ−1)/(a−1). Rényi is the increasing function Tₐ(z)=log(1+(a−1)z)/(a−1) of the corresponding divergence. Its sharp loss is Tₐ(A v)−Tₐ(F(w)), with A,F computed for φₐ. Applying Tₐ to the difference would be incorrect.

## 2. If only the decrease δ = v−w is fixed

For the convex divergence itself the exact range is

    F(δ) ≤ Δ ≤ Aδ + max_{0≤w≤V−δ} [Aw−F(w)].

The upper bound follows by optimizing §1. Each endpoint is attained. Mixtures on disjoint alphabets that retain their component label give every intermediate loss with the same δ.

**Lower bound.** Within a class of mean y>1 clip X from above at c ≥ 1 until Z=min(X,c) has conditional mean 1. Such c exists by continuity, and c ≥ y. A supporting slope at c shows E[φ(X)−φ(Z) | class] ≥ φ(y)−φ(1). Indeed the removed mean is y−1 and the slope at c is at least the secant slope from 1 to y. When y equals the upper endpoint the class is constant and the same inequality holds directly. For y<1 clip from below with c ≤ y and reverse the slope comparison. For y=1 take Z=X.

In each class the smaller of the surplus and deficit is unchanged, and the larger shrinks to match it. Hence TV(Z)=δ by the cancellation identity in D7.5. Summing gives Δ ≥ D(Z) ≥ F(δ). Grouping a minimizing binary law of TV δ into one class gives equality. This proof is for convex scores. The nonlinear Rényi transform requires separate handling.

**Exact TV preservation can hide loss.** Take equal Q weights on the three ratios 1/2, 1 and 3/2. Merge the last two. TV remains 1/6, while every strictly convex score decreases by strict Jensen. Thus even a fixed bounded interval need not yield an upper bound tending to zero with δ.

## 3. Why the parity histogram is extremal

Write e=B/(2H), l=1/(1+e), u=2l, b=3l/2. The input puts reference mass e at u and the rest at l. The output puts 2e at b and the rest at l. Thus v=V and w=(1−2e)(1−l). The measured l exceeds 0.9. The output corresponds to the largest feasible t in I(w).

For a differentiable convex generator let T(x)=φ(x)+(1−x)φ′(x), its tangent evaluated at 1. The derivative of the binary objective with respect to t is T(1+w/t)−T(1−w/(1−t)). The objective is convex as a sum of perspectives. Hence T(b) ≤ T(l) certifies the right endpoint as a minimum. Equivalently, use the tangent at b to the right of 1 and the line joining (l,φ(l)) to (1,T(b)) to the left. This piecewise linear minorant touches both output values.

**Simultaneous certificate.** For all a>0 the generators above have φₐ″(x)=a x^(a−2), including KL at a=1 by continuity. Squared Hellinger is half the a=1/2 score. Therefore

    T(l)−T(b) = a ∫[l,b] (x−1)x^(a−2) dx
               ≥ a ∫[l,b] (x−1)x^(−2) dx
               = a [log(3/2) − 1/(3l)] > 0.

The inequality uses (x−1)(xᵃ−1) ≥ 0. The last sign follows from log(3/2) ≥ 2/5 (integrate 1/x using its midpoint tangent) and l ≥ 9/10. This proves the same optimizer works for the whole family. Requiring the ending TV is essential to this conclusion.

## 4. A counterexample at the same δ

Keep the parity interval and δ. Choose w′=(1−10⁻¹⁹)w, v′=w′+δ and t′=1−w′/(1−l). Apply the two splits in §1. The new v′ is slightly below V. This small change allows a much less divergent output.

| Quantity | KL loss in nats |
|---|---:|
| Parity | 6.344803660777 × 10⁻⁴⁰ |
| Alternative with w′=w/2 | 7.212995208215 × 10⁻⁴⁰ |
| Alternative with w′=(1−10⁻¹⁹)w | 1.442599041643 × 10⁻³⁹ |

The last value is within about 1.48 × 10⁻¹⁹ in relative terms of A V, an upper bound on any KL loss in this interval. It is a feasible witness, not a claim of an exact optimizer for fixed δ. The absolute values remain tiny.

## Verification boundary

* [Neo/LossBounds.lean](Neo/LossBounds.lean) proves the general affine certificate, the endpoint split identity, the KL upper bound for [l,2l] with 0.9 ≤ l < 1, and equality of that expression with the two histogram scores at the parity parameters. The connection to the counting law uses the histogram derivation in D7.6. The joint construction, clipping proof and simultaneous all-order extremality are paper arguments.
* Run `lake build neo` and `python3 experiments/loss_bounds.py`. The script uses exact rational masses for the construction. It checks 1,635 grouping comparisons and 231 endpoint constructions for Pearson χ². For this score F(w)=w²/[t(1−t)] at the feasible t nearest 1/2. It also evaluates the parity example with 150-digit decimal arithmetic and checks alternative outputs at selected orders. Finite checks do not establish the continuous optimization.
