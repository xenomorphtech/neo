# Sharp cost for coupled blocks

The [common-subspace example](PROBE_CONVOLUTION.md#3-an-obstruction-to-further-mass-estimates) preserves a positive amount of light collision mass at every first child. Nevertheless, for that initial family the infimum over complete graph chains, allowing a fresh choice of the first compression, is

    Θ(q^(p/x)) = Θ(d^1.56024780688…),      x=2−p,    p=1.556595837442… .

Here d=q^2.25. The exponent depends on fixing q as in the example. The infimum includes the prescribed initial correction. We prove a more general result using the two marginal laws alone.

## 1. The two-block theorem

In the [independently scaled graph model](PROBE_BALANCE.md) take d≥16, initial axis sizes q, and L₀ labels. Let μ be the initial maximum off-diagonal overlap averaged over labels. At each label use binary direct sums, with input and output block sizes a,b such that ab=q and

    q^ε ≤ a ≤ q^(3/8)

for fixed ε>0. The splitting may depend on the label. Under the uniform index i write the maps as (x,y) ↦ (S_i x, T_i y). Assume

* At each nonzero x the small-block output S_i x is uniform.
* The large-block output T_i y is uniform at each nonzero y, and outputs at any two different nonzero y are jointly uniform.

There is no independence condition between blocks and no pair agreement bound. Then, with removal of all later zero atoms allowed,

    inf W = Θ_ε(d²μ + L₀² q^(p/x)).                              (1)

In particular W ≳ d^p by μ≥1/q, considering q≤d^x and q>d^x separately. Here and below x in an exponent denotes the Walsh parameter.

## 2. Separating the two kinds of probes

A probe is pure if at least one block is zero, and mixed otherwise. Use the joint squared sign matrix

    R((x,y),(u,v)) = (E_i [ (−1)^⟨u,S_i x⟩ (−1)^⟨v,T_i y⟩ ])².

Every entry with a mixed probe and a nonzero pure probe vanishes, in either order. Exactly one nonconstant sign remains and the corresponding marginal is uniform. On nonzero pure pairs the only ones are on opposite blocks, with total energy 2(a−1)(b−1). This is of order q, too large for the unmodified [joint energy estimate](JOINT_PROBE.md).

For each fixed x,u≠0 the small sign is a unit vector in the real function space of the uniform index. The large signs indexed by y,v≠0 are orthonormal. Different y use joint uniformity, and for a common y distinct v give a nontrivial character. Bessel's inequality gives

    Σ_{y,v≠0} R((x,y),(u,v)) ≤ 1,
    Σ_{both probes mixed} R ≤ (a−1)² ≤ q^.75.                        (2)

The two families can be functions of the very same random bits.

Replace R on nonzero pure pairs by zero, leaving all other entries unchanged, including the two axes through the zero vector. Call the result E. Every mixed row and column is unchanged. A nonzero pure row or column is now the delta function at zero. The zero row and column are constant one. Hence every full row and column still has nonnegative Fourier coefficients summing to one, also after restriction to any subspace. The bounds on the Fourier absolute sums are needed for the full-row tests in the alternating part of the joint energy proof.

## 3. Transfer at fixed q

Here are the details of the scale change and the exceptional probes. They also give a criterion beyond block maps. One may use any matrix E in [0,1] equal to one on the zero axes, dominating R on every row or column outside its respective exceptional set, with total energy off the zero axes O(q^.75) and uniformly bounded Fourier absolute sums of rows and columns. Each exceptional set must be covered by a bounded number of subspaces of density O(q^−ε). We may enlarge it to their union and include zero.

For the proof raise every entry below q⁻⁴ to q⁻⁴, keeping the notation E. This adds at most q⁻² to the energy and at most q⁻³ to any row or column Fourier absolute sum, since there are q coefficients each changing by at most q⁻⁴. Restriction groups coefficients and preserves the bound. This rounding lets d grow independently of q.

At every stage declare all surviving exceptional probes bad. For the others use the old test that the sum of E over the nonzero opposite probes exceeds 1/16. For a good probe E bounds the true energy term by term, so its projected output law has total variation at most 1/8 from uniform by Parseval. In the block case the two exceptional subspaces on each axis have densities 1/a and 1/b. Track each separately by its indicator. The normalized Fourier absolute sum of a subspace indicator is one by character orthogonality, even after restriction. Track the energy-based bad indicator separately, excluding the exceptional set. Its count is at most 16 times the current nonzero energy. On the axis left in place that set can only shrink.

Write D=(q/2²⁵)^(1/x) and run [Joint probe, §§2–5](JOINT_PROBE.md) with D in the schedule wherever that proof uses d for the size parameter. Keep the actual d indices in the graph and the averages. Normalize every label count by L₀, and consequently divide the cost budget by L₀². This is valid because the path width is linear in the label count, child multiplicities do not change, and uniform label marginals are preserved. We argue under W/L₀² < 2⁻²⁴ D^p for large q.

* The required initial ratio λ=q/D^x=2²⁵ holds by choice. The initial bad density is O(q^−ε+q^−.25). The path proof for later layers uses no initial correction inequality once the ratio is given. The extra bounded number of indicators fits within the test allowance T by increasing its implicit constant. Each exceptional density increases by at most T times the selected mass proxy at a drop. The sum is at most O(J T D^(−t_J))=o(1), with J=ceil(log₄ log₂ D)+3 and t_J from the Walsh recurrence.
* Initial weighted energy is O(q^.75/λ²)≤D^.334 for large q since .75x<.334. The rounded minimum q⁻⁴ gives O(log D) dyadic groups per rectangle. Apply the alternating rectangle estimates to E. For a test summing k′ full rows use norm bound C₀ k′ for a fixed C₀≥1 by the preceding Fourier check. This replaces T by C₀ T in the upper estimates of §§4–5, preserving its allowed growth. The zero-axis term remains exactly k′. The Fibonacci bound and the bad-count estimate of §5 apply to the energy-based indicator alone. The estimates after a repeated axis in §3 use only the ambient size of the restricted axis and hold for this indicator as well.
* Thus the energy-based density increases by o(1) in total and the exceptional densities remain o(1). The stopping threshold cannot be reached, and the label-growth contradiction gives W ≳ L₀² q^(p/x). Bounded q follows from terminal width at least L₀. The initial block separately costs d²μ in cubed units.

For the upper bound use the [rounded Walsh compressions](WALSH.md#rounding-without-a-growing-cost-factor) with u=(log₂ q)/x, starting on the given maps. The dimensions and displacement collision bounds of every later correction are independent of the maps. The widths there multiply by L₀ and the masses do not increase. This gives later cubed cost O(L₀² q^(p/x)). Adding the initial cube root and using (a+b)³≤4(a³+b³) proves (1). No special form of the individual compressions is assumed for the lower bound.

## 4. Applying the result to the common subspace

In the example a=q^.06, b=q^.94. Each complete cycle of the small constant coefficient c₀ gives uniform output at nonzero input. In the large block d is a multiple of b², so for each fixed higher coefficient the first two coefficients run over every pair. At distinct nonzero y,z the binary-field polynomial evaluations have coefficient determinant yz²+zy²=yz(y+z)≠0. This proves the pair property even for arbitrary enumerations of the field elements and any coupling preserving these marginals.

The initial overlap is between 1/q and 2⁴¹/q. With L₀=1, d²μ=Θ(q^3.5) while p/x=3.51055756549… . Thus (1) gives the claimed exponent. The lower bound also holds if the specific cheap first step is prescribed. The matching upper bound allows the first step to vary.

[Energy on narrow strips](STRIP_ENERGY.md) extends the cost formula to some nonuniform marginal laws and nonzero cross terms, with a separate test for the energy that reaches ordinary probes.

## Checks and limits

[Finite checks](../experiments/block_energy.py) use six couplings on blocks of sizes 4 and 16, verify both orientations and all binary hyperplane restrictions, and bracket the scale inequalities. [Lean](../Neo/BlockEnergy.lean) proves the mixed Bessel estimate using the [finite Bessel lemma](PROBE_SLICE.md), a character cancellation step and two scalar inequalities. The scale transfer and asymptotic theorem are paper proofs. The argument does not establish that arbitrary fixed-agreement families admit this separation. No priority claim is made.
