# A spectral bound after the second compression

**Theorem.** In the equal-size binary graph model of [Heavy sites](HEAVY_SITES.md), assume at each initial label that distinct measurement indices agree on at most 131072 inputs, counting zero. With the prescribed initial correction, independent scaling, arbitrary depth and optional deletion of subsequent zero atoms,

    W ≥ c d^1.555557.

The gain over 14/9 is 13/9000000. The earlier results give better exponents for smaller agreement bounds. The new point is a tighter upper bound on the first surviving size. A large first survivor forces an expensive second compression. The resulting Gram has both a small average entry after trimming and a pointwise bound off the diagonal from the original agreement hypothesis.

## 1. Parameters and prior estimates

Write J=2^17, P=1.555557, r=(√17−1)/2>1.56155. As in [Heavy sites, §§1–3](HEAVY_SITES.md), the label spectrum argument disposes of d≤q², and W≤d^P implies q≥d^(2−P). For d>q² use σ=.000044, s=q^σ, κ=.5619 and the following exact decimals.

| regime | w | t | u | v | f | 18λ |
|---|---:|---:|---:|---:|---:|---:|
| d≥q^2.24 | 3.50002 | .499979 | .4997 | .498 | .60 | 2.239 |
| q²<d<q^2.24 | 3.486 | .513 | .51 | .50 | .55 | 1.999 |

Then W≤q^w. Take M=1−λ/2. The [rational checks](../experiments/second_compression.py) verify the inequalities (4) in Heavy sites with one replacement. Use 2t+r(1+.62−σ)>w for the preliminary cutoff .62. We will obtain the stronger cutoff κ by a separate argument.

Use the same stopped history, with the following changes built into the proxies before selecting a path. At the first principal step add a second indicator test for zero and original probes with q p_x>s⁸, where p_x is the original collision probability in the direction with these probes as inputs. Use norm bound O_J(√q/s⁴) and the same smoothing rule as for the first indicator. On the selected path the fraction of this new exceptional set in the first surviving B is

    O_J(s⁻⁸ + q^(.5−t) s⁻⁴) = o(s⁻³).

Indeed .5−t<σ/2. This test is fixed in both possible orientations. The first-step budget and trimmed Gram estimate still give C₁,b₁>q^t and m(G₁) ≳_J b₁ q/s. The preliminary cutoff excludes b₁≥q^.62 by the spectral suffix bound. If b₁<q^κ we proceed exactly as in Heavy sites §§3–6. In particular M+κ−t+5σ<1, so that proof closes. It remains to exclude

    q^κ ≤ b₁ < q^.62.                                               (1)

## 2. Cost on the large branch

After step one on this branch ignore every drop touching less than δ=s⁻² of all measurements averaged over inputs, until the next such fraction at least δ or live termination. Charge that step and stop. Throughout the ignored interval the product ab of current sizes satisfies

    ab ≳_J b₁ q/s,        a ≳_J q/s,        b ≳_J b₁/s.               (2)

Indeed the sum of nuclear norm changes is at most 4d δ log₂ q=o(d). The projector onto the current Gram range captures d−o(d) of G₁'s trace. Its rank must exceed m(G₁), since any projector of rank at most that threshold captures at most d/4 here. The rank is at most ab, and the two sizes never exceed q,b₁ respectively.

At a parent in this interval write n for the input size and e for the output size. Omit the extra exceptional probes defined in §1 on B. On A omit zero and probes with original q p_x>s⁸, initially of fraction O_J(s⁻⁸). By (2) either omitted fraction is o(δ). At each remaining probe keep only indices on original sites with mass at most s¹¹/q. This loses at most s⁻³ per good probe, by the collision bound. The mean retained mass is 1−o(δ) and the projected cap is s¹¹/e by equal fibers. Choose these weights afresh at the parent for its orientation.

For a charged child the touched retained fraction is at least δ/2. Thus the parent's active width is at least δ ab/(2s¹¹), since each site contributes at most s¹¹/(ne). At termination the occupied width satisfies the same bound. Use H=Lab and

    ρ = 1/C + mean increase in retained collision probability

on charged drops, with ρ=1 at termination. The increase uses the same weights immediately before and after the quotient. Its conditional expectation is at most a₀ by averaging over independent partner indices, counting only distinct parent sites. Also a₀≥δ/C if any child is charged. More precisely the touched fraction for that child contributes at least δ/C to a₀. Thus the conditional expected proxy mass is at most (1+s²)a₀ on the drop layer, using zero for ignored children.

Consequently H/(2s¹³) and ρ/(1+s²) satisfy the expected width and mass bounds. Add these scaled proxies to the stopped-history selection of Heavy sites §4, together with the spectral cost V. This yields on one history the old bounds where applicable and, on this branch,

    (Lab)²ρ ≤ q^(w+28σ+o(1)),             V=O(q^w).

The branch decision uses only b₁, known before the new proxies are used. No conditioning on a rare event is required. By (1), (2) and L≥C₁>q^t, we get ρ=o(q^−z), where

    z=2(t+κ+1−2σ)−w−36σ ≥ .621978.

Thus termination is excluded and C₂>q^z.

## 3. Two bounds on the same Gram

Let e′ be the new output size. The retained mean collision after this drop satisfies

    (1−o(1))/e′ ≤ μ ≤ s¹¹/e + ρ.

The lower bound follows by Cauchy–Schwarz on the retained mass. Form the child graph with discarded entries zeroed, retaining the usual 1/√n normalization on the graph vectors. Its Gram T has entries in [0,1] with mean μ. For i≠j,

    T_ij ≤ J q/(n e′).

Indeed the difference of the two original maps in this orientation has kernel size at most J, also for the transpose. Each of the q/e′ points projecting to zero has at most J preimages even before restricting the inputs. Therefore

    ‖T‖F²/d² ≤ 1/d + J q μ/(n e′).                                  (3)

For an A drop, e=a ≳_J q/s, so μ=O_J(q^−z) since 1−12σ>z. Hence e′ ≳_J q^z and n=b ≳_J q^(κ−σ). For a B drop, e=b ≳_J q^(κ−σ), so μ=O_J(q^(−κ+12σ)), e′ ≳_J q^(κ−12σ) and n=a ≳_J q^(1−σ). The respective exponents bounding (3) by O_J(q^−m) are

    m_A=κ−σ+2z−1,           m_B=2κ−25σ.

Both exceed or equal .805812 and are below 2. The discarded graph entries have squared Frobenius norm o(d). For any rank-k projector on measurement space, the projected trimmed graph has squared Frobenius norm at most √k ‖T‖F by Cauchy–Schwarz. Taking k a sufficiently small constant times q^.805812 and adding back the discarded graph by the triangle inequality gives projected squared norm below d/4. Thus the full child Gram has m(G₂) ≳_J q^.805812.

Now the [spectral suffix bound](LABEL_SPECTRUM.md) forces

    V ≳_J q^(2(t+z)+.805812 r),       2(t+z)+.805812 r > w.

This rules out (1) and completes the proof.

## Limit of this estimate

[Testing sums of probes](PROBE_CONVOLUTION.md) improves the light-energy condition below and extends the theorem to 2³⁵ agreements.

At the limiting budget w=3.5 with t=.5 and σ tending to zero, write κ=.5+β. Then z tends to .5+2β and the A-drop rank exponent to .5+5β. This requires β at least (1.5−.5r)/(4+5r) ≈ .06091. Meanwhile the light-energy condition at d near q^2.25 requires β below 1.125/(h+1) for J=2^h. At h=18 this is only .05921. The [fixed agreement theorem](FIXED_AGREEMENT.md) avoids this cutoff by testing truncated collisions on large outputs. A useful next target is a stronger estimate on the second moment of projected pair agreements in (3), particularly when many differences nearly exhaust the fiber bound.

[Exact checks](../experiments/second_compression.py) cover both parameter regimes, the inherited schedules and (3) on 256 subspace pairs. [Lean](../Neo/SecondCompression.lean) checks four scalar inequalities. The path selection and spectral argument are paper proofs. No priority claim is made.
