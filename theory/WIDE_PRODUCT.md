# Both signs are necessary in the actual wide product

Use the [wide coefficient setup](WIDE_RANK.md), including the allowed deletion of mass f per candidate at the narrow end. Write L=log n, g=Z/n^(3/2), f=C₁g/√n and m=1/(256f²). Suppose g≤K L^(1/4) and at least half the inputs form a set I₀ with at most s retained entries each through bucket scale H=Bm. Use the constants B,D and λ=(16B)^(−s)≥D/√L of that result, increasing B,D if necessary.

At **every** cutoff H≤J≤λn/256 form the actual product and its symmetric part on the candidate coordinates

    W = (Σ_{x>J} U_x V_x)[I₀,I₀],       A = (W+Wᵀ)/2.

Only middle buckets enter W. In particular it excludes the final entry error E. Put a=4Z/J², so ‖W‖max≤a by geometric summation. Let μ₁≥μ₂≥… be the eigenvalues of A and r=floor(2m).

**Theorem.** For sufficiently large n,

    Σ_{i>r} max(μ_i,0) > n/12,                                      (1)
    #{i : μ_i < −λn/(64m)} > 1/(64a²).                            (2)

For fixed s at the upper cutoff, this forces Ω(n/√log n) negative eigenvalues of magnitude Ω(√log n). At least r+1 positive eigenvalues exceed 1/12. The bounds are asymmetric. They permit the positive mass to be spread over many more directions.

In particular every rank-r approximation to W incurs nuclear error >n/12, even allowing nonsymmetric approximants. The same holds for the full product before restriction by contraction under compression. No auxiliary representation of W enters the proof. This transfers part of the [coefficient obstruction](WIDE_RANK.md) to the output, with a smaller rank threshold. Unlike the [common negative test](COMMON_TEST.md), this tests a terminal segment of the middle **without** the narrow tail F, under a narrow support hypothesis.

## 1. A positive test with a prescribed kernel

As in [the selection argument](WIDE_RANK.md#3-combining-restrictions), partition at least n/4 candidates into disjoint groups Ω, each of size h≥λn/4 with at most m distinct retained narrow rows. Within each principal restriction write

    I_h = F + E + Σ_{H<x≤J} U_x V_x + W_Ω,
    rank F≤2m,      ‖E‖max≤2f.

Here F includes the selected rows, E includes the deletions and W_Ω denotes principal compression. We use only h≥64m and intermediate width ≤h/16. These follow from 2m≤λn/64 in the earlier proof after increasing D to ensure m≤λn/256, and 4J≤h/16.

Use the [normalized Grams and triple-angle filter](TRACE_FILTER.md#constructing-the-test) on just the intermediate blocks,

    M=Σ (H/(4x)) M_x,       R=(H_k(M)/k)²,

with k the largest power of three ≤L/(8 log 7). Empty sums give R=I. This positive contraction fixes ker M, and ‖R²‖₁→₁≤7^(2k)≤n^(1/4). Thus

    |tr(E R²)|≤h/16,       |tr(W_Ω R²)|≤h/16                     (3)

eventually since a+2f≲g⁵/√n. For any subspace S of dimension ≤r in the group, let Q project onto the sum of the row space of FR and R S. Put

    T = R(I−Q)R,       P = RQR.

Both are positive contractions, T kills S, and FT=0. We have rank Q≤4m and tr T≥h−h/16−4m≥7h/8. Moreover

    |tr(E P)| ≤ 2hf √(4m) = h/4.

For the intermediate terms use T M T≤I/k², which follows from RMR≤I/k² by contraction on both sides. The [middle trace estimate](TRACE_FILTER.md#paying-for-the-middle-blocks) gives

    Σ |tr(U_x V_x T)| ≲ h Z/(k H^(3/2)) ≲ h K⁴/B^(3/2) ≤ h/8

by choice of B. Taking the trace of the identity against T now yields

    tr(A_Ω T) ≥ h(7/8−1/8−1/16−1/4) > h/3.                       (4)

Here symmetry of T discards the skew part exactly. From (3) and T+P=R²,

    tr(A_Ω P) < −h/4.                                             (5)

The two tests need not commute. In particular (5) does not assert that P kills S.

## 2. From local tests to global spectra

For any subspace of dimension ≤r on I₀, use its coordinate restriction in each group as S and assemble the T matrices as a block diagonal contraction, zero elsewhere. It kills the original subspace and pairs with A above n/12 by (4). Taking the leading r eigenvectors proves (1) by computing the trace in an eigenbasis. Taking the column space of any rank-r approximant gives the nuclear error assertion by trace duality. The latter also holds for approximants whose symmetric part has at most r positive eigenvalues, using their positive eigenspace.

For (2), take S=0 in one group. Then tr P≤2m. Eigenvalues of A_Ω at least −h/(16m) contribute at worst −h/8 in total. By (5) the remaining negative eigenvalues have absolute sum >h/8. If there are d of them this sum is at most √d ‖A_Ω‖F≤√d h a. Hence d>1/(64a²). The same negative subspace embeds by zero extension into I₀, with threshold h/(16m)≥λn/(64m). This proves (2). For fixed s at J=λn/256, a=O_s(f), so the count is Ω_s(m).

## 3. Common tests across cutoffs and replacements

Fix J₀=λn/256 and build R using all intermediate buckets through J₀. Keep the actual product beyond J₀ fixed. Add to it any sum

    Σ_{H<x≤J₀} B_x V_x,       ‖B_x‖max≤1,

before restricting to I₀. This includes every earlier cutoff by setting B_x either to zero or to U_x. For a prescribed S the **same** T and P in each group satisfy (4) and (5) for every such choice.

Indeed the intermediate terms left in the identity now use U_x−B_x, of entry bound two. Choose B large enough to make twice the original intermediate trace estimate ≤h/8. The modified product has entry bound 4Z/H², so (3) persists uniformly. The rank of Q, the small error E and the cancellation of F are unchanged. For the original cutoffs use the sharper individual a in (2).

Consequently (1) and (2) hold also for every convex combination of these products, with a replaced by any positive upper bound on the maximum absolute entry of that combination. In particular averaging over the cutoffs cannot yield a semidefinite symmetric part. The common object is the trace test. The eigenspaces attaining the counts can vary.

## 4. A cost consequence for a semidefinite suffix

A version away from the fourth-root order gives a quantitative alternative. Fix an integer s≥1. In the range g≤L set

    B=B₀ max(1,(g⁴/L)^(2/3)),       H=Bm

with B₀ sufficiently large. Assume the same narrow support hypothesis through this H and suppose the symmetric part of the product of all remaining middle buckets x>H on I₀ is positive or negative semidefinite. Then

    g ≳_s L^(s/(4s−3)).                                            (6)

Indeed take J=H, so the intermediate sum is empty. If λ=(16B)^(−s)≥256m/n, the same selection and tests with R=I give both signs, impossible. This step has no upper cutoff condition on H since there are zero intervening rows. Thus g²≲_s B^s. The [unconditional bound](TRACE_FILTER.md) gives g→∞, so eventually the growing branch applies and g^(8s−6)≳_s L^(2s). This proves (6). For g>L the numerical lower bound already holds. The cutoff depends on g. For this empty intermediate case the stronger direct conclusion g²≲(16B)^s holds for any chosen B≥1 with the corresponding support and sign assumptions.

## Scope and verification

The actual product can have either skew or symmetric contributions. These conclusions concern quadratic forms and singular approximation, without a claim about the real eigenvalues of W itself. A linear count of large product singular values remains open. The hypotheses might be unattainable at the stated cost. For comparison, [Alon’s perturbed identity theorem](https://people.csail.mit.edu/dmoshkov/courses/codes/lec-8-Alon.pdf) bounds the rank of matrices close to an identity entrywise. Here that comparison applies naturally to I−E. The product W alone has small diagonal entries as well. The two signs above follow from testing after the intermediate blocks and tail have been controlled separately. This is a limited comparison and no priority claim is made.

[Lean](../Neo/WideProduct.lean) checks scalar trace, counting and coverage steps. [Numerical tests](../experiments/wide_product.py) check 768 joint trace pairs using 192 compressions in 96 synthetic identities. They calibrate the uncompressed trace to isolate the finite argument, without constructing asymptotically feasible witnesses. Selection, matrix inequalities and asymptotics remain paper proofs.
