# Ordered sign changes in the narrow tail

Use the [common test setup](COMMON_TEST.md) for unrestricted matrix decompositions or direct smooth extraction. Write g=Z/n^(3/2), where Z=W in the matrix problem and Z=C₀/(ρd) in the smooth problem. The identity is split as

    I = E + Σ_i U_i V_i + F.

Keep the narrow tail F and the middle right factors V_i fixed. For every choice of entrywise unit-bounded W_i put B_W=F+Σ W_i V_i. In particular W=0 tests **the tail alone**. No symmetry is required.

Suppose g=O((log n)^(1/4)), the order allowed by the [general lower bound](TRACE_FILTER.md). There is one choice M of the weighted middle coefficient matrix that works simultaneously for all W. Order its distinct eigenvalues above a=c/g⁸ increasingly, and let P_x project onto the entire eigenspace at x. Consider the real lists

    u_W(x) = tr(P_x B_W),
    v_W(x) = tr(P_x (B_W−I)) = u_W(x)−rank P_x.

**Theorem.** After discarding zero entries, the first list has at least

    Ω(log log log n / log log log log n)

sign changes. This remains true under any perturbation with total absolute size ≤n/(4√L), where L=⌊log₂ g⌋. The second list has Ω(log n / log log n) sign changes. This latter order persists after [repeated cumulative integration](#even-cumulative-centered-traces-oscillate). These rates concern traces in the spectral order of M. They are not statements about the ordered eigenvalues of B_W. Taking the trace on a whole eigenspace removes dependence on a choice of basis within a repeated eigenvalue.

For each fixed integer s≥1, there is also a cost consequence. If **for every** weight in the sweep there is some W such that u_W has fewer than s sign changes, then

    Z ≳_s n^(3/2) (log n)^(1/4) (log log n)^(1/(8s)).           (1)

Here and below the cutoff a and weight sweep are those specified in section 1. A semidefinite symmetric part has no sign changes, so s=1 includes the [positive replacement bound](COMMON_TEST.md#a-stronger-cost-bound-from-any-positive-replacement).

## 1. A uniform estimate at the bottom of the spectrum

Use the [unrestricted and smooth width split](WEIGHT_SWEEP.md#unrestricted-matrices-and-smooth-witnesses) with g≤log n. Larger g already gives the cost consequence. In particular

    f=C₁ g/√n,    m=1/(256 f²),    r=n/g,    L=⌊log₂ g⌋,
    G=C₂ g⁴,      a=1/G²,          M=M(2^(−j)), 1≤j≤L.

For the matrix application the middle includes m≤x_i≤n/8, where w_i=(N_i² a_i/Z)^(1/3), x_i=N_i/w_i and a_i is the maximum absolute column sum of V_i. Use weights h_i=w_i up to x_i=r and h_i=2^(−j) w_i above. For smooth extraction the middle has dyadic widths m/4≤N_i≤n/32. Use h_i=m/(8N_i) up to N_i=r/2 and multiply by 2^(−j) above. As before M=Σ h_i M_i with M_i=Σ vvᵀ/(a_i ‖v‖₁) over nonzero rows vᵀ of V_i.

We have rank F≤m≤n/256, rank M≤n/8, ‖E‖max≤f and S=Σ a_i √(N_i/h_i)≲g⁴. Choose C₂ large enough that S/G≤1/32. The entry error satisfies ‖B_W−I‖max≤f+2Σ a_i≲g⁵/√n uniformly. This follows from the [middle mass estimate](COMMON_TEST.md#2-replacing-the-left-factors).

Take any real polynomial p with p(0)=1, absolute coefficient sum ≤n^(1/4) and 0≤p≤1 on [0,a]. Define R=p(M) P_{[0,a]}. Then

    |tr(B_W R)| ≤ n/4,       tr R ≥ 7n/8.                       (2)

Indeed, let Q project onto the column space of F. Since QF=F,

    tr(F R)=tr(Q R)−tr(Q E R)−Σ tr(Q U_i V_i R).

These terms in absolute value, summing the bounds for the last family, are at most m, nf√m and nS/G respectively. For the error use ‖E‖F≤nf and ‖R Q‖F≤√m. For the last bound cycle Q to the right and use (R Q)ᵀ M (R Q)≤I/G² in the [middle trace estimate](TRACE_FILTER.md#paying-for-the-middle-blocks). Adding back the replacement blocks costs at most another nS/G by the same argument. The kernel of M contributes at least 7n/8 to tr R.

On the full spectrum the induced 1-norm of p(M) is at most n^(1/4). Consequently

    |tr((B_W−I)p(M))| ≲ n^(3/4) g⁵ ≤ n/8                       (3)

eventually. Subtracting the bottom interval using (2) proves

    Σ_{x>a} p(x) v_W(x) ≥ n/2.                                  (4)

If in addition tr p(M)≥3n/4, then

    Σ_{x>a} p(x) u_W(x) ≥ 3n/8.                                 (5)

## 2. Roots and robustness

Suppose a real target list z(x) changes sign at most s−1 times. Put a root strictly between each successive pair of nonzero entries of opposite sign. If the first nonzero entry is positive, add a root at a. Then the product

    q(x)=∏_{i=1}^d (1−x/b_i),       a≤b_i≤1,       d≤s

satisfies q(x) z(x)≤0 at every tested x. The empty product is allowed. On [0,a] the product lies in [0,1]. Its absolute coefficient sum is at most (1+G²)^s.

For the centered list v_W take s=⌊log n/(4 log(1+G²))⌋ and p=q. By (4) the distance to any such z in total absolute value is at least n/(2(1+G²)^s)≥n^(3/4)/2. This proof holds at every sweep weight. In particular any fixed bound on the number of centered sign changes for g≤log n is impossible at large n.

### A power bound from centered sign changes

For a fixed integer s≥1, if at even one weight there exists a W for which v_W has fewer than s changes, then

    g ≳_s n^(1/(16s+10)).

If W_i=U_i for every middle block, the exponent improves to 1/(16s+2). These bounds allow g larger than log n. It suffices to treat g≤n^(1/8), since the conclusions already hold above that. The width estimates and (2) are unchanged in this range. Use q with at most s factors. The direct estimate replacing (3) is

    |tr((B_W−I)q(M))| ≲ n (g⁵/√n) (1+G²)^s.

The bottom interval contributes at most −5n/8 by (2) and the upper part is nonpositive by the choice of signs. Thus g^(5+8s)≳_s √n. For the original remainder B_U−I=−E use g in place of g⁵ in the direct estimate. This gives the second bound. A constraint on the sign ordering suffices even when all eigenvalues above the cutoff are distinct.

### Even cumulative centered traces oscillate

For any integer l≥1 consider the repeated integral of the centered list,

    V_l(t)=Σ_{x>t} (x−t)^(l−1) v_W(x),     a<t<1.

The first case is the centered trace on the entire upper spectral subspace, with no weighting. For g≤log n this function must have at least s changes of sign whenever s≥1 and

    [4(1+G²)]^(s+l) ≤ n^(1/4).

In particular the number of integrations and the required number of changes can both be Ω(log n/log log n). This rules out an explanation based solely on adjacent entries of opposite sign cancelling after accumulation.

To see it, suppose V_l has fewer than s changes, ignoring zeros. The function is piecewise polynomial, so choose a product q with at most s roots as before so that (−1)^l q(t) V_l(t)≤0 off the knots. Either initial orientation can be achieved using a root at a if needed. Put

    D=∫₀ᵃ t^(l−1) q(t) dt,      p(x)=(−1)^l ∫ₐˣ (x−t)^(l−1) q(t) dt / D.

Since q(t)≥(1−t/a)^s on [0,a], integration gives D≥a^l/(l binom(s+l,l)). We have p(0)=1 and 0≤p(x)≤1 on [0,a] by reversing the limits. The numerator is a polynomial. For each monomial t^j in q, split the integral as the integral from 0 to x minus that from 0 to a. The former is a single monomial with coefficient ≤1/l. For the latter the absolute coefficient sum is at most ∫₀¹(1+t)^(l−1)dt=(2^l−1)/l. Thus the coefficient sum of p is at most

    2^l binom(s+l,l) G^(2l) (1+G²)^s ≤ [4(1+G²)]^(s+l).

But Σ_{x>a} p(x)v_W(x)=(−1)^l ∫ₐ¹ q(t)V_l(t) dt / D≤0, contradicting (4).

## 3. A single weight for all the uncentered tests

Now take 1≤s≤log log n. Let k be the largest power of three ≤log n/(64(s+1)log 7). Put h=H_k/k from the [triple-angle recurrence](TRACE_FILTER.md#constructing-the-test), and define

    p=q h^(2s+2),    Φ(x)=k²x h(x)^4,    A=(1+G²/k²)^s.

The sign inequality persists, and the absolute coefficient sum is at most (1+G²)^s 7^((s+1)k)≤n^(1/4) eventually. Also 0≤p≤1 below the cutoff. For x>a,

    |p(x)| ≤ A Φ(x) ≤ A.                                       (6)

For a nonempty product, bound one factor by G²x and reserve four powers of h. Each remaining factor paired with h² costs at most 1+G²/k², since |h|≤1 and x h²≤1/k². If there are no factors, use h^(2s+2)≤h⁴ and G²x≥1.

The [resolvent sum](WEIGHT_SWEEP.md#2-summing-the-tests) gives a j with tr Φ(M)≤6(n/L+r)≤12n/L. This choice depends on s and the coefficient data alone. If

    A ≤ L/96,                                                   (7)

the high part of tr p(M) has absolute value ≤n/8 by (6), while the low part contributes at least 7n/8. Thus (5) applies. Since p z≤0 and |p|≤A on the tested eigenvalues,

    Σ_{x>a} |u_W(x)−z(x)| ≥ 3n/(8A).                            (8)

This holds simultaneously for all W and all z with fewer than s changes. In particular a matrix perturbation of nuclear norm below this amount cannot remove the alternation, since the total absolute change in the traces is bounded by that norm by testing against a signed sum of the orthogonal projectors.

For fixed s, failure of (7) implies (G/k)²≳_s L^(1/s) for large n. Thus if a low-alternation replacement is available at each weight, (1) follows from k≍_s log n and L≳log log n. For the stated lower order g=O((log n)^(1/4)), we have G/k=O(s+1). Taking s=⌊c log L/log log L⌋ with sufficiently small fixed c>0 gives log A≤(log L)/2 eventually. This proves (7) and the claimed robustness from (8).

The [spacing argument](TRACE_SPACING.md) subsequently improves the centered count to Ω(log n) at the logarithmic lower order, with a quantitative separation and deletion guarantee.

## Checks and limitations

[Exact tests](../experiments/tail_alternation.py) check 716 sign patterns including zeros, the filtered envelope, eight signed interpolation systems, 44 deletions and nine cumulative identities. The interpolation systems reproduce evaluation at zero on low-degree polynomials. They test the sign argument and do not construct near-optimal decompositions. [Lean](../Neo/TailAlternation.lean) checks the root sign, paired multiplier, trace subtraction and scalar robustness comparisons. The spectral and asymptotic arguments are paper proofs. The link between moment cancellation and sign changes is classical. For related exact orthogonality results see [Musin, Chebyshev systems and zeros of a function on a convex curve](https://arxiv.org/abs/0903.1908). Here the coefficient bound handles approximate identities, and the sweep chooses one matrix for the entire family of replacements. These tests give necessary conditions. The unrestricted optimal exponent and literature priority remain open.
