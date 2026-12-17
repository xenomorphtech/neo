# The collision-tail bound at equality

**Theorem.** Use the [binary graph model](TAIL_WINDOW.md) with equal initial axis sizes q, prescribed width-d initial correction, independent scaling and pruning of later zero atoms. Fix a common measurement law. At each initial label in both orientations let c be the output collision probability multiplied by q. Assume for fixed H

    mean c ≤ H,              |{z : c(z)>H}| ≤ H q^(2r₁).

Then with the Walsh parameters p, x=2−p and r₁=4−p/x,

    inf W = Θ_H(d²μ + L₀² q^(p/x)).

Together with the [counterexamples](TAIL_WINDOW.md#2-deterministic-counterexamples), this makes the set of guaranteed exponents in [0,1] exactly the **closed interval [0,2r₁]**.

At equality the first indicator need only leave a vanishing exceptional fraction. There is no prescribed rate. The resulting second size factor Y must itself tend to infinity. The important distinction in the proof is between errors paid by Y, which might grow arbitrarily slowly, and errors paid by a positive fraction of a scheduled exponent. Only the latter can freely absorb the number of tests.

## 1. Endpoint selection

We give the modifications to [Tail supremum](TAIL_SUPREMUM.md). Use the same units [v]=q^(v/1000000), R_j=1000000 r_j, W₀=4000000−R₁. Suppose along a sequence W/(L₀²[W₀])=ε→0. Terminal width forces q→∞. Use the stopped uniform history and Hölder selection of [Smoothed restriction](PROBE_REACH.md#the-stopped-history) and [First touches](FIRST_TOUCHES.md). Use q itself as the size reference, so a new size is F_i[R_i]. All constants for bounded runs in the first three steps are fixed independently of ε.

Assign the positive excess of each test, divided by its Fourier cost, a nonnegative weight in the mass proxy. Weights at each parent sum to at most one. Give a fixed positive share to the original exceptional indicator at step one and to the full sum test at step two below, in both possible orientations. For the step-one rank tests in §4 use a fixed share times

    w_k=1/((k+1)(k+2)),        k=0,1,… .

These sum to one by telescoping. Share the rest equally among the other tests at the parent. The reciprocal child count and size terms are always included without dilution. Conditional expectations of the weighted tests satisfy the same bound as a single test. Parent-dependent proxy losses are divided out **before** averaging. Thus on the selected history a fixed-share test costs at most a constant times the selected proxy, and the rank k tests cost O((k+1)²) times it. This selection also applies to terminal and failed-entry histories as in the preceding proofs.

For the first three principal steps the true mass proxy is at most Cε[R_j]⁻¹ times the inverse square of the width surplus factor, using actual parent sizes. Bounded runs cost fixed factors here. In particular F₁ and the first child count divided by [R₁] tend to infinity. The exceptional indicator has Fourier cost ≤√H [R₁]. Its new density is

    O_H(q^(2r₁−1) + ε) = o(1).                                      (1)

This gives the bounded run at the next entry. In the alternating prefix B,A,B the second parent width surplus factor dominates F₁ up to constants. Consequently

    Y=F₂ → ∞,                 F₁² ≤ Y

eventually. The second child count divided by [R₂] also tends to infinity. At the third parent the width surplus factor dominates Y. Both new factors there exceed Y² by factors tending to infinity. The A entry after step two uses the usual initial B strip mean and core indicator as in [Adaptive strip §2](ADAPTIVE_STRIP.md#2-keeping-the-first-two-entries-under-control). The B probes still have the fixed cap outside o(1) by (1) and bounded runs. None of these bounded-run arguments needs a rate in (1).

At step two test the sum of the full surviving B rows on A. Its old mean is O_H(1) by the original total and bounded A index, and its Fourier cost is at most the current B size by positivity. Multiplying the new mean by the new A size and dividing by the B size gives a bound

    O_H(Y [R₂−R₁]/F₁ + εY) = O_H(Y)                                 (2)

for the mean on B of the sum of **any** subset of surviving columns, including the adaptive strip P. This replaces the strict restoration estimate. The use of all B rows here removes dependence on an exceptional-density rate.

## 2. Finite branches

If the second step repeats B, its old exceptional indicator has density o(1) and costs at most the square root of the axis size. This fits R₂>R₁/2 with the width surplus absorbing the size factor. The other axis keeps its original cap off o(1). A repeat of A at step three similarly uses R₃>R₂/2. The repeat supplies a fixed power surplus, so [the direct shortcut](JOINT_PROBE.md#3-uniform-slack-and-the-easy-schedules) needs only a fixed number of subsequent steps.

For Y>[4331] use the [large branch](TAIL_WINDOW.md#when-the-second-size-is-large). The third B indicator error has strict slack since R₁/2−8662<R₃. Its old density is o(1). The fourth A test uses the product bound E₃≲[338000] and the initial B strip sum. A fourth B repeat uses the whole-axis estimate. Direct tests suffice thereafter. In these finite branches a bounded mean outside an o(1) fraction propagates via the truncated means of [Collision runs](COLLISION_RUNS.md#closing-the-finite-prefix). If the fraction has no specified rate, it suffices to take the truncation level tending to infinity slowly enough. More explicitly, if the current excluded fraction is bounded by η=o(1), use min(log q,1/√η) with the usual infinite convention. The excluded part adds o(1) to its truncated mean, and the next excluded fraction is O(1/truncation) by Markov. The bounds can be chosen recursively before selection using (1), ε and the fixed power error bounds. Equivalently use a constant cap covering all but a sufficiently small fixed fraction in a fixed finite direct suffix.

For [225]≤Y≤[4331] use the [large-surplus certificate](TAIL_SUPREMUM.md#1-reduction-to-a-small-positive-size-surplus) unchanged. The first factor already satisfies F₁≤√Y. Use the exceptional-row test of Tail window (4) here, with the count bound O(F₁[R₁]) from the entire B size. The saving from G₂⁻² remains, giving h=u−2f as in the certificate. The initial A exceptional exponent saving exceeds 21114. The first B saving was used only to obtain bounded runs through step three. The third B core test re-establishes a power saving independently of (1). Thus (1) suffices for this finite branch too.

## 3. The growing horizon and the run charges

It remains to treat 1<Y<[225]. Set [l]=Y exactly. Then l may tend to zero but l log q→∞. Use the coefficients a_n,A_n,b_n,D_n,p_n and the recurrence G_n,Λ_n,z_n of [Tail supremum §2](TAIL_SUPREMUM.md#2-paying-for-a-variable-number-of-intervals). In particular

    a_n=.03n²,     A_n=Σ_{i≤n} a_i,    b_n=1.05+A_n,
    D_n=Σ_{i≤n} b_i,      p_n=a_n+b_n,            j=n+3.

Let N be its first terminal contradiction index. By Λ_n≥4^(n−2) for n≥24 we have N≤log₄ log q+O(1), since log Y≥1 eventually. Thus

    R_{N+3} log q ≥ c (.55)^N log q ≥ c′(log q)^κ,    κ=1+log₄(.55)>0.

Call a factor allowable if bounded by exp(O((1+log log q)^C)) for a fixed C. Such factors cost less than any fixed positive fraction of R_{N+3} in exponent. They need not be small compared with Y.

At interval n replace the actual A,B probe caps by

    J_n=(n+1)^6(1+log Y)²,      U_n=Y^a_n/J_n,     V_n=Y^b_n/J_n.      (3)

Both tend to infinity uniformly in n. Require the above-cap fractions to be o(Y^(−b_n)) and o(Y^(−a_n)) respectively. On an A drop use the first-touch threshold equal to the entry input count divided by U_n J_n, and on B exchange U_n and V_n. The run indices are at most 64V_n,64U_n. Indeed before a first crossing there are only O(1+p_n log Y) strict drops including the crossing by doubling. Summing ignored first touches and pulling back to surviving inputs costs O((1+p_n log Y)/J_n)=o(1) uniformly. The initially bad fraction there is o(1). The [untouched mass argument](FIRST_TOUCHES.md#1-first-touches-and-width) now applies unchanged.

For both width and mass the proxy loss is at most a fixed constant times

    U_n V_n J_n = Y^p_n/J_n ≤ Y^p_n.

In particular no factor depending on log q is needed here. The selected reciprocal size and child count terms obey the actual bound Cε[−R_j−2g]Y^(3p_n) with g the width surplus exponent at entry. The run indices are ≤Y^b_n,Y^a_n eventually. Thus (1) of Tail supremum applies with **no accumulated rounding or logarithmic loss**. At the fourth entry the surviving sizes have gains at least l and 2l, and labels at least 2l, by §1. For all subsequent entries the same surplus induction and terminal contradiction apply.

For test means the [single multiplier](RETAINED_CAPS.md#1-a-single-multiplier) is at most C V_n on A and C U_n on B, including the run. For sufficiently large q these are at most Y^b_n/2 and Y^a_n/2. These bounds also hold on the unchanged side. Keeping the factor 1/2 is useful for estimates uniform in the target number.

## 4. Two scales of error

We verify the entry hypotheses for all targets n≤N, with and without a direct shortcut. Until a direct shortcut carry the same nonnegative components as [Tail supremum §§3–5](TAIL_SUPREMUM.md#3-counts-and-core-energy-with-the-two-cap-losses). Assign the A active head and tail and the B active sum each a fixed fraction of its target cap. Use a constant allowance H+1 for the original core and allocate total allowance one over the released pieces, for example by weights 1/((i+1)(i+2)) for release i. These allocations fit since both caps diverge uniformly. At a direct shortcut take the union bound at each future target cap and carry the resulting whole indicators. Their multiplicative losses are the same, so below we count all n−1 intervals before the target, including intervals after a shortcut.

**A head.** Put t=(D_n+.55)l. Use the first 2^k ranked B rows with k=⌈2t log₂(q)/1000000⌉. The original active set has size ⌈[220000]⌉, so this cut fits by the strict bound in Tail supremum (2). At step one test counts and remaining normalized active scores for every dyadic cut with the weights of §1. At step two include all dyadic heads and all candidate orders up to the horizon bound, before Y is known. The new count is O((k+1)²[t]F₁). Use

    m=⌊D_n/a_n⌋+1 for n<24,        m=2(⌊D_n/a_n⌋+1) for n≥24.

The [moment checks](../experiments/tail_endpoint.py) give m(D_n+1.08)l<min(21114,R_j). For n≥24 use m≤.271n², D_n+1.08≤.0041n⁴ and l≤2000000/4^(n−2). The resulting bound 4000n⁶/4^(n−2) is below R_j/2 at n=24 and decreases faster thereafter. The remaining finite comparisons have strict margins. Since F₁≤√Y, raising the count to power m costs at most an allowable factor times [m(D_n+1.05)l]. This fits the initial A exceptional saving and every Fourier test of the power through the target. In particular the old moment is at most H^m plus a negligible error, and its subsequent additive errors retain a positive fraction of the scheduled exponent. Here and below errors with such slack may be multiplied by allowable factors.

By Markov the head contribution to the bad fraction divided by Y^(−b_n) is therefore bounded, apart from negligible errors, by

    2^(1−n) (C J_n)^m Y^(D_n−m a_n).                               (4)

For n<24 the exponent saving is at least .01. For n≥24 it is at least m a_n/2. Uniformly log(C J_n)=o(a_n log Y), so (4) tends to zero. Doubling the late moment avoids relying on a fixed rounding gap against a growing moment order.

**A tail.** The remaining active row sums divided by q have counting norm O(2^(−k/2)). Their surviving normalized sum is at most

    C (k+1)² F₁ ([R₁−1000000]+[−t]) ≤ C′(k+1)² Y^(−D_n−.05).

This estimate needs the rank weights. An unweighted list with a log q penalty would not suffice. The sum bounds the old mean up to a constant at the second parent. Use the full remaining sum at subsequent A restrictions. With the allotted multipliers, its contribution relative to Y^(−b_n) is at most

    C 2^(1−n) (k+1)² J_n Y^(−.05),

where we dropped the additional Y^(−a_n) saving. This tends uniformly to zero because k+1=O((n+1)^4(1+log Y)) and 2^(1−n)(n+1)^14 is bounded.

**B strip.** The full P sum has mean O(Y) by (2), and the step-three test preserves this up to a constant and a power-small error. Its relative contribution after all multipliers, divided by Y^(−a_n), is at most

    C 2^(1−n) J_n Y^(1+A_n−b_n) = C 2^(1−n) J_n Y^(−.05).

Again this is uniformly o(1). The two small-scale estimates use fixed constants, independent of N, for the initial means. In particular no factor depending on the number of released pieces enters these bounds.

## 5. Uniformity of the other estimates

Here are details justifying the use of the remaining estimates of [Tail supremum §§3–5](TAIL_SUPREMUM.md#3-counts-and-core-energy-with-the-two-cap-losses) with a growing N.

* **Number of tests.** There are O(log q) dyadic cuts at the first parent and polynomially many orders in 1+log log q at the second. After the second child Y is known. The past tests required for the realized Y were all included. If the size or label bound fails on another history, stop there, retaining the crossing step. It suffices to prepare tests through a deterministic upper bound log₄ log q+O(1) for N. The dyadic degree partitions have at most O(log q) children per group by rounding and polynomially bounded weights. There are O(N) release times. Every list length and inverse ordinary test share is therefore at most exp(O((1+log log q)²)). The fixed shares and first rank weights are treated separately in §§1 and 4.
* **Counts and products.** Use the frozen creation factors of Tail supremum. The index and mean multiplier bounds used in (3) and (4) there are valid with the same exponents by §3 here. Write B for one allowable factor covering test shares, degree rounding constants and partition counts. The two-step product and single-step inequalities have errors at most a fixed power of B. The backwards Fibonacci argument subtracts a common O(log B) from log masses, so between background restarts the log error is O(log B) by [Joint probe §4](JOINT_PROBE.md#backwards-along-the-rectangles). A background restart adds a previous log error with coefficient one. Even allowing O(N) successive restarts and summing partitions at each step costs only O(N log B) in log mass. The same bound covers iterative active counts. There is no need for a power saving in an individual group whose weighted count is below one.
* **Core savings.** At the second and third restrictions the initial A and B core errors have savings strictly greater than 1550 and 320 respectively as in Tail supremum, using F₁≤√Y and u=l. These numbers dominate D_n l and A_n l uniformly by the strict finite checks and the decreasing late envelopes. The third test uses the old core mass, independently of the rate in (1). At steps 4 through 17 use the checked gaps R_j−e_{j−1}/2>min(1550,.017R_{j−2}). Subsequently the old core has saving at least .05R_{j−2}. The active supports and zeros obey the same needed inequalities by the count bound. The allowance per release costs at most O((N+1)²) in the indicator counts.
* **Strip errors and releases.** The A head power errors are paid before Markov, so their allowable factors are absorbed by the moment margins in §4. Every other full strip sum after the prefix costs at most an allowable factor times [g+.34R_{j−2}]. Its additive error saves at least .11R_{j−2} up to that factor. The whole active means used for ranking have bounds O(Y^D_i) and O(Y^(1+A_i)) after i variable intervals, by (2), the bounded original A mean and the same multiplier estimates. The releases from step 17 therefore keep the margins of [Tail supremum §5](TAIL_SUPREMUM.md#5-long-prefixes-and-shortcuts). In particular the birth and next-step savings exceed .09R_i up to allowable factors, and the restart mass exponent .411R_i is strictly below .44R_i. Since the late cumulative costs are below .0001R_j, these gaps absorb the allowable factors.
* **Direct tests.** At a first repeat the difference between R_j and R_{j−1}/2 exceeds .05R_{j−1}≥.026R_{j−2}. After a shortcut the whole-indicator error saves at least (.45+.15−.045−.5)R_{j−2}=.055R_{j−2}. Both exceed .017R_{j−2}. Thus direct tests preserve the small relative errors in §4 even if the shortcut occurs long before the target.

For clarity, when propagating any of these additive density errors to target n, the total multipliers including the required final density divisor cost at most Y^D_n on A or Y^A_n on B. The checks just quoted pay these costs with a strict exponent gap, bounded below by a fixed positive multiple of R_{N+3}. All additional factors above, including powers arising from m=O((1+log log q)²), are allowable. The argument for the two exceptional small-scale means and the head moment in §4 keeps the actual factors 1/2 and the fixed threshold shares, so no allowable factor is charged against an arbitrarily slowly growing Y.

This proves the entry hypotheses uniformly through the first possible failure. Hence the label surplus reaches the contradiction at N. No sequence with ε→0 exists. The [prescribed initial charge and matching construction](BLOCK_ENERGY.md#3-transfer-at-fixed-q) complete the order estimate.

## Evidence and limits

The [endpoint certificate](../experiments/tail_endpoint.py) checks the modified moment orders and polynomial envelopes. The [strict-range certificate](../experiments/tail_supremum.py) supplies the schedule, core and large-surplus comparisons. [Lean](../Neo/TailEndpoint.lean) checks the rank-share sum, cap cancellation, first factor implication and moment slack algebra. Run `python3 theory/verify.py` for the integrated checks. The asymptotic endpoint argument and its dependencies are paper proofs. No external novelty or priority claim is made.

The [quantitative extension](TAIL_LOSS.md) shows that any multiplier tending to infinity can break the uniform order along a sequence, and gives a matching square-root loss there. The implication from fixed pair agreement alone remains open.
