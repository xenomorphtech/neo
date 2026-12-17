# Sign-vector approximation without an entry budget

We use the [coefficient stack](SIGN_RIGIDITY.md) for the identity cost Z=W in dimension n or the [direct extraction](FACTORIZATION.md#extracting-matrices-from-arbitrary-witnesses) from a smooth witness of distance ρ, with n=⌈d/2⌉ and Z=C₀/(ρd). Write

    g=Z/n^(3/2),     f=C₁ g/√n,     m=1/(256 f²),     A=Z/m².

Here C₁ is a sufficiently large absolute constant. Thus m≍n/g² and A≍g⁵/√n. For B≥4, V contains the middle coefficient rows up to scale Bm. It has at most 2Bm rows and maximum absolute column sum O(A). Write

    Δ(V,H)=‖V−H‖∞→₁/(n A),    ‖D‖∞→₁=max_{s∈{−1,1}^n} ‖Ds‖₁.

**Theorem.** Suppose 1≤g≤n^(1/8), 4≤B≤n^(1/8), and H has rank r≤m. There are absolute positive constants c and c' such that if Δ(V,H)≤c/B², then

    g⁴ ≥ c' B^(3/2) [1+log(m/(r+1))/log B].                    (1)

There is no restriction on the entries of H. If in addition the sum of absolute entries of H is ≤C n A for fixed C, the stronger conclusion is

    g⁴ ≳_C B^(3/2) [1+log n/log B].                             (2)

This improves the [earlier bounded-entry result](SIGN_RIGIDITY.md#low-rank-approximation-on-sign-vectors) in both the error threshold and the power of B.

* Suppose g≤K(log n)^(1/4). For every fixed 0<ε<1 there is a fixed B depending on K,ε such that every approximant of rank ≤n^(1−ε) has Δ bounded below by a positive constant. Indeed log(m/(r+1))≥(ε/2) log n eventually, and B^(3/2)/log B grows unboundedly.
* More quantitatively, at this order an error ≤c/B² requires r+1 ≥ m exp(−O_K(log n·log B/B^(3/2))). Here B changes the stack. The next corollary fixes a single matrix.
* For B=n^η with fixed 0<η≤1/8, even at rank m an error o(B^(−2)) forces g≳n^(3η/8). At rank m and fixed B, (1) does **not** prove the constant-error conclusion without an entry budget. That case remains open.

### One fixed stack

Let V_all concatenate every middle coefficient block in section 2. At g≤K(log n)^(1/4) and for any fixed 0<ε<1, all sufficiently large n satisfy

    inf_{rank H ≤ n^(1−ε)} Δ(V_all,H) ≳_K (ε/log(e/ε))^(4/3).

Indeed restriction to the rows of any smaller stack preserves the rank bound and can only decrease the absolute output sum. Use B=C_K (log(e/ε)/ε)^(2/3) in (1). Since log B≤(log C_K+4/3)log(e/ε), choosing C_K sufficiently large makes the right side exceed K⁴ log n. The lower bound follows from c/B². Thus vanishing relative error on this single family requires rank n^(1−o(1)).

At the larger rank threshold m one still has Δ(V_all,H)≳g^(−5). Use the first construction below with no wider middle blocks, polynomial identically one and exceptional space given by the orthogonal complement of ker(X_R−Y). Test with the projector onto that kernel, then eliminate F on the right as in section 3. The exceptional space costs at most nf√m and the middle charge is at most a constant times n A √n Δ(V_all,H), by (3) and total width ≤n/8. The trace comparison gives the claim since A√n≍g⁵. This last bound alone tends to zero at the logarithmic order.

## 1. Weights from the sign error

Use the real [Grothendieck factorization theorem](https://arxiv.org/pdf/1101.4195) in its bilinear form on two finite sets. For D=V−H it gives probability weights p on the rows and q on the columns such that

    |yᵀ D x| ≤ K_G ‖D‖∞→₁ (Σ p_i y_i²)^(1/2) (Σ q_j x_j²)^(1/2).     (3)

Indeed the norm of this bilinear form on the two sup-norm balls is exactly the sign norm. The factorization is used only as a mathematical existence statement. An empty stack may be padded by one zero row, also zero in H.

Keep J={j:q_j≤8/n}, so |J|≥7n/8. Fix a matrix R with the same size as V and maximum absolute column sum on J bounded by A₀, where A₀≥A. For its rows v_iᵀ restricted to J, put

    b_i=‖v_i‖₁+n A₀ p_i,       X_R[i,:]=v_iᵀ/√(A₀ b_i).

Rows with b_i=0 are set to zero. The induced 1-norm of X_Rᵀ X_R is ≤1, by summing absolute entries column by column. Also Σ b_i≤2n A₀. Apply the **same** diagonal scaling to D restricted to J, calling the result Y. By (3),

    ‖Y‖op ≤ √8 K_G ‖D‖∞→₁/(n A₀) ≤ √8 K_G Δ(V,H).

To see this, for a unit row test vector z substitute y_i=z_i/√(A₀ b_i), using zero at omitted indices. Its weighted norm is at most 1/(√n A₀). A unit vector supported on J has weighted norm at most √(8/n). This proves the estimate. For Δ≤c/B² with c sufficiently small, ‖Y‖op≤B^(−2).

For (1) we take R=V and A₀ an absolute constant times A. Then X_R−Y has rank at most r. On a subspace of codimension at most r, X_R agrees with Y. This is where the approximation rank enters. No entry estimate on H has been used.

## 2. Adding the wider blocks

The [original split](TRACE_FILTER.md#applying-the-inequality) gives

    I = E + U V + Σ_{wide i} U_i V_i + F,

where ‖E‖max≤f, rank F≤m, and U,V together with the displayed wider middle blocks have total inner width ≤n/8. All left factors have entries bounded by one. For the identity problem the middle scales are m≤x_i≤n/8 where w_i=(N_i² a_i/Z)^(1/3), x_i=N_i/w_i and a_i is the maximum absolute column sum of V_i. For smooth extraction they are dyadic widths m/4≤N_i≤n/32. The wide indices in this display are those middle scales above Bm. All smaller middle blocks are concatenated in U V.

Restrict the identity to J on both axes. In (1) put

    M=X_Rᵀ X_R + Σ_{wide i} h_i (M_i)_{JJ},

where M_i are the [usual coefficient matrices](TRACE_FILTER.md#constructing-the-test), retaining the original row denominators. Use h_i=B^(−4)w_i in the identity problem, and h_i=B^(−4) Bm/(8N_i) for smooth extraction. In either case Σ h_i≤B^(−4). Thus ‖M‖₁→₁≤2 and rank M≤n/8. By section 1 and the min-max principle at most r eigenvalues of M exceed

    u=2/B⁴.

The trace budget for these weights is

    S=A₀ √(4Bm) + Σ_{wide i} a_i √(N_i/h_i) ≲ √B g⁴.           (4)

Indeed the wide sum in the matrix problem is at most B² Z/(Bm)^(3/2). In the smooth case use a_i≤Z/N_i² and sum 1/N_i over dyadic widths above Bm to obtain the same order. The first term uses the bound on Σ b_i and the stack width. All three estimates use Z/m^(3/2)≍g⁴.

## 3. Truncating the polynomial on the exceptional space

Let L=max(0,log(m/(r+1))). Take the largest power of three k≤L/(4 log(14/u)), using k=1 when the ratio is below one. Write

    P=H_k(M/u)/k,

using the [triple-angle polynomials](TRACE_FILTER.md#constructing-the-test). Set T equal to P on the spectral interval [0,u] and zero above it. The truncation is essential because the polynomial can grow rapidly outside this interval. We have

    ‖T‖op≤1,       T M T≤u I/k²,      tr T≥|J|−2 rank M.

The last bound uses T=I on ker M. Both ‖P‖₁→₁ and ‖P‖op are at most b=exp(L/4), since for k>1 the coefficient estimate gives (14/u)^k and for k=1 we have P=I. Consequently ‖P−T‖F≤b√r.

Let Q project orthogonally onto the row space of the restricted F times T. Then F T(I−Q)=0 in the restricted identity. The test T(I−Q) has trace at least |J|−2 rank M−m. The error term is bounded by

    |tr(E T(I−Q))| ≤ nf (b + b√r + √m) ≤ 3n/16.                (5)

For the three terms expand as P−(P−T)−TQ and bound the last two by Frobenius norms. Here b≤√m and b√r≤√m for large n by construction.

The [weighted trace estimate](TRACE_FILTER.md#paying-for-the-middle-blocks) gives an absolute middle contribution at most n S √u/k. For the stack the sum of squared row responses divided by b_i is at most A₀ (2Bm) u/k², by rank and the bound on T M T. Cauchy–Schwarz with Σ b_i≤2n A₀ yields the first term in (4). Subtracting (5) from the trace lower bound gives

    1/4 ≤ S √u/k ≲ g⁴/(B^(3/2) k).

Since k≳1+L/log B, this proves (1).

## 4. If there is also an entry budget

In (2) take R=D and replace F by F+U H before restriction. Remove also those columns of D with absolute sum above A₀=C' A. Choose C' depending on C so that at most n/16 additional columns are removed. We retain |J|≥13n/16 and the new tail has rank ≤2m. Section 1 now gives X_R=Y exactly, so M has no exceptional eigenvalues. Use L=log n in the choice of k. The error estimate becomes nf(n^(1/4)+√(2m))≤n/8 eventually because g≤n^(1/8). The trace comparison gives (2).

The [entry mass bound](APPROX_MASS.md) quantifies the cost of a vanishing error at rank m even after trimming exceptional rows and columns.

## Checks and limitations

[Tests](../experiments/free_approx.py) include four exact Hadamard examples where the sign error is an eighth of the original total mass while the ratio of the approximant's absolute entry sum to that mass grows. The example uses full row rank and isolates the distinction between the two norms. The 96 numerical checks plant a known weighted factorization and test column selection, the rank bound, spectral truncation and the residual energy estimate. They do not compute an optimal Grothendieck factorization or certify the asymptotic lower bound. [Lean](../Neo/FreeApprox.lean) checks scalar weighting, trimming and trace arithmetic. The matrix argument and asymptotics remain paper proofs.

Grothendieck factorization is classical. The application here combines its probability weights with the absolute row sums to control both the operator norm and the induced 1-norm in one trace test. Priority of the resulting bounds has not been established.
