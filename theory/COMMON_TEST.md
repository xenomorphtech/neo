# A common negative trace test for all middle replacements

Take an unrestricted [identity decomposition](FACTORIZATION.md) in dimension n with cost Z=W, or the dyadic extraction of a smooth witness of distance ρ with n=⌈d/2⌉ and Z=C₀/(ρd). Put g=Z/n^(3/2). Assume for a fixed K and sufficiently large n that

    g ≤ K (log n)^(1/4).

The [general lower bound](TRACE_FILTER.md) then gives g≍(log n)^(1/4). Use the unrestricted or smooth cutoffs from the [weight sweep](WEIGHT_SWEEP.md#unrestricted-matrices-and-smooth-witnesses) to write

    I = E + Σ_i U_i V_i + F.

Here E contains the widest blocks and F the narrowest. The U_i are bounded by one entrywise. For every choice of replacement left factors W_i of the same sizes, also bounded by one entrywise, set

    B_W = F + Σ_i W_i V_i,         A_W = (B_W+B_Wᵀ)/2.

**Theorem.** There is a single positive semidefinite matrix P, independent of all W_i, such that

    ‖P‖op ≲ 1,     rank P ≲ n/g²,     tr(P A_W) ≤ −n/8.        (1)

For each replacement, at least c n/g² eigenvalues of A_W are ≤−c g². This gives order n/√log n such eigenvalues at magnitude at least order √log n. The constants can depend on K. The negative eigenspaces themselves may change.

This strengthens the [previous log log n threshold](WEIGHT_SWEEP.md#counting-negative-directions). It covers the original remainder I−E, every subset of middle blocks, and the tail F alone. In particular a positive semidefinite tail alone excludes the assumed order. A symmetric correction making any A_W positive semidefinite must have nuclear norm Ω(n) by (1) and rank Ω(n/g²) by the eigenvalue count. The theorem fixes the right factors and F. It does not rule out arbitrary indefinite decompositions.

## 1. One weight with small trace

Keep the notation and weights of the [weight sweep](WEIGHT_SWEEP.md). In particular

    f=C₁g/√n,    m=1/(256 f²),    r=n/g,    L=⌊log₂ g⌋,
    G=C₂g⁴,       k≍log n,         M(t)=C+tD,     t=2^(−j), 1≤j≤L.

Write a_i for the maximum absolute column sum of V_i and h_i for its weight. In the matrix application w_i=(N_i² a_i/Z)^(1/3), x_i=N_i/w_i, and the middle has m≤x_i≤n/8. Use h_i=w_i up to r and h_i=t w_i thereafter. In the smooth application the middle consists of dyadic widths m/4≤N_i≤n/32. Use h_i=m/(8N_i) up to r/2 and multiply by t thereafter. The [original estimates](WEIGHT_SWEEP.md#the-width-split) give

    S=Σ a_i √(N_i/h_i) ≲ g⁴,    rank C≤r,    rank F≤m.

Take C₂ sufficiently large that 2S/G≤1/32 uniformly in j. Choose k as in that proof so that for h=H_k/k and p(x)=(1−G²x)h(x)^4 the absolute coefficient sum B(p)≤(1+G²)7^(2k) is at most n^(1/4) eventually. Thus f B(p)≤1/8 and G/k≍1 under our hypothesis.

For each j form the positive part T=(−p(M(t)))₊ and the complementary R₀=p(M(t))₊. Then T=R₀−p(M(t)). The [signed trace estimate](WEIGHT_SWEEP.md#1-a-positive-trace-required-at-every-choice-of-weights) gives tr(E T)>n/4. Moreover

    0≤T≤(G²/k²) Φ(M(t)),        Φ(x)=k² x h(x)^4≤1.

The [resolvent sum](WEIGHT_SWEEP.md#2-summing-the-tests) bounds the sum of the traces of Φ by 6(n+Lr). Fix one j with tr T≤6(G²/k²)(n/L+r)=o(n). Then ‖T‖op=O(1). All remaining estimates use this choice.

## 2. Replacing the left factors

For any matrices H_i bounded by two entrywise,

    |tr((Σ H_i V_i) T)| ≤ 2n S/G + 2n B(p) Σ a_i ≤ n/16       (2)

eventually. Indeed √x max(p(x),0)≤1/G on [0,1], so R₀ has the [middle trace bound](TRACE_FILTER.md#paying-for-the-middle-blocks). The induced 1-norm of p(M) is ≤B(p), while each entry of H_i V_i is at most 2a_i in magnitude. Finally Σ a_i≲ Z/m²≲g⁵/√n by the width cutoffs, using geometric summation for smooth witnesses. This proves (2). In particular

    tr(T B_W) = tr T − tr(T E) + tr(T Σ (W_i−U_i)V_i)
              ≤ n/32 − n/4 + n/16 = −5n/32.                    (3)

The subtraction of the full polynomial in (2) avoids paying for the large spectral values of T directly.

### A stronger cost bound from any positive replacement

If there exists even one allowed W with A_W positive semidefinite, then

    Z ≳ n^(3/2) (log n)^(1/4) (log log n)^(1/8).

To verify this without assuming g=O((log n)^(1/4)), take g≤log n, since the claim already holds above this range. Keep G=C₂g⁴, k comparable to log n, and L=⌊log₂ g⌋. The estimates of section 1 up to the choice of j still hold, as does (2). The chosen j now satisfies tr T≤6(G²/k²)(n/L+r). Positivity and the identity in (3) require tr T≥3n/16. Since Lr≤n, we obtain G²≳L k², giving the bound. In particular this applies when the symmetric part of F alone is positive semidefinite. In the smooth application this is a conditional upper bound on the witness distance, with the same extra factor in the denominator.

### How much freedom does a repair require?

For a common bound B≥0 on the absolute entries of W_i, put

    μ(B)=max_W λ_min(A_W)
        =min_{P≥0, tr P=1} [tr(P F) + B Σ_i |V_i P|₁],          (4)

where ≥0 means positive semidefinite and |·|₁ sums absolute entries. Indeed λ_min is the minimum trace against a positive semidefinite matrix of trace one. Both domains are compact convex sets and the trace pairing is bilinear in P and affine in W, so finite-dimensional minimax interchanges the extrema. Entrywise maximization then gives (4). Equivalently μ(B)≥0 tests whether the left factors can be chosen to make the symmetric part positive semidefinite. At the lower order the P in (1), scaled to trace one, shows μ(1)≤−c g² by the rank and norm bounds.

More generally if μ(B)≥0 and g≤log n, then

    (1+B) g⁴ ≳ log n √(log log n).

It suffices to treat B≤(log n)². In the positive replacement argument increase G to C₂(1+B)g⁴. In (2) replace 2 by 1+B in both terms. The polynomial charge remains negligible because G and B are polylogarithmic, and the other term is ≤n/32 by the choice of C₂. Thus G²≳L k² as before. At the original lower order, any successful repair requires B≳√(log log n), even if the entries may be chosen separately after seeing the entire decomposition.

## 3. Reducing the rank of the test

Let J=T^(1/2). We have ‖J‖op=O(1) and

    J M J ≤ (G/k²)² I,

since x max(−p(x),0)≤G² x² h(x)^4≤G²/k⁴. For a large fixed constant b, call the middle blocks with x_i≤b m in the matrix problem, or N_i≤b m in the smooth problem, the retained blocks. Denote the remaining index set by D₀. The retained total width is at most 2b m. The same sums as in the [width split](WEIGHT_SWEEP.md#unrestricted-matrices-and-smooth-witnesses) give

    S_D₀=Σ_{i in D₀} a_i √(N_i/h_i)
       ≲ Z/(b m)^(3/2) + √g Z/r^(3/2)                   (matrix),
    S_D₀ ≲ Z/(b m √m) + √g Z/(r √m)                      (smooth).

Here b m<r/2 eventually. Thus S_D₀/g⁴≲1/b+1/√g.

Let Q be the orthogonal projection onto the span of the rows of F J and all retained V_i J. Set P=J Q J. Then 0≤P≤T and rank P≤(1+2b)m. The tail and retained blocks annihilate T−P=J(I−Q)J on the right. For the other blocks, (T−P) M (T−P)≤‖J‖op²(G/k²)² I. The middle trace estimate therefore gives

    |tr(B_W(T−P))| ≤ n ‖J‖op (G/k²) S_D₀ ≤ n/32

by taking b large depending on K and then n sufficiently large. This proves (1) from (3) for every W with the same P.

## 4. From trace to many eigenvalues

The energy estimate we need is

    ‖B_W J‖F ≲ √n g.                                           (5)

For the original B_U=I−E this follows from ‖E‖F≤nf and the norm of J. To bound the change, write each nonzero coefficient row as vᵀ and let s_v=‖v‖₁. Stack the rows √(h_i/(a_i s_v)) vᵀ into X, so XᵀX=M. Put the matching columns of W_i−U_i multiplied by √(a_i s_v/h_i) into Y. Then

    Σ (W_i−U_i)V_i = Y X,    ‖Y‖F² ≤ 4n² Σ a_i²/h_i,    ‖X J‖op≤G/k².

The bound on Y uses Σ_{v in i} s_v≤n a_i. In the matrix problem

    Σ a_i²/h_i ≤ Z²/m⁴ + g Z²/r⁴ ≲ Z²/m⁴,

using a_i=Z w_i/x_i². For smooth witnesses the bound is O(Z²/m⁴+g Z²/(m r³)) by geometric summation of N_i^(−3). These estimates give (5) because Z/m²≍g⁵/√n and G/k²=O(g^(−4)).

Consider Q J A_W J Q. It has rank ≤C n/g², trace ≤−n/8 and Frobenius norm O(√n g) by (5) and symmetrization. The negative eigenvalues of magnitude below g²/(16C) can account for at most n/16 in absolute sum. The others have total absolute value at least n/16, so Cauchy–Schwarz gives Ω(n/g²) of them. On their span the map z↦J Q z is injective, and

    (J Q z)ᵀ A_W (J Q z) ≤ −g² ‖z‖²/(16C).

Since ‖J Q‖op=O(1), the min-max principle proves the claimed eigenvalue count for A_W. The concentration estimate (5) is only needed after multiplication by J. A direct bound on the unfiltered Frobenius norm of every replacement would be substantially weaker.

The [ordered trace test](TAIL_ALTERNATION.md) also forces alternating signs on the eigenspaces of a single weighted coefficient matrix, simultaneously for all replacements.

## Checks and scope

[Exact tests](../experiments/common_test.py) use six rational noncommuting matrix systems and 162 signed or deleted choices of left columns. They also certify six matching primal and dual repair values for a rank-one example with V=vᵀ, v=(1,−1,1,−1)/2 and F=I−2vvᵀ, where μ(B)=min(2B−1,1). The compression checks cover preservation on the retained rows, the correction to the trace and the weighted energy bound. The fixtures use a rational inverse for J and test the compression algebra. They do not instantiate an asymptotically optimal decomposition. [Lean](../Neo/CommonTest.lean) checks the scalar multiplier, trace arithmetic, replacement inequality and count estimate. The matrix and asymptotic arguments are paper proofs. Literature priority remains open.
