# Breaking tensor symmetry with three-factor phases

**Result.** For the [two-block tensor problem](TENSOR_KERNEL.md), one can keep the product labels, product sample space, each one-factor restriction and both target widths, and achieve cost

    W = 8 D^(8/5)

with positive semidefinite remainders. The construction changes the phases across factors. It works for every k≥2. For k≥3 it requires interactions among at most three factors, and **no pairwise phase scheme in the model below can match its coherence**. The pairwise optimum is exactly q⁻² when the labels form a subfield. The three-factor optimum is q⁻ᵏ.

This is a composition rule for the character frames, not a general tensor law for positive chains. In particular it does not improve the [Walsh bound](WALSH.md) on the unrestricted exponent. Here the aim is to match the two-block exponent while preserving the individual factors.

## Phase model

Let r be a power of two, q=r², m=q², d=rm, D=d^k, M=m^k. Take a set S of r elements of K=GF(q), and fix a nontrivial additive character χ of K with values ±1. Use a basis label a∈S^k and linear labels b,c∈K^k. Columns are indexed by x,y∈K^k. A row of the D × M sign matrix V is

    phase_a(x,y) χ(b·x+c·y).

The normalized row has length one after division by √M. Within each basis label the rows are orthogonal, since the linear labels run over all binary characters. Coherence μ denotes the largest absolute inner product between distinct normalized rows. The change between any two orthonormal bases has rows of squared norm one, so μ≥1/√M=q^(−k).

A phase of order at most s is a product of signs each depending on at most s of the triples (a_i,x_i,y_i). Local factors may be arbitrary functions of these triples. Impose the axis condition that when only (x_i,y_i) may be nonzero, the phase is χ(a_i x_i y_i) for every a. Thus the local characters of the [original frame](TWO_SCALE.md) are preserved. The plain tensor has phase χ(Σ a_i x_i y_i) and coherence 1/q.

Put H=VVᵀ/M, a positive semidefinite matrix of rank M. Use the Gram chain I → H → 0 with states I,Vᵀ/√M,0. The first correction has mass μ and width D, and the second mass one and width M under common normalization. With independent normalization the first mass is still μ because its right factor is I, and the final mass stays one since all frame entries have equal magnitude. Hence

    W = ((D² μ)^(1/3) + (M²)^(1/3))³.

## Symmetric field multiplication with a prescribed diagonal

Take the degree-k extension L of K with basis e₁,…,e_k. The squares e_i² also form a K-basis. Indeed each scalar has a square root and squaring is injective in this field of characteristic two. For a∈K^k define the unique K-linear functional ℓ_a on L with ℓ_a(e_i²)=a_i. Set

    C(a)_ij = ℓ_a(e_i e_j),           phase_a(x,y) = χ(xᵀ C(a) y).

Then C is a symmetric matrix-valued linear function with diagonal a. For a≠0 the bilinear form (u,v) ↦ ℓ_a(uv) is nondegenerate. For any nonzero u multiplication by u maps L onto L, so ℓ_a(uv) cannot vanish for every v. Thus distinct labels give invertible matrix differences.

For clarity, if a bilinear difference matrix has rank ρ, its normalized character sum against arbitrary linear labels has magnitude at most q^(−ρ), with equality at zero frequency. Summing first over y leaves the x solving a linear system with q^(k−ρ) solutions when consistent. The peak is therefore q^(−k) for our construction. Every off-diagonal coefficient of C(a) is a linear combination of the a_h. Expanding χ over this sum gives factors on {h,i,j} of size at most three. The prescribed diagonal gives the axis condition.

Since D=q^(5k/2), both D² q^(−k) and M² equal D^(8/5). This proves the claimed cost. The construction is related to symmetric matrix sets with invertible differences used in [symplectic spreads and mutually unbiased bases](https://www.degruyterbrill.com/document/doi/10.1515/advgeom-2017-0033/html). The field argument is included above. The locality statements here concern the specified factor labels and restrictions. Priority has not been established.

## Why this escapes the previous obstruction

Fix k≥2 and let r grow. For P from the [tensor obstruction](TENSOR_KERNEL.md), the rank of H is D/r^k, well below rank(P)/2. In that theorem's trace inequality (3) we have g=1 and f=q^(−k). Thus

    tr(PH)/D ≥ 1 − k/r − k(1−1/r) q^(1−k).

This tends to one. The compressed matrix PHP has low rank and carries almost the full trace, so it cannot act as a scalar on the product kernel. In particular the construction cannot be obtained by just reordering, splitting and recombining the original tensor words. The symmetry-restricted cost exponent was 2−2/(5k), versus 8/5 here.

## Exact obstruction to pairwise phases

Take labels a,a' differing in a single position h, and write R for the ratio of the phases. In a pairwise scheme only factors involving h survive in R. On the slice (x_h,y_h)=0 this leaves a product of one-variable functions of the other coordinate pairs. At the origin and along each remaining axis the ratio is one. A product of one-variable signs with these restrictions is identically one on the slice.

Average the normalized Fourier coefficients of R over the q² frequencies at h, setting all other frequencies to zero. Orthogonality selects that slice, so the average is q⁻². Some coefficient has magnitude at least q⁻². Every coefficient corresponds to a cross-basis inner product. This proof allows nonlinear pairwise signs.

For sharpness take S=GF(r) inside K, choose u∈K outside S and set

    C(a)_ii=a_i,          C(a)_ij=u(a_i+a_j) for i≠j.

This is pairwise and preserves the axes. For a nonzero label difference z choose i with z_i≠0 and any j≠i. The principal two-by-two minor has determinant z_i z_j − u²(z_i+z_j)². If z_i=z_j it is nonzero. Otherwise the second term is outside the subfield and the first lies inside, since u² cannot belong to S. Thus the rank is at least two. A change at just one coordinate has rank at most two by its row and column support. This proves equality. In this two-block normalization the optimal pairwise cost for fixed k≥2 is Θ(D^(2−4/(5k))). For k=2 this already gives 8/5.

### Allowing errors on the axes

Keep the origin normalized to one. Suppose each phase disagrees with its prescribed sign on at most a fraction ε of each axis, uniformly in the labels. For a one-label change at h the ratio disagrees with one on at most 2ε of each other axis. On the slice at h it equals the product of those axis restrictions since its origin value is one. Uniformly averaging over the free coordinate pairs factors the mean, so for ε≤1/4

    μ ≥ q⁻² (1−4ε)^(k−1).

In particular attaining μ=q^(−k) for k≥3 requires ε ≥ [1−q^(−(k−2)/(k−1))]/4. For ε>1/4 that necessary condition is automatic. This bound uses axis error rates, without any assumption that the errors on different axes were generated independently.

## How many triples?

Suppose the phase has order at most three. For each h form a graph on the remaining k−1 positions with edge ij whenever a factor uses {h,i,j}. Choose a vertex cover T. If the labels differ only at h, setting the coordinate pairs at {h}∪T to zero again leaves a product of one-variable signs in the ratio. It is one by the axis condition. Averaging frequencies as before proves

    μ ≥ q^(−2(1+|T|)).

Consequently μ=q^(−k) requires vertex cover number at least ceil(k/2)−1 at every h. Each graph has at least that many edges and every distinct triple contributes to three graphs. At least k(ceil(k/2)−1)/3 distinct triples are needed.

For odd k dividing q−1, at most k(k−1)/2 suffice. Take a generator c of K's multiplicative group and a root θ of X^k−c. Its q-th power is θ times c^((q−1)/k), a primitive k-th root of unity in K. Thus its Frobenius orbit has length k and 1,θ,…,θ^(k−1) form a basis. The squared basis permutes these monomials up to nonzero scalars because doubling is invertible modulo k. Every product e_i e_j is a scalar multiple of one squared basis element. Hence a single label controls each unordered off-diagonal pair. The two symmetric bilinear terms use the same triple. This gives quadratic order on the compatible family. No matching count is claimed here for even k.

## Verification

[Exact field tests](../experiments/tensor_coupling.py) check the prescribed diagonal, nonsingularity and pairwise minors for all 358 nonzero subfield differences across six (q,k) combinations. The smaller instances also use an independent full Walsh transform to measure peaks. [Lean](../Neo/TensorCoupling.lean) checks the slice identity given character orthogonality, the peak-from-average step and the field multiplication witness. The composition, locality and counting proofs remain paper arguments.

For multistage polynomial graphs, [graph composition](GRAPH_COMPOSITION.md) preserves diagonal responses operation by operation and bounds the cost of the whole chain.
