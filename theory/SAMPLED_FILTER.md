# Sampling a filter in two norms

The [scale gap theorem](SCALE_GAP.md) required growing support at the fourth-root order. Here we obtain a stronger lower bound on **mass beyond the largest entries**. We allow a fully dense remainder. The main tool is a tradeoff between the number of available dictionary columns, the number used per input and the charge left outside the dictionary.

Use the [usual split](TRACE_FILTER.md#applying-the-inequality) with dimension n, budget Z, g=Z/n^(3/2), f=C₁g/√n and m=1/(256f²). Write L=log n and h=log* n, the number of natural logarithms needed to reach at most 1. Denote the j-fold iterated natural logarithm by log^{(j)}.

**Mass theorem.** For sufficiently large n, for every integer 1≤s≤floor(h/16), put

    K_s=log^{(6s+4)} n.

If g≤K_s L^(1/4), then more than half the columns of the middle stack retain absolute mass greater than

    f K_s²                                                        (1)

after deleting their s largest magnitudes, independently in each column. This applies to both matrix cost and direct smooth extraction, with the original normalization of the left factors. For fixed s the lower bound relative to f is the square of a fixed iterated logarithm. [A separate tradeoff](#6-faster-growth-when-the-two-ends-are-measured-together) reaches powers of log log n at the narrow end when the wide mass is small. The number of entries that can be deleted uniformly still grows only on the log-star scale.

For comparison the [earlier rounding bound](SCALE_GAP.md#6-absolute-mass-beyond-the-largest-entries) gave f√s/256 after deleting floor(s/4) entries at s=floor(h/16). The new bound is much larger asymptotically. Both are far below the available column budget O(f g⁴). These are necessary conditions at a hypothetical cost, with no claim of attainability.

## 1. A dictionary inequality

Suppose g tends to infinity with g≤L. On N coordinates, n/4≤N≤n, consider any representation

    I_N = F + E + Y + Σ_i U_i V_i + U V,
    rank F≤m,      ‖E‖max≤f.

Assume the following.

* Y=DC where D has u columns, with no entry restriction, and each column of C has at most s nonzeros. Use s≥1.
* The intermediate blocks U_i V_i have bounded left entries of magnitude ≤1, widths r_i of sum r, and maximum absolute column sums a_i for V_i. For some positive weights h_i of sum ≤1 set S=Σ a_i √(r_i/h_i). An empty sum is allowed.
* The last block has ‖U‖max≤1, rank V≤N/2, and maximum absolute column sum of V at most b f with b≥1. Its columns need not be sparse.

There are absolute constants c>0 and C₀>0 such that

    exp(C₀ b) S ≤ c L   implies
    log(N/(r+2m)) ≤ log 32 + s exp(C₀ b) log(8(1+u/m)).           (2)

The support bound is per column of C. In particular the dictionary may mix the original output coordinates. This is a finite-dimensional inequality for sufficiently large n.

**Example with no intermediate blocks.** If u≤A m for a fixed A, (2) forces s exp(C₀ b) ≳_A log g. Consequently for s≤(log g)^(1−η), with any fixed η>0, the remaining charge b f must be at least a constant times η f log log g for large g. When b stays bounded one needs Ω_A(log g) entries per input in the worst case, with the constant also depending on the bound for b. This tradeoff requires a small dictionary. It does not apply directly to the whole middle stack of width up to n/8.

## 2. A sparse, generally nonsymmetric first test

Set W₀=E+UV and let P be the [squared polynomial filter](FIVE_ENTRY.md#2-a-filter-with-small-neighborhoods) for V with charge a=bf and index k the least power of three ≥b. If V vanishes take P=I. The energy and charge estimates imply

    0≤P≤I,    tr P≥N/2,    ‖P‖₁→₁≤7^k,
    ‖W₀P‖F≤2Nf,             ‖W₀‖max≤(1+b)f.

The Frobenius bound uses ‖UVP‖F≤Na/k. There is no useful support bound here when V is dense.

Replace P by a matrix X with at most d=⌈128²·7^(2k)(1+(1+b)²)⌉ entries per column. To obtain column j, write p=P[:,j] and sample a signed coordinate vector of magnitude ‖p‖₁ with probabilities proportional to |p| and signs from p. Take the mean of d independent draws. A zero column stays zero. The mean is unbiased. For the linear map

    z ↦ (z, W₀ z/(√N f))

the expected squared Euclidean error is at most ‖p‖₁²(1+(1+b)²)/d≤1/128². Indeed each image of a coordinate vector has squared norm at most 1+(1+b)², and centering subtracts a nonnegative squared mean. Fix an outcome attaining this upper bound separately in each column. Thus

    ‖X‖₁→₁≤7^k,   ‖(X−P)[:,j]‖₂≤1/128,
    W=W₀ X,       ‖W‖F≤3Nf,       ‖W‖max≤(1+b)f 7^k.               (3)

In particular we do not require X to be a contraction. This distinction allows sparsification even if P spreads across all coordinates.

## 3. Selecting inputs and charging overlaps

Choose C₀ large enough that d, 7^k and (1+b)7^k are each ≤exp(C₀ b). Suppose (2) fails with its premise satisfied. Set q=sd. Then q=O(log g), because the left side of (2) is at most log(n/(2m))=O(log g). In this regime (3) gives ‖W‖max=f n^o(1).

List for column j the rows of C needed to form (CX)[:,j], taking the union over the support of X[:,j]. Each list has size at most q. Include automatically all row indices occurring in more than n^(1/4) lists. There are at most Nq/n^(1/4)=o(m) such indices. Counting occurrences **after sampling the filter** avoids a row support assumption on X.

From the remaining pool sample floor(m/2) indices uniformly without replacement, taking all if fewer. Remove automatic indices from the lists. A column qualifies if the entire remaining list is selected. As in the [thinned selection proof](FIVE_ENTRY.md#3-a-restriction-chosen-after-filtering), independently thin qualifying columns to the smallest qualification probability λ. Since q=o(m),

    λ ≥ [8(1+u/m)]^(−q),       λ N > 32(r+2m).                     (4)

The second inequality follows from failure of (2). Write J for the selected set and j₀ for its cardinality. We have E j₀=λN. Disjoint lists have joint retention probability ≤λ², except that diagonal pairs are charged separately. The number of diagonal or overlapping ordered pairs is at most N(1+q n^(1/4)). Hence

    E ‖W_JJ‖F² ≤ λ² ‖W‖F² + N(1+q n^(1/4)) ‖W‖max²
                ≤ (9+o(1)) λ² N² f².                              (5)

Indeed λ≳1/g² by (4). Also A=((F+Y)X)_JJ has rank ≤2m, since only one selected dictionary of at most m columns is used. Products precede restriction throughout.

## 4. Second filter and the nonsymmetric error

After multiplying by X and restricting, the equation becomes

    X_JJ = W_JJ + A + Σ U_i[J,:] (V_i X)[:,J].

Use the [second filter of the scale gap proof](SCALE_GAP.md#4-second-filter-on-the-intermediate-blocks) on the intermediate blocks with new charges 7^k a_i. For each J this gives a positive contraction R with rank(I−R)≤r and induced 1-norm ≤n^(1/4). Let Q project onto the row space of AR and put T=R(I−Q). We have AT=0. The middle trace charge is O(j₀ 7^k S/L)≤j₀/32 for sufficiently small c. When the intermediate stack is empty take R=I.

The W term is bounded by j₀‖W‖max n^(1/4)+√(2m) ‖W_JJ‖F. The first term is at most j₀/32 eventually. For the left side use

    tr(X_JJ T) ≥ tr P_JJ − r − 2m − j₀/128.

The first two rank losses follow from P_JJ being a positive contraction, and the final loss follows by pairing the Frobenius error ≤√j₀/128 with ‖T‖F≤√j₀. No spectral property of X is assumed. The empty restriction contributes zero.

Taking expectations and applying (4) and (5) gives

    λN/2 ≤ E tr P_JJ
          ≤ r+2m + λN(1/128 + 1/32 + 1/32) + 4√(2m) f λN
          < λN(1/128 + 3/32 + 3/8).

This is impossible. The only use of the constant 128 was to fit the trace slack. This proves (2).

## 5. Applying the tradeoff to dense tails

Assume the failure of (1) on at least n/2 columns. Use the [dyadic buckets](SCALE_GAP.md#1-a-robust-form-of-the-input) with bucket scale x, width ≤2x, charge ≤Z/x² and total width ≤n/8. Mark the s largest entries per qualifying column, using all if fewer. The unmarked mass is at most f K_s². We need a gap only among the marked entries.

Start with T₀=K_s and put T_{j+1}=exp(exp(T_j^8)) for 0≤j<2s. All T_j tend to infinity uniformly for s≤h/16. Since a step is at most three exponentials for large arguments, T_{2s}≤log^{(4)} n. In particular s≤T₀ eventually. Among the 2s disjoint intervals (n/T_{j+1},n/T_j] one is avoided by the marks of at least half the qualifying columns. Restrict to these N≥n/4 coordinates. Write T=T_j and T'=T_{j+1} for the chosen interval.

Put B=exp(T⁴), H=mB. Then H<n/T' by g≳L^(1/4) and BT'≤(T')². Split the coefficients as follows, allowing different parts of any row to retain the same left column.

* Marked entries at x≤H form the dictionary. It uses u≤4H columns with at most s per input.
* Marked entries at H<x≤n/T' form the intermediate blocks of total width r≤4n/T'. The [geometric width estimate](SCALE_GAP.md#1-a-robust-form-of-the-input) gives S≲ Z/H^(3/2).
* All unmarked entries and the remaining marks form one dense final block. Its width is at most n/8≤N/2 because we store each original row once in this block. Its charge is at most f K_s² + O(Z T²/n²) ≤ C f T² by summing the buckets at x>n/T.

Use b=C T² with a sufficiently large absolute C. The premise of (2) holds since

    exp(C₀ b) S/L ≲ exp(C₀ C T²) K_s⁴ exp(−3T⁴/2) = o(1).

But the right side of (2) is ≤exp(T⁴), while the left side is at least log(T'/20) eventually. Indeed 2m=o(n/T') and N≥n/4. This contradiction proves (1) including arbitrary dense unmarked entries.

## 6. Faster growth when the two ends are measured together

The gap search in section 5 costs many iterations of the logarithm. A different conclusion holds without searching for an empty interval. Fix 0<η<1, write l=log log n, θ=η/4 and assume

    g ≤ L^(1/4) exp(l^θ/8).

For bucket scales put

    H=m exp(l^θ),      J=n exp(−l^(1−θ)),      s=floor(l^(1−η)).

For large n, H<J because log(n/m)≥l/2−O(1). In each column delete the s largest entries among scales x≤H, or all such entries if fewer. Denote the remaining absolute mass at x≤H by a and the full absolute mass at x>J by b₊. Then on **more than three quarters of the columns**,

    a + b₊ > c_η f log l.                                         (6)

The intermediate scales H<x≤J can be arbitrarily dense within the original budgets. In particular if the wide end has mass ≤c_η f log l/2 in every column, more than three quarters require more than (log log n)^(1−η) entries at the narrow end. The support conclusion is conditional on the wide end. The mass alternative (6) uses only the bound on g.

**Proof.** Otherwise restrict to N≥n/4 columns failing (6). Use the deleted narrow entries as the dictionary, the intervening buckets unchanged as intermediate blocks and the two measured remainders together as the last block. Its rank is ≤n/8. We have u≤4H, r≤4J and S≲Z/H^(3/2). Choose c_η=θ/C₀ in (2), so that b=c_η log l gives exp(C₀ b)=l^θ. The premise holds by

    exp(C₀ b) S/L ≲ l^θ exp(−l^θ) = o(1).

The left side of (2) is at least l^(1−θ)−O(1), since m=o(J). Its right side is O(l^(1−η+2θ))=O(l^(1−2θ)). This is impossible.

## Scope and checks

[Lean](../Neo/SampledFilter.lean) checks scalar estimates for the joint image, trace slack and counts. [Numerical and rational tests](../experiments/sampled_filter.py) check five exact second moments and 3840 sampled columns in 48 systems. The numerical tests use smaller sample sizes and check the corresponding second moment bound, with no claim of realizing the asymptotic constants. The sampling and matrix arguments are paper proofs. The empirical averaging step is a second moment calculation. No priority claim is made for its use here or for the tradeoff.
