# A narrower interval for the collision-tail threshold

In the [pruned graph model](PROBE_BALANCE.md) fix equal axis sizes q, the prescribed width-d initial correction and a common measurement law. Write c for the output collision probability multiplied by q. At each initial label in both orientations require, for some fixed H,

    mean c ≤ H,                |{z : c(z)>H}| ≤ H q^s.                  (1)

Let s* be the supremum of s in [0,1] for which (1) implies

    inf W = Θ_{H,s}(d²μ + L₀² q^(p/x))                                (2)

uniformly in q,d and the initial maps. Here μ and L₀ denote initial overlap and label count, p is the Walsh exponent and x=2−p. Write r_i=t_i/x for the [Walsh schedule](WALSH.md#balancing-the-widths) in q units, so r₁=4−p/x and r₃=25r₁−12.

**Result.** The following conclusions hold with strict inequalities at the respective endpoints.

| Range | Conclusion |
|---|---|
| s < (8r₁+4r₃)/5 = .971956585205… | The exact order (2) holds. |
| s > 2r₁ = .978884869000… | Single-label examples violate (2) by a fixed power of q. |

The [variable cap proof](VARIABLE_CAPS.md) subsequently reaches .973. The [untouched weight argument](RETAINED_CAPS.md) reaches .9755. [Charging first touches](FIRST_TOUCHES.md) reaches .9771. [Counting ranked rows twice](RANKED_ROWS.md) reaches .97862 inclusive. The [variable horizon proof](TAIL_SUPREMUM.md) subsequently proves s*=2r₁, and the [endpoint proof](TAIL_ENDPOINT.md) includes equality. The upper endpoint is exactly where testing a general exceptional indicator of size q^s by its square-root norm at the first restriction ceases to give a power saving. The double inequality concerns the fixed-q formula. The examples do not improve the dimension exponent p or have bounded pair agreement.

## 1. Improving the lower bound

It suffices to consider .94≤s<(8r₁+4r₃)/5 by [Strip moments](STRIP_MOMENTS.md). We give the changes to that proof and its [adaptive strip estimates](ADAPTIVE_STRIP.md). All comparisons of powers below have strict slack. The symbol ≲ absorbs exp(O((log log q)²)) factors, and negligible means smaller than any fixed inverse power of log q.

Choose f with

    .0034 < f < .004,        s/4−2f < r₃,        s/2+f < r₁.           (3)

The second and third inequalities define an open interval with endpoints (s/4−r₃)/2 and r₁−s/2. They meet at the claimed threshold, with common value between .0034 and .0036. The interval expands as s decreases.

### First restriction and second parent

As before call the first restricted axis B. Keep the initial top q^.22 strip and the first weighted core bound E₁≲q^.89. The count of surviving originally exceptional B probes divided by F₁ is now ≲q^(s/2). This follows from the initial indicator test, since s+r₁−1<s/2. Its density is negligible by (3). A second-step repeat still pays for that indicator since s/4<r₂. The alternating second-step core indicator on A uses .89/2<r₂ as before.

At step one **also test** c on B zeroed where c>q^.06. Its counting squared norm is at most H q^1.06. The selected restriction therefore leaves total c on this truncated part at most

    ≲ F₁ (q^r₁ + q^.53) ≲ F₁ q^.53.

The remaining B probes number at most H q^.94 originally by the mean bound. Test their indicator too. Their surviving count is ≲ F₁ q^.47. Runs only remove entries and change size factors by bounded amounts.

At the alternating second parent form g on A by summing the nonzero-axis matrix over inactive B rows with original c≤q^.06, including rows with c between H and q^.06. Take P to be its top ⌈q^.13⌉ nonzero columns. The total of g is ≲ F₁ q^.53. The Euclidean norm after removing P is ≲ F₁ q^(.53−.065) by ranking. Testing this function and multiplying the selected mean by q^r₂/F₁ gives weighted mass off P at most

    ≲ q^(.53+r₂−1) + q^.465.

For the other inactive B rows the full row sum test costs ≲ F₁ q^.47 in Fourier norm, giving weighted mass ≲q^r₂+q^.47. Consequently removing P still gives E₂≲q^.471. Test the P count, leaving ≲ F₂ q^.065 members. The [count checks](../experiments/scattered_energy.py) verify .13/2^(j/2)<.34r_j for even j through 16. Thus the larger set fits the same later releases and core recurrence.

### Recovering the omitted rows

The new issue is that the number of surviving columns times the fraction of exceptional rows need no longer be small. Instead, at the same second parent test

    h(w) = Σ_{z still in B, original c(z)>H} R(z,w)

on A, including active rows and the zero frequencies. Its old mean is O(1) since the full initial total is ≤Hq and A has size Ω(q). Its Fourier absolute sum is ≲ F₁ q^(s/2) by positivity. Therefore the sum over the new A divided by the size of B is bounded by

    ≲ F₂ (q^(r₂−r₁)/F₁ + G₂^−2 q^(s/2−r₁)).                       (4)

This bounds the contribution from the omitted B probes on **every** subset of the new columns by nonnegativity. The test is made before the child is known. When F₂≤q^f both terms vanish by (3) and r₂+.004<r₁. Activate the surviving P. The ordinary B probes contribute at most H each, so the new strip mean is bounded.

The same estimate restores the omitted probes in the [horizon-dependent tail tests](STRIP_MOMENTS.md#4-head-moments-and-tail-means). Keep the original fixed H for the scores and pointwise tests. The larger cutoff q^.06 is used only in constructing g. The exceptional fractions at head creation are now ≲q^(s−1) and ≲q^(s/2−r₁), respectively. Both still absorb the moment cost q^(.001 r_i) by (3). Choose the small-factor threshold η of Strip moments below .0006 as before. This proves both the finite-interval mean bounds and the growing-horizon pointwise bound on the small branch.

### When the second size is large

If F₂>q^f, leave P in the core. The product calculation gives E₂≲q^.5 as before. The third restriction on B tests the original exceptional indicator. Its additive error is

    ≲ √F₁ G₃^−2 q^(s/4−r₃) ≲ q^(s/4−r₃−2f),

since G₃ dominates F₁F₂ up to constants at this alternating parent. This is negligible by (3). A repeat on A costs only the whole-axis estimate with r₂/2<r₃. The third mass calculation and fourth indicator estimate of Adaptive strip are unchanged. From step five the old direct shortcut applies with an even larger surplus, since f>.0006. Earlier repeats or shortcuts keep their old rules. In particular the finite branch triggered by F₁ or F₂ above q^η uses these same estimates through the decision. This completes the lower bound by the existing stopping argument and fixed-size Walsh upper bound.

## 2. Deterministic counterexamples

Fix s>2r₁. Choose integers n,k with

    0 < k−nr₁ < 1/4,        r₁ < a=k/n < min(s/2,47/96),
    l=n−2k,                 1 ≤ l < k.

Such choices exist for arbitrarily large n. The Walsh cubic root R is irrational by the rational root test, and r₁=5−R+2/R=5−R+(5−R)R is irrational since the cubic is irreducible. For completeness, pigeonholing multiples modulo one gives arbitrarily small nonzero distances to integers. A multiple just below an integer suffices. If the fractional part is a small positive u, multiplying by ⌊1/u⌋ gives a fractional part strictly between 1−u and 1.

Take E of order Q=2^m with m tending to infinity, F of order B=Q^k, and a fixed l-dimensional E-subspace V of F. Let V* be its E-dual. Set q=Q^n=B² Q^l. Write Tr for the relative trace F to E, and define π:F→V* by π(y)(b)=Tr(by). The trace pairing is nondegenerate. Use probe space F×F×V* and output space F×E×E^(n−k−1). Identify the probe space linearly over E with the field K of size q by a map ι. Choose a surjection P:K→E^(n−k−1) linear over E.

For independent uniform α∈F, β∈V, γ∈K use the maps

    (x,y,z) ↦ (αx+βy, Tr(αy)+z(β), P(γ ι(x,y,z))).                   (5)

All are binary linear. The maps are distinct by testing the first coordinate and then using the surjection. Take a single label with d=B Q^l q=q^(2−a) indices, using the transposes of (5) so that the first restriction acts on the displayed probe space. The initial charge is at most d²=q^(4−2a) even using μ≤1.

### Both collision tails

For a nonzero probe the last coordinate is uniform independently of the first two. For x≠0 the first coordinate u is uniform independently of β. The second then equals

    Tr(uy/x) + (z+π(y²/x))(β).

It is independently uniform unless z=π(y²/x), in which case c=Q. These exceptional probes number (B−1)B. For x=0 and y≠0, the first coordinate has Q^l possibilities and the second is independently uniform, giving c=B/Q^l. For x=y=0 and z≠0 the second is uniform and c=B. At zero c=q. The total is at most

    q + B² Q + B² + B Q^l + q ≤ 5q,

and the number possibly nonuniform is ≤B²+B Q^l≤2B². In reverse, any probe with nonzero last component has a uniform output from varying γ alone. Indeed the corresponding nonzero binary functional composed with multiplication by γ ranges bijectively over all binary functionals on K. There are only BQ remaining reverse probes. The mean rates in the two orientations are equal by the common squared sign matrix. Thus (1) holds with H=5.

### A first compression with at most two hits

For each t∈F take the size-B binary subspace

    S_t = {(x,tx,π(t²x)) : x∈F}.

Every nonzero member satisfies the exceptional equation. Compress onto its dual by restriction. Every displacement functional on the probe space has the form

    (x,y,z) ↦ Tr_{E/𝔽₂}(Tr(ux+vy)+z(w)),       u,v∈F, w∈V.

On S_t the coefficient paired with x is u+vt+wt². For any nonzero displacement this polynomial has at most two roots. The B children therefore give mass at most 2/B with width at most q². The first cubed cost is at most 2q^(4−a). After transposition the second width is at most B² q/Q by the same occupied-site count as in [Cone chain](CONE_CHAIN.md#3-spending-the-width-saving).

### Perturbing the first two Walsh sizes

Write ε=a−r₁ and δ=1/n, so δ>4ε. Use the [rounded Walsh schedule](WALSH.md#rounding-without-a-growing-cost-factor) at size q with just two changes. Use the B children above at step one. At step two use polynomial compression with size and child count q^(r₂−2ε) up to downward binary rounding. From step three onward use the original rounded sizes and stopping index. The first two sizes differ from the reference by ratios Θ(q^ε) and Θ(q^(−2ε)). All size reductions remain proper for large q, and the changed input-to-output bit ratios in the polynomial evaluations remain bounded.

Put w=p/x=4−r₁. The first cost has exponent w−ε. The second has exponent at most

    2(1+2a−δ)−(r₂−2ε) = w+6ε−2δ < w−ε.

Relative to the original full Walsh widths, the width ratios at steps three, four and every later step including termination are respectively O(q^(−2ε)), O(q^(−3ε)) and O(q^−ε). This follows by counting the first two factors in the label product and the two current axes. Polynomial mass bounds from step three onward remain within a constant of the original upper bounds. Thus the summable Walsh cube-root estimate gives W=O(q^(w−ε)), disproving (2). Here ε is fixed after s is chosen. This construction improves the tail range of [Cone chain](CONE_CHAIN.md) and avoids sampling first compressions.

## Checks and limits

[Exact checks](../experiments/tail_window.py) bracket the endpoints, test schedule perturbations and enumerate 6,400 collision rates and 3,197 nonzero displacements over small fields. [Lean](../Neo/TailWindow.lean) verifies the threshold interval, the second budget, the three width changes and the quadratic root implication. The graph arguments are paper proofs. The [endpoint proof](TAIL_ENDPOINT.md) covers 2r₁. The independent question for bounded pair agreement remains open. In particular (5) has pairs differing only in γ with kernel size Q^(k+1), and d here is well below the dimension scale needed to improve the Walsh exponent. No priority claim is made.
