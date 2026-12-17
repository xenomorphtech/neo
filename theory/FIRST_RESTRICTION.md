# A cost bound from the first restriction alone

Use the [independently scaled binary graph model](PROBE_BALANCE.md) with equal initial axis sizes q, the prescribed width-d correction, and optional pruning of subsequent zero atoms. Use a common probability law on the measurement indices. At each initial label, in each orientation, let

    c(z) = q Σ_y P_z(y)² = Σ_w R(z,w)

where P_z is the output law and R the squared sign expectation. Both sums include zero. Suppose the mean of c is bounded by a fixed H. For each fixed truncation height T≥1 suppose there is a nonnegative majorant f_T of min(c,T) with

    mean f_T ≤ H,       ‖Fourier(f_T)‖₁ ≤ C_T M(q),      1 ≤ M(q) ≤ √q.      (1)

The Fourier transform uses uniform averages. H may be enlarged once, independently of T. All bounds are uniform over labels and orientations. Only sufficiently large q depending on T are required. No tests on proper subspaces are assumed.

**Theorem.** With initial overlap μ and initial label count L₀,

    W ≳ d²μ + L₀² q^(7/2) min(q^(1/98), √q/M(q)).                       (2)

The constant may depend on the fixed hypotheses. The first term uses the actual initial charge, independently of the law used in the proof. In particular M(q) ≤ q^(24/49) gives W ≳ d^(344/221) by μ≥1/q, splitting at q=d^(98/221). This exponent exceeds 14/9 by 2/1989 and is about .000035 below the Walsh exponent.

The [full count estimate](ALL_COUNTS.md) combines the large-count part of this theorem with the collision-tail argument. The [strip moment theorem](STRIP_MOMENTS.md) gives the exact Walsh order when at most O(q^.94) probes exceed a fixed cap and mean collision is bounded.

### Consequences for linear total energy

* Suppose c≤H₀ off at most m(q)=o(q) probes per orientation and label, with mean c bounded. Use H₀ plus T times the exceptional indicator. Parseval gives M=max(1,√m). For m≤q^(48/49) the exponent is 344/221. For m≤q^(1−η) with η>0 take w=7/2+min(η/2,1/98) to obtain W ≳ d^(2w/(1+w)). Even m=o(q) alone forces W/d^(14/9)→∞ as d grows. Indeed a bounded ratio would force q≳d^(4/9) by the initial charge, contradicting (2).
* Under fixed agreement J and d≥q the uniform law gives mean c≤J+1 by pair counting and transposition. The additional tail condition above concerns only probes with a large **fixed** collision rate. The total nonzero energy may be Θ(q) spread over ordinary probes. For example, the uniform list of all pairs of scalar multiplications on two diagonal field blocks (q the product of their sizes) has c=1 on mixed probes and c equal to the missing block size on pure nonzero probes. With equal block sizes m≤2√q and mean c≤4. This example illustrates the criterion without a fixed agreement bound.
* The [collision run theorem](COLLISION_RUNS.md) gives a stronger exponent when its smaller core hypothesis holds. Here even an arbitrarily small power saving in that hypothesis yields a strict gain over 14/9. Indeed with core O(q^(1−η)), exceptional subspace densities O(q^−ε) and strips as there, majorize min(c,T) by one plus the opposite full masked strip sum, plus T times the indicators of the exceptional subspaces, the same-side strip and the probes with core row sum above one, plus one for the remaining core. The strip sum has bounded mean and Fourier norm O(q^.14). Subspace indicators cost one each. The other indicators cost O(q^.07+q^((1−η)/2)). For this application require a bounded mean of unmasked c, as supplied by fixed agreements with d≥q. Thus one can use M=q^max(.14,(1−η)/2).

## 1. A finite budget

Put w=7/2+δ with q^δ=min(q^(1/98),√q/M). Thus δ can depend on q. Suppose W < c₀ L₀² q^w for a sufficiently small constant c₀. Use the [run lemma and step proxies](COLLISION_RUNS.md#1-counting-levels-of-the-running-maximum) for at most six principal steps. At each run entry we require a bounded mean of each current collision function outside a sufficiently small fixed exceptional fraction, counted as zero. The bounds can change with the step. At the first entry use the entire original mean. A run reduces each size by at most a fixed factor and increases any nonnegative mean by at most that factor. The true c on surviving probes can only decrease as the opposite axis shrinks.

Here is the budget in q units. Start with nominal size exponents a=b=1 and label exponent l=0. At a principal step set

    r = 2(l+a+b)−w.

Increase l by r and replace the chosen size exponent by r. At the parent write F_A,F_B for actual sizes divided by q^a,q^b and G for their product times (L/L₀)/q^l. All factors are bounded below by positive constants. For a nonnegative test of Fourier norm at most N the selected path gives

    new mean ≤ B times parent mean + ξ N G^−2 q^−r,
    child count and new size ≥ ξ^−1 G² q^r.                             (3)

B depends on the entry bound. The constant ξ can be made arbitrarily small by reducing c₀ after the finitely many tests and entry constants are fixed. Indeed the path bound of [§3](COLLISION_RUNS.md#3-using-a-finite-number-of-principal-steps) gives proxy mass at most a constant times c₀ q^w divided by ((L/L₀) times the two actual sizes)². This proves (3) and the factor lower bounds inductively for ξ≤1, allowing bounded losses between steps. Live termination is impossible since all r are strictly positive. Stop on violation of an entry condition, including the crossing step, as in that proof.

The [affine checks](../experiments/first_restriction.py) give the following facts for every axis word. For each fixed word every comparison is affine in δ, so checking both endpoints suffices.

* Step one has t=r=1/2−δ. Step two on the other axis has u=1/2−5δ≥22/49.
* Apart from these two cases, r is at least half the nominal exponent of the axis being replaced. Equality is possible at the third step on an alternating prefix, where r−t/2=(172−49w)/2.
* By step six r>1, contradicting new size ≤q. A word that already fails earlier needs no continuation.

## 2. Transferring a bounded mean

At an ordinary step satisfying the half-exponent inequality, write v=F q^a for the actual size being restricted. Test min(c,T). Its Fourier norm is at most T√v by Parseval. Its parent mean is bounded by the previous mean bound times the run factor plus T times the parent exception density. To avoid dependence on the previous exception tolerance, instead test min(c,T) **zeroed on the inherited exception**, and also test the indicator of that exception. Both tests cost at most (T+1)√v, and

    √v G^−2 q^−r = O(1)

since G dominates F up to constants. The new truncated mean off the inherited exception is therefore bounded by a constant independent of T after ξ is made small. The new exception consists of the inherited one and points above T. The latter add at most the new mean bound divided by T. The inherited density grows by at most a fixed multiplier plus an arbitrarily small error. On the unchanged side keep the old bounds with the run factor.

At step one use f_T from (1) on the bounded-index parent. Its mean grows by at most the run factor and restriction groups Fourier coefficients. Since M≤q^t, (3) gives the same conclusion by choosing ξ sufficiently small depending on C_T. No exception is inherited at this step.

For precision on the order of choices, first propagate six mean bounds taking additive errors at most one. This fixes all run factors, multipliers and positive exception tolerances. Next choose the required outgoing errors backwards so that even after the remaining multipliers the tolerances hold. Choose fixed truncations large enough for these errors, then ξ small enough for all tests. The special second step below adds vanishing errors and a fixed mean bound independent of these choices. This argument also covers equality in the half-exponent test.

## 3. The second restriction on the other axis

Write B for the first restricted axis. At the initial label split B according to the original full row sum c_B. There are O(q^.30) rows above q^.70. Call these high. On B let g equal c_B on the other rows and zero on high rows. Then

    Σ g² ≤ q^.70 Σ c_B = O(q^1.70).

Add g to the first tests, in either possible orientation. Its Fourier norm is O(q^.85) and its initial mean is bounded. Thus if the first new size is F₁ q^t the total low row energy surviving against **all** original A probes is

    O(F₁ q^t (1 + q^(.85−t))) = O(F₁ q^.85).

An intervening run only removes entries. At the second parent mark A probes with surviving low row sum above one. Their count is O(F₁ q^.85), so we separate two ranges of F₁.

If F₁≤q^.10 the density is O(q^−.05) since A still has size Ω(q). Test this indicator at step two. The additive error is O(√F₁ G^−2 q^(.425−u))=o(1), since G≳F₁. Also test the sum of the surviving high rows on A. Its mean is bounded by the original total energy divided by the current A size. Its Fourier norm is O(q^.30), since each full squared sign row has nonnegative Fourier coefficients summing to one, including on restrictions. Its new mean is O(1) by (3). Outside the marked probes the low rows add at most one. This proves the required entry condition.

If F₁>q^.10 use the ordinary truncated test directly. Its cost after the factor in (3) is O(T q^(.5−.20−u))=o(1). In either branch the B collision function only decreases on the second step. This completes the proof of (2).

## Scope and checks

[Lean](../Neo/FirstRestriction.lean) verifies the high and low split, a surplus inequality, the alternating third-step identity and the exponent difference. The path and asymptotic estimates are paper proofs. A bounded first moment alone gives (1) with M=√q by Parseval, yielding the baseline exponent. The [fixed agreement theorem](FIXED_AGREEMENT.md) gives a strict gain for every fixed J. No priority claim is made.
