# Sharp deletion margin for the nested Chebyshev differences

For the [fixed sequence and unit-range convention](BASIS.md#measurement-design), the largest hidden sup-norm discrepancy satisfies

    M_d = Θ(1/(d⁵ log d)).

This determines the logarithmic factor for this particular sequence. The [degree theorem](NESTED_DEGREE.md) determines the exponent across nested designs of these degrees, leaving a logarithmic gap. The two appearances of the harmonic sum have different roles. It amplifies a single missing coordinate in the upper bound and pays for simultaneous probability reserves in the lower bound.

Use n=d+1, s=(4x−5)/3 and write H_m=Σ_{j=1}^m 1/j. In s coordinates the required mean is −1/3. We work with unscaled scores f_j and divide by m(F_j) at the end. These divisors are between 8/9 and 8/3.

## Upper bound

For each k between ⌈n/3⌉ and ⌊2n/3⌋ take m=⌊n/4⌋ and

    D_k = Σ_{j=1}^m (T_{k+j}−T_{k−j})/j.

At s=cos θ this is −2 sin(kθ) Σ sin(jθ)/j, uniformly bounded. Indeed for 0<θ≤π the terms through ⌊1/θ⌋ cost at most one in absolute sum. All later partial sine sums starting at the next term are bounded by 1/sin(θ/2) by geometric summation. Summation by parts bounds the weighted tail by π. At zero the sum vanishes.

For large n the coefficient of f_k in the loss of D_k is k⁴H_m by the triangular inverse in [the original estimate](BASIS.md#upper-estimate). The coefficient of f_n is zero. Compare the witnesses deleting n and k. Both have bounded D_k loss, and they agree except possibly on n and k. Thus the k witness misses its target by at most O(1/(n⁴ log n)) at k. Average the witnesses for the indicated k with equal weights. This is feasible by disjoint mixing with separate group labels. Each coordinate suffers at most one error divided by the number of witnesses, proving the upper bound.

## Lower bound

Take n≥512, h=1/32, ε=1/(20000 H_n). We will increase only f_n by ε/n⁴ from a feasible baseline. For each deletion use exactly the [functional V](BASIS.md#required-changes-in-the-chebyshev-coordinates) specified there. In particular V kills affine functions and T_n. The values V(T_j) for 1≤j<n have magnitude at most ε. Starting at j=2 they are nonincreasing. The deletion of 2 starts at a small positive value b₀=ε/(Σ_{i=3}^n i⁴−1), and the others start at zero. The change V matches the target at every retained score.

### A signed repair and its missing constraint

Use nodes s_i=cos(iπ/n), 0≤i≤n, with Lagrange cardinals L_i. Write c_i=1 except c_0=c_n=1/2. Then

    L_i = (2c_i/n) Σ_{j=0}^n c_j cos(ijπ/n) T_j.

Evaluation on the grid proves this by the cosine product identity and the vanishing of Σ c_j cos(jℓπ/n) for 1≤ℓ<2n, obtained by reflecting to the full circle. Set u_i=V(L_i). Interpolation gives the signed repair Σ u_i δ_{s_i}. The sequence on 1≤j<n is a negative step of height ε or zero for deletions other than 2. For deletion of 2 split off the positive term at j=2. The remaining negative part increases in magnitude to ε−n⁴b₀, so the combined heights are at most ε. By summation by parts, using the bound 1/sin(iπ/(2n)) ≤ n/i for every consecutive cosine sum,

    |u_i| ≤ 2c_i ε/i  (i≥1),      |u_0| ≤ ε.

Use odd indices strictly below n as outputs O. All others are inputs, including the exceptional left endpoint in odd degree. A repair of the signed difference of laws must also preserve the output mean after accounting for any unused probability. Define

    A = Σ_{i∈O} L_i = (1−T_n)/2 − ρ L_n,
    B = Σ_{i∈O} s_i L_i = (s−T_{n−1})/2 + ρ L_n,

where ρ is n modulo two. These identities follow by evaluation. In general V(B) need not vanish.

Take k the largest even integer ≤ n/2, θ=(kπ+h)/n and z=cos θ. Add one input at z and adjust the grid by interpolation. In signed input-minus-output convention set

    t=V(B)/B(z),        Δ_i=u_i−t L_i(z),        Δ_z=t.

This still implements V on every polynomial through degree n. The signed change on O has first moment zero. An idle class at s=0, with identical input and output, can now absorb its mass change.

### Uniform reserves for all repairs

The cardinal formula at z is

    |L_i(z)| = c_i sin θ sin h / (n |z−s_i|).

It follows by differentiating the nodal polynomial (1−s²)T_n′ at the grid points, including the two endpoints. Here |z|≤.02 and sin θ≥.99. For the left endpoint the formula gives |L_n(z)|≤.52h/n. Also

    T_{n−1}(z)=z cos h + sin θ sin h.

Thus |B(z)|≥.45h using sin h≥.99h. Since |V(B)|≤ε/2+ε/n we have |t|≤3ε/h. The absolute mass change on O is at most

    |V(A)−t A(z)| ≤ ε/n + (3ε/h)(h²/4+.52h/n) < ε/20.

For i≠k, the cosine difference formula gives |z−s_i|≥|i−k|/(2n). Indeed the sine of the mean angle exceeds .6 and the sine of half the angular gap is at least the gap divided by π. Hence |L_i(z)|≤2h/|i−k|. At k use |L_k(z)|≤2 by the cosine sum. Reserve at each grid point other than the two main input endpoints

    r_i = 3ε/i + (7ε/|i−k| if i≠k, otherwise 7ε/h).

At the exceptional left input in odd degree use just 3ε/n, valid since |Δ_n|≤(1+3·.52)ε/n. At z reserve 4ε/h. Each reserve strictly exceeds the required change. Their sum is at most 17ε H_n + 11ε/h < .005.

### Realizing the laws

Take main input endpoints b=1 and a=s_{n−ρ}≤−.9. Allocate the reserves as positive masses on the respective input and output sides. Use an idle class of mass ε/20 at zero. Give an additional .1 to the output closest to zero, which has absolute value ≤.1. Allocate the remaining output probability at the two extreme members of O to obtain mean −1/3. This is possible since those members straddle [−.9,.9] and the already assigned output mass including the idle class is below .11.

For each deletion add Δ to the signed masses, hence subtract Δ_i from the output weights on O. Adjust idle mass to restore total output probability. It stays positive and the output mean is unchanged. In both baseline and repaired laws put all inputs other than a,b and the idle atom into the central output class. Their total is below .01. That class has mass at least .1 and absolute location at most .1, so its remaining required conditional mean lies strictly between a and b. Fill with a,b and split every other nonidle output between a,b at its own mean. These are genuine finite grouped laws. The resulting changes at a,b agree with the interpolation prescription by uniqueness from signed total mass and first moment, both zero. The idle class cancels in the signed law.

At baseline all nonidle outputs have T_n=−1. All nonidle inputs have T_n=1 except z and possibly the left endpoint. Thus the deficit from loss two is at most

    2ε/20 + 2·3ε/n + (4ε/h) h²/2 < ε/2.

The target increases T_n loss by ε. The [separation bound](../Neo/LossMargin.lean) gives distance at least ε/(2B_n), where B_n=Θ(n⁵) is the coefficient norm in unit-range coordinates. This completes the proof.

## Verification and scope

[Exact rational tests](../experiments/extremal_basis.py) use rounded nodes, exact interpolation and reserves chosen from the largest actual movements for d=15,16,23,24,31,32. They check conditional splits, total masses, means, every retained score and separation. These small cases test the construction separately from the large-n estimates. [Lean](../Neo/ExtremalBasis.lean) checks the centering identity, central split inequalities and deficit arithmetic. The trigonometric estimates and the full theorem are paper proofs. The older finite table remains a separate certificate. No claim of literature priority is made.

## Extension to variable scales

Replace j⁴ by any fixed positive sequence a_j≥j⁴ in the generators for j≥3. The same curvature and normalization estimates hold. Let S_n=Σ_{j=3}^n a_j and C_n=Σ_{⌈n/3⌉≤j≤⌊2n/3⌋} a_j. Then, with absolute constants,

    1/(S_n log n) ≲ M_{n−1} ≲ 1/(C_n log n).

Indeed change the target increment to ε/a_n and replace i⁴ by a_i in the deletion of 2. Its positive initial height is ε/(S_n−1) and its largest negative magnitude is ε−a_n ε/(S_n−1). All step repairs and all reserve estimates remain valid. The inverse coefficient norm is comparable to S_n. In the upper bound D_k now has coefficient a_k H_m. Mix the central witnesses with probabilities a_k/C_n.

Consequently any sequence with C_n ≳ S_n has the sharp order 1/(S_n log n). This includes a_j=j^α for every fixed α≥4, giving order 1/(n^(α+1) log n), and allows irregular weights without monotonicity. The argument leaves a gap when the total weight is concentrated in the last few degrees.

## Literature comparison

[Musco, Musco, Rosenblatt and Singh](https://arxiv.org/abs/2408.12385) study Wasserstein recovery of a probability distribution given noisy Chebyshev moments. Here each deletion may use a different pair of input and grouped laws, all retained scores must match exactly, and the objective is distance to their joint attainable region in normalized score coordinates. A recovery guarantee for one underlying distribution does not directly bound this quantity. Geometrically the outer set is the intersection of the inverse images of the coordinate projections of the attainable body. The discrepancy is its directed sup-norm Hausdorff distance to that body. A broader comparison with projection approximation remains open.
