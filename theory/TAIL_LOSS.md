# The cost of enlarging the exceptional set

Use the [endpoint model](TAIL_ENDPOINT.md). Keep the bounded mean hypothesis in both orientations under one law. Write K for the maximum number of probes above H over all initial labels and orientations. Put

    M=max(1,K/q^(2r₁)),          w=4−r₁=p/x.

**Uniform bound.** For K≤H q^.979,

    W ≳_H d²μ + L₀² q^w / √M.                                      (1)

For K≥q^(2r₁) the second term is L₀² q⁴/√K. The [full count estimate](ALL_COUNTS.md) subsequently extends the lower bound to K≤q.

**Sharpness.** Single-label examples attain the order in (1) along sequences with K comparable to q^.979. Moreover, for every function h(q) tending to infinity there are sequences with

    M→∞,        M≤h(q),        log M / log q→0,        W=Θ(q^w/√M).

Consequently even an arbitrarily slowly diverging multiplier in the endpoint count hypothesis destroys a uniform constant lower bound of order q^w. These are existence statements along sequences. They do not assert a matching example for every prescribed q,K pair.

## 1. Lower bound

Suppose ε=W/(L₀² q^w) satisfies ε√M→0. Then ε→0. In the selection of [Tail endpoint §1](TAIL_ENDPOINT.md#1-endpoint-selection) the original indicator costs at most √K≤√M [R₁]. Its new fraction is

    O_H(K/q + ε√M)=o(1).

The old A exceptional fraction has exponent saving at least 21000 in millionths. All other uses of the first B count in the endpoint proof are through the entire surviving B size or the vanishing fraction. In particular when testing the original B indicator again, its current count is at most F₁[R₁]. The large second factor branch uses R₁/2−8662<R₃ independently of K. The full sum estimate (2) in Tail endpoint also remains unchanged.

For clarity, the large profiles use h=u−2f from the second-parent full sum bound, retaining the factor G₂⁻² in the error. The old mean term is O([u+R₂−R₁]/F₁), which vanishes throughout the range in question. The new A saving of 21000 replaces 21114 in the initial head moments. The [extended certificate](../experiments/tail_endpoint.py) repeats all 3,179,904 large-profile and word comparisons, choosing moments for this saving. It checks the small-profile recurrence and doubled late moments with the same saving. The initial A core test only needs 1550. Thus all other estimates carry over with their strict gaps. The terminal contradiction gives the second term of (1). The prescribed initial charge supplies the first.

## 2. Uniform constants in the examples

Take the [field construction in Tail window](TAIL_WINDOW.md#2-deterministic-counterexamples) with Q=2^m, B=Q^k, q=Q^n, l=n−2k and

    1≤l<k,        0<γ=k−nr₁<1/4,        k/n≤979/2000.

Set T=B/q^r₁=Q^γ. Take H=5 and Q>5. There are at least B(B−1) probes with collision rate Q, and at most 2B² potentially nonuniform probes in either orientation. The mean is ≤5. Thus K satisfies the condition of (1), and √M is comparable to T with absolute constants.

Here n,k can vary, so check the uniformity of the upper construction. The initial cost is ≤d²=q⁴/B². The B first children cost at most 2q⁴/B since a nonzero displacement vanishes on at most two of their subspaces. Each surviving nonzero input has support at most q/Q, making the next width ≤B² q/Q. Choose the second size and child count comparable to q^r₂/T² by downward binary rounding. Its bit exponent is bounded below by .4 log₂ q up to rounding. The second cubed cost is therefore

    O(q^w T⁶/Q²) ≤ O(q^w/T)

because T⁴<Q. From step three use the original [rounded schedule](WALSH.md#rounding-without-a-growing-cost-factor). The standard widths at steps three, four and all subsequent steps including termination are multiplied by factors O(T⁻²), O(T⁻³) and O(T⁻¹), respectively. The first two modified bit lengths stay in fixed compact subintervals of (0,log₂ q) after normalization by log₂ q. The subsequent affected polynomial degree bounds are absolute since the third and fourth exponents are fixed positive constants. The summable cube-root estimate is uniform. Thus W=O(q^w/T), and (1) gives the reverse inequality.

## 3. Two choices of the field parameters

For the top of the certified range take n=2000, k=979 and let m grow. Then l=42 and .114<γ<.116, using the bracket 0.489442<r₁<0.489443. This gives K comparable to q^.979.

For an arbitrary h(q)→∞, choose integers n,k with 1/8<k−nr₁<1/4 and n arbitrarily large. Indeed r₁ is irrational by the cubic argument in Tail window. Take an arbitrarily small positive error k₀−n₀r₁ by pigeonholing fractional parts, then multiply the pair by the first integer taking the error strictly above 1/8. The resulting error stays below 1/4. For sufficiently large n the two other restrictions on k hold.

At index j≥3 take m=j and take such an n so large that n≥j, the resulting q increases, and h(q)≥2·2^(j/2). This is possible by the limit assumption. Then

    2^(j/8) < T < 2^(j/4),       T²/2 ≤ M ≤ 2T² ≤ h(q).

Also log M/log q≤(1+j/2)/(jn)→0. The uniform cost estimate proves the claim. In particular the exponent 1/2 on M cannot be decreased uniformly even for subpolynomial excess.

## Scope

The [checks](../experiments/tail_endpoint.py) and [Lean algebra](../Neo/TailEndpoint.lean) cover numerical margins, the square-root identity and the width comparison. The path proof and construction are mathematical arguments. No priority claim is made. Pair agreements are unbounded in the examples and the result does not settle the unrestricted dimension exponent.
