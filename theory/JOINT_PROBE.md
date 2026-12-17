# Joint Fourier energy closes the gap for Walsh triples

**Theorem.** In the [independently normalized graph model](PROBE_BALANCE.md), take initial sizes A=V=q with q≤√d/16. At each initial label use any d distinct triples over the field of size q, acting by

    u ↦ a u + b u² + c u⁴.

Then W ≥ c₀ d^p for an absolute c₀>0, with the [Walsh exponent](WALSH.md) p=1.556595837442… . This includes removal of zero atoms in the prescribed corrections, arbitrary depth, either choice of side at each step and label-dependent binary linear compressions. The initial width is d. The usual schedule q=2^floor((2−p)log₂ d) lies in this range for all sufficiently large d and gives the matching upper order.

This closes the [previous exponent gap](PROBE_DRIFT.md) in that range. The proof is asymptotic. The [label spectrum theorem](LABEL_SPECTRUM.md) handles larger fields separately. Neither argument rules out an isolated W<d^p or gives a sharp bound for arbitrary binary linear initializations or unrestricted identity decompositions.

## 1. The two directions share one matrix

Work at one initial label. With a uniform measurement index i, let

    R(u,z) = (E_i (−1)^(z·f_i(u)))².

Use both full axes at first. The sum over u,z both nonzero is at most q³/d by [the distinct character calculation](PROBE_DRIFT.md). Each row and column, **including the zero coordinate**, has nonnegative Fourier coefficients summing to one. For example the row is the character expectation for f_i(u)+f_k(u) with independent i,k. These properties persist on subspaces. In fact these energy and positivity properties, rather than the triple parametrization, suffice below.

Along a label path retain the two probe subspaces from the [initial probe proof](PROBE_BALANCE.md). A drop replaces just one subspace by a proper subspace. At each state mark a probe bad if it is zero or if its sum of R over the other **nonzero** coordinates exceeds 1/16. For any other probe, Parseval on the other subspace and Cauchy–Schwarz give total variation at most 1/8 from uniform on the effective output image. This follows by identifying its dual with the other probe subspace. The old bad set on the axis left unchanged can only shrink. On the replaced axis it simply restricts. Each initial bad fraction is at most 1/q+16q²/d.

The proof tracks the same matrix through all restrictions. A large entry contributes to both directions, so separately propagating two arbitrary exceptional sets loses information.

## 2. Choosing a path with simultaneous estimates

Use x=2−p and the [Walsh recurrence](WALSH.md), t₋₁=t₀=x,

    t_j=(5−R₀)t_{j−1}+(2/R₀)t_{j−2},   R₀³−5R₀²+2=0,  4.9<R₀<5,
    n_j=Σ_{1≤i<j} t_i + t_{j−1}+t_{j−2},       2n_j=p+t_j.

Here R₀ denotes the scalar root. We argue by contradiction for sufficiently large d, assuming W<2⁻²⁴ d^p. Thus λ=q/d^x>2²⁴ by the initial overlap 1/q or larger. Both bad fractions start below 1/8.

Track a uniform random label history up to termination, a bad fraction above 3/4, or J drops, including the crossing step, where

    J=ceil(log₄ log₂ d)+3.

At a live label let v be the size of the probe subspace U being restricted, b the child size and η the maximum kernel hit probability on a nonzero displacement. As in [the single-set argument](PROBE_DRIFT.md), the mean independent charge here is at least γη for γ=3/16. Any label admitting a drop contributes at least γ times the product of its two effective sizes to the number of active atoms. This uses only the current good fraction and the common uniform measurement law.

We will request finitely many tests before choosing each child. For a real function f on U, let Δ(f) be the positive part of its increase in average on restriction. Character orthogonality gives

    E_child Δ(f) ≤ η ‖f̂‖₁.

Two useful costs D(f) bounding this Fourier norm are √k for the indicator of any k points, and k for a sum of k full rows or columns of R. The latter uses positivity and the value one at zero. Empty tests can be omitted. Include the current bad set on the restricted axis and the degree class tests specified in §4. All sets and functions tested are fixed before the child is sampled.

Use T=exp(O((log log d)²)) large enough to bound the number of tests per label, as counted below. On a drop charge proxy width H=L times the two current effective sizes and proxy mass

    s=max(1/C,1/b) + (1/T) Σ_tests Δ(f)/D(f),

where C is the number of children. Use the same width and s=1 at live termination, zero proxies otherwise. A child without a drop has zero increases. The [path calculation](PROBE_DRIFT.md) gives E H≤N/γ and E s≤4α/γ at each layer of width N and independent mass α. Indeed the first term of s has conditional mean at most 3η and the tests together at most η. Hölder gives a path with

    (Σ (H²s)^(1/3))³ ≤ (4/γ³) W < 2⁻¹² d^p.

Index only drops and live termination. Before step j assign role j−1 to the most recently replaced axis and j−2 to the survivor, breaking the initial tie arbitrarily. Write H_j=G_j d^n_j. Each axis in role i has size F d^t_i with F≥1, and G_j dominates both factors F. Indeed G₁=λ², and inductively the label count is at least the product of d^t_i over earlier drops. The budget implies

    s_j ≤ 2⁻¹² G_j⁻² d^(−t_j),      C,b ≥ 2¹² G_j² d^t_j.              (1)

This excludes live termination, proves the size induction and gives G_{j+1}≥G_j⁴, from the two new factors alone. If the newest axis is replaced again at j≥2, the older survivor adds a further factor d^(t_{j−2}−t_{j−1}) to that lower bound. Each test on this path satisfies Δ(f)≤T s_j D(f).

There cannot be J drops, since (1) would force b>q. It remains to show that the path cannot cross the density threshold.

## 3. Uniform slack and the easy schedules

The recurrence gives, for j≥1,

    .489 ≤ t_j/t_{j−1} ≤ .916,        .44 ≤ t_j/t_{j−2} ≤ .49.

The first interval holds at j=1 and maps into itself under r ↦ 5−R₀+2/(R₀r). The second follows by substitution, using t₀/t₋₁=1 separately. In particular t_J log d grows at least as a fixed positive power of log d by the definition of J. Throughout the proof any fixed power of T or J is therefore negligible compared with d^(c t_J) for any fixed c>0.

The bad fraction increase at a drop is at most T s_j √v. Since v≤G_j d^t_{j−2}, this is at most

    T G_j^(−3/2) d^(t_{j−2}/2−t_j).                                (2)

If λ≥d^.002, then log_d G_j≥.004·4^(j−1). For j=1,2,3 the respective exponent differences in (2) are below .006, .024, .096 strictly. From j=4 the penalty is at least .384, larger than x/2. Thus the total increase is o(1).

Otherwise consider only the alternating prefix **and the first step repeating the newest axis**, if any. After a repeat at j≥2, log_d G_{j+1}≥.084 t_{j−2}. For every later k the positive exponent in (2) is at most .06 t_{k−2}≤.06 t_{j−2}. The penalty is at least .126 t_{j−2}. These increases also sum to o(1).

## 4. Energy along an alternating prefix

Assume λ<d^.002. Give each nonzero point on an axis of size F d^t_i weight 1/F. The **mass** of any submatrix is the sum of its entries times the two point weights. Omit zero coordinates throughout mass calculations. Let E_j be the mass of the whole matrix after j alternating drops. Initially

    E₀ ≤ q³/(d λ²) = λ d^(3x−1) ≤ d^S,       S=.334.

We prove, with Fibonacci numbers P₀=P₁=1, P_j=P_{j−1}+P_{j−2},

    E_j ≤ U d^(S/P_j),                 U=exp(O((log log d)²)).        (3)

Here and below U can be chosen once, independently of j≤J.

### First drop of a pair

Partition the entries recursively. Start with the full nonzero rectangle. At each alternating drop i, in each current rectangle group the points on the axis about to be restricted by their weighted sum over the opposite part of the rectangle. Use dyadic intervals [h,2h), ignoring zero rows. Each positive entry is at least d⁻² because it is a squared average of signs. The point weights are between 1/q and 1, so positive row sums are between d⁻²/q and q. There are O(log d) groups per rectangle. Intersect each group with the sampled subspace and carry these rectangles forward. Transpose the description when changing sides. Up to J steps there are at most (O(log d))^J rectangles at any level. Test each group's indicator, and at the next alternating drop test the sum of full rows indexed by the surviving points of each such group. This proves the asserted bound on T, including the bad-set test.

For a group of k points let K=k/F be its weighted count. Write K′ for its weighted count after restriction, using the new factor F′=b/d^t_i. From the indicator test and (1),

    K′ ≤ d^(t_i−t_{i−2}) K + T G_i⁻² √k
       ≤ (1+T) min(K,√K).                                          (4)

For the first term use K≤d^t_{i−2} and 2t_i≤t_{i−2}. For the second use F≤G_i and k≥1. If X is the parent rectangle mass before the drop and Y the restricted group's mass, then

    X ≥ hK,        Y ≤ 2hK′ ≤ 2(1+T) X.

### Second drop of a pair

At j=i+1 restrict the opposite axis, of size v=F d^t_{j−2}. Let Z be any descendant mass after this restriction, before or after splitting the group further. If there are k′ surviving points in the first group, apply the full-row test with D=k′. The sum on those rows over the old opposite axis, **including zero**, is at most k′+E_i F′ F. The full matrix dominates the rectangle entrywise. Multiplying the new average by d^t_j/F′ therefore gives

    Z ≤ d^(t_j−t_{j−2}) E_i + (1+T) K′.                              (5)

Indeed the extra zero term is K′ d^t_j/v≤K′, and the test error is at most T K′ by (1). Using full rows here avoids any assumption of Fourier positivity for a truncated row.

Either Z≤2 d^(t_j−t_{j−2}) E_i, called the background bound, or

    Y Z ≤ 4(1+T) h (K′)² ≤ 4(1+T)³ X.                               (6)

Thus two successive drops use the same group count twice. This is where the proof improves on iterating the separate square-root estimates.

### Backwards along the rectangles

Fix any nonzero final rectangle at level j, with ancestral masses M₀,…,M_j. Set C₀=4(1+T)³. We have M_i≤C₀ M_{i−1} and either the background bound at i≥2 or M_i M_{i−1}≤C₀ M_{i−2}. Let k be the last background index, or 0 if none. With y_i=log(M_i/C₀), each product inequality gives y_{i−2}≥y_{i−1}+y_i. Using y_{j−1}≥y_j−log C₀ and iterating backwards gives

    M_j ≤ C₀² max(1,M_k)^(1/P_{j−k}).

For k=j this is immediate. For k=0 it yields the desired power. For k≥2, use (3) inductively at k−1. The numerical slack needed is

    S/P_{k−1} + t_k − t_{k−2} ≤ S/P_{k+1} − c t_{k−2}                (7)

for an absolute c>0. For k=2,…,7 direct substitution gives strict inequalities. For k≥8, S/P_{k−1}≤.51 t_{k−2}, with strict slack already at 8 and 9 and geometric improvement every two steps since P_{i+2}/P_i≥2.5 for i≥2 and t_{i+2}/t_i≥.44. Thus the factor 2U in the background bound is absorbed for large d and M_k≤d^(S/P_{k+1}). Since P_j≤P_{k+1}P_{j−k} by Fibonacci addition, the desired power follows again. Sum over the rectangles, taking U=T C₀² with T also bounding their count. This closes the induction.

## 5. From energy to the stopping rule

Before any drop j on the alternating prefix, or at the first repeat, the axis about to be restricted has at most

    1 + 16 F₁ F₂ E_{j−1}

bad points, where F₁,F₂ are the current size factors. This follows by summing the nonzero row energies and adding zero. Since F₁ F₂≤G_j, the indicator test, (1) and (3) bound the density increase by

    5 T √U d^(S/(2P_{j−1})−t_j).

Here S/P_{j−1} ≤ 1.9 t_j for every j≥1. Check j=1,…,4 directly and propagate by the same two-step ratio bounds. The increases therefore sum to o(1). Together with §3, neither axis can reach bad density 3/4. This contradicts the stopping alternatives and proves the theorem. Bounded d are covered by reducing the absolute constant using W≥1.

## Verification

[Exact checks](../experiments/joint_probe.py) bracket the recurrence, test the finite inequalities and verify the positive Fourier coefficients and two successive restrictions on small triple families. [Lean](../Neo/JointProbe.lean) checks a weighted positivity inequality, the product dichotomy and a backwards Fibonacci step. The path, partition and asymptotic arguments are paper proofs. No priority claim is made.

The [structured exception argument](MASKED_PROBE.md) applies the same recurrence after removing selected frequencies from both axes. It covers alternating trace families for which the original count of bad probes is maximal.

[The matrix code extension](PROBE_SLICE.md) verifies the energy condition for subsets of arbitrary maximum rank distance completions with four agreements and allows a small power of d such groups.
