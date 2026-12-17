# Three blocks improve the smooth exponent

**Theorem.** For the [identity decomposition cost](FACTORIZATION.md), three blocks suffice for

    W_d ≤ C d^(73/46) (log d).

Consequently the optimal [smooth margin](SMOOTH.md) satisfies B_d ≥ c d^(−119/46)/(log d) and its limiting decay exponent satisfies

    5/2 ≤ β ≤ 119/46 = 2.58695652…

In particular β < 13/5. This separates the three-block construction from the two-block optimum in the matrix model. The result is asymptotic and allows the continuous generators to change with dimension.

[Repeated sparse projections](CASCADE.md) subsequently improve the three-block bound to β ≤ 59/23 and give β ≤ (1+√17)/2 with more blocks. The walk construction remains a separate route.

## A sparse intermediate representation

For large d round the following quantities up to integers

    s = d^(19/92),     n = d^(84/92),     m = d^(71/92),     R = d/n.

Draw d independent uniform s-subsets Sᵢ of [n]. Let H be their n × d incidence matrix. In its bipartite graph define Pᵢᵦ to count paths i,a,k,b with k≠i and b≠a. Let Fᵢⱼ count extensions i,a,k,b,j with j≠k. Here a,b are right vertices and i,k,j are left vertices. These are walks without immediate reversal. The case j=i is included.

Every walk counted in (PH)ᵢⱼ either contributes to Fᵢⱼ or has k=j. In the latter case each common neighbor of distinct i,j gives s−1 choices of b. Thus

    PH = (s−1)(HᵀH−sI) + F,
    D = Hᵀ/s − P/[s(s−1)],         DH = I − F/[s(s−1)].       (1)

The correction cancels the entire two-step overlap. The remaining walks have small endpoint multiplicity.

### Simultaneous bounds

Write L = log d. With probability tending to one, all of the following hold.

* Each right degree is at most 2sR. It is binomial with mean sR, so the exponential tail dominates the union over n vertices.
* All distinct pairs of sets intersect in at most 6 points. Conditional on one set, the chance of at least 7 common elements is at most binom(s,7)(s/n)^7. Multiplication by d² still gives o(1).
* Every entry of P is O(1) and every entry of F is O(L).

For the third assertion, fix i,j and condition on Sᵢ,Sⱼ (only once if equal). For each k outside these indices, the probability of containing distinct a ∈ Sᵢ and b ∈ Sⱼ is at most s² s(s−1)/(n(n−1)). The number of successful k has bounded conditional mean since d s⁴/n² = O(1). For P fix i,b and condition only on Sᵢ. The corresponding event is containment of b and some distinct a ∈ Sᵢ, with mean count O(d s³/n²). In both cases the trials over k are independent conditionally. For mean at most C the chance of at least t successes is at most (eC/t)^t by summing over t-subsets. For F take t = ceil(10L). For P the mean is O(d^(−19/92)), so t = 12 already gives probability O(d^(−228/92)) per endpoint pair. Both choices allow a union over all endpoints. On the simultaneous pair-intersection event each successful k contributes at most 36 walks for F and 6 for P. The independence calculation precedes imposing the intersection event.

Fix any such graph. Each row of P sums to at most s·2sR·(s−1). Its squared Euclidean norm is at most its sum times its maximum entry. Consequently

    M = max_i ‖D[i,:]‖₂ ≤ C √(R/s),       ‖F‖max ≤ C L.       (2)

## Compressing the dense part

Take an independent m × n random sign matrix G with equiprobable entries. There is a realization satisfying

    ‖DGᵀ‖max ≤ C M √L,       ‖GH‖max ≤ C √(sL),
    ‖D − DGᵀG/m‖max ≤ C M √(L/m).                            (3)

Indeed, a sign sum with coefficient norm u has two-sided tail ≤ 2 exp(−t²/(2u²)), by multiplying cosh bounds in its moment generating function. This proves the first two bounds after a union bound. For the last one, fix a row v of D and coordinate b. In each row g of G, the difference (v·g)g_b − v_b equals Σ_{a≠b} v_a g_a g_b. Conditional on the signs in column b the remaining products are independent signs across rows and coordinates. The average therefore has coefficient norm at most M/√m. Union over d n choices proves (3).

Now use the exact identity

    I = (DGᵀ)(GH/m) + (D − DGᵀG/m) H + F I/[s(s−1)].

Normalize each left factor by its maximum absolute entry, multiplying the right factor by the same amount. Zero terms can be omitted. With a the maximum absolute column sum of the resulting right factor, the costs are

| Block | Count N | Bound on a up to constants | Power of d in N²a |
|---|---:|---|---:|
| Coarse | m | M √s L | (142+4)/92 |
| Middle | n | s M √(L/m) | (168−22)/92 |
| Fine | d | L/s² | (184−38)/92 |

In the middle block every column of H has exactly s ones. This is where sparsity controls the coefficient mass. The coarse block pays for the larger norm of D through √R. By (2) every row of the table costs O(d^(146/92) L). The cube of the sum of the three cube roots costs at most 27 times the largest term. Apply the lower direction of the [smooth comparison](FACTORIZATION.md). Constants can cover bounded d.

## Scope and checks

The incidence step is related to [deterministic ℓ∞/ℓ₁ recovery](https://www.cs.cmu.edu/afs/cs/user/dwoodruf/www/nnw12.pdf). Here the norm of the decoder and the mass of the correction both matter. For other uses of walks without immediate reversals in bipartite graphs see [Dumitriu and Zhu](https://arxiv.org/abs/2008.11760). These comparisons do not establish priority.

[Integer checks](../experiments/three_scale.py) enumerate walks directly, compare their counts with matrix identities, verify exact reconstruction in four dimensions, and check the exponents as fractions. The small examples have large constants and do not certify a finite improvement at those sizes. [Lean](../Neo/ThreeScale.lean) checks the scalar cancellation in (1) given the counting identities. The probability estimates and resulting asymptotic theorem are paper proofs.

The three-block lower exponent for W is still 32/21. A next question is whether a decoder with smaller row norms can retain the same overlap cancellation. The proof would also benefit from an independent audit of the logarithmic losses and the graph model.
