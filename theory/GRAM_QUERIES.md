# Equal Grams can hide a later output

The [two-query theorem](TWO_QUERIES.md) raises a possible shortcut. Does preserving the Gram at a free change of representation already let one recover an output of the new graph from a few queries to the old graph? The following example rules this out for any fixed query count, even with linear maps at both ends.

**Proposition.** Fix t≥1, let q be an odd prime, h=t+1, k=2h+1 and d=q^k. There are two linear graph families f,g on the same d measurement indices, each with input space 𝔽_q^k and scalar outputs, with identical normalized Grams. For a uniform unknown index i and a uniform independent target input y, any adaptive procedure with at most t evaluations of f_i and at most R guesses for g_i(y) has success probability at most

    1/q + (1−1/q) min(1,2R/q).

The procedure knows both families and y. No restriction on its query addresses is required.

The [Walsh transpose example](#a-walsh-transpose-with-small-rank-and-small-initial-charge) below also has small initial charge and small Gram rank for two queries.

## Construction

Write i=(u,z) with u in 𝔽_q^(2h), z in 𝔽_q. Set

    B(u)=Σ_{j=1}^h u_(2j−1) u_(2j),
    π(u,z)=(u,z+B(u)),
    f_i(x)=x·i,          g_i(y)=y·π(i).

Subtracting B gives the inverse of π. Each pair of distinct indices agrees at exactly a fraction 1/q of inputs in both representations, since each nonzero linear equation with zero right-hand side cuts out a hyperplane. Both Grams with diagonal one are (1−1/q)I+11ᵀ/q. Even their labeled pair agreement tables coincide.

The maps of inputs are linear for every fixed i. The permutation acts on the measurement indices, so there need not be any common linear change of inputs taking one family to the other.

## Proof with adaptive queries

Fix y with nonzero last coordinate and condition on all random coins. Fix a transcript of positive probability. Along this transcript all query vectors are fixed, even if the addresses were chosen adaptively. The consistent indices are exactly the solutions of the corresponding linear equations, because matching each answer forces the same next query and stopping decision. Thus the conditional law is uniform on an affine subspace with direction W of dimension at least k−t.

Projection of W onto the u coordinates has dimension at least k−t−1=h+1. The polar form B(u+v)−B(u)−B(v) has matrix consisting of h invertible exchange blocks of size two. A subspace on which B vanishes lies in its polar orthogonal complement and therefore has dimension at most h. Consequently there is a direction w in W with B(w_u) nonzero.

Split the transcript cell into lines parallel to w. On each line the target is a polynomial of degree two with leading coefficient y_k B(w_u) nonzero. Any guessed value is attained at most twice per q points. The list is fixed on the transcript, so the conditional success is at most min(1,2R/q). Average over transcripts and coins, and allow arbitrary success when the last target coordinate vanishes. This proves the proposition.

## Implication and limit

For t=2 one has d=q⁷ and Q=d^(1250/2813). Even R=O(Q^.03632) gives success tending to zero, since 7·1250·.03632/2813<1. In contrast, if the target representation is f itself, the query pair x,x+y with uniform x recovers the target exactly by subtraction. These two prediction problems share the same individual Gram matrices.

## A variant satisfying the initial cost bound

For t=2 the preceding full family already costs d²/q=d^(13/7) at the initial correction. One can remove this objection. Take d=q²⌊q^(1/4)⌋ indices forming a union of full lines parallel to the last coordinate in 𝔽_q³, using q⌊q^(1/4)⌋ distinct lines. Use the same dot products as before but take π a uniformly random permutation of these d indices. Both Grams are unchanged in form, and the prescribed initial charge obeys

    (d²/q) / d^(4376/2813) = Q/q ≤ q^(−1/5626).

Fix a nonempty cell S cut out on the index set by at most two linear query equations. Write s=|S|. Fix a target y with last coordinate nonzero and a single target value z. There are exactly d/q indices mapping to z before the permutation. For any k specified members of S the chance all k permuted images belong to this set is at most q^(−k), by sampling without replacement. Thus

    Pr[at least k hits in S] ≤ binom(s,k) q^(−k) ≤ (e s/(q k))^k.

The last bound follows by comparing the k-th term of exp(k) with its sum, giving k!≥(k/e)^k. Take k=⌈2e s/q+20 log₂ q⌉. The probability is at most q^(−20), including the trivial case k>s. Padding with zero equations, there are at most q⁸ choices of the two equations and q⁴ choices of y,z. A union bound gives a single permutation working for all cells and all such targets.

Even a strategy designed with knowledge of that permutation has at most q² leaves for fixed coins and target. Each leaf is a cell of the tested kind. Summing over leaves shows that success is bounded by

    1/q + R (2e/q + (20 log₂ q+1) q²/d).

This tends to zero for R=O(Q^.03632). Thus even the initial cost bound together with exact Gram preservation leaves room for poor prediction.

**Remaining obstruction.** Both families have trace-one Gram with eigenvalue (1−1/q)/d of multiplicity d−1 and one further eigenvalue larger by 1/q. Their quarter-trace ranks are of order d, so the [spectral suffix bound](LABEL_SPECTRUM.md) rules out a cheap continuation. The examples do not refute the graph lower bound. The abstract partition model allows individual Gram-preserving changes, while the abelian model only needs dual transpositions. The next example handles the rank obstruction.

## A Walsh transpose with small rank and small initial charge

Take q=2^n with n divisible by four, q≥16. In the [Walsh triple family](WALSH.md), take a,b arbitrary in the field and c ranging over any fixed subset of size s=q^(1/4). Thus d=q^(9/4). Use the binary coordinate transpose as the target,

    f_i(x)=a x+b x²+c x⁴,         g_i(y)=f_iᵀ(y).

The two Grams agree by rank equality. Their rank is at most q² by graph row count. The initial charge is at most 4d²/q=o(d^(4376/2813)) since Q/q=q^(−1/5626). Even the rank-only suffix estimate with exponent r=(√17−1)/2 has right side at most a constant times q^(2r), below q^(7/2). Nevertheless the success of any adaptive two-query procedure is bounded by

    1/q + (1−1/q) min(1,4R/s).                                         (1)

This holds for any subset size s with d=q²s. In particular the success tends to zero for R=O(Q^.03632) at the specified size.

**Proof.** Fix y≠0 and the coins. Consider a transcript with two distinct nonzero addresses x,u. The determinant xu²+ux² is nonzero, so for every c there is exactly one pair a,b matching both answers. The conditional c is uniform on its subset. Dependent addresses, including zero or a repeated query, can be handled by refining the transcript with enough independent answers to reach two. An upper bound after refinement also bounds the original success.

As c varies the consistent map has the form f₀+c L, where L is the monic linearized polynomial vanishing at x and u,

    L(X)=X(X+x)(X+u)(X+x+u).

Indeed the product is (X²+xX)²+(u²+xu)(X²+xX), and the determinant gives uniqueness of the two lower coefficients. The image of L has size q/4 since its kernel consists of four distinct points. Writing m_c for field multiplication by c, the variable part of the target is Lᵀ m_cᵀ y. The map c↦m_cᵀ y is binary linear and injective since multiplication by any nonzero difference is invertible. It is therefore bijective. Each target value occurs for at most four c even before restricting the subset, since ker Lᵀ has size four. This proves (1), including adaptive addresses because consistent answers fix the transcript.

**What is still missing.** This example uses an actual free transpose. It shows that initial charge, small rank and Gram equality alone do not imply two-query prediction. It does not realize the narrow active widths of a cheap chain. In fact the [Walsh triple lower bound](LABEL_SPECTRUM.md) excludes such a chain for these maps. The [compressed example](WALSH_PREFIX.md) meets both adjacent width and charge budgets while still defeating prediction. The cost obstruction comes from the continuation.

[Finite checks](../experiments/gram_queries.py) enumerate the indices in every transcript of 220 sampled two-query strategies for q=3 and 5 and compare pair agreements on sampled distinct indices. They also test 3,297 Walsh query-pair and target combinations at q=8 and 16. The all-t proof and the probabilistic variant are on paper.
