# A power gain for every fixed agreement bound

Use the [independently scaled binary graph model](PROBE_BALANCE.md) with equal initial sizes q, d measurement indices, L₀ initial labels, prescribed width-d correction and arbitrary depth. Subsequent zero atoms may be removed. Suppose at every initial label two different measurement maps agree on at most J inputs, counting zero. Fix J≥1 and put

    k = 1 + floor(log₂ J),     x = min(1/200, 1/(32k)),
    w = 7/2+x,                  P = 2w/(1+w) = 14/9 + 8x/(81+18x).

**Theorem.** W ≳_J d^P. For d≥q^2.2 we also have W ≳_J d²μ + L₀² q^w.

| Agreement limit J | Guaranteed exponent P (rounded) |
|---|---:|
| 2⁵ | 1.55604883 |
| 2¹⁰ | 1.55583596 |
| 2³⁵ | 1.55564127 |
| 2⁴¹ | 1.55562903 |
| 2¹⁰⁰ | 1.55558611 |

Use the stronger [earlier bound](HEAVY_SITES.md) when available. The gain in this formula tends to zero as J grows. The [spectral restriction theorem](SPECTRAL_RESTRICTION.md) gives an additional lower exponent 14702/9451 independent of J. There is no claim of a uniform exponent for unbounded agreements or of the full Walsh exponent. The result applies to the specified factorizations. Agreement averaged over labels does not imply its hypothesis.

The previous [heavy-site argument](HEAVY_SITES.md) needed a small first surviving axis to control its light mass. Its spectral cutoff left a gap even as the target exponent tended to 14/9. Instead we use the [size-weighted restriction estimate](SQUARED_RESTRICTION.md) on the complementary range. Only the small-output branch needs a site hypothesis.

## 1. A more general sufficient condition

Let 0<x≤1/200 be fixed. Assume a common measurement law π has mean normalized collision at most H in both orientations at every initial label. For each original probe z write P_z for its output law. With τ=q^(−70x) put

    h_z = Σ_{y : P_z(y) ≥ τ} P_z(y).

Suppose, in each orientation at each label,

    Σ_{z≠0} h_z² ≤ D                                                   (1)

for a fixed D. Then W ≳_{H,D,x} d²μ + L₀² q^(7/2+x). The condition allows a large sum of the h_z themselves. We prove this version first.

Use the following exact exponents, with s=q^σ and ℓ=log₂ q.

    t=.5−1.01x,   σ=2.03x,   u=.5−9.15x,   v=.5−42x,   f=v+.1,
    κ=.5+1.6x,    M=1−35x,   z₃=.5−4x.

Suppose W≤L₀² q^w for arbitrarily large q. Follow a uniform label history. Write l=L/L₀ for label growth. Use the [stopped width and mass proxies](RECIPROCAL_RUNS.md#2-simultaneous-history-budget), including the π-weighted spectral cost V along the whole path. For a charged parent let H₀ denote its proxy width divided by L₀ and ρ its proxy mass. Normalizing by fixed constants and powers of ℓ gives one history satisfying simultaneously

    H₀²ρ ≤ q^(w+o(1)),        V/L₀² ≲ q^w.                             (2)

Here and below use the extra auxiliary factor specified in §4. Indeed each layer's expected normalized width and mass are bounded by the actual width divided by L₀ and actual mass respectively, before applying Hölder to the cube roots. Stop at a failed live check, retaining the crossing step. Choose branches only after the first output is known. Hence no probability of a branch divides the estimates. Terminal spectral width gives l≲q^(w/2) throughout.

## 2. A common first step

Use the fixed bounded-mean run and first principal threshold of [Collision runs §§1–2](COLLISION_RUNS.md). Both parent sizes are Ω_H(q). Take H₀ comparable to l q² and start the drop mass at max(1/C,1/b), for child count C and new size b. Use mass one at termination. By (2) termination is impossible and ρ≤q^(−.5+x+o(1))=o(q^(−t)). In particular C₁,b>q^t. Denote the restricted axis by B and its opposite by A.

Preassign the following tests in both orientations, using c(y)=q Σ P_y² for the original normalized collision (the sum is over outputs).

* For min(c,N), N a fixed large number, use the squared excess proxy of [Squared restriction §1](SQUARED_RESTRICTION.md#1-squaring-the-smoothed-excess), with its constant parent trim. Its squared sum is at most NHq.
* For the indicator of zero and c>s/ℓ use ordinary smoothing with Fourier absolute sum bound O_H(√(qℓ/s)). Its new density is o(1) since 2t+σ>1.
* Let g(y)=q times the sum of squared probabilities of sites below τ, setting g(0)=0. Its mean is at most H and its maximum at most qτ. Its Fourier absolute sum is at most √(Σ g²)≤√H q^M. Ordinary smoothing gives mean_B g=O_H(1+q^(M−t)).

The parent has bounded index, so the old means increase by at most a fixed factor. All ordinary smoothing proxies use positive excess divided by the displayed Fourier bound. These tests are valid with missing partners by [Probe reach](PROBE_REACH.md).

## 3. Large output, b≥q^κ

The squared test gives

    mean_B min(c,N) ≲_H 1 + √(N q^(.5+x+o(1))/b) = O_H(1).

The constant is independent of N for q sufficiently large, since κ>.5+x. On A the same bound follows from bounded index. Consequently both axes have bounded mean outside exceptions c>N of density O_H(1/N). Original c always bounds the current normalized collision by restriction of the nonnegative squared sign array.

Use two further bounded-mean runs as in [Squared restriction §4](SQUARED_RESTRICTION.md#4-outputs-with-fd-r), with H₀=l times the size product. The second parent has H₀≳q^(t+1+κ). Its mass satisfies

    ρ₂ ≤ q^(−.5−.18x+o(1)),       2(t+1+κ)−w=.5+.18x.

Test min(c,N) on whichever axis is restricted with ordinary smoothing. Its Fourier absolute sum at this parent is at most N√q, so the additive error tends to zero. The unchanged side only loses a bounded run factor. Thus the third entry has bounded truncated means independent of N and exception densities O_H(1/N). Fix the two run factors first, allowing one unit for each vanishing error, then choose N large enough for both touched-mass tolerances and for third-parent exception densities below 1/32. This choice is made before sampling.

Termination at step two is impossible. Its child count and new size exceed √q. The unchanged size is Ω_H(√q) since κ>.5. Therefore H₀≳q^(t+.5+1) at parent three. Include the mean collision increase in the third proxy. Then

    2(t+.5+1)−w=.5−3.02x>z₃.

So C₃>q^z₃ and ρ₃=o(q^(−z₃)). Outside the exceptional inputs the old collision probability is O_H(N/√q). The child Gram retaining only those inputs has normalized squared Frobenius norm ≤O_H(q^(−z₃)) by the collision increase bound. The omitted positive part has trace at most d/32. Thus the quarter-trace threshold m is Ω_H(q^z₃) by projector Cauchy, as in [Squared restriction §5](SQUARED_RESTRICTION.md#5-common-spectral-conclusion). The spectral suffix with exponent greater than 3/2 contradicts (2) since

    2(t+.5+z₃)+(3/2)z₃ > w.

## 4. Small output, b=q^(t+β)<q^κ

Here apply [Heavy sites §§4–6](HEAVY_SITES.md#4-charging-both-directions). We detail the starting bounds, changes for π and all exponent requirements. No spectral cutoff at step one is needed.

At B inputs delete the exceptional probes from the second test in §2 and sites above s/q elsewhere. The mean deficit is o(1) by the collision bound on the remaining probes. The retained cap on outputs of size a is s/a by equal fibers and is also O_H(s/q) initially. The light energy summed over B and the whole original A is O_H(q^(M+β)) by the third test and M>t. Mark zero and A probes where the light squared signs from nonzero surviving B sum to more than one. Call this set E. It has size O_H(q^(M+β)). At every other A probe the normalized collision on the reverse outputs is bounded by

    1 + 2 Σ_{y≠0} h_y² + 2 ≤ 3+2D.

Indeed each heavy sign has absolute value at most h_y and the zero B row contributes one. Trim reverse weights at 4(3+2D)/b there, retaining at least 3/4 mass. This gives the two caps needed in Heavy sites.

All deficits and touched fractions in that argument use π. The fixed reverse weights are dominated by π. On A drops the collision increase of the retained submeasure is bounded in child expectation by the same partner charge by averaging against an independent retained partner. At a renewal we may zero all indices lying in an overweight bin, so retained weights of each index are either its original π weight or zero. The final projection therefore uses graph columns scaled by √(d π_i), with squared distance from the trimmed graph equal to d times the mean deficit. This is the [cap renewal projection](RENEWAL.md) with the weighted Gram convention of (2).

For clarity, the schedule uses T₀=max(q^z,a/s) for current A size a and absolute cap O(q^(−z)), initially z=1−σ. The B size below refers to its current value. Principal widths are at least a constant times l b T₀. On A drops renew z to u,v after steps two and three respectively. A principal B drop uses the reverse cap and resets b. The ignored-run argument of Heavy sites §5 bounds cumulative A loss by 4s per interval and B loss by a constant. A small auxiliary B drop instead pays

    (l a b)²/C ≤ q^(w+3σ+o(1))

from the touched threshold q^(−σ)ℓ⁻³. These bounds hold through any first failed check. The three successive lower exponents on l b T₀ are 2t+β+1−σ, 2t+2u and t+2u+2v. Thus (2) forces the three principal child counts above q^u,q^v,q^f, with extra factor q^(2β) at step two. The needed comparisons are

    2(2t+1−σ)−w>u,     4(t+u)−w>v,      2(t+2u+2v)−w>f,
    1−σ>t>u>v>.267,    f>max(v,κ/2),    v−3σ>.23,   8(.23)>w/2.

Eight auxiliary steps are impossible by the label count. The initial E density and step-two indicator error remain vanishing after their remaining multipliers because

    M+κ−t+5σ = 1−22.24x < 1,        M/2+4σ−u = −.23x < 0.

The step-two error before later multipliers is O(q^(M/2+σ−u−3β/2)). The other deficit and step-three density comparisons of Heavy sites §6 are

    κ<2u,    t/2<v,    (u+σ)/2+2σ<v,    .5+2σ−v−2(1−σ−t)<0.

This verifies the live conditions and excludes termination through step four. The remaining average retained collision is O(q^(−v)) with deficit o(1). The weighted projection gives m≳q^v and now 2(t+u+v+f)+(3/2)v>w contradicts (2). This proves the sufficient condition.

## 5. From agreement to the dimension bound

For d≥q^2.2 use the uniform law. Pair counting gives H=J+1 in both orientations, since transposition preserves kernel dimension on the equal axes. Any k independent inputs and their outputs determine the measurement index because 2^k>J. Apply the [heavy incidence count](HEAVY_SITES.md#1-incidences-of-heavy-sites) to sites with probability ≥τ. If m=Σ_{y≠0} h_y then

    d (m−J)₊^k ≤ (m/τ)^k.

This uses at most J forbidden inputs in the span before each choice, since 2^(k−1)≤J. As 70kx≤70/32<2.2, τ d^(1/k) tends to infinity. Hence m≤2J eventually, and (1) follows with D=2J. Combining q^w with the initial charge d²μ≥d²/q gives the stated dimension exponent.

For q≤d<q^2.2 the same mean bound gives W≳_J q^3.5 by [All counts](ALL_COUNTS.md), and 3.5>2.2P. For d<q off-diagonal overlaps at each initial label are at most J/q. The [label spectrum theorem](LABEL_SPECTRUM.md) gives W≳_J d^((√17−1)/2), stronger than required. This covers all relative growth rates.

## 6. Why the square in the site condition matters

For x=1/200 take q=2^(4m) and two blocks X,Y of size √q. Mix a uniform binary linear map of the full space with probability 1−α and a uniform map of the form (u,v) ↦ (0,Gv) with probability α=q^(−1/4), where G is a uniform linear endomorphism of Y. Both components are invariant in law under transposition. The family includes distinct maps agreeing on q/2 inputs.

At a nonzero pure X probe the output law is uniform mixed with an atom at zero. Only zero is heavy for large q, with mass α+(1−α)/q. At any probe with nonzero Y component the second part is uniform on Y, so every mass is ≤1/q+α/√q<q^(−.35). Consequently Σ h_y grows like q^(1/4) over nonzero probes while Σ h_y² tends to one. The normalized collisions are respectively 1+α²(q−1) and 1+α²(√q−1). Including the zero probe, their mean is at most four. This separates the two site conditions for the specified law. The family admits other laws, so this example makes no claim about optimal choice of π.

## Checks and scope

[Exact arithmetic](../experiments/fixed_agreement.py) verifies 69 affine margins including every small-branch axis word. Nonnegativity at zero and strict positivity at 1/200 suffice on the entire half-open interval. [Lean](../Neo/FixedAgreement.lean) checks the incidence exponent, the two density comparisons, the large-output margins and the dimension identity. The run selection, incidence count and spectral projection remain paper proofs. No external priority claim is made.
