# The Walsh exponent from a collision tail

Use the [first restriction model](FIRST_RESTRICTION.md) and write c for the normalized collision rate, including the zero frequency. At every initial label in both orientations assume

    mean c ≤ H,                 |{z : c(z)>H}| ≤ H q^.94                 (1)

for one fixed H≥1. For every ε>0, with Walsh exponent p and x=2−p,

    W ≳_{H,ε} d²μ + L₀² q^(p/x−ε),             W ≳_{H,ε} d^(p−ε).

The initial correction is prescribed and later zero atoms can be deleted. The law used to test collisions must be common to the labels. The mean hypothesis follows for the uniform law from fixed agreement J and d≥q. The count hypothesis remains additional. The result allows Θ(q) nonzero energy on ordinary probes. It needs no sparse cover of that energy.

The [strip moment theorem](STRIP_MOMENTS.md) removes the exponent loss under precisely (1). The finite-prefix proof here supplies its core estimates.

The proof chooses a small set of columns **after observing the first restriction**. This gives a cheap test for the remaining column sums. The selected columns themselves are cheap in mean because almost all surviving rows already have bounded total energy. We use this argument only for a finite number of steps depending on ε.

## 1. Setup

Follow [Collision runs §§1–3](COLLISION_RUNS.md#1-counting-levels-of-the-running-maximum) through any fixed number N≥18 of principal steps, with the same run bounds, path budget, size factors F, width surplus G and shortcuts. Use q units r_j=t_j/x, so the scheduled sizes are comparable to q^r_j. Write ≲ allowing constants and fixed powers of log q in the exponent estimates. For the entry means themselves all bounds will be fixed constants. As there, a test of Fourier norm U on the restricted axis has new mean at most a fixed multiple of its old mean plus

    O(polylog(q) U G_j^−2 q^−r_j).                                    (2)

Include the indicator tests, dyadic partitions and full row tests of [Scattered energy](SCATTERED_ENERGY.md). Work with M equal to R off the two zero axes and zero on them, rounding nonzero-axis entries up to at least q^−4 as there. This keeps the row and column Fourier norms bounded and adds at most q^−2 in total. Always mark zero separately. Initially mark a probe exceptional if c>H. In the core, mark a probe when its original rectangle contributes more than H+1, and use the usual small allowances for later released rectangles. The original rectangle means the part left over from time zero, with any further removals below. Its bad indicator can only shrink on unchanged probes. For a nonzero unmarked probe the true c is bounded by H+3 plus the active strip contribution. Thus the fixed entry mean induction applies if these bad fractions are negligible and strip means are bounded.

Call the first restricted axis B. The prescriptions can be prepared for both orientations before sampling, since the tests for a drop depend on its parent. Work along the alternating prefix through the first repeat. The direct shortcut after a repeat or F_i≥q^(.20 r_i) up to the scheduled constant uses the truncated means of Collision runs. In particular we need the detailed argument only through a triggering step.

## 2. Keeping the first two entries under control

At the start activate the top ⌈q^.22⌉ nonzero B rows by full M sum, breaking ties arbitrarily. Their contribution on A has bounded initial mean by (1). It stays bounded through step one by deletion and bounded runs. At step one test their count and the original exceptional B indicator. The respective surviving counts divided by F₁ are ≲ q^.11 and ≲ q^.47. Both have negligible density since r₁>.48943. A retains its original exceptional density up to a constant. This proves the first entry bound.

Let E_j be the weighted core mass, dividing by both size factors, as in Scattered energy. At step one also test the remaining row sums. Their total is O(q) and each is O(q^.78) by ranking. Their Euclidean norm is O(q^.89). Thus E₀≲q and E₁≲q^.89 by (2). On an alternating second step the old A bad indicator for the core has count ≲ F₁ q^.89. It has negligible parent density by (1) and bounded runs. Its test adds o(1) since .445<r₂ and G₂ dominates F₁ up to constants. Test the surviving B strip sum on A with norm O(strip size). Its mean remains bounded since .11<r₂. On a repeat at step two use the B exceptional indicator again, with .47/2<r₂, and the active count test. This proves the second entry bound even before making any new column set active.

## 3. Choosing columns at the second parent

Suppose step two restricts A. Among surviving inactive B rows call those with original c≤H ordinary. Sum their M entries on each current A column, obtaining a function g. Its total is O(F₁ q^r₁). Take P to be the top ⌈q^.037⌉ nonzero columns of g, or all if fewer. Test the P indicator and g zeroed on P. The surviving count of P is ≲ F₂ q^.0185. The squared norm of the second test in counting measure is at most

    (Σ g)² / q^.037,

by ranking. Consequently the weighted mass from ordinary rows off P after step two is

    ≲ q^(r₁+r₂−1) + q^(r₁−.0185) ≲ q^.471.

Here we multiplied the restricted mean by q^r₂/F₁. The norm estimate uses Parseval and requires no Fourier information about P.

For the other inactive B rows test the sum of their full M rows on A. Its norm is ≲ F₁ q^.47 and its old total is O(q) by (1). The weighted mass after step two is ≲ q^r₂ + q^.47. All tests use the same parent and selection. For the dyadic partitions the removal of P may be made by splitting every second-step group into its intersections with P and its complement before testing. The old degree bounds on these subgroups remain valid.

**Small F₂.** If F₂≤q^.0006, activate the surviving P. On B, ordinary rows contribute at most H+1 each to this strip sum. Each exceptional row contributes at most the surviving count of P. Its overall mean is therefore at most

    H+1 + O(polylog(q) q^(.47+.0185+.0006−r₁)) = H+1+o(1).

The new active set has negligible density on A. Its removal leaves E₂≲q^.471. Future opposite restrictions test its full sum with cost bounded by a constant times its size. Neither this mean estimate nor the tail estimate asserts that the new strip is independent of B.

**Large F₂.** Otherwise keep P in the core. The usual product estimate gives E₂≲q^.5, since .89+r₂−1<.5. At step three on B use the original exceptional B indicator with surviving weighted count ≲ q^.47, so .235<r₃ suffices. A repeat on A instead uses the whole-axis square-root cost since r₂/2<r₃. After an alternating third step the product calculation gives

    E₃ ≲ q^max(1/3, .89+r₂−1, .5+r₃−r₁),

whose exponent is less than 2r₄. Thus step four also has negligible bad density error. From step five onward use direct truncated means. Indeed G₃≳F₂, G₅≳F₂^16 and 1.5·16·.0006>r₃/2−r₅. At step six 1.5·64·.0006>.06r₄, and the later comparisons only improve. This absorbs the square-root cost with the factor G^−3/2. Earlier repeats have their usual shortcut.

## 4. Completing the small branch

Until step 16 retain all active survivors. Their weighted counts at their own restrictions are bounded up to test factors by

    q^(.22/2^ceil(j/2)) for odd j,        q^(.037/2^ceil(j/2)) for even j.

Both exponents are below .34r_j. On the opposite side the mean estimates therefore propagate with fixed multipliers and vanishing additive errors. At the first repeat use only the count and mean tests as in Scattered energy.

For alternating steps take e₀=1, e₁=.89, e₂=.471. For 3≤j≤17 set, with P₀=P₁=1 and Fibonacci sums thereafter,

    e_j = max{1/P_j, max_{2≤k≤j} (e_{k−1}+r_k−r_{k−2})/P_{j−k}}.

The [backwards product argument](JOINT_PROBE.md#backwards-along-the-rectangles) gives E_j≲q^e_j, excluding fresh releases. Indeed the k=2 estimate uses the pre-removal E₁. For k≥3 both active strips have the required count bounds, so the ordinary background calculation applies. The [rational checks](../experiments/scattered_energy.py) give e_{j−1}<2r_j for 2≤j≤18 and e₁₇<.44r₁₆. This proves the indicator estimates, including a first repeat. At a step restricting an active axis, test its indicator separately. A run multiplies each old density by at most a fixed constant.

Start ranked releases at step 17, restarting the old partitions just after that step. The ratio r₁₇/r₁₆ is already in [.65,.71], and the two-step bounds at 17 follow directly from the recurrence. Thus [Scattered energy §§2–4](SCATTERED_ENERGY.md#2-shrinking-the-sets-and-releasing-rows) apply with the earlier restart, treating the release at 17 separately from E₁₇. As in Collision runs the ranked score sum can be any fixed constant. All constants are fixed for N steps. The label count after N such steps and terminal width give the claimed result by taking N sufficiently large for ε.

## Limits and checks

The adaptive strip has a bounded mean. The proof does not show that its light contribution vanishes uniformly through a growing number of restrictions. Its columns were chosen after seeing B, so the initial fixed-strip argument for that conclusion cannot simply be applied. The finite-prefix method alone therefore loses an exponent even under fixed agreements. Whether fixed agreements alone imply a useful collision tail remains open.

[Lean](../Neo/AdaptiveStrip.lean) checks the tail second moment, the strip mean inequality and the narrow exponent gap. The graph theorem is a paper proof. No priority claim is made.
