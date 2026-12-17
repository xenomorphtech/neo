# Fourier complexity on the surviving probe space

Low pair overlap does **not** force a small global Fourier majorant. We give a family at the Walsh scale with overlap O(1/q) in which every sparse majorant of the bad probes costs Ω(q^(1/14)) in Fourier absolute sum, for every measurement law. Nevertheless its optimum graph cost is Θ(d^p). The relevant bound can be recomputed on each surviving probe space.

## A local criterion

Use [the stopped history and bad probes](PROBE_REACH.md) in the independently scaled binary graph model. The width-d initial correction is prescribed and later zero atoms may be pruned. Write p=1.556595837442… and x=2−p. Fix s≥1, c>0, C≥1 and 0≤θ<.4. Suppose one common measurement law π admits a fixed nonnegative majorant f of the bad indicator at each initial label in each orientation, with

    mean f ≤ d^(−c),       ‖Fourier(f restricted to U)‖₁ ≤ C |U|^θ      (1)

for every binary subspace U of that probe axis. Fourier coefficients use the uniform average on U. Then W≥c₀ d^p with c₀>0 depending only on the fixed parameters.

**Proof.** In the smoothed restriction inequality use M_U=C v^θ where v=|U|. This is known at the parent before sampling the child. Divide the positive excess in the proxy h by this local value. The estimates for expected width and mass are unchanged. As in the [fixed-s proof](PROBE_REACH.md), suppose W<d^p/(8BK⁸) and select a path with proxy budget Y<d^p/K⁸. Here K, B are the constants there. The same size and label induction forces a bad fraction above 3/4 by J=ceil(log₃ log₂ d)+3 large drops.

Keep the actual width surplus g=H/d^n_j at large drop j, where H is the current label count L times the two effective sizes and

    n_j=Σ_{1≤i<j} t_i + t_{j−1}+t_{j−2},        2 n_j=p+t_j.

We have g≥1 and **v≤g d^t_{j−2}**. Indeed the opposite side is at least d^t_{j−1}/K^j, and for j≥2 the induction gives L≥K^(2j) d^(Σ_{1≤i<j} t_i). At j=1 both sides are at least K⁷d^x after the first run. Thus the additive error in the mean at each large drop satisfies

    M_U h ≤ C K⁻⁸ g^(θ−2) d^(θ t_{j−2}−t_j)
          ≤ C d^(−(.4−θ)t_J),

using t_j≥.4 t_{j−2} from the [Walsh recurrence](WALSH.md). A run without large drops can increase a nonnegative mean by at most K. A large drop multiplies it by at most 2s before the additive error. The offending mean is therefore at most

    K^(2J+2) (d^(−c) + JC d^(−(.4−θ)t_J)) = o(1).

Indeed t_J ln d grows at least as a positive power of ln d. This contradicts the stopping fraction and proves the claim for large d. Reduce the constant for bounded d using W≥1.

## An additive condition that implies (1)

Let Z be a union of subspaces such that any at most four distinct components form a direct sum. Include zero. On any U of size v let n_i count the nonzero points of each component inside U, T=Σ n_i and m=max n_i. All sums of two nonzero points from different components are distinct up to order. An equality would give a relation among at most four components, so the summands must match. Hence

    (T−m)² ≤ T²−Σ n_i² ≤ 2v.

Keep the largest intersection as a whole subspace. Its indicator has Fourier absolute sum one. The remaining T−m points have indicator norm at most √(T−m) by Parseval and Cauchy–Schwarz. Thus the indicator of Z has local norm at most 1+(2v)^(1/4). This proves (1) with θ=1/4 when the original density is polynomially small. In fact the same argument works if each mixed sum has at most O(v^δ) unordered representations on U for fixed δ<.6, provided components intersect only at zero. The exponent becomes (1+δ)/4.

## A family forcing polynomial global norm

Let E have order Q=2^floor((x/14) log₂ d), put q=Q^14 and work on E^14 as a binary space. Use the coordinatewise absolute trace pairing. We construct d binary linear maps with the following properties for all sufficiently large d.

1. Each distinct pair agrees at most O(1) times, with an absolute but large constant.
2. For every measurement weighting the forward bad probes for fixed s include the cone Z of the rational normal curve. Its lines have directions

       (1,t,t²,…,t^13) for t∈E,       (0,…,0,1).

3. Under uniform weights and s=8 all other forward probes are good. In reverse the bad probes lie in the subspace supported on the first two coordinates.

Any four of the curve directions are independent over E by the Vandermonde determinant, using the first three coordinates for three finite points when the last direction occurs. Hence the lines satisfy the direct sum condition over the binary field. The cone has size 1+(Q+1)(Q−1)=Q². Both exceptional sets have density Q⁻¹². The local criterion applies in both directions. Conversely, the initial correction costs O(d²/q)=O(d^p), and the [Walsh upper schedule](WALSH.md) applies with the initial bit sizes rounded down by at most 13 extra bits. Thus these initial maps achieve sharp order in the graph model.

**Why no cheap global majorant exists.** Choose a uniform curve line then a uniform point on it, including zero. Every nontrivial binary character has expectation between zero and 13/(Q+1). Indeed averaging on a line tests whether its direction annihilates the coefficient vector over E, by nondegeneracy of trace. A nonzero polynomial of degree ≤13 has at most 13 finite roots, or at most 12 if its leading coefficient vanishes and the point at infinity counts. For any nonnegative majorant f of the bad indicator for any weighting,

    1 ≤ E_line,point f ≤ mean f + (13/(Q+1)) ‖f̂‖₁.

Thus mean ≤1/2 forces norm at least (Q+1)/26. For the cone itself the sum of the Q+1 line indicators is a majorant of norm ≤Q+1 and mean (Q+1)/Q^13. This pins down the order for the uniform weighting. It excludes the subpolynomial global criterion as a universal consequence of low overlap.

## Construction of the maps

Number input coordinates from 0 to 13. Write τ for squaring on E. The first two output coordinates R(x), S(x) are paired sums with independent uniform coefficients a_{ji} in E,

    (R,S) = Σ_{j=0}³ Σ_{i=0}^{13−h_j} a_{ji} (τ^j x_i, τ^j x_{i+h_j}),
    h_j = 8/2^j.

There are 41 coefficients. Each other output coordinate is an independent sum of all τ^j x_i for 0≤j≤32, 0≤i<14 with independent uniform coefficients.

On a finite curve line S=t⁸ R identically. On the last line R=0. Consequently at most q/Q outputs occur on the cone for any selection of maps, implying badness when Q>2s. Off the cone the adjacent pairs at j=3 span E². Otherwise the two shifted lists (x₀,…,x₁₂) and (x₁,…,x₁₃) are proportional or the first is zero, exactly the curve condition. Hence a random map has uniform output at every exterior probe. At a reverse probe with a nonzero coordinate beyond the first two, varying just the degree-zero coefficients in the corresponding row makes the transposed output uniform.

## Pairwise overlap via polynomial elimination

A difference of independent random maps has the same distribution as one map. We bound the probability of a large kernel. Work with formal polynomials in τ acting by composition, so τ a=a² τ. A product of nonzero polynomials is nonzero and degrees add by the leading coefficient rule. A nonzero polynomial of τ-degree k has at most 2^k roots as a function on E by ordinary polynomial degree.

First exclude a formal relation P R + H S=0 with P,H of τ-degree at most three, not both zero. For each fixed pair the map from all 41 coefficients to this row is injective as an additive map. Indeed take the least j with a nonzero coefficient vector and the least power ℓ present in either multiplier. At degree j+ℓ the vector of coefficients is a combination of the 2^ℓ powers of that vector and its shift by h_j, padded with zeros. These two vectors are independent by their distinct first nonzero positions. Thus only the zero array gives the zero row. Even the union bound over Q⁸ multiplier pairs costs at most Q⁻³³.

To eliminate a nonzero entry b below pivot a of degrees at most k, solve P a + H b=0 with degrees ≤k. There are 2k+2 scalar unknowns for 2k+1 equations linear over E in the left multipliers. Both multipliers are nonzero since there are no zero divisors. Replace the lower row by the indicated combination. If b=0 simply leave the row alone. This operation preserves every common zero and at most doubles degrees. Excluding the preceding relation ensures that R has a pivot and the second row after elimination has a pivot in another column.

Process the remaining rows in order. Fix earlier rows and their pivot columns. In the new row expose only its entries in those columns, and perform the previous eliminations using multipliers selected from the pivot entries alone. In any one remaining column the result is a fixed row contribution plus a nonzero left multiple of the original entry. That entry was independent and uniform on Q³³ formal polynomials, so the probability of losing every possible pivot is at most Q⁻³³. A union bound over the twelve rows gives total failure probability at most 13 Q⁻³³ including the first pair.

With all pivots present the original rows are left independent over formal polynomials. To see this, take their left multiples with multiplier degrees ≤D. The triangular rows are left independent by looking at successive pivot columns. They are combinations of the original rows with some finite maximum multiplier degree b. Thus the span of the original multiples has E-dimension at least 14(D−b+1) for D≥b. A nonzero relation of degree r would, by multiplying it on the left by 1,τ,…,τ^(D−r), give D−r+1 independent relations by distinct leading degrees. The resulting upper bound 14(D+1)−(D−r+1) is impossible as D grows.

**Bounding the kernel without degree inflation.** Let n=log₂ Q>32. Among formal rows of degree <n, take multiples of each original row with multiplier degree <n−k_i, where k_i=3 for the first two and 32 otherwise. By independence their span has codimension at most Σ k_i=390 over E. Every row in this span vanishes on the common binary kernel. All formal rows of degree <n represent all binary linear functions from E^14 to E, since evaluation is injective by the root bound on each coordinate separately and the binary dimensions agree. Vanishing on a binary subspace of dimension h imposes exactly h independent E-linear conditions by extending a binary basis. Thus h≤390 and each successful pair agrees at most 2^390 times. This is still a very large constant.

## Simultaneous selection

Sample 2d independent maps. As 14/x<33 and d=O(Q^(14/x)), the expected number of failed pairs is O(d² Q⁻³³)=o(d). With probability tending to one there are fewer than d such pairs. For each exterior probe and output in either direction the count of maps realizing that output is binomial with mean 2d/q. Its probability of reaching 8d/q is at most exp(−(8 ln 2−2)d/q) by applying Markov to two raised to the count. The union bound over at most 2q² choices tends to zero. Delete one endpoint of each failed pair and thin to d maps. Counts cannot increase, proving the simultaneous cap and the overlap bound. No explicit efficient selection algorithm is claimed.

## Verification and scope

[Exact checks](../experiments/probe_local.py) verify the formal relation ranks for binary coefficient arrays, all cone incidences in a four-coordinate analogue, mixed sums, 400 restricted Fourier norms and 1,024 evaluations of the full paired formula. [Lean](../Neo/ProbeLocal.lean) checks the mixed sum estimate, the scalar dual certificate and a surplus inequality. The existence proof, elimination argument and path theorem are paper proofs. The example refutes a general shortcut and does not settle the unrestricted optimum or establish priority.

The [quadratic cone construction](PROBE_CONE.md) violates (1) with small overlap averaged over multiple labels. The single-label version remains open.
