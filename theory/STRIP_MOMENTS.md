# Sharp graph cost from a collision tail

**Theorem.** In the [adaptive strip model](ADAPTIVE_STRIP.md), suppose a common measurement law gives, at each initial label and in both orientations,

    mean c ≤ H,               |{z : c(z)>H}| ≤ H q^.94,                (1)

where c is the output collision probability multiplied by the initial axis size q. H is fixed. Then for the prescribed initial correction, independently scaled atoms and optional deletion of later zero atoms,

    inf W = Θ_H(d²μ + L₀² q^(p/x)),                 W ≳_H d^p,

where μ is the initial overlap, L₀ the initial label count, p the Walsh exponent and x=2−p. No agreement bound is needed. Under fixed agreement J with d≥q, the uniform law gives the mean bound automatically. The count condition still needs proof or verification for any application.

The earlier proof loses an arbitrarily small power because a strip mean can grow by a constant factor with each restriction. We test a different moment for each possible stopping time. High moments can afford this growth on a small part of the strip. The rest has a small mean after its own axis is restricted. The separation is made at the parent of that restriction, so it also works for columns chosen using the preceding child.

For example, take a single label with all binary alternating matrices in dimension n, q=2^n, under the uniform law. At each nonzero z the output is uniform on its orthogonal hyperplane. Indeed in a basis with z first, the off-diagonal entries of the first column are free and the diagonal is zero, with the dual basis on outputs. Hence c=2 off zero, c(0)=q, and (1) holds with H=3. The nonzero squared signs form a diagonal of ones. Deleting any two strips of sublinear cardinality and masking a product of vanishing-density sets leaves q−o(q) energy. This separates the hypotheses from a sublinear core bound. The [structured exception theorem](MASKED_PROBE.md) also treats alternating constraints.

## 1. Setup and constants

Use [Adaptive strip §§1–4](ADAPTIVE_STRIP.md) with the [collision run budget](COLLISION_RUNS.md#3-using-a-finite-number-of-principal-steps). Write D=(q/Λ)^(1/x), r_i=t_i/x, and N=⌈log₄ log₂ D⌉+3. We argue under W/L₀²<c₀D^p. Our aim is a **single** run bound through N steps on the branch requiring that many steps. The pointwise run lemma works with c≤H_* outside a sufficiently small fixed fraction ρ at each run entry. Take H_*=10(H+2) and choose ρ as in [Collision runs §§1–2](COLLISION_RUNS.md#1-counting-levels-of-the-running-maximum). The first step already leaves this cap outside a polynomially small fraction by (1) and the original exceptional indicator test on B. The opposite A probes retain their old cap by monotonicity.

Fix C≥2 large enough for the pointwise run bound, the smoothed mean multiplier, and their product in a single interval, increasing it to cover a final run as needed. All multiplicative factors for a nonnegative test over j intervals are then at most C^(j+1). Choose an integer M so large that for every i≥2,

    8 C^(4i+10) 2^(−Mi) < ρ/4.                                      (2)

The additive errors in (2) of Adaptive strip use a common allowance exp(O((log log q)²)) for the test count and partition factors. Call an error negligible here if it decays faster than every inverse power of log q. In particular q^(−c r_N/N) times any fixed power of the allowance is negligible for fixed c>0, since r_N≥.489^N. The additional O(N) tests at each parent fit the allowance. A constant to the power O(N) costs only a power of log q.

## 2. The horizon and the first two factors

For each horizon i=2,…,N put

    m_i = Mi,                  θ_i = .001 r_i / m_i.

There is a fixed η in (0,.0006) such that on a path with F₁,F₂≤q^η reaching step i, both factors satisfy

    F₁,F₂ ≲ q^(θ_i/8).                                                (3)

Here F₁,F₂ are the new size factors just after their respective steps. Indeed G_i≤q³ for large q by the terminal label bound L≤√W and both sizes ≤q. At the next principal parent G_{k+1}≳F_k for k=1,2, allowing the bounded run. At i=3 both factors are still present on the alternating prefix. Since G_{j+1}≥G_j⁴, for i≥3 both first factors are O(q^(3/4^(i−3))). For large i this exponent is below .489^i/(8000Mi). The ratio of 4^i .489^i/i at successive indices exceeds 1.3 for i≥2. Choose η below the finitely many earlier thresholds, including i=2. The same argument applies up to a first failed entry using the estimates through its crossing step.

If F₁ or F₂ exceeds q^η, or step two is a repeat, use the finite-prefix argument of Adaptive strip. The surplus then forces G>q³ in a fixed number of steps depending on η, by the fourth-power growth and the repeat gain. Use the finite-prefix constants for that many steps. All tests through the branch decision are available with the old constants, taking their union when needed. Fix the common Λ, proxy scaling and c₀ after these choices. This order avoids making M depend on the potentially much larger constants of the finite branch.

On the remaining branch, stop the detailed partition analysis after the first shortcut at step s (a repeat or a new factor at least D^(.20 t_s)). The direct indicator estimates apply thereafter. There are fewer than 2s+6 steps in total if the entry conditions hold that far. Indeed G_{s+1}≥q^(.08 r_s) for large q by the repeat gain or the new factor, and .08·4^(s+5)·.489^s>3. This bound also applies up to any first failure. Thus an exceptional density exponentially small in s with a sufficiently large constant in the exponent suffices at a shortcut.

## 3. Two score lists

Use full squared signs R for the following strip tests. They dominate the needed nonzero sums. Rounding M as in Adaptive strip adds at most q^−3 per probe and is immaterial here. On either strip let z index its members and w the opposite probes. Denote its rows in this orientation by R_z(w).

* For the top B strip of size at most ⌈q^.22⌉ at the first parent, take p_z to be the mean of R_z on the current A. Then Σ p_z=O_H(1) by the original total and the bounded first run. On A the sum of these rows is ≤H outside a fraction O(q^−.06).
* For the adaptive A strip P at the second parent, take p_z to be the mean of R_z on the current B **with originally exceptional B probes counted as zero**. Take all originally ordinary B probes here, including any active ones. Again Σ p_z≤H. The sum over P is ≤H outside a fraction ≲ q^(.47−r₁) by the first indicator test and the bounded run.

Both lists are available before restricting their own axis. In particular the second list uses the realized first restriction. For each horizon i split each list into a head p_z≥q^−θ_i and the remaining tail. Only surviving active members are kept in later tests. At a shortcut step include any new releases in the tests for this step. Deletions of members only decrease nonnegative sums.

## 4. Head moments and tail means

Fix i before executing the tests. The estimates below are required only if the path actually reaches i without an earlier shortcut.

**Head.** There are O_H(q^θ_i) members. Let f be the sum of their full rows on the opposite axis. The initial mean of f^m_i at list creation is at most

    H^m_i + O_H(1)^m_i q^(.001 r_i) times the exceptional fraction.

The second term is negligible in both cases by §3. Each row restricted to a subspace has nonnegative normalized Fourier coefficients summing to one, since it is the transform of a difference law. Consequently the Fourier absolute sum of f^m_i is at most (head count)^m_i by convolution. This holds for any later surviving subset. Test this power at every opposite restriction through i. The total additive error is negligible since r_j≥r_i for j≤i and .001r_i<r_i. On its own axis the strip only shrinks. At entry i the fraction with f>2(H+1) is at most

    2 C^(i+1) 2^(−Mi) + negligible,                                  (4)

by Markov. The tests were made for all candidate horizons, without conditioning the history on reaching one of them.

**Tail.** At the strip's own first restriction k=1 or 2, test p restricted to the tail and extended by zero elsewhere. Its Fourier absolute sum is bounded by its counting Euclidean norm, O_H(q^(−θ_i/2)), using Σp_z=O_H(1). The parent axis still has size Ω(q). Multiplying the new mean estimate by the child size bounds the total surviving score by

    ≲ F_k (q^(r_k−1) + q^(−θ_i/2)).

This is negligible by (3). For the second strip restore the omitted probes. Their mean contribution is at most their fraction times the surviving P count, hence

    ≲ q^(.47−r₁) F₂ q^.0185 ≲ q^(.47−r₁+.0006+.0185),

also negligible. This restoration uses the tested count of the whole P. The scores themselves need no Fourier estimate on the ordinary-probe mask.

From now on test the full sum of surviving active tail rows at every opposite restriction through i. Its Fourier norm is at most the active count. The count and release bounds of Adaptive strip give negligible additive errors, including on a first repeat. The factors C^(i+1) preserve negligibility. Thus the fraction where this sum exceeds one is negligible.

## 5. Closing the induction

Use the active counts, core mass recurrence and ranked releases of [Adaptive strip §4](ADAPTIVE_STRIP.md#4-completing-the-small-branch). Their hypotheses on the strip means hold with at most O(C^(i+1)) growth, by the full strip tests there, including the original adaptive mean estimate. Such a factor is absorbed in the allowance in every ranked score and release estimate. The strict early margins and the late restart argument give negligible exceptional densities for the core, the active probe sets and zero. The original core contributes at most H+1 and the released pieces together at most one outside those exceptions.

At entry i, each orientation sees just one opposite strip. Adding (4) and the tail bound gives c≤H_* outside at most 4 C^(i+1) 2^(−Mi) plus negligible density. This is within ρ by (2). At a shortcut keep the new releases active for this estimate. For all later steps use the indicator of c>H_* on the current axis. It can only shrink on unchanged probes. Its additive errors are negligible by the [direct shortcut estimate](SCATTERED_ENERGY.md#1-path-estimates). The old density is multiplied by at most C^(2s+7) through the remaining steps by §2, still within ρ by (2). This proves nonfailure on the selected path with one fixed pointwise cap.

The budget excludes termination and forces a size above q by N. This contradiction gives the continuation lower bound. The initial charge and [fixed-q upper construction](BLOCK_ENERGY.md#3-transfer-at-fixed-q) give the stated order. Splitting at q=d^x and using μ≥1/q yields the d bound.

## Verification and scope

[Exact checks](../experiments/strip_moments.py) cover the horizon margins and 35,912 finite moment tests with adaptive columns. [Lean](../Neo/StripMoments.lean) checks the entry moment inequality, error accumulation, exponential comparison and growth margin. The full asymptotic graph theorem is a paper proof. The exponent .94 is sufficient. The [cone compression](CONE_CHAIN.md) rules out 95/96 in its place. The [collision-tail bounds](TAIL_WINDOW.md) strengthen both endpoints. The optimal threshold and the implication from fixed agreement alone are open. No priority claim is made.
