# Sharp graph costs with energy on narrow strips

The sharp [coupled block cost](BLOCK_ENERGY.md) persists under some biases and cross terms. The point is that a set of columns can contribute order q energy to ordinary rows, even when the remaining matrix contributes only O(q^.75). A column subspace has a cheap indicator test. After its first restriction we can bound the number of remaining columns, which controls the cost of testing their contribution on the opposite axis.

## 1. Criterion

Use the [independent graph model](PROBE_BALANCE.md), prescribed initial width d≥16, equal binary axis sizes q, L₀ labels and initial overlap μ. Let p be the Walsh exponent and x=2−p. At each initial label write

    R(z,w) = (E_i (−1)^⟨w,F_i z⟩)²

under the uniform index. Call the axes A,B. Choose linear subspaces X⊂A and Y⊂B of sizes at most q^.43. In each axis choose an exceptional set Z_A or Z_B that is a union of a bounded number of subspaces of densities O(q^−ε), for fixed ε>0, containing X or Y respectively. Require

    Σ_{z∉X,w∉Y} R(z,w) = O(q^.75),                                  (1)
    q⁻¹ Σ_{z∉Z_A, w∈Y∖{0}} R(z,w) ≤ 1/128,
    q⁻¹ Σ_{w∉Z_B, z∈X∖{0}} R(z,w) ≤ 1/128.                          (2)

The constants are uniform across labels. No agreement bound is required. Then

    inf W = Θ(d²μ + L₀² q^(p/x)).                                     (3)

This includes arbitrary finite depth and deletion of later zero atoms. In particular W ≳ d^p. The bound concerns the specified graph factorizations.

## 2. Tracking the energy in a strip

Define E by keeping R on the rectangle in (1), setting all other entries to zero except that both zero axes are one. Each full row and column has normalized Fourier absolute sum at most three. Indeed R has norm one there, multiplication by the complement of a subspace indicator costs at most two by Fourier convolution, and restoring a delta at zero costs one. For rows in X and columns in Y the functions are simply constant one or a delta. Restrictions cannot increase the norm. Raise small entries to q⁻⁴ as in [the fixed-size transfer](BLOCK_ENERGY.md#3-transfer-at-fixed-q).

At current subspaces U⊂A and V⊂B define

    g_V(z) = 1_{z∉Z_A} Σ_{w∈(Y∩V)∖{0}} R(z,w),

and symmetrically g_U on B. On U the Fourier absolute sum of g_V is O(|Y∩V|). Each column costs one, and the mask is a product of a bounded number of complements of subspace indicators. This estimate depends on the **surviving** columns.

Declare a probe bad if exceptional, if its nonzero E sum on the opposite space exceeds 1/32, or if its g value exceeds 1/32. A good probe has true nonzero sum at most 1/16, hence total variation at most 1/8. All three bad sets only shrink on the unchanged axis and simply restrict on the replaced axis.

Use the path selection of [Joint probe, §§2–5](JOINT_PROBE.md) with D=(q/2²⁵)^(1/x) replacing the schedule parameter d and with label counts normalized by L₀, exactly as in [Block energy, §3](BLOCK_ENERGY.md#3-transfer-at-fixed-q). Include the following tests before sampling children.

* Use the tests for E and for each exceptional subspace. Changing the energy threshold replaces 16 by 32 in the bad-count estimate, a constant factor.
* Test the indicators of X and Y on their respective axes, each with norm one. When restricting U test g_V, and vice versa, with the norm bounds above.
* Include the indicator of the entire current bad set on the restricted axis with norm bound the square root of that axis size.

For clarity, suppose W/L₀² < 2⁻²⁴ D^p and use the selected history up to the usual stopping step. The bounds used below are those of the joint proof. At step j the mass proxy is ≤2⁻¹² G_j⁻² D^(−t_j), the increase of any test mean is bounded by T times that proxy times its norm bound, and G_j dominates each current size factor. Here T=exp(O((log log D)²)), t₋₁=t₀=x and t_j is the [Walsh schedule](WALSH.md). The extra tests are bounded in number per step. As before the selection retains the crossing step.

Consider the alternating prefix and the first repeat of the newest axis, if any. When restricting U there are two cases.

1. If V has never been restricted, j is 1 or 2. The norm cost is O(q^.43). Both t₁ and t₂ exceed .44x, so the increase is O(T D^(−.01x)).
2. Otherwise let i be the first restriction of V, necessarily i=1 or 2. Its new size was F D^t_i. The subspace test gives

       |Y∩V_i| ≤ F D^t_i (q^−.57 + T D^(−t_i)) ≤ F(1+T),

   since t_i≤.49x. Counts can only decrease thereafter. The factor F is at most G_{i+1} by the size induction, and G_{i+1}≤G_j by growth. The increase is therefore O(T² G_j⁻¹ D^(−t_j)).

When V is restricted instead, g_V can only decrease pointwise. The symmetric estimates hold on B. Up to J=ceil(log₄ log₂ D)+3 the summed increases are o(1), since D^t_J dominates every fixed power of T and J. Thus (2) keeps the fraction failing the g test at most 1/4+o(1) by Markov's inequality.

The exceptional densities and E-based bad densities are o(1) through this prefix by the fixed-size transfer. Its energy argument only needs the Fourier norms, entry floor, (1) and the count of the E-based bad set. The total bad fraction is at most 1/4+o(1). After the first repeat use the entire bad indicator and the [post-repeat estimate](JOINT_PROBE.md#3-uniform-slack-and-the-easy-schedules), which bounds further increases by o(1) without any structure hypothesis. Thus the 3/4 stopping threshold cannot be reached. The same terminal-width and label-growth contradiction proves the lower bound. The matching upper schedule in Block energy applies to all initial maps.

## 3. A test for maps that mix two blocks

Use block sizes a,b with ab=q and q^ε≤a≤q^.43. Write

    F_i(s,y) = (S_i s + U_i y, V_i s + T_i y).

Take X and Y to be the small-only subspaces of input and dual output, respectively. Use the union of both pure subspaces as the exceptional set in each orientation. Assume the law of T_i is dominated pointwise by K times a reference law with uniform evaluations at nonzero inputs and jointly uniform evaluations at distinct nonzero inputs. For fixed small input s and small dual output u let m(s,u) count the distinct pairs (U_iᵀu,V_i s). A sufficient condition for (1) is

    K Σ_{s,u} m(s,u) = O(q^.75).                                    (4)

To see this, partition the indices for s,u by these pairs. On each class the cross terms are a fixed sign depending on y,v. Before that sign, the class contribution to the mean is the correlation of the large sign (−1)^⟨v,T y⟩ with the signed class density relative to the reference law, weighting indices by (−1)^⟨u,S_i s⟩. The absolute density is bounded by the unsigned class density, which is at most K and integrates to the class probability. By Bessel, summing squared correlations over y,v≠0 costs at most K times that probability. Cauchy–Schwarz across classes and summation over s,u prove (4)'s implication. Neither cross term needs to be independent of the diagonal blocks.

For a random variable H write col(H)=Σ_h Pr(H=h)². Sufficient tests for (2) are

    Σ_{u≠0} [col(S_iᵀu,U_iᵀu) − col(U_iᵀu)/a] ≤ 1/128,
    Σ_{s≠0} [col(S_i s,V_i s) − col(V_i s)/a] ≤ 1/128.               (5)

For example, averaging the squared sign at (u,0) over all inputs gives the first joint collision by Parseval. Removing inputs with s=0 subtracts exactly the indicated marginal term. Further removal of y=0 only decreases the sum. Transposition proves the other test. The exact block theorem follows with K=m=1 and zero leakage.

### Stability under replacing indices

The sharp order (3) also holds if, separately at each label, a subset of at least a fixed fraction θ>0 of the indices meets the hypotheses under its own uniform law. Use the actual μ for the full family. To see this, take the subfamily only for the local probability and energy tests. At every parent, occupied sites and partner choices for this subfamily are contained in those of the full family. The active width bound survives, and its mean partner charge is bounded by 1/θ times the full uniform mean. The latter is still bounded by actual mass after averaging labels. The same comparison works for any test law bounded by 1/(θd) per index, propagated unchanged to each descendant. There is no need to choose identical subsets across labels. The fixed cost factor is absorbed by decreasing the contradiction constant for W/L₀². The rounding in the fixed-size transfer avoids any minimum atom assumption. This conclusion allows arbitrary replacements on the remaining indices, although they can raise the initial overlap.

## 4. A fixed-agreement family with order-q leakage

Take q=2^(100n), a=q^.06, b=q^.94 and d=q^2.25 for sufficiently large n. Use binary trace pairings on the fields of sizes a,b. On the small block use the symmetric binary-linear maps S_i given by

    Tr(u S_i s) = Tr(g_i u s + Σ_{j=1}^{38} c_{ij}(s^(2^j)u + s u^(2^j))).

Choose distinct 38-tuples of coefficients with c₁ cycling completely for each selected tail. This is possible since a³⁸>d and a divides d. On these cycles assign a fair bit h and a scalar g independently of each other and of c₁, with law g∼(1/16)δ₀+(15/16)Uniform. The number d/a of cycles is a multiple of 32a. Take U_i=h_i U and V_i=h_i V for fixed rank-one binary linear maps U,V in the respective directions.

For s,u nonzero and distinct the coefficient of c₁ is nonzero, so averaging kills the small sign even conditional on h. On the diagonal u=s≠0 its mean is 1/16 by the law of g. In the first strip the resulting squared mean for a mixed probe (s,y) and frequency (u,0) is exactly

    1_{s=u} 1_{Tr(u U y)=0} / 256.

The transpose gives the other strip. Thus the full sums in (2) are Θ(q) before dividing by q, and each normalized value is at most 1/256. The collision tests (5) also pass. A positive fraction of mixed probes carry this energy. Removing any bounded union of vanishing-density exceptional subspaces on the mixed side still leaves order q energy. Consequently the earlier whole-row domination condition of Block energy cannot hold for this uniform law, since even an ordinary row must be dominated at all frequencies.

On the large block take d distinct maps y↦c y+e y²+f y⁴ from a pool of 2d such maps with complete (c,e) cycles. The reference law uniform on the pool has the pair property and K=2 suffices for any subset. For instance, keep the half satisfying Tr(c+e+f)=0. The evaluation at y=1 is then confined to a hyperplane. Couple the blocks by any bijection of their index lists. Condition (4) holds since m≤2.

Differences on the small block have kernel size at most 2⁷⁶ by applying the 38th Frobenius power to the equation for the difference, as in [the alternating forms calculation](MASKED_PROBE.md#alternating-forms-with-arbitrary-coefficient-subsets). The scalar term has degree 2³⁸, distinct from all other formal powers. On the large block the bound is four. Adding the two cross terms to the block diagonal difference loses at most two ranks, giving at most 2⁸⁰ agreements. For one initial label d²μ=O(q^3.5), so (3) gives sharp cost Θ(q^(p/x)) for this class at its specified size.

The [scattered probe argument](SCATTERED_ENERGY.md) allows arbitrary sets of size at most q^.14 under related energy budgets.

## Evidence and limits

[Exact tests](../experiments/strip_energy.py) check four dependent couplings, both collision identities, the energy estimate and Fourier norms on subspaces of a five-bit example. [Lean](../Neo/StripEnergy.lean) verifies the class sum inequality, the survivor count implication and two scalar bounds. The path argument and asymptotic construction are paper proofs. The example has structural assumptions beyond its agreement count. Whether every fixed-agreement family admits comparably useful control remains open. No priority claim is made.
