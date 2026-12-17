# A test for smooth optimality at any fixed surplus power

In the [polynomial deletion model](TENSOR_BANDS.md), put
Pγ(d)=P(d,⌊d^γ⌋). Let B_d=d^(−β+o(1)) be the optimum with the degree constraint removed, as in the [matrix reduction](FACTORIZATION.md). Write

    x=.44340416255… ,   βW=3−x,   γ*=2(1+x)/3=.96226944170… .

**Theorem.** For each fixed γ in (γ*,1], the following are equivalent.

1. β < βW.
2. For some ε>0, Pγ(d) ≥ d^(−βW+ε) for every sufficiently large d.
3. For some ε>0, Pγ(d) ≥ d^(−βW+ε) for infinitely many d.

Consequently, proving Pγ(d) ≤ d^(−βW+o(1)) at even one such γ would settle β=βW. The same holds for an upper bound along an unbounded subsequence. The strict endpoint matters. At γ* the polynomial bound already holds regardless of β.

## Quantitative version

Define

    e=β−5/2,    c=1/x−2,    k=c+2,    r=1−e/c,
    D=k+1+r(k+1/2)+r²k,     s=c/D,     Γ(β)=1−s.

Then for 0≤γ≤1,

    max(β, 4−3γ/2) ≤ liminf (−log Pγ(d))/log d
                     ≤ limsup (−log Pγ(d))/log d
                     ≤ 4−3 min(γ,Γ(β))/2.

In particular the exponent exists and equals 4−3γ/2 through Γ(β). The function Γ decreases strictly with β because r is positive and D increases strictly with r.

| Hypothetical β | Guaranteed through γ | Decay exponent there |
|---:|---:|---:|
| 2.500 | .96911640 | 2.54632540 |
| 2.525 | .96630387 | 2.55054420 |
| 3−x | .96226944 | 2.55659584 |

At βW, e=cx/2 and r=1−x/2, so D=3k and Γ=γ*. For β<βW and γ>γ* the upper bound on the limsup is strictly below βW. This proves 1 ⇒ 2. Implication 2 ⇒ 3 is immediate and 3 ⇒ 1 follows from Pγ(d)≤B_d and existence of β. The leftmost inequality follows from this comparison and the [endpoint bound](DEGREE_SURPLUS.md).

## A finite certificate and the size of its payoff

Suppose a single exact decomposition of I_n, n≥2, has [cube-root cost](FACTORIZATION.md#a-matrix-cost) W. Set Δ=2−x−log_n W. For Δ>0, every fixed γ>γ* up to one satisfies

    Pγ(d) ≥ d^(−βW + min(Δ/6, 3(γ−γ*)/2) − o(1)).

Indeed [submultiplicativity](FACTORIZATION.md#why-the-exponent-exists) gives β≤βW−Δ. Write r₀=1−x/2. Subtracting the two thresholds gives

    Γ(β)−γ* = (βW−β) (k+1/2+k(r+r₀))/(3kD) ≥ (βW−β)/9.

The numerator in the fraction is at least 3k−1/2, and D≤3k+3/2. Even using 2.25≤k≤2.26 separately in numerator and denominator gives 9·6.25>6.78·8.28. Apply the quantitative version. Conversely, any strict polynomial improvement in the theorem implies existence of a finite certificate by the infimum formula for β. When screening constructions it is essential to charge the full cube-root cost including constants, since tensor powers repeat those constants.

## Fitting an arbitrary smooth construction into the tensor

We use the same axis proportions throughout γ*≤γ≤Γ. For γ≤γ* use [the original tensor theorem](TENSOR_BANDS.md), and for larger γ use monotonicity of P in m.

In dimension b the dyadic extraction from a near-optimal smooth witness in dimension 2b gives an exact identity decomposition in O(log b) blocks of width ≤2b. Each block has cost N²a ≤ b^(3/2+e+o(1)), where a is maximum absolute column sum of the right factor and the left factor is bounded by one entrywise. This follows directly from the [interpolation error estimate](FACTORIZATION.md#extracting-matrices-from-arbitrary-witnesses). In particular no assumption on the ranks of efficient approximate identities is needed.

Choose proportions

    f=k/D,     b=(k+1/2)/D−(1−r)f,     a=1−b−f.

Here a,b,f refer only to the proportions. They solve

    c a+e(b+f)=(k+1)s,     c b+e f=(k+1/2)s,     c f=k s.          (1)

Indeed the last two are immediate, and adding the equations with multipliers 1,r,r² gives c=Ds. We have b−f=(1/2−(1−r)k)/D≥0 and a−b=r(b−f). Also f≥k/(3k+3/2)>1/4.

Take γ*≤γ≤Γ, S=1−γ, m=⌊d^γ⌋, L=1+log d. In a shifted-grid group with t=d^u≤d/m set A=γ+u. Ignore O(1/log d) errors from rounding. Use axis proportions v=(a,b,f) and axis dimensions n_i comparable to (mt)^v_i, with product large enough for the group. Choose powers of two

    q_i ≍ √(n_i/t) / L⁵.

Because A v_i≥γ*/4>3S, q_i³≥n_i eventually. Thus each axis has the [Walsh graph representation](TENSOR_BANDS.md#2-three-axes-below-the-switch) I_i=E_i+G_i with costs O(n_i²/q_i) and O(q_i^w), respectively, w=2c+3. Their widths are at most n_i and q_i². For each untouched I_i use the smooth decomposition above.

Expand in order, using shared terms G₁ I₂ I₃, E₁ G₂ I₃, E₁ E₂ G₃, with juxtaposition denoting tensor product. The fine residual E₁ E₂ E₃ has maximum entry

    O(1/(q₁ q₂ q₃)) = O(L¹⁵ t/√m).

Each shared block has width O(m/L¹⁰). There are O(L³) blocks per group. Concatenate blocks in each dyadic width class horizontally on the left and vertically on the right. This gives O(L) blocks per group of width O(m/L⁷). The maximum absolute column sum is at most the sum of the individual maxima, so the sum of costs grows by at most O(L⁶), using the factor two within each class. This fits the [simultaneous interpolator](SHIFTED_GRID.md).

## Budget and sharpness within this calculation

For term j the exponent of t times the sum of its block costs is bounded above, up to o(1), by

    H_j(u) = u + Σ_{i<j}(3A v_i/2+u/2)
               + (c+3/2)(A v_j−u) + (3/2+e) Σ_{i>j} A v_i.

All slopes in u are positive, being at least 1−c. At u=S, A=1 and subtracting the fine budget exponent 4−5γ/2 gives

    H_j(S)−(3/2+5S/2) = c v_j+e Σ_{i>j} v_i−(k+(3−j)/2)S.

By (1) this is nonpositive since S≥s. Thus in each group the shared cost is at most d^(4+o(1))/(t m^(5/2)). The fine and wide mass bounds in the [grouping realization](TENSOR_BANDS.md#3-from-blocks-to-actual-grouping) now both fit that quantity, absorbing logarithms into d^o(1). The same projection, neutral top-up and normalization give distance at least m^(3/2)/d^(4+o(1)). All axis dimensions grow at least as a fixed positive power of d, making the extraction errors uniform.

Conversely, to certify all three displayed H bounds at u=S with any proportions summing to one, multiply the three excesses by 1,r,r² and add. The sum is c−DS. Hence S≥s is necessary for this certificate. This restriction concerns the specific cost estimates and ordering. A different bound on the actual costs or a different decomposition could go further.

## Verification and limits

[Lean](../Neo/TensorBands.lean) checks the outer excess, weighted inequality, normalization and strict increase of D. [Exact arithmetic](../experiments/axis_transfer.py) checks the original term formulas at 101 choices of e for each of two rational x values bracketing the Walsh parameter. The analytic transfer is a paper proof. The table evaluates a guarantee conditional on β. It supplies no evidence that β<βW. Determining β and closing the remaining gap for γ>Γ when β<βW are open. Literature priority has not been established.
