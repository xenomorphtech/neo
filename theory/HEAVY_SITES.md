# Counting heavy sites before restricting the probe axes

**Theorem.** Use the [independently scaled binary graph model](PROBE_BALANCE.md), with equal initial axis sizes q, the prescribed width-d initial correction, arbitrary depth and deletion of later zero atoms. At each initial label require that two different measurement indices agree on at most J inputs, counting zero. Then W≥c d^P for each row below, with an absolute positive constant. The bounds also apply to any smaller agreement limit.

| J | P |
|---:|---:|
| 16 | 1.55611 |
| 32 | 1.55609 |
| 64 | 1.55594 |
| 128 | 1.55581 |
| 256 | 1.55570 |
| 512 | 1.55562 |
| 1024 | 1.55556 |

All seven exponents exceed 14/9. The first extends [the four-agreement exponent](RENEWAL.md) to sixteen agreements. The restriction is label by label. An overlap bound only after averaging over labels does not imply these hypotheses.

The new estimate separates unusually heavy output sites from the rest of each probe law. The heavy part costs only a constant in the reverse collision bound, simultaneously on every subspace. The light part has a smaller Fourier norm. A second change to the proof lets either axis shrink a little without charging that step to the main exponent schedule.

## 1. Incidences of heavy sites

Write J=2^h and k=h+1. Fix a label and an orientation. For a uniform index i let P_x be the law of F_i x, and p_x its collision probability. Any k independent inputs determine the index by their outputs, since distinct indices agreeing there agree at 2^k inputs. This also holds for the transpose family by equality of ranks.

Consider any list of N pairs (x,y) with x nonzero. Write m_i for the number hit by index i, and m for its mean. The ordered k-tuples of hits with independent inputs are disjoint across indices. For each index there are at least (m_i−J)₊^k such tuples, since before any choice the span of the already selected inputs has size at most J, and there is at most one hit per input. Convexity gives

    d (m−J)₊^k ≤ N^k.                                                (1)

Hence if every listed site has probability ≥τ then N≤m/τ and

    m ≤ J/(1−1/(τ d^(1/k)))              whenever τ d^(1/k)>1.

This is independent of the shape of the list. We use τ=q^−λ with λ=2.239/k for d≥q^2.24 and λ=1.999/k for q²<d<q^2.24. For sufficiently large q the sum of the heavy masses over all nonzero probes is ≤2J.

At each nonzero x split P_x into heavy and light submeasures at this threshold. Denote their unnormalized sign transforms by H_x(y), L_x(y) respectively, where y now indexes characters. Define

    g(x)=Σ_y L_x(y)²,        g(0)=0,       M=1−λ/2.

By Parseval g(x)≤qτ and Σ g≤q Σ p_x≤q(J+q/d), since two independent indices agree on at most J inputs unless identical. Hence

    ‖ĝ‖₁ ≤ √(Σ g²) = O(q^M).                                        (2)

For any surviving input subspace B and every opposite probe y,

    Σ_{x∈B, x≠0} (H_x(y)+L_x(y))² ≤ 4J + 2 Σ_{x∈B, x≠0} L_x(y)².    (3)

Indeed H_x(y)² is bounded by the heavy mass at x. This is why even a common nonzero kernel is allowed. In particular if the light sum on the right is ≤1, the reverse output law projected to the dual of B has collision probability ≤(4J+3)/|B|, by Parseval including the zero frequency. The conclusion persists on smaller B with the new denominator.

## 2. Parameters and path conventions

It suffices to exclude W≤d^P for all sufficiently large d. For d≤q² the one-label effective dimension is at least d/(1+J²) and the [label spectrum theorem](LABEL_SPECTRUM.md) suffices. Otherwise q≥d^(2−P) by the initial correction. For d≥q^2.24 choose w for the seven rows in order from

    3.505621, 3.505418, 3.503896, 3.502578, 3.501463, 3.500653, 3.500046.

Then P/(2−P)<w and W≤q^w. The following decimals are exact. Put r=(√17−1)/2 and set

    t = 4−w−.000001,                σ = 1−2t+.000002,       s=q^σ,
    u = 2(2t+1−σ)−w−.00001,         v = 4(t+u)−w−.0001,
    f = 2(t+2u+2v)−w−.0001,         κ = (w−2t)/1.56155−1+σ+.00005.

For q²<d<q^2.24 instead use w=3.486>2.24P, so again W≤q^w. Take t=.513, σ=.0001, s=q^σ, u=.51, v=.50, f=.55 and κ=.58. Here M is largest at k=11, so checking this case suffices for all seven rows.

The [rational checks](../experiments/heavy_sites.py) verify for each row

    4−w>t,       2t+σ>1,        κ<2u,       2(2t+1−σ)−w>u,
    4(t+u)−w>v,                 2(t+2u+2v)−w>f,
    1−σ>t>u>v>.267,         f>max(v,κ/2),         v−3σ>.23,
    M+κ−t+5σ<1,            M/2+4σ<u,            t/2<v,
    (u+σ)/2+2σ<v,          .5+2σ−v−2(1−σ−t)<0,
    2t+r(1+κ−σ)>w,         2(t+u+v+f)+rv>w.                        (4)

Follow a uniform history as in [cap renewal](RENEWAL.md). Use L for the label count, C for the number of children. At a parent the mean a₀ of the maximum child collision probability with one distinct occupied partner is taken over uniform indices and inputs. Its label average is at most the actual layer mass. A measurement is touched by a child if its output merges with another distinct occupied output. A strict drop halves at least one effective size. Non-drops preserve all equality classes.

We use four principal steps, counting live termination as a principal step. There can also be auxiliary steps defined below. As in the earlier proof, H is a width proxy and ρ a mass proxy. We will obtain on a single history

    H²ρ ≤ q^(w+o(1)) at principal steps,      V=O(q^w),                (5)

with V the [spectral path cost](LABEL_SPECTRUM.md). The suffix starting at label count L with one-label Gram G always satisfies V≥2⁻¹⁶ L² m(G)^r. The rank threshold m(G) measures how many leading eigenvalues fit within a quarter of the total trace. In particular the terminal width gives L≤√W throughout.

We repeatedly use the [smoothed restriction estimate](PROBE_REACH.md). When at least one quarter of the input probes have submeasures of mass ≥1/2 capped at S divided by the effective output size, the positive excess of a nonnegative test's restricted mean over 2S times its old mean has conditional expectation ≤16 S a₀ times the Fourier absolute sum of the restricted test at the parent. A valid upper bound for that norm is the square root of the sum of squared test values. All tests are chosen before sampling a child.

## 3. Before the first principal step

Put ℓ=log₂ q. Ignore drops touching less than ℓ⁻² of all measurements on average. On any such prefix each effective size stays ≥c_J q for a constant c_J>0. Indeed each drop changes the one-label Gram by nuclear norm at most twice d times the touched fraction. The old and new equality matrices coincide off the touched square, where both are positive semidefinite of trace the touched count. There are at most 2ℓ drops. Thus the Gram stays within o(d) in nuclear norm of its initial value, whose squared Frobenius norm is ≤(1+J²)d²/q². A projector onto the current range captures d−o(d) of the initial trace, forcing rank Ω_J(q²). The effective product bounds this rank, proving the assertion even through the last ignored drop.

At such a parent every distinct pair agrees on O_J(1) effective inputs in either orientation. Indeed restricting inputs can only remove kernel points, and quotienting outputs with bounded fiber size multiplies the kernel size by at most that factor. The mean output collision probability is O_J(1/q). Thus at least a quarter of probes have submeasures of mass ≥1/2 with cap O_J(1/q), by trimming high sites. On the first principal drop use H=Lq². A label admitting one has Ω_J(q²/ℓ⁴) active sites by Cauchy–Schwarz on the touched mass and the collision bound. At termination the same bound holds for occupied sites. Use ρ starting at max(1/C,1/b₁) where b₁ is the new size, and ρ=1 at termination. Its conditional expectation on charged children, counting the others as zero, is O_J(ℓ² a₀). For 1/C use the touched fraction. For 1/b₁, the average increase of collision probability is ≥1/b₁−O_J(1/q) and has conditional expectation ≤a₀. The remaining O_J(1/q) times the charged probability is controlled by testing a uniform partner among all output sites, which detects every touched site with probability at least 1/q.

Call the restricted axis B and its opposite A. Add the smoothed test excesses for g and the indicator of zero and probes with q p_x>s/ℓ, divided by their respective norm bounds O_J(q^M) and O_J(√(qℓ/s)). Restriction to the parent costs at most these bounds and initial means increase by at most a constant on the bounded-index parent. Thus (5) forces ρ=o(q^−t), C,b₁>q^t and on the selected B

    mean g = O_J(1+q^(M−t)),      exceptional fraction = o(1).

Here 2t+σ>1. At each nonexceptional B probe keep all indices except those on original sites with mass above s/q, losing at most 1/ℓ mass. Keep nothing at exceptional probes. The mean deficit is o(1). If a is the current A size, this gives cap s/a and also O_J(s/q) on the projected outputs.

The [trimmed Gram estimate](RENEWAL.md) still gives m(G)≳_J b₁ q/s at this child. Omit the exceptional B probes and use the O_J(1) bound on pair agreements together with the O_J(s/q) collision bound at each remaining probe. The omitted trace is o(d). By (4) the spectral suffix excludes b₁≥q^κ. Write b₁=q^(t+β) with β≥0. By (2) and the mean bound above, the total light energy over surviving nonzero B and all A probes is O_J(q^(M+β)). Define Z_A to include zero and the A probes where the light sum in (3) exceeds one. Then

    |Z_A|=O_J(q^(M+β)),      initial density on surviving A = O_J(q^(M+κ−t−1)).

Fix reverse weights at each A probe outside Z_A by deleting sites above D/b₁ on the dual of B, where D=4(4J+3). By (3) at least 3/4 mass remains. Use zero weights on Z_A. These reverse weights keep cap D/b on all further quotients to size b. They serve only to test drops of B.

## 4. Charging both directions

Maintain the B-probe weights with mean deficit ≤1/8 and Z_A density ≤1/4, including the crossing step before stopping. Let b,a be the current B,A sizes. Keep the B-probe output cap at most s/a and at most C_J q^−z with a fixed sufficiently large constant C_J. Initially z=1−σ. Put T=max(q^z,a/s). Then a≳_J T. At live termination use H=LbT, ρ=1. Either orientation gives the requisite occupied width by the two cap bounds.

**A drops.** Follow [cap renewal](RENEWAL.md) with threshold ℓ⁻³ on the mean touched B-probe weight. Below threshold delete touched weights and ignore the drop. Otherwise this is a principal step, with H=LbT and

    ρ=1/C + collision increase + smoothed excess for 1_{Z_A}/(s min(√|Z_A|,√a)).

The increase is averaged on B before any further deletions. The cap implies active width Ω_J(bT/ℓ³) on any label admitting such a drop. The conditional expected ρ is O_J(ℓ³ a₀). At principal steps two and three restricting A, discard bins with mass above q^−z′ for z′=u,v respectively and set z=z′. This adds at most q^z′(C_J q^−z+ρ) to the deficit. The s/a cap always holds because these are subsets of the originally retained weights.

**B drops.** Fix K=16D. If b′≤b/K this is a principal step. For every good A probe the untouched reverse mass is ≤D/K, so a constant fraction of all weight is touched and Ω_J(ab) sites are active. Use H=Lab and ρ starting at max(1/C,1/b′). Its conditional expectation on these drops is O_J(a₀). Indeed at good probes with retained mass m≥3/4 the collision increase is at least m²/b′−mD/b≥1/(4b′). Add the smoothed excess of the current B deficit function divided by √b, using S=D. The mean deficit on B therefore increases to at most 2D times its old value plus √b ρ.

For b′>b/K call the drop auxiliary if the mean touched reverse weight is ≥δ=q^−σ ℓ⁻³. Otherwise ignore it. Auxiliary drops change the deficit by at most a factor K simply by restriction. A label admitting an auxiliary drop has at least Ω_J(δ ab) active sites and a₀≥δ/C. Its proxies are δLab and δ/C. Consequently the selected-history estimate for these steps is

    (Lab)²/C ≤ q^(w+3σ+o(1)).                                      (6)

The principal and auxiliary cases can coexist among children of a single parent. The proxy estimates add. Dividing the principal proxies by a fixed sufficiently large power of ℓ gives expected width and mass bounded by constants times actual width and mass at each layer. The auxiliary proxies already satisfy this. Apply Hölder to the sum of cube roots of proxy costs and simultaneously include V^(1/3), as in [the earlier path argument](RENEWAL.md). This proves (5) and (6). Stop after four principal steps, eight auxiliary steps after the first principal step, a failed live condition, or termination, retaining the crossing step.

## 5. Why ignored steps cannot accumulate

In a run of ignored drops after step one the A and B sizes shrink by factors less than 4s and K respectively. Consider a first crossing. Through that step, if restricting A the final B probes have index less than K in earlier B spaces. Thus their mean deficit at the start, after restriction, is at most K times the starting deficit. The A-step deletions contribute at most Kℓ⁻² more. When the starting deficit is o(1), at least half the mass must survive. Yet at a factor-4s crossing at most 1/4 survives, by the starting cap s/a and deletion of every touched retained class.

If B crosses first, average over the surviving A probes. The union of all weights touched on B drops has mean ≤4sℓδ=o(1), by the index bound on A. A good surviving A probe has at most D/K untouched reverse mass by the starting cap. Since the A density is still ≤1/4 on the B crossing, this contradicts the retained mass ≥3/4 on good probes. Both arguments apply up to a possible first failed live condition. During a run the deficit is therefore at most K times its starting value plus Kℓ⁻².

Across auxiliary B drops the same argument for A applies cumulatively up to the next principal step. In fact there are at most nine ignored runs and eight auxiliary drops in that interval, so the index of final B probes in the starting B is at most K^17. Restrict all deletions and the starting deficit to those probes. The resulting bound is still o(1). Thus A shrinks by at most 4s over the entire interval, and Z_A density grows by at most that factor, including at a possible first failure. Across all these runs b loses at most a constant factor per interval. This argument starts from a vanishing deficit and is used inductively below.

## 6. Closing the schedule

At each upcoming principal step, including the intervening auxiliary steps, the bounds on LbT up to constant factors are

| Step | Lower bound |
|---|---|
| 2 | q^(2t+β+1−σ) |
| 3 | q^(2t+2u) |
| 4 | q^(t+2u+2v) |

These follow inductively because C exceeds q^u,q^v,q^f at the corresponding principal steps by (5). The charged axis is reset to at least its target size, either by 1/b′ or by cap renewal, and the survivor loses at most a constant factor. Thus the sorted b,T dominate q^u,q^t before step three and q^v,q^u before step four, up to constants. Since Lab≳_J LbT, (6) forces C≥q^.23 at every auxiliary step by (4). Eight such steps would give L≥q^1.84>√W. Consequently they cannot trigger stopping.

For completeness the error estimates validating the induction are as follows.

* Step two has ρ=o(q^(−u−2β)). A B step adds at most q^(κ/2−u) to the multiplied deficit. An A step adds o(1) by renewal and gives a density error O(q^(M/2+σ−u−3β/2)) after the multiplier 2s.
* At step three put R=bT/q^(t+u)≳_J 1. Then ρ=o(q^−v R⁻²). A B step contributes O_J(q^(t/2−v)) since b≲_J q^t R. An A step renews with o(1) loss. If step two restricted A, then b≳_J q^t, so the density error is O_J(q^((u+σ)/2+σ−v)) using a≤sT. If step two restricted B, then T≥q^(1−σ) and R≳_J q^(1−σ−t), giving error O_J(q^(.5+σ−v−2(1−σ−t))).
* All deficits through these steps are o(1), since the multipliers on them are bounded constants. The initial density is amplified at most five times by O(s), the step-two error at most three times and the step-three error at most once. All remain o(1) by (4), so no failed condition stops the history before step four.
* Step four has ρ=o(q^−f). If B drops, the deficit error is O(q^(κ/2−f)) and the absolute cap remains O_J(q^−v). If A drops, the average retained collision after the step is O_J(q^−v)+ρ. Either way the deficit is o(1) and the average retained collision is O_J(q^−v). No further density control is needed.

Termination was impossible at any of the four steps since ρ=1 there. After step four the [final projection argument](RENEWAL.md) gives m(G)≳_J q^v. Namely zeroing discarded entries changes the normalized graph by o(√d) in Frobenius norm and leaves a Gram with squared Frobenius norm O_J(d² q^−v). Now L≥q^(t+u+v+f), contradicting the last inequality of (4) via the spectral suffix bound. This completes the proof.

## Where this argument stops

The [second compression estimate](SECOND_COMPRESSION.md) lowers the cutoff κ and extends the strict improvement to 131072 agreements.

The obstruction in this calculation is M+κ−t+5σ<1. As w decreases to 3.5 and the strict margins are taken to zero, t approaches .5, σ approaches zero and the spectral cutoff κ approaches 2.5/r−1. For k=12 (2048 agreements), consider d of order q^2.25, the limiting size at the 14/9 exponent. Even taking λ up to 2.25/12 gives a limiting M of .90625. Then M+κ−t tends to .40625+2.5/r−1>1. Thus simply reducing the claimed gain toward zero cannot repair this choice of estimates. A stronger cutoff or a better way of transferring light energy would be needed for this schedule.

## Checks and limits

[Integer and rational checks](../experiments/heavy_sites.py) verify (4), all eight principal axis choices in each row, the incidence counts and the reverse energy split on a finite family. [Lean](../Neo/HeavySites.lean) checks four scalar implications. The graph argument and the combinatorial counting in (1) are paper proofs. The [fixed agreement theorem](FIXED_AGREEMENT.md) replaces the spectral cutoff above to handle arbitrary fixed agreement bounds. The unrestricted optimum remains open. No claim of priority is made.
