# Joint energy away from structured exceptional pairs

A family can fail balance at **every** nonzero probe in both directions and still have the sharp [Walsh cost exponent](WALSH.md). The obstruction is easiest to see for alternating forms. Probe u forces one or more linear constraints on the output, but the constraints change with u. A compression must use the same map at every input of its label. Enough inputs still allow any given displacement to detect that compression.

## A sufficient condition for general binary linear maps

Take the [independently scaled graph model](PROBE_BALANCE.md) with initial sizes A=V=q and initial width d. Allow all zero atoms in the later corrections to be removed. Put p=1.556595837442…, x=2−p and r=(√17−1)/2. For a uniform measurement index i at each initial label define

    R(u,z) = (E_i (−1)^(z·f_i(u)))².

Choose a set B of exceptional **pairs** of nonzero probes at this label. Let s=2^k, k a nonnegative integer. Require both of the following conditions.

* For each input u, every z paired with u in B belongs to the binary span of at most k vectors T₁(u),…,T_k(u), where the T's are fixed linear maps. Require the same property in reverse with possibly different maps. The maps can depend on the initial label.
* The remaining energy obeys

      Σ_{u,z≠0, (u,z) outside B} R(u,z) ≤ s⁴ q³/d.                  (1)

For q≤√d/(16 s^(5/2)), these hypotheses imply

    W ≥ c s⁻⁸ d^p.                                                 (2)

The constant is absolute. If in addition each pair of distinct measurements at each initial label agrees on at most s⁶ inputs, then for **all** q,

    W ≥ c′ min(s⁻⁸ d^p, s^(−17r) d^r).                           (3)

Indeed above the cutoff the [label spectrum theorem](LABEL_SPECTRUM.md) gives effective dimension ≥d/(1+256s¹⁷). For the original Walsh triples one can take the empty set in (1) and use the separate four-root bound for large fields.

### Allowing polynomial constraints

The same proof permits vector-valued maps vanishing at zero whose coordinates are binary polynomials, provided the sum of the degree bounds over the list is at most k in each direction. Omit zero maps. For any fixed displacement w, at least a fraction 1/s of every input subspace satisfies w·T_j(u)=0 for all j. For linear maps this is rank-nullity. In general restrict the binary polynomial Π_j(1+w·T_j(u)) to the subspace. It is one at zero and has degree at most k. A nonzero multilinear polynomial of degree ≤k on a binary cube is one on at least a 2⁻ᵏ fraction. To see this, split on a variable on which it depends. The sum of the two restrictions is nonzero of degree ≤k−1, and at each point where that sum is one exactly one restriction is one. Induct, starting with constants. Reduction to multilinear form does not increase degree.

## Why the exceptional pairs can be removed

Let D equal R off B on nonzero pairs and zero on B and both coordinate axes. Restrict D to the current two probe subspaces as in [the joint energy proof](JOINT_PROBE.md). At each state mark zero and every probe with sum over the other axis greater than 1/16 as bad. As before, the bad set on an axis being restricted just restricts, and that on the other axis can only shrink.

Fix a good input probe u. Identify the current output group of size v with the dual of its probe subspace U. Let H be the intersection of U with the span of the T_j(u). Average the output law P over translations by the annihilator of H, obtaining Q. This retains precisely the Fourier coefficients with frequencies in H. Parseval and Cauchy–Schwarz give

    TV(P,Q) ≤ (1/2) √(Σ_{z in U outside H} R(u,z)) ≤ 1/8,
    max_y Q(y) ≤ |H|/v ≤ s/v.

For any nonzero displacement w in the current output group, extend it to a functional on the original probe space. At least a fraction 1/s of current input probes annihilate all the corresponding constraints, by the preceding argument. For these probes Q is invariant by w. Work up to the first bad fraction exceeding 1/(2s) on either side, including that crossing step. At least 1/(2s) of inputs thus have both properties. Uniform ambient inputs give uniform probes on the effective input subspace.

For each such input,

    Σ_y min(P(y),P(y+w)) ≥ 1−2 TV(P,Q) ≥ 3/4.

The set of occupied sites having an occupied w-partner therefore has P-mass at least 3/4 and Q-mass at least 5/8. Even the weaker overlap 1/2 gives at least 3v/(8s) such sites. These are active whenever a child kills w. Choosing w of maximum kernel hit probability η shows that the mean charge is at least γη and the active count at a label admitting any drop is at least γ times the product of effective sizes, with γ=1/(8s²). Live termination has at least this many occupied sites by the same cap on Q at good inputs. This replaces the uniform-output step in the earlier path proof.

## Quantitative transfer of the joint energy argument

The rest uses [§§2–5 of the joint energy proof](JOINT_PROBE.md). Here are the changes, including the dependence on s when it grows. Assume W<2⁻³² s⁻⁸ d^p. Then λ=q/d^x>2³² s⁸ by the initial overlap. The initial bad fractions are at most 1/q+16s⁴ q²/d≤1/(8s).

* The path selection constant becomes 4/γ³=2¹¹ s⁶. For the selected path this gives proxy cost below 2⁻²¹ s⁻² d^p. In the notation of that proof the step mass is bounded by 2⁻¹² s⁻² G_j⁻² d^(−t_j). The label and size induction, including growth G_{j+1}≥G_j⁴, holds unchanged.
* In the tests of sums of full rows or columns use D. Each nonzero row of R, even on a subspace, has absolute Fourier sum one by positivity. Erasing the zero coordinate and the exceptional entries subtracts at most s point masses of size at most one. A point indicator has absolute Fourier sum one, so the test cost for h rows is at most (1+s)h. This multiplier is absorbed by s⁻² in the path budget up to a factor two. Thus the second-drop estimate (5) there holds with 2T in place of T. Indicator tests are unchanged. Positive entries of D are still at least d⁻², so the counts of dyadic classes and tests are unchanged.
* For λ<d^.002 the initial normalized energy satisfies

      E₀ ≤ s⁴ λ d^(3x−1) ≤ λ^(3/2) d^(3x−1) ≤ d^.334,

  since 3x−1+.003<.334. The degree-class product inequalities and Fibonacci induction now apply with the same exponents. For λ≥d^.002 only the direct indicator estimate is needed.
* In both regimes, and after any repeat, every bound on a bad fraction increase retains the extra factor s⁻² from the step mass. The summed increases are o(s⁻²) uniformly, below the available 3/(8s) for large d. The threshold cannot be crossed. As in the original proof the path cannot terminate or reach the drop cutoff. This contradiction proves (2), after reducing the absolute constant to cover bounded d.

## Alternating forms with arbitrary coefficient subsets

Take a field K of size q=s^m over a subfield F of size s=2^k≥2. Put φ equal to the absolute binary trace on K. Identify K with its binary dual through φ(xy). For each distinct coefficient triple a in K³ use the binary linear map f_a defined by

    φ(z f_a(u)) = φ(Σ_{j=1}³ a_j (u^(s^j) z + u z^(s^j))).

Any d distinct triples may be used per label. The trace representation of alternating forms is classical. See the [binary representation on pp. 86–87 of this Kyoto proceedings paper](https://www.kurims.kyoto-u.ac.jp/~kyodo/kokyuroku/contents/pdf/1687-09.pdf#page=3) and the [historical discussion of alternating forms in Schmidt](https://math.uni-paderborn.de/fileadmin-eim/mathematik/AG-Diskrete_Mathematik/Publications-schmidt/bilinear.pdf#page=1). The issue here is the cost of subsequent graph corrections.

**What defeats the earlier tests.** For every u≠0 and every z in F u the displayed form vanishes identically. The output is confined to the annihilator of F u. For every weighting of the measurements its TV distance from uniform is at least 1−1/s. The same holds in reverse. The unmodified joint energy is at least (q−1)(s−1), and the initial one-label Gram has rank at most q². For fixed s at the Walsh scale q of order d^x, the old q³/d energy estimate fails by a power of d and the starting rank is o(d). Neither of the earlier sufficient criteria gives the sharp bound here.

**What remains after removal.** Choose B to be these nonzero dependent pairs. Multiplication by the k elements of a binary basis of F gives the required maps in both directions. For an independent pair, the first two coefficients of the corresponding character on K³ are

    A=u^s z + u z^s ≠ 0,        B₂=u^(s²) z + u z^(s²).

Both u and z are roots of A X^(s²) + B₂ X^s + A^s X, by expanding. This is a nonzero F-linearized polynomial, so its roots are exactly the s² points of the span of u,z. The number of ordered pairs with these coefficients is at most (s²−1)(s²−s)<s⁴. Parseval on K³ bounds the sum of squared character means by q³/d, proving (1) for every subset.

**Pair overlap.** For a nonzero coefficient difference a, the equation f_a(u)=0 after applying the third power of the s-Frobenius is

    Σ_{j=1}³ (a_j^(s³) u^(s^(3+j)) + a_j^(s^(3−j)) u^(s^(3−j))) = 0.

Indeed the trace pairing moves a Frobenius on z to its inverse on the other factor. The displayed polynomial has distinct formal degrees and is nonzero, so there are at most s⁶ roots. The bound is vacuous for smaller fields but remains valid. This proves (3).

For fixed s, take q=s^floor(x log_s d). Eventually q³≥d. The initial mass is at most s⁶/q and all later steps of the [Walsh upper construction](WALSH.md) work with this smaller dyadic side, since the initial bit length only decreased. This gives W=O(s⁷ d^p) for a one-label construction. Consequently the optimum over fields and subsets is Θ_s(d^p) for fixed s. Even for s=d^o(1) it is d^(p+o(1)).

## Checks and limits

[Exact checks](../experiments/masked_probe.py) test 111 coset comparisons and 3,840 restricted displacements, enumerate off-mask frequencies at q=16 and 128 and check 128 sampled ranks and root identities at q=128 and 16384. [Lean](../Neo/MaskedProbe.lean) verifies an overlap inequality, the active-site calculation and the determinant identity. The path transfer and asymptotic claims are paper proofs. This argument does not show that arbitrary binary families have a structured exceptional set satisfying (1). Priority for the graph cost result remains unaudited.

The [probe occupancy theorem](PROBE_OCCUPANCY.md) uses a different condition on the output laws and gives a twisted family where no mask of subpolynomial span size suffices for (1) under uniform measurement weights.
