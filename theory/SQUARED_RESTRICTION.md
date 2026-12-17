# A size-weighted restriction estimate and a strict gain at bounded mean

Use the [equal-axis binary graph model](PROBE_BALANCE.md) with initial sizes q, prescribed width-d correction, L₀ initial labels, independent scaling and optional pruning of later zero atoms. Assume a common law π on the measurements gives mean normalized collision at most H on both axes at each initial label. Write T=log log q, for q sufficiently large depending only on H.

**Theorem.** Uniformly in depth and in the maps,

    W ≳_H d²μ + L₀² q^(7/2) T².                                      (1)

In particular, the q^(7/2) order from the [count bound](ALL_COUNTS.md) cannot be attained at bounded mean, regardless of the exceptional count. The two lower bounds can be combined by taking their maximum. Neither this result nor the known examples determine a sharp exponent for bounded mean.

**Dimension consequence.** For large d the same hypotheses imply

    W ≳_H d^(14/9) (log log d)^(4/9).                                (2)

This holds also for every fixed pair agreement limit J per label, with a constant depending on J. The [fixed agreement theorem](FIXED_AGREEMENT.md) adds a power gain under that hypothesis. For the dimension estimate the [active-site theorem](ACTIVE_TRANSFER.md) now gives a power gain even without bounded mean. The analogous improvement in the q exponent under bounded mean alone remains open.

## 1. Squaring the smoothed excess

At a parent use [the smoothed restriction setup](PROBE_REACH.md#a-smoothed-restriction-inequality). The current axis U has size v. A child kernel D leaves U′=D^⊥ of size b=v/|D|. Let a be the parent mean maximum partner charge. Assume at least a quarter of inputs retain mass at least 1/2 when the output probabilities are capped at s/v. For every nonnegative f on U,

    E_child b (mean_U′ f − 2s mean_U f)₊² ≤ 32 s² a Σ_U f².            (3)

The weight b is inside the expectation, even for children of different ranks.

Indeed choose a good input of charge ≤4a and normalize its capped law to λ. As in the smoothing proof put w(y)=v Σ_z λ(z)λ(z+y) and c(y)=Pr(y∈D). Then 0≤w≤2s and c(y)w(y)≤16s a for y≠0. For the latter bound only occupied pairs with difference y enter, each weighted by λ(z) times at most 2s/v, and λ is dominated by twice the input law. The nonnegative squared characteristic function of λ takes value one at zero. Convolution with it using the counting sum majorizes f. Averaging this convolution over U′ bounds the positive excess e by Σ_{y∈D, y≠0} w(y)|f̂(y)| with normalized Fourier coefficients. Hence

    b e² ≤ v Σ_{y∈D, y≠0} w(y)² |f̂(y)|².

Take expectations, use c(y)w(y)²≤32s²a and apply Parseval. This proves (3). In particular we never need c(y) small for displacements with no occupied partners.

## 2. The common first step

Use the principal steps, stopped history budget Z, and weighted spectral cost from [Reciprocal runs §§2–3](RECIPROCAL_RUNS.md). As there, put U₀=W/(L₀² q^(7/2)). We show that no history can have Z≤R, where

    R = ε_H T²

and ε_H>0 is a sufficiently small fixed constant. Take q large enough that R≥1. All stopping rules and test lists below are set before sampling the relevant child. At the first principal parent keep the same bounded-index run and fixed trim s depending on H. Add two proxy masses b e²/(Σ f²) from (3), taken as zero for the zero test. Use the original collision function c(x)=q p_x on the axis being restricted, and test

    f=√c,          f=min(c,N)

for a fixed large N chosen in §4. On this parent Σ f²≤Hq and ≤NHq respectively. Their parent means are bounded in terms of H by the bounded initial index. Inequality (3) makes the added conditional mass cost independent of N. Use the two subsequent run rules of §3 or §4 according to the first output, and always include the third collision increase and the full spectral proxy. Normalizing the width and mass by the corresponding parent constants as in Reciprocal runs gives

    E Z^(1/3) ≲_H U₀^(1/3).

Suppose Z≤R. The first parent has size product ≳_H q², hence mass ≲_H R/√q. Termination is impossible. Let B be the axis just restricted, b its size, A the other axis, F=b/√q and C₁ the child count. Write M=1+mean_B √c. The size and squared excess estimates give

    F ≳_H 1/R,       C₁ ≳_H √q/R,
    M ≲_H 1+√(R/F),      mean_B min(c,N) ≲_H 1+√(NR/F).              (4)

The implicit constants are independent of N and ε_H. Fix D≥1 depending only on H and N as in §4.

## 3. Outputs with F≤D R

Keep the definitions X={x in B : p_x>q^(−.4)} and Q=1+Σ_X √p_x. By (4),

    F M² ≲_{H,D} R,      M ≲_H R,      M Q ≤ M+F M² ≲_{H,D} R.

This is where the square in (3) matters. The bound on M alone would lose a factor depending on F.

Use the reciprocal run proof with the larger path allowance R throughout. To check its range explicitly, b≤D R√q and

    Σ_{B outside X} p_x ≤ q^(−.2) F(M−1) ≤ q^(−.2+o(1)).

Thus the exceptional A set where the low rows contribute more than one has size at most q^(.8+o(1)). Its indicator has Fourier absolute sum ≤q^(.4+o(1)), as does the frozen test g by Q≤q^o(1). The first reciprocal run has

    K₂ ≤ exp(C_{H,D} √R).

At parent two the mass is at most q^(−.5)(K₂ R)^O_H(1) by the size product and C₁ in (4). Hence both the child count and new size are at least √q/(K₂ R)^O_H(1). Carrying the indicator and g on A and √c on B gives exceptional density ≤q^(−.1+o(1)) and both next run parameters M′,S≤(K₂ R)^O_H(1), exactly as in [Reciprocal runs §3](RECIPROCAL_RUNS.md#3-three-steps-suffice). In particular log K₃≤(K₂ R)^a for fixed a independent of ε_H. Choose ε_H so that a C_{H,D} √ε_H<1/2. Then K₃=q^o(1), and all entry density and size checks hold. We reach §5.

## 4. Outputs with F>D R

Here use the [bounded-mean run lemma and its principal proxies](COLLISION_RUNS.md#1-counting-levels-of-the-running-maximum) twice. We give the tolerance choices because using an arbitrary growing truncation in the first run would be circular.

Choose D≥N so that (4) bounds the truncated mean by a constant depending only on H. On B mark c>N as an exception of density O_H(1/N). Outside it the mean counting exceptions as zero is O_H(1). On A the full mean is O_H(1) by the initial bounded index and monotonicity. These bounds specify a constant run factor K₂. At the second parent the same bounds increase at most by K₂, including the density bound. With n,v the effective sizes in either orientation, nv≳_H qb, and L/L₀≳_H √q/R. The mass at step two satisfies

    h₂ ≲_H R³/(√q F²).                                              (5)

This excludes termination and gives C₂ and the new size at least q^(.5−o(1)). We verify the next entry conditions for each orientation.

* **Restrict B again.** Test min(c,N) and the original exception indicator. Their Fourier absolute sums on the current axis are at most N√b and √b by Parseval. The errors are o(1) since √b h₂≲_H q^(−.25) R³/F^(3/2). The mean outside exceptions stays bounded and the density is O_H(1/N)+o(1). A only loses terms.
* **Restrict A with F>q^.1.** Test the current full A collision function. It is a sum of at most b squared sign rows, each with nonnegative Fourier coefficients summing to one. Thus the error is O_H(b h₂)=O_H(R³/F)=o(1). Its old mean is bounded. The B estimates persist.
* **Restrict A with F≤q^.1.** Use the same split X as in §3. The sum of the surviving high rows has Fourier absolute sum ≤|X|≤H q^.4 and bounded parent mean. The other rows have total probability ≤q^(−.2) F(M−1)≲_H q^(−.1) by (4). The A probes where they contribute more than one therefore number O_H(q^.9). Test the high sum and the indicator of those probes. Their errors in (5) are o(1) since the indicator costs O_H(q^.45). The A mean outside the resulting exception is bounded and its exception density is o(1). B only loses terms.

In each case the third entry mean bound can be fixed independently of N by allowing one unit for each vanishing error. This fixes K₃. Choose N large enough for both runs that the entry exceptions, even after multiplication by the run factors, meet the touched-mass tolerances of Collision runs §2 and have density below 1/32 at the third parent. Then fix D=N and finally choose ε_H as in §3. Stop before a failed check on other paths. The checks above show that no failure occurs here.

## 5. Common spectral conclusion

On either branch both third parent sizes are ≥q^(.5−o(1)) and L/L₀≥q^(1−o(1)). The normalized proxy estimate gives h₃≤q^(−.5+o(1)). Thus termination is impossible and the child label count is ≥L₀ q^(1.5−o(1)). Discard at most 1/16 of the parent inputs so the remaining normalized collisions are ≤q^o(1). For §3 use the Markov trim of Reciprocal runs, for §4 discard the exceptions and apply Markov outside them with a sufficiently large fixed threshold.

On retained inputs the old collision probability is at most q^(−.5+o(1)). The child increase averaged over all inputs is bounded by h₃. In the π-weighted child Gram the retained part therefore has squared Frobenius norm divided by d² at most q^(−.5+o(1)), since the unweighted entries are in [0,1]. The discarded positive part has trace at most d/16. Projector Cauchy at rank a sufficiently small constant times the reciprocal of the overlap bound gives m≥q^(.5−o(1)) at the quarter-trace threshold. The [weighted spectral suffix](RECIPROCAL_RUNS.md#2-simultaneous-history-budget) forces V≥L₀² q^(3.75−o(1)) since the spectral exponent exceeds 3/2. This contradicts Z≤R.

Taking expectations yields U₀≳_H R. The prescribed initial charge gives (1). Since μ≥1/q, multiply seven copies of W≳d²/q and two of W≳_H q^(7/2) T². This gives W⁹≳_H d¹⁴ T⁴. For q≥d^(1/3) this proves (2), and below that cutoff the initial charge alone suffices. For a fixed agreement bound and d≥q the uniform law gives mean at most J+q/d by pair counting, also after transposition by equality of kernel dimensions. When d<q the [label spectrum bound](LABEL_SPECTRUM.md) with off-diagonal overlap ≤J/q gives W≳_J d^((√17−1)/2), stronger than (2).

## 6. Counts and different measurement laws

For K probes above H per label and orientation put

    B*(K) = min(max(q^r₁,√K), √q/T²),

where r₁ is the first Walsh exponent. Combining (1) with the count theorem gives continuation cost Ω_H(L₀² q⁴/B*(K)). In particular if K T⁴/q→∞, the ratio to the old continuation bound grows at least as T²√(K/q)→∞. This comparison concerns the continuation alone, since the initial charge can dominate both estimates. The examples with K comparable to q^(76/77) do not reach this range.

More generally under [the domination hypotheses of All counts §3](ALL_COUNTS.md#3-individual-labels-and-weighted-measurement-laws),

    W ≳_H d²μ + (q⁴/L₀) (Σ_{r∈I} (ρ_r/B*(K_r))^(1/3))³.

Indeed the new proof for one root uses only its descendant widths and its average partner charges under π_r, including the weighted spectral proxy. Thus the V_r defined there satisfies both V_r³≳_H q^(7/2) T² and the old count estimate. Apply the same layerwise Hölder inequality to their maximum before summing over roots.

## Verification boundary

[Lean](../Neo/SquaredRestriction.lean) checks kernel Cauchy, the frequency cap, the product estimate and dimension algebra. [Exact rational tests](../experiments/squared_restriction.py) check the weighted estimate for nonuniform laws, missing partners and mixtures of different kernel sizes. The stopped history, run and spectral arguments are paper proofs. No priority claim is made.
