# The limiting exponent of the two active-site transfers

Use exactly the [active-site model](ACTIVE_TRANSFER.md), including independent scaling, pruning of inactive sites and the prescribed initial charge. There are no agreement, occupancy or axis-size assumptions. Set

    r = (√17−1)/2,      x = (r−3/2)/(21+106r),
    w = 7/2+x,          P = 2w/(1+w).

**Theorem.** W ≳ d^P, where 1.555588145596945 < P < 1.555588145596946.

The gain over 14/9 is more than 73 times that of [Active transfer](ACTIVE_TRANSFER.md). This is an endpoint estimate with a constant. The [Walsh upper exponent](WALSH.md) is still larger. Section 5 identifies a limitation of these particular estimates. It gives no upper bound on what other proofs can establish.

## 1. Budget with a vanishing coefficient

Suppose along a sequence with d growing that W=δ Q^w with δ→0 and

    Q=d^(2/(1+w)),        d=Q^((1+w)/2).

Write b for the initial number of labels. Then μ≤δ/Q. Use the trace-one normalization and notation of [Active transfer §§1–3](ACTIVE_TRANSFER.md). In particular G₀ is the initial individual Gram. At least half the roots satisfy

    tr G₀² ≲ b Q⁻²,         (G₀)ij ≤ b/(dQ) for i≠j.

Indeed the average squared norm is at most 1/d+bμ², and the entry estimate holds at every root. Select one path from these roots as in that proof. At each step n counts the current active sites, L the current labels, h the sum of the partner charge and the six nonnegative transfer proxies from §2 below, and ω the share of this step in the sum of cube-root proxy costs. Use h=1 at termination and omit zero-cost steps while retaining their label growth. Thus

    Σ ω=1,       (Ln)² h ≲ δ ω³ Q^w,       L² M^r ≲ δ Q^w.               (1)

Here M is the quarter-trace rank threshold at any point. The last bound uses the exact exponent in the [spectral suffix proof](LABEL_SPECTRUM.md#the-rank-schedule). All test parameters, including δ, are fixed by the chain and the parent history before drawing the child. The implicit constants are independent of δ because each proxy is normalized to have conditional expectation at most the parent mean partner charge. The root estimate gives M≳Q²/b by Cauchy and hence b≤Q^.9 eventually since 2r+.9(2−r)>w.

## 2. Exact transfers

We recall the [single-child estimate](ACTIVE_TRANSFER.md#transfer-through-one-child). At a parent with m inputs and Gram G take a positive semidefinite reference A. Set η no greater than tr(G−A)₊ by the contraction of that proof. For a trimming fraction τ and group size cutoff K, the two associated proxies give

    G_child ⪯ 2K A + D',          D' ⪰ 0,
    tr D' ≲ τ + h n/(τ m K) + η + h√(η n/m)/τ.                         (2)

Let A₁,A₂ retain the part of G₀ with eigenvalues at most b Q^(−2+λ), for λ=2x,66x respectively. Use the following three tests at every parent. The stage column specifies where we need the test. In each row set K=⌈Q^k⌉ and write K₁,K₂,K₃ for the three cutoffs. Define τ=δ^(1/4) Q^(−p).

| Stage | A | e in η≲Q^(−e) | p | k |
|---|---|---:|---:|---:|
| 1 | A₁ | 2x | 0 | 1/2+x |
| 1 | A₂ | 66x | 16x | 1/2+33x |
| 2 | 2K₂ A₂ | 16x | 0 | 1/2+7x |

At a charged step suppose L≥b Q^l, n≳ω Q^z/b, m≳Q^i/b. With a=w−2(l+z), (1) gives

    h n/m ≲ δ Q^(a+z−i),         h√(n/m) ≲ δ Q^(a+(z−i)/2).

Both expressions decrease with n after inserting (1), and remaining powers of ω are positive. Use these stage parameters.

| Stage | l | z | i | a |
|---|---:|---:|---:|---:|
| 1 | 0 | 2 | 1 | −1/2+x |
| 2 | 1/2−x | 3/2−3x | 1/2−x | −1/2+9x |

Each test satisfies the **equalities**

    a+z−i+2p=k,        a+(z−i−e)/2+2p=0.

Since e>p, the trace bound in (2) is at most a constant times

    (δ^(1/4)+δ^(3/4)) Q^(−p) + Q^(−e) = o(Q^(−p)).

In particular we need no extra power for either trimming or the ceiling in K. Once stage one is justified the child G₁ satisfies

    G₁ ⪯ 2K₁ A₁ + D₁,        tr D₁=o(1),
    G₁ ⪯ 2K₂ A₂ + D₂,        tr D₂=o(Q^(−16x)).                       (3)

The first comparison controls width and input count. The second controls the residual in the next transfer.

## 3. Why both stages are reached

As in [Active transfer §4](ACTIVE_TRANSFER.md#4-locating-the-two-children), call branching C≥Q^.21 or termination large. Each stage ends at its first large step. Start the first stage at G₀ and the second at G₁, using (3) only after completing stage one. We check all hypotheses used in §2.

**Preceding changes.** Up to the large parent, take the small-width cutoff n<ω Q^j/b, with j=1.94,1.44 respectively. Such differences have total rank ≤Q^j/b. All other intervening changes have total nuclear norm O(δ Q^(w−2(l+j)+.21)) by the bound 2Ch and (1). For entry Gram G_* the total nuclear distance is bounded by twice the entry trace captured at rank ⌊Q^j/b⌋ plus three times that last nuclear estimate, by the negative spectral projector argument of Active transfer. In stage one the captured trace is O(Q^(−.03)) by Cauchy. In stage two the second line of (3) bounds it by

    O(Q^(1.44+1/2+33x+66x−2)) + o(Q^(−16x)).

The resulting distances are o(Q^(−66x)) and o(Q^(−16x)), respectively. Since tr(G₀−A_j)≲Q^(−λ_j) by the root squared norm estimate, the positive spectral part convention in §2 gives both first-stage error bounds. The second-stage error bound follows from (3). This also shows that each parent has

    G ⪯ K₀ G₀ + D,      tr D=o(1),

with K₀=1 and 2K₁ respectively.

**Input count.** In the two stages a rank ⌈Q^s/b⌉ projector captures at least 1/4 at the parent, for s=2.245,1.65 respectively, by (1) since 2l+rs>w. The ranks times K₀ are o(d) as s+log_Q K₀ is strictly below (1+w)/2 eventually. The [input-size estimate](ACTIVE_TRANSFER.md#3-two-input-size-estimates) with f=1/Q gives m≳Q/(K₀ b), exactly the exponents i used above.

**Width and branching.** At the parent any rank ≤2c Q^z/b projector captures less than 1/8 for a sufficiently small fixed c>0. Use the preceding distances and either Cauchy at the root, giving O(√c), or the first line of (3), giving O(c)+o(1) since z+1/2+x+2x=2 in stage two. If a nonterminal large step had n<cω Q^z/b, enlarge a child projector of rank ⌊c Q^z/b⌋ by the range of the traceless Gram difference. Its captured trace stays below 1/8. If the touched fraction were below ω/32 the nuclear change would be at most 1/16 and the captured trace below 1/4. Either case contradicts (1) at the child because 2(l+.21)+rz>w. Termination must have at least this width by parent rank, and then h=1 contradicts h≲δ ω Q^a with a<0. Thus each large step is a merger, with the required width and touched fraction at least ω/32. Since the latter is at most Ch,

    C ≳ δ⁻¹ Q^(−a) ≥ Q^(−a)

eventually. In particular stage two has the claimed l. This proves (3) after stage one and justifies the last transfer after stage two.

## 4. Closing the endpoint

The second large child has G₂ ⪯ 4K₃K₂ A₂ + D₃ with tr D₃=o(1). Thus M≳Q^(1−106x)/b by the operator cutoff. The exponent 1−106x is greater than .9. Label growth gives L≥b Q^(1−10x), so

    L² M^r ≳ b^(2−r) Q^(2(1−10x)+r(1−106x)) ≥ Q^w.

The last exponent equals w by definition of x. This contradicts (1) since δ→0 and proves the theorem.

## 5. What another iteration would need

Consider the following **specific relaxation of the proof**, with b=1. Keep the root Frobenius cutoff, the input bound from domination by G₀, both error terms of (2), and only the guaranteed trace error O(Q^(−p)) after each transfer. Exponents may be chosen continuously with weak inequalities. This gives an upper limit on what this bookkeeping can certify, without asserting realizability by graphs.

The first width and input exponents supplied are at most 2 and 1. Use those most favorable values. First label growth l≤1/2−x, and the first low cutoff λ and bin exponent k obey λ≥2x and k≥1/2+x by the two transfer comparisons with p≥0. Thus the second width and input estimates have exponents

    z≤2−λ−k,             i≤1−k.

Let p be the first transfer's high-test error exponent. To give a vanishing residual at step two requires p≥2w−4l−3z−i≥16x. Indeed even setting the final trim exponent to zero requires w−2(l+z)+(z−i−p)/2≤0. The high cutoff and first high bin exponent must therefore satisfy λ'≥2x+4p and k'≥1/2+x+2p. The second bin exponent is at least w−2l−z−i≥1/2+7x. The combined rank exponent certified from the product of the two bin bounds and the initial cutoff is consequently at most 1−106x. Total label growth guaranteed at these thresholds is at most l+2(l+z)−w≤1−10x. These bounds concern what the inequalities guarantee. Actual children could have many more labels or higher rank.

At this optimum the input estimate from multiplying the two bin factors through G₀ gives no positive exponent at stage three, since the sum of the two bin exponents already exceeds one. With only m≥1, let l,z now denote the label and available width exponents at a later stage. If that width comes from the current operator cutoff, another application of (2) requires a bin exponent at least w−2l−z. Subtracting it from z leaves rank exponent at most g=2(l+z)−w, also the branching exponent supplied by the budget. Even overlooking all further error costs, the new suffix slack is then at most

    2(l+g)+rg−w = (3+r)(2l+rz−w),

using r²+r=4. A nonpositive slack stays nonpositive. This rules out a gain by repeating this single-cutoff calculation alone. A useful next target is an input estimate at the second child that does not multiply both bin factors, or a bound that uses the distribution of bin sizes in place of their maximum. The [surviving input argument](SURVIVING_INPUTS.md) subsequently obtains an input bound from matched pairs and a stronger exponent in a range of binary axis sizes.

## Verification boundary

[Lean](../Neo/TransferFrontier.lean) verifies the relaxed two-stage inequalities, the exact endpoint identity, transfer balances and the one-step obstruction. The [rational certificate](../experiments/transfer_frontier.py) encloses r and x and checks 17 strict margins at all corners, using separate affinity in each variable. The analytical proof depends on the paper lemmas of Active transfer and Label spectrum. It has not been fully formalized or independently reviewed. No priority claim is made.
