# The exact degree threshold for the Walsh exponent

Use the [polynomial deletion model](DEGREE_SURPLUS.md). For d convex generators on [1/2,2] with maximum losses one, curvature bounded above by 12 and degrees ≤d+m, P(d,m) is the optimal sup distance to feasibility among targets passing every single deletion. The generators may change with d. Let B_d denote the unrestricted smooth optimum. Use

    L=1+log d,     x=.44340416255… from the Walsh schedule,
    p=2−x,         w=p/x,         γ*=2(1+x)/3=.96226944170… .

**Theorem.** For all sufficiently large d and 1≤m≤d,

    min(m^(3/2)/d⁴, d^(−1−p)) / L^12 ≲ P(d,m) ≲ min(m^(3/2)/d⁴, B_d).

In particular, writing m=d^(γ+o(1)):

* For 0≤γ≤γ*, the optimal decay exponent is **4−3γ/2**. This gives 2.56 at γ=.96.
* The least power γ at which one can achieve the [Walsh smooth exponent](WALSH.md) 1+p is exactly γ*. Equality is on the exponent scale, allowing subpower factors.
* If the smooth optimum exponent β equals 1+p, the entire exponent curve is max(4−3γ/2,1+p). Conversely, attaining the smooth optimum exponent at γ* implies β=1+p. For γ>γ*, a strict power improvement over the Walsh rate would improve the unrestricted smooth exponent too. The [unequal-axis transfer](AXIS_TRANSFER.md) proves the converse at every fixed γ in (γ*,1]. The optimal rate at γ=.99 remains open.

The upper estimate is the [multiple endpoint test](DEGREE_SURPLUS.md#1-testing-many-directions-at-the-endpoint). For m≤d^.94 use the [shifted-grid theorem](SHIFTED_GRID.md). For m>d^γ* use monotonicity at ⌊d^γ*⌋ and 4−3γ*/2=1+p. It remains to give a construction for d^.94≤m≤d^γ*.

## 1. The local matrix problem

Keep the [shifted grid and triangular averages](SHIFTED_GRID.md#1-a-grid-with-room-for-wide-splits), with R=d/m. Group its d retained fine indices by dyadic t≤R as there. A group has at most Cmt measurements, fine radii comparable to t/(dR L²), and one fine site per measurement.

For a block U V use the [matrix convention](FACTORIZATION.md) with |U|≤1 entrywise, N columns of U and maximum absolute column sum a of V. Call N²a the block cost. We sum these costs because we give each block its own interval allocation. For tensor products of blocks the widths and costs multiply by the column sum product formula. Sums of block costs therefore multiply for tensor products of decompositions. We may restrict to a principal submatrix without increasing any cost.

Define

    z=(1−2x)/(2+2x)=.03920997244…,
    h=z+p(1+z)=z+w(1/2−z)=1.65683988978… .

We have (5/2+h)γ*=4. In each group we construct

    I = A + Σ_b U_b V_b,      ‖A‖max ≲ L⁶ t/√m,
    N_b≤m/L⁴,               Σ_b N_b² a_b ≲ L⁴ m^h/t.                 (1)

We use only O(L) blocks per group. The matrix A is the residual assigned to the fine sites. The challenge is to keep the product of errors small while fitting all shared widths.

For t≥m^z the [single graph argument](SPARSE_RESIDUAL.md#1-what-a-group-needs) applies unchanged with the new switch z. A power of two q comparable to √m/(t L²), rounded down, has q³≥d since t≤m^(3/47). The fine error is O(1/q), shared widths are ≤q² and shared cost is O(q^w). Thus t q^w≤m^(w/2) t^(1−w)≤m^h.

## 2. Three axes below the switch

For t≤m^z choose an integer b comparable to (mt)^(1/3) with b³ at least the group size. Take q the largest power of two at most

    c √(b/t) / L²,

with c a sufficiently small fixed constant. Then b²q²≤m/L⁴. Also q³≥b eventually since b≥c' m^(1/3) and t≤m^.04. On each axis form a [Walsh graph](WALSH.md) of side q for b measurements. Write I_b=E+G, with G the graph Gram. We need three representations:

| Matrix | Maximum block width | Sum of block costs |
|---|---:|---:|
| G | q² | O(q^w) |
| E | b | O(b²/q) |
| I_b | b | O(b^p) |

For G use the [suffix after the initial correction](WEIGHTED_BANDS.md#2-a-different-graph-size-for-each-group), with schedule scale (log₂ q)/x. For E use the single block E times the identity with normalization from ‖E‖max≤4/q. For I_b use a **separate** full Walsh construction at its natural scale b. It need not use the q chosen for G. The number of blocks for each representation is O(1+log L), since the schedule parameters decrease geometrically every two steps.

Use the ordered expansion

    I_b ⊗ I_b ⊗ I_b
      = E ⊗ E ⊗ E
      + G ⊗ I_b ⊗ I_b
      + E ⊗ G ⊗ I_b
      + E ⊗ E ⊗ G.

This is a telescoping identity obtained by replacing one identity at a time with E. Assign only the first term to the fine sites. Its maximum entry is bounded by

    (4/q)³ ≲ L⁶ (t/b)^(3/2) ≲ L⁶ t/√m.

Every shared term has one designated G factor and hence width at most q² b². There are O((1+log L)³)=O(L) blocks. The crucial cost inequality is b²/q≲L² b^p, because

    t ≤ m^z   implies   t ≤ C b^(1−2x)

by the definition of z. Thus a preceding error factor costs at most a logarithmic multiple of a full identity. The total shared cost is O(L⁴ q^w b^(2p)). To check the last budget in (1), write t=m^u. Ignoring a constant factor and the favorable denominator in q, the power of m in t q^w b^(2p) is

    u + w(1−2u)/6 + 2p(1+u)/3.

Its slope is 1−w/3+2p/3>0. At u=z the equality (1−2z)/6=x(1+z)/3 makes the expression h. Restrict an arbitrary set of the required number of measurement labels on both axes of the resulting matrix. This proves (1).

The ordering matters for this estimate. Expanding all remaining identities in terms of G would introduce three costly G factors. Keeping separate identity decompositions avoids that charge. No positive semidefinite assumption on the partial sums is needed.

## 3. From blocks to actual grouping

Follow [the weighted realization](SPARSE_RESIDUAL.md#4-returning-to-polynomial-scores). Choose a vector λ with sum zero and |λ_i| comparable to 1/t in group t. The total H=‖λ‖₁ is O(mL), with a lower bound of order m from the bounded-t groups. Write σ=sign λ and P v=v−σ(λ·v)/H.

Assign ±P U_b[:,l] to the two wide sites of column l, zero to a neutral site and −σ_i P A[:,i]/‖A[:,i]‖∞ to fine site i, using zero when the column vanishes. The simultaneous interpolator allows O(L²) blocks in total. Divide the resulting curvature perturbation by C L and add the constant one vector. Integrate twice. These polynomials have degree ≤d+m, unscaled curvature in [3/4,5/4] and zero λ loss for every grouping.

A unit correction in direction −σ_i P e_i uses wide coefficients from column i of each V_b with the appropriate signs and fine coefficient ‖A[:,i]‖∞. A coefficient of size v at radius r uses mass 2C L v/r². Since the wide radii are comparable to 1/(N_b L²), the respective wide and fine mass bounds are

    O(L⁹ m^h/t),      O(L¹¹ d⁴/(m^(5/2) t)).

The latter covers both since m^(5/2+h)≤d⁴. Choose δ=c₁m^(5/2)/(d⁴ L¹¹) and scale by δ/|λ_i|. Total mass is O(c₁). The neutral site dominates the other gains up to constants. Top up to 1/32 of its gain and fill with a singleton restoring mean one. The [finite grouping argument](WEIGHTED_BANDS.md#target-and-normalization) gives a target of λ score δ with discrepancy −δ/λ_i in deletion i and zero discrepancy elsewhere. Distance is at least δ/H even after unit normalization. The normalized curvature is below 12. This proves the theorem.

## Checks and limitations

[Exact checks](../experiments/tensor_bands.py) cover three small full integer tensor products, 99 rational repairs in the slot model, all 6,400 one-axis entries at b=80 and 500 sampled entries of the corresponding Walsh tensor using a compression. The slots use prescribed abstract gains and test the directional algebra and budget. They do not certify polynomial interpolation. The [separate shifted-grid tests](../experiments/shifted_grid.py) test the interpolation numerically. Rational interval arithmetic encloses the crossover. [Lean](../Neo/TensorBands.lean) verifies the scalar tensor expansion, width comparisons and switch and endpoint identities. The full theorem is a paper proof.

The tensor ingredients are the existing [multiplicative cost argument](FACTORIZATION.md) and the [product residual](TENSOR_KERNEL.md). The latter study imposes a condition on all positive remainders. Here only the final residual uses that product. The intervening terms may be indefinite. Literature priority remains unestablished.
