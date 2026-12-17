# Reaching a concentrated probe subspace

A cheap chain must select exceptional probes along nearly every random history. A large exceptional subspace can exist and still be too costly to select. The key estimate uses the squared Fourier transform of a trimmed output law to control a restriction even when some displacements have no occupied partners.

## Results

Use the [independently scaled binary graph chains](PROBE_BALANCE.md) with the prescribed width-d initial correction, pruning all later zero atoms if desired. Write W for the cube of the sum of (N²α)^(1/3) over corrections of width N and mass α, including termination. Put p=1.556595837442… and x=2−p as in [the Walsh schedule](WALSH.md).

Fix a common law π on measurements. At each initial label, in each orientation, call an original probe bad if its output law P under π satisfies

    Σ_y min(P(y),s/V) < 1/2,

where V is the original output size in this orientation and s≥1. Thus fewer than V/(2s) sites carry more than half the mass (take P(y)>s/V). Choose a nonnegative function f majorizing the bad indicator, separately for each label and orientation. Write ρ for its mean and M≥1 for an upper bound on the sum of absolute normalized Fourier coefficients. Fix these functions before sampling a history.

* **Sharp bound.** For fixed s and c>0, suppose every such test has ρ≤d^(−c) and M≤exp(√ln d). Then W≥c₀(s,c)d^p. There is no requirement on the fraction of good probes inside arbitrary subspaces.
* **Necessary condition.** Fix 0<ε≤1. If W≤d^(p−ε), put s=d^σ with σ=ε²/1000. For sufficiently large d depending on ε, for every π, with probability at least 1−d^(−ε/8) a uniform history visits a state with both effective sizes ≥s and more than three quarters bad probes on one of its two axes. For that initial label and orientation,

      ρ ≥ d^(−ε/8)    or    M ≥ d^(ε/4).

The history starts at a uniform initial label and takes a uniform child at each step. Badness always refers to the original output law. The probabilities hold separately for each π. The second result implies the same fraction of initial labels must admit an offending orientation.

## A smoothed restriction inequality

At a live label at least a quarter of each current probe space is good. Write U for the probe space being restricted, v=|U|. Its dual is the current effective output space. A child has kernel D on that output, replacing U by U′=D^⊥. For w≠0 put c(w)=Pr_child(w∈D). At a current input u write m_u(y) for the maximum c(y+y′) over distinct occupied partners y′ of output y, zero for an empty maximum. Let a be the average of m_u(y) over uniform input and π. Then

    E_child (mean_U′ f − 2s mean_U f)₊ ≤ 16s a M.                 (1)

Indeed choose a good input u with π-average of m_u at most 4a. Use the [fixed trimmed weights](PROBE_OCCUPANCY.md) for this input and normalize to probability λ on the effective outputs. Their mass before normalization is at least 1/2. Equal fibers of the quotient give max λ≤2s/v, and λ is dominated by twice the original law pushed forward. For the difference law r(w)=Σ_y λ(y)λ(y+w),

    v r(0) ≤ 2s,
    v c(w) r(w) ≤ 2s Σ_y λ(y)m_u(y) ≤ 16s a       (w≠0).

Only occupied pairs contribute. In particular c(w) may equal one when r(w)=0.

On U let g(t)=(Σ_y λ(y)(−1)^⟨t,y⟩)². It is nonnegative with g(0)=1 and normalized Fourier coefficients r. Therefore

    F(z)=Σ_{t∈U} g(t) f(z+t) ≥ f(z),
    mean_U′ F = v Σ_{w∈D} r(w) f̂_U(w).

Here f̂_U is the normalized transform of the restriction. Its absolute sum is at most M because restriction groups original characters by their images. The zero term is at most 2s mean_U f. Bound the other terms by absolute values and average over children to obtain (1). A direct estimate with multiplier one can fail even for an injective map on the occupied sites. In two bits keep only the low bit, occupy 00 and 01, and test the indicator of the surviving dual line. Its mean doubles at zero partner cost.

## The stopped history

Stop on first seeing more than three quarters bad on either axis, including at the root. Use the [occupancy definitions and estimates](PROBE_OCCUPANCY.md) with 16s≤K<32s a power of two and δ=1/(64K²). A large drop touches retained mass at least δ on average. A run without large drops starting with both sides above K loses less than a factor K per side. This remains true through the stopping step. At a first factor-K crossing the opposite probes used in the run proof were unchanged by that last step and still have at least a quarter good.

At a large drop with C children and new effective size b use proxies

    H = L times the product of the two current effective sizes,
    h = max(1/C,1/b) + (mean_U′ f − 2s mean_U f)₊ / M,

with L the current label count and the test for the axis being restricted. At live termination use the same H and h=1. Otherwise use zero, including after stopping. Retain the step that triggers stopping. The occupancy width and mass bounds and (1) give at each layer

    E H ≤ (s/δ)N,       E h ≤ (32+(4s+1)/δ+16s)α.

For Y=(Σ (H²h)^(1/3))³, Hölder therefore gives

    E Y^(1/3) ≤ (B W)^(1/3),     B=(s/δ)² (32+(4s+1)/δ+16s).

The proxy sum excludes the initial correction. Suppose W≤d^p/K⁸ and consider histories with Y<d^p/(D₀ K⁸), D₀≥1. Both initial sizes are at least K⁸d^x by the initial overlap bound. Index only large drops and live termination. Use the nonincreasing Walsh sequence t₋₁=t₀=x,

    2(Σ_{1≤i<j}t_i + t_{j−1}+t_{j−2}) = p+t_j,    t_j ≥ .4 t_{j−2}.

As in the occupancy induction, put G₁=1 and G_j=L/(K^(2j)d^(Σ_{1≤i<j}t_i)) for j≥2. The sorted sizes before step j are at least d^t_{j−1}/K^j and d^t_{j−2}/K^j respectively. Indeed either survivor suffices, a run costs at most K and the new side exceeds d^t_j by the following budget calculation. We have H≥G_j d^((p+t_j)/2), using the initial slack for j=1. Thus

    h < D₀⁻¹ K⁻⁸ G_j⁻² d^(−t_j).

This excludes live termination and forces C,b>D₀ K⁸ G_j² d^t_j. Consequently G₂≥D₀K⁴ and G_{j+1}≥D₀K⁶G_j³ for j≥2 whenever those steps occur.

Choose J so this growth would force L>√W at index J, and d^t_J/K^J>Ks. The latter validates all run starts and keeps both sizes above s through stopping. Since every label contributes to actual terminal width, index J is impossible. A finite history must therefore stop at a bad fraction above 3/4. A run increases each test mean by at most K by nonnegativity. A large drop increases the affected mean to at most 2s times the old mean plus M h. Iterating through at most J drops and J+1 runs gives for the offending test

    3/4 < K^(2J+2) (ρ + J M D₀⁻¹ d^(−t_J)).                      (2)

## Two parameter choices

For fixed s suppose W<d^p/(8BK⁸). Take D₀=1 and J=ceil(log₃ log₂ d)+3. Markov applied to Y^(1/3) gives the required budget with probability at least 1/2. Iterating the cubic growth gives G_J≥K^(4·3^(J−2))>d if reached. Also t_J ln d grows at least as a constant times (ln d)^(1+ln(.4)/(2 ln 3)), whose exponent exceeds 1/2. Thus the run condition holds and the right side of (2) tends to zero under the sharp bound hypotheses. Bounded d are covered by W≥1.

For the necessary condition take D₀=d^(ε/2) and J=ceil(log₃(4/ε))+3. Since BK⁸=O(s¹⁷), the probability of missing the proxy budget is at most (BK⁸ d^(−ε/2))^(1/3)≤d^(−ε/8). Now G_J≥D₀^(3^(J−2))>d if reached. The [occupancy estimates](PROBE_OCCUPANCY.md) t_J>.01ε and (J+2)σ≤.008ε ensure the run condition and K^(2J+2)≤d^(.017ε) for large d. If both alternatives fail, (2) is impossible.

## A whole bad subfield for every weighting

Let q=4^floor(x log₄ d)=2^n for large d, and F the subfield of size √q. With absolute trace pairing use the binary alternating maps defined by

    Tr(z f_a(u)) = Tr(Σ_{j=1}^5 a_j (u^(2^j) z + u z^(2^j))),    a∈F⁵.

There are q^(5/2) choices, enough for d. Distinct coefficient tuples agree on at most 2^10 inputs. Indeed the difference map has Frobenius shifts ±1,…,±5 by trace invariance. Raising to power 32 gives a nonzero polynomial with distinct possible exponents 2^0,…,2^4,2^6,…,2^10 when n>10. Hence the initial correction costs O(d²/q). The [Walsh upper schedule](WALSH.md) applies unchanged since rounding the two initial bit sizes down by at most one extra bit only reduces the widths and required hash degrees.

Include a full batch varying a₁,a₂ freely with the rest fixed and take π uniform on this batch. For u,z∈F the form vanishes for **all** tuples by relative trace. Thus for any weighting, each u∈F sees at most √q outputs and fails the s=4 test for large q. Symmetry gives the same obstruction in reverse.

Outside F the batch has output probabilities at most 4/q. Indeed a character z with nonzero expectation requires both

    A=u²z+uz² ∈ F,       B=u⁴z+uz⁴ ∈ F

by orthogonality and relative trace. For z outside {0,u}, A≠0 and the roots of A X⁴+B X²+A² X are precisely the binary span of u,z by substitution and degree. This span is invariant under conjugation over F, so contains both u and its conjugate, which are independent. Thus z lies in their span, giving at most four characters including 0 and u. Fourier inversion gives the cap.

The indicator of F has mean q^(−1/2) and Fourier absolute sum one. The sharp bound applies in both directions even though the hereditary occupancy hypothesis fails for every weighting. Also the [small mask test](MASKED_PROBE.md) with subpolynomial mask size leaves order q unit-energy pairs in F×F, exceeding d^o(1) q³/d. This example attains Θ(d^p) in the prescribed graph model. It leaves open arbitrary exceptional sets and the unrestricted smooth margin.

[Integer checks](../experiments/probe_reach.py) cover the smoothing bound and character sets. [Lean](../Neo/ProbeReach.lean) checks three scalar inequalities only. The path and field arguments are paper proofs. No priority claim is made.

The [local Fourier criterion](PROBE_LOCAL.md) allows the norm budget to depend on the surviving probe space. A curve example shows why a single global bound can be too expensive even at low pair overlap.
