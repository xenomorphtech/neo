# The same atoms must contribute on both sides of the tail space

Use the [matrix cost or direct smooth split](TRACE_FILTER.md#applying-the-inequality), with g=Z/n^(3/2), f=C₁g/√n and m=1/(256f²). Thus

    I=F+E+Σ_i U_i V_i,    rank F≤m,    ‖E‖max≤f,    ‖U_i‖max≤1.

The sum is over the middle blocks. Let Q be **any** orthogonal projector of rank ≤4m whose range contains the column space of F. Write P=I−Q. This includes Q projecting onto the tail range itself. An atom is a column u of U_i paired with the transpose v of the corresponding row of V_i.

**Theorem.** Fix K and suppose g≤K(log n)^(1/4). For all sufficiently large n, for each such Q there is one set S of at least c m atoms through scale Bm for which, for all real coefficients z on S,

    ‖Σ z_i Q u_i‖₂ ≥ c √n ‖z‖₂,     ‖Σ z_i P u_i‖₂ ≥ c √n ‖z‖₂,
    ‖Σ z_i v_i‖₂ ≥ c (√n/m) ‖z‖₂.                                 (1)

Here and below constants may depend on K and the fixed split constants. Scale means N_i/w_i for the matrix budget and N_i for smooth extraction. The set can depend on Q. All statements use the given left bound of one.

In particular these middle left columns cannot be split into columns parallel to the narrow tail space and columns orthogonal to it. In the exactly split case, without assuming the fourth-root order, **g≳n^(1/10)**. This yields cost Ω(n^(8/5)) or smooth margin O(d^(−13/5)) under that hypothesis. A quantitative version follows below. The argument uses no support restriction on V_i.

## 1. What the budget controls across spectral bands

Use a_i=‖V_i‖₁→₁ and weights h_i=w_i for the matrix split, h_i=m/(8N_i) for the dyadic split. Skip zero rows. For an atom in block i set

    κ=√(a_i ‖v‖₁/h_i),     x=v/κ,     y=κ u.

Stack xᵀ into X and y as columns of Y. Thus YX=Σ U_i V_i, and M=XᵀX is the [normalized Gram matrix](TRACE_FILTER.md#constructing-the-test), of rank ≤n/8 and induced 1-norm ≤1. The split gives

    Σ_i a_i ≲ Z/m²,     Σ_atoms κ² ≤ n Σ_i a_i²/h_i ≲ n (Z/m²)²,
    ‖Y‖F² ≲ n g¹⁰,     Σ_i a_i √(N_i/h_i) ≲ g⁴.                  (2)

For the matrix case sum a_i=Z w_i/(N_i/w_i)² using Σ w_i≤1. For smooth extraction the sums are geometric from N_i≥m/4. Restricting the final sum to scales above Bm improves it to O(g⁴/B) for B≥1.

For disjoint spectral bands of M write Π_j for the projectors and b_j for the upper endpoints. For k>0 the original budgets imply

    Σ_j ‖(I−Π_j) F Π_j‖F²/(1+k² b_j) ≤ 2n² f² + 2‖Y‖F²/k².       (3)

Indeed F=I−E−YX. The E terms sum in squares to at most ‖E‖F². For the product use Σ XΠ_j Xᵀ/(1+k² b_j)≤I/k² by singular decomposition. At k comparable to log n and the assumed order this costs O(n g²) altogether. The [rank reuse example](BAND_INERTIA.md#5-what-cross-terms-can-hide) with d of order m and amplitude g² already fits this order of squared energy even without the denominators. This comparison concerns the energy inequality alone. It motivates retaining the individual atoms.

## 2. A signed pairing for each atom

Take k the largest power of three ≤log n/(8 log 7). Let R=(H_k(M)/k)² from the [triple-angle filter](TRACE_FILTER.md#constructing-the-test). Then R is a positive contraction with trace ≥7n/8, induced 1-norm ≤7^k and ‖k R Xᵀ‖op≤1. Since PF=0,

    Σ_atoms ⟨P u,Rv⟩ = tr(P(I−E)R)
        ≥ 7n/8 − 4m − nf 7^k − nf √(4m) > n/2.                  (4)

Here tr(QER) is bounded by Frobenius pairing. Yet the unsplit pairings satisfy

    Σ_atoms |⟨u,Rv⟩| ≤ 7^k Σ_atoms ‖v‖₁ ≤ 7^k n Σ_i a_i = o(n).  (5)

Consequently the individual projected pairings must largely cancel in pairs. To localize them, the sum of absolute P pairings beyond scale Bm is ≤Cn g⁴/(k B) by (2) and the [middle estimate](TRACE_FILTER.md#paying-for-the-middle-blocks). The same proof works with P since ‖P u‖₂≤√n. Choose B so this costs ≤n/16.

There are at most 2Bm remaining atoms. Write

    l=u/√n,     h=k R x,     b=m κ/(k√n).

Then ‖l‖₂≤1, the matrix of h columns is a contraction, and Σ b²≤C m by (2). The normalized pairings are b⟨P l,h⟩=(m/n)⟨P u,Rv⟩. Dropping atoms with b>T costs at most Σ b²/T≤m/16 for T large. Dropping atoms with |b⟨l,h⟩|>t/2 for fixed t>0 now costs o(m), since their count is o(m) by (5) and each remaining contribution is at most T in magnitude. Finally drop pairings b⟨P l,h⟩<t, losing at most 2Bmt≤m/16 by taking t=1/(32B). The retained sum exceeds m/4 eventually.

Thus at least m/(4T) atoms have t≤b≤T and

    ⟨P l,h⟩≥t/T,       ⟨Q l,h⟩≤−t/(2T).                         (6)

This conclusion even localizes to a fixed spectral interval. Replace h by h'=Π h for Π the spectral projector of M on [ε²/k², ε^(−2)/k²]. The discarded operator norm is at most ε since k√λ (H_k(λ)/k)²≤min(k√λ,1/(k√λ)) at positive λ. With ε=t/(4T), both signed pairings in (6) still have magnitude at least ε. The projection onto the band occurs **before** applying P or Q.

## 3. One subset for all four projections

We use [Spielman and Srivastava, Theorem 2](https://arxiv.org/pdf/0911.1114), the restricted invertibility theorem applied to the coordinate basis. For a matrix with N columns, operator norm ≤C and Frobenius norm ≥c√N, it selects a constant fraction of columns with smallest singular value bounded below by a positive constant depending only on c,C.

Consider the four column families P l, Q l, P h', Q h' on the retained indices. The last two have operator norm ≤1 and each column has norm ≥ε by (6) after clipping. The first two may have large operator norm. For either of those families on **any** N retained indices let L be the column matrix, and H the corresponding projected h' matrix, with its sign reversed on the Q side. Then

    ‖L‖* ≥ tr(Hᵀ L) ≥ ε N,      ‖L‖F² ≤ N.

Here the star denotes nuclear norm. Singular values above 2/ε have sum ≤εN/2. Project their left singular directions away. The resulting matrix has norm ≤2/ε and Frobenius norm ≥ε√N/2 by Cauchy–Schwarz. A lower singular bound for a column subset of this projection holds for the original columns too.

Apply restricted invertibility successively to the four families, always on the indices left by the preceding step. Each application keeps a constant fraction. Earlier lower bounds persist by extending coefficient vectors by zero. This proves the two left inequalities of (1), and also the analogous constant lower bounds for both projected h' families. Since h'=k Π R v/κ and κ≥t k√n/m, contraction gives the last inequality in (1).

## 4. A quantitative cost obstruction

Write s_i for the scale of block i divided by m. In the same split define

    η² = Σ_atoms s_i² κ² min(‖P u‖₂²,‖Q u‖₂²) / (n² (Z/m²)²).

This is O(1). In the weighted version of (2) the matrix sum reduces to Σ w_i/s_i²≤1 and the smooth sum is bounded by a constant times Σ 1/s_i. Also Σ_atoms 1/s_i²≤C m since N_i=w_i m s_i for matrix blocks or N_i=m s_i on dyadic scales. For any fixed 0<δ<1/10, if g≤n^(1/10−δ) then

    η g⁴ ≳_δ log n.                                               (7)

Indeed choose k comparable to δ log n with 7^k≤n^δ, so (4) and (5) still hold. In the P pairing use whichever projected column is shorter, paying the unsplit pairing in (5) when choosing Q. Cauchy–Schwarz then gives

    n/3 ≤ Σ κ min(‖P u‖₂,‖Q u‖₂) ‖R x‖₂
        ≤ η n (Z/m²) (Σ ‖R x‖₂²/s_i²)^(1/2)
        ≤ C η n (Z/m²) √m/k.

Here every ‖R x‖₂≤1/k and Z/m^(3/2)≍g⁴. This proves (7). In particular the uniform bound min(‖P u‖₂,‖Q u‖₂)≤α√n on all middle columns implies η≲α.

For exact separation take R=I directly. Pairings in (4) are either zero or unsplit, so n/2≤n Σ_i a_i≲n g⁵/√n whenever g is below n^(1/10) and n is sufficiently large. This proves the stated power bound. The argument does not require an asymptotic choice of δ in this case.

## 5. Sharpness with a tail of order m

The matrix exponent 8/5 is sharp under exact separation even with rank F comparable to m and middle columns on both sides. Let q run through powers of four, d=q^(5/2), r=floor(α q²) and n=d+r for a sufficiently small fixed α>0. Use the [two-scale character matrix](TWO_SCALE.md#the-coding-step) V with d rows and q² columns. Put A=VVᵀ/q², so ‖q(I−A)‖max≤1. In the splitting into r and d coordinates use three products:

| Left | Right | Width | Charge |
|---|---|---:|---:|
| embedding of the first r coordinates | half their coordinate restriction | r | 1/2 |
| diag(I_r,V) | diag(I_r/2,Vᵀ/q²) | r+q² | 1 |
| q(I−A) embedded in the last d rows | last d coordinate restriction divided by q | d | 1/q |

Their sum is I. For widths N and charges a, the cost is Z=(Σ (N²a)^(1/3))³. Thus Z/q⁴ tends to

    z = ((α²/2)^(1/3) + (1+α)^(2/3) + 1)³,

and m/q² tends to 1/(256 C₁² z²). The first block's scale divided by q² tends to (2α z)^(1/3), which can be made strictly below this limit since z tends to 8 as α decreases to zero. The second scale is at least q² and O(q²), while the third is at least d. Hence for large q the first block is F, the second is middle and the third is E. With Q the first coordinate block, every middle left column lies entirely in one of the two spaces. Both families have order q² columns and r≍m. The constants can be small. This proves sharpness along an infinite sequence for the matrix model only.

## Scope and verification

The scale-dependent result uses the supplied factorization. It forces the same set of atoms to have lower singular bounds on both sides, without asserting upper singular bounds for the left families or a common subset for different Q. The separated case gives a conditional power, leaving the unrestricted exponent open.

[Lean](../Neo/AtomMixing.lean) checks scalar trace slack, removal arithmetic, pairing signs and a triangle bound. [Numerical checks](../experiments/atom_mixing.py) cover 96 weighted systems, 480 bands, 192 projected pairings, three exact split identities and three large-scale cutoff checks. The fixtures test finite estimates, without claiming a design at the conjectural cost. The matrix argument is analytic and uses the cited restricted invertibility theorem. Priority of the application has not been established.
