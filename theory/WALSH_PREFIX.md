# Two affordable mergers can hide the next output

**Result.** The adjacent active widths and charges alone do not force the prediction property in [Two queries](TWO_QUERIES.md). A Walsh chain can pay o(d^(4376/2813)) through two large mergers while two adaptive queries between them have vanishing success even with O(Q^.03632) guesses and unrestricted query addresses. Yet after just the first specified merger **every** continuation in the [partition model](ACTIVE_TRANSFER.md) costs at least order d^r, where r=(√17−1)/2. This localizes the obstruction to completing the chain.

## 1. The prefix

Let q=2^n with n a growing multiple of four, B=√q and d=q^(9/4). Use the [linearized polynomial family](GRAM_QUERIES.md#a-walsh-transpose-with-small-rank-and-small-initial-charge)

    f_i(x)=a x+b x²+c x⁴

over the field of size q, with a,b arbitrary and c in any fixed subset of size q^(1/4). The index i=(a,b,c) is uniform. Use binary coordinates and split each field value into two blocks of size B, viewed as elements of the field of size B. For each h in that smaller field set P_h(v,w)=v+h w. These are surjective binary linear maps with B-element kernels. A nonzero difference belongs to at most one kernel.

Branch into all B maps, then transpose for free. The two representations at this change are

    first child       F_i(x)=P_h f_i(x),
    second parent     G_i(y)=f_iᵀ P_hᵀ y.

All transposes use the chosen binary coordinates. At the second parent compress the q-element output by the same family of B maps, with no further transpose needed.

For each nonzero input the original outputs are uniform, and at two distinct nonzero inputs they are jointly uniform, even conditional on c. This follows from the nonzero determinant xu²+ux². The original transposes have the same property. Indeed a binary Fourier character testing two distinct nonzero dual inputs y,z with frequencies s,t has sign

    (−1)^(⟨y,f_i(s)⟩+⟨z,f_i(t)⟩).

If s,t are nonzero and distinct the mean is zero by joint uniformity. If exactly one is nonzero or s=t≠0, use uniformity at one input and y,z,y+z nonzero. Orthogonality gives the assertion. Restricting dual inputs by the injection P_hᵀ or projecting outputs by a surjection preserves these uniformities.

All sites at nonzero inputs are active. Each measurement there has maximum partner charge 1/B since every hash has a nontrivial kernel. The input zero has none. Thus with pruning, including the labels in each total width,

| Merger | Labels before | Inputs per label | Active sites per label | Independent mass |
|---|---:|---:|---:|---:|
| First | 1 | q | q(q−1) | (1−1/q)/B |
| Second | B | B | q(B−1) | (1−1/B)/B |

Both widths are at most q². The initial charge costs at most 4d²/q by the polynomial root bound. Combining the three cube roots and cubing costs O(q^(7/2))=O(d^(14/9)). This is strictly below the target order, and both branchings exceed Q^.21 for Q=d^(1250/2813). The calculation excludes termination and all subsequent corrections.

## 2. Prediction still fails

For every h, any procedure given y and allowed two adaptive queries of F_i has probability at most

    1/B + (1−1/B) min(1,2R/B)                                         (1)

of listing G_i(y) with R guesses, averaged over uniform y,i. In particular this holds for the query distributions in Two queries.

Fix y≠0 and the coins. Give the procedure c as extra information. For two distinct nonzero addresses x,u, the full values f_i(x),f_i(u) are independent uniform conditional on c. Given a consistent transcript they remain independent uniform on their respective B-element fibers, since fixing the answers fixes the addresses. One can refine repeated or zero queries by adding independent addresses up to two distinct nonzero ones.

Further reveal the full value at u. Varying the full value at x by t in ker P_h varies f_i by m_t L, where m_t is field multiplication by t and

    L(X)=(X²+uX)/(x²+ux).

Indeed this polynomial has value one at x and zero at u and the two coefficients are uniquely determined. Its kernel has two points. The target changes by Lᵀ m_tᵀ P_hᵀ y. As t ranges over the full field the middle expression m_tᵀ P_hᵀ y is bijective, since P_hᵀ y≠0 and every nonzero multiplier is invertible. The kernel of Lᵀ has two points, so at most two of the B equally likely choices give any specified target. Averaging proves (1). Here Q<q, so R=O(Q^.03632) gives vanishing success.

## 3. Spectral accounting

For a graph with A inputs, a constant zero output at zero and pairwise independent uniform outputs of size D at distinct nonzero inputs, the trace-one Gram has spectrum

    1/A+1/D−1/(AD)           once,
    1/(AD)                    (A−1)(D−1) times,
    0                         otherwise.

Indeed each nonzero-input equality matrix divided by d is 1/D times the orthogonal projector onto functions of that output. After separating the constant vector, these centered spaces are mutually orthogonal by independence. The zero input gives just the constant projector. Average over inputs.

Apply this to (A,D)=(q,q),(q,B),(B,q),(B,B) respectively. In particular the root satisfies the [initial spectral tail hypothesis](FLAT_SPECTRUM.md) at t=0 since the scale Q there is smaller than q, and the exceptional mass is at most 2/q. At the second child the quarter-trace rank is Θ(q) and there are q labels. The [spectral suffix bound](LABEL_SPECTRUM.md) alone forces continuation cost Ω(q^(2+r)), well above the prefix budget.

## 4. Even changing the second merger cannot repair this first one

Start at the first child, with B labels. Allow arbitrary free changes preserving each individual Gram, arbitrary partitions with the prescribed active-site charges and finite depth. The continuation cost alone satisfies

    W_suffix ≳ q^(9r/4) = d^r.                                        (2)

We prove this independently of the second merger in §1. Write w=9r/4=3.5134938… and suppose the suffix costs o(q^w). The [path budget and spectral estimates](TRANSFER_FRONTIER.md#1-budget-with-a-vanishing-coefficient), applied from these labels with one transfer test, give

    (Ln)² h ≲ δ ω³ q^w,          L² M^r ≲ δ q^w,         Σω=1,         δ→0.

Here M is quarter-trace rank and L≥q^.5. No new initial correction is assumed. Every starting Gram G₀ has off-diagonal entries at most 4/(dB), since any difference of original maps has at most four preimages per value and P_h has kernel size B. By §3 we have G₀⪯A+E with A⪯G₀, ‖A‖op≤q^(−1.5) and tr E≤2/B, separating the constant vector.

Before the first suffix step with branching at least q^.21, counting termination as large, split small widths at ω q^1.44. The [traceless rank split](ACTIVE_TRANSFER.md#before-a-large-step) bounds the nuclear distance to G₀ by

    O(q^(1.44−1.5)+2/B)+O(δ q^(w−2(.5+1.44)+.21)) = O(q^(−.06)).

At the large parent a rank ⌈q^1.65⌉ projection captures at least a quarter since 1+1.65r>w. This rank is o(d). The [input count estimate](ACTIVE_TRANSFER.md#3-two-input-size-estimates) with reference G₀, coefficient one and pair bound 4/B gives m≳q^.5. At rank ⌊2c q^1.5⌋ for sufficiently small c the captured trace is below 1/8 by the comparison with A. As 2(.5+.21)+1.5r>w, the [large-step argument](TRANSFER_FRONTIER.md#3-why-both-stages-are-reached) forces n≳ω q^1.5 and touched fraction at least ω/32. Termination is impossible and branching is at least q^g for g=4−w, since h≲δ ω q^(−g).

Use reference A, τ=δ^(1/4) and K=⌈q^(1−g)⌉ for the test at this parent. The error parameter η is O(q^(−.06)). Substituting the budget and width gives

    h n/m ≲ δ q^(1−g),        h √(η n/m) ≲ δ q^(.5−g−.03).

The latter exponent is negative. Thus the [transfer](ACTIVE_TRANSFER.md#transfer-through-one-child) gives a child dominated by 2K A plus a positive error of vanishing trace. Hence M≳q^(.5+g) and L≥q^(.5+g). Since r²+r=4,

    (2+r)(.5+g)=(2+r)(4.5−2.25r)=w,

contradicting the suffix budget at equality. This proves (2). In particular a proposed construction copying this first merger cannot succeed simply by finding a better second representation.

## Verification and limits

[Exact and numerical checks](../experiments/flat_spectrum.py) cover the margins, 25 graph spectra and 20,160 query cells at q=16. [Lean](../Neo/FlatSpectrum.lean) checks scalar trace, rank and endpoint implications. This is a paper proof. It leaves open the optimal continuation cost and the case of other first mergers. It rules out inferring useful prediction from two affordable consecutive charges alone.
