# Counting ranked rows after a second restriction

**Theorem.** Under [Tail window (1)](TAIL_WINDOW.md), at each initial label and in both orientations assume a common law gives mean normalized collision rate at most H and at most H q^s probes above H. For s ≤ .97862, with the prescribed initial correction, independent scaling and pruning of later zero atoms,

    inf W = Θ_{H,s}(d²μ + L₀² q^(p/x)).

Thus .97862 ≤ s* ≤ 2r₁ = .978884869… . The deterministic examples above 2r₁ still apply. The remaining interval has length less than .000265.

The main observation is that a ranked set of rows can be tested twice. After the second restriction its **count** can already fall below the desired collision threshold. This avoids a costly moment estimate for the same rows. We also count exceptional probes at their actual thresholds and carry the resulting savings into subsequent indicator tests.

## 1. Prefix and parameters

Follow [First touches](FIRST_TOUCHES.md), including its stopped selection and its width and mass proxies. All integer exponents are in millionths, [u]=q^(u/1000000), R_i=1000000 r_i. The symbol ≲ allows the same subpolynomial factors as there. Take s=.97862. Now

    R₁−489310 > 130,        244655−2·4300 < R₃,       R₂+4300 < R₁.

Use the small branch of [Tail window §1](TAIL_WINDOW.md#1-improving-the-lower-bound) for F₂≤[130], and its large branch for F₂>[4300]. The large branch only uses the second inequality and the finite shortcut. For the small branch reduce the coefficient .001 in the [strip moment horizons](STRIP_MOMENTS.md#2-the-horizon-and-the-first-two-factors) to .0001 throughout, replacing 8000 by 80000 in the comparison for η. This is allowed because (4·.489)^i/i still grows without bound. Choose η again below the finitely many early thresholds. The resulting head costs .0001R_i fit the exceptional savings 130 and 21380. Tail restoration uses Tail window (4) and the first and third inequalities here. Earlier repeats, a third repeat on A and direct shortcuts use the same arguments as in First touches.

For the remaining B,A,B prefix split the F₂ exponent into intervals [l,u] of width 25 from 130 to 4300, clipping the last one. Use the small branch again if F₁≥[(u−130)/2]. Otherwise split the F₁ exponent from zero to ⌈(u−130)/2⌉ into intervals [f,g] of width at most 25. As before h=u−130−2f bounds the restored mean exponent. The first three steps have constant run bounds.

Write F₃=[y] and ξ=y−2l. Since G₃ dominates F₂, ξ≥0 up to absorbed losses. Use lower endpoints e=0,4000,…,24000 for ξ, with width 4000 except that the last interval extends to infinity. All tests for all candidate profiles are included before the respective child is sampled. Their number is independent of q. Boundary losses may be absorbed in the first bin as the power comparisons below have strict slack.

## 2. Two counts for the same set

Rank the original nonzero B rows as in [Untouched weights §3](RETAINED_CAPS.md#3-a-tails-and-their-continuation-at-step-four). A prefix of rank ⌈[2v]⌉ with v≤250000 has ≲[v+g] surviving rows after the first count test. At the third parent on B test the indicator of the remaining members. Its old density is ≲[v+g−R₁], and its additive density error is ≲[(v+g)/2−R₃−2l]. Multiplication by the new size [R₃+y] gives count

    ≲ [R₃+2l+ξ+v+g−R₁] + [(v+g)/2+ξ] ≲ [(v+g)/2+ξ].              (1)

Indeed 2(R₃+2u)+250000+g<2R₁. Deletion also preserves the first count bound. The gain in (1) depends on the excess ξ in **size**. We only use the guaranteed gain 2l in the step-three mass budget.

## 3. Choosing the caps and proving the tails

Use intervals i=4,…,7 for u≤1100 and i=4,…,6 otherwise. Start D=L=0 for cumulative A and B density savings. At each i put

    z=D+L+h+1,       t=z+g+10.

Among 2≤m<150 with m(t+g)<180000 minimize the pair (a,m) lexicographically with

    a=1+floor((z+max(0,m(t+g)−21380))/(m−1)).

Set K=t+g in the unbounded bin. In the others use K=min(t+g,⌈(t+g)/2⌉+e+4000). If a>K replace (a,m) by (K+1,0). Update L by adding a, put b=L+h+1 and update D by adding b. Save a_i,b_i,D_i,L_i. Then t=D_i−a_i+g+10. For each target i we show that after step three the fractions above [a_i],[b_i] have exponents strictly below −D_i,−L_i.

**A probes.** Abbreviate the target parameters by a,b,D,L. Split the B rows at ranks ⌈[2t]⌉ and ⌈[500000]⌉. Test both counts at steps one and three. As in Untouched weights use the true squared signs for sums, with the zero B row contributing one separately.

* For the head, m=0 means the sum is ≤ the surviving count ≲[K] after step three by (1) or the first count. It is then below [a]/4 and can only decrease. For m>0 test the m-th power of the head sum at step two. The old mean is ≲1+[m(t+g)−21380] by the exceptional fraction on A. The Fourier absolute sum is ≲[m(t+g)] by positivity and convolution. Markov at [a]/4 suffices since ma>D+max(0,m(t+g)−21380).
* For the middle group test normalized row sums at step one as in Untouched weights. The surviving normalized total is ≲[g]([R₁−1000000]+[−t])≲[a−D−10]. Its full sum on A has Fourier cost ≲[250000+g] at step two, with R₂>250000+g+D−a. At step four (1) reduces the cost to ≲[125000+g/2+ξ].
* For the last group the step-one row sum test costs ≲[750000] since the original maximum is O([500000]) and total O(q). At step two test the indicator of contribution above [a]/4. Its old density and additive error have exponents at most 750000+g−a−1000000 and (750000+g−a)/2−R₂, both below −D. The [parallel product tests](RETAINED_CAPS.md#3-a-tails-and-their-continuation-at-step-four) give total mass ≲[338000+u+y] after step three. Hence its step-four indicator count is ≲[338000+u+y−a], allowing the possible zero A input separately. The exponent here is positive.

**B probes.** Keep the [truncation and P split](FIRST_TOUCHES.md#3-the-tail-estimates) at [200000] and [400000]. The P mean is ≲[h] after step three and b>L+h. Use threshold [b]/4 on the remaining core at the third parent. Its weighted mass is ≲[400000], giving old density ≲[400000+u−R₁] even before the threshold saving. Its indicator now costs ≲[(400000+u+g−b)/2]. The active B strip and zero cost ≲[(110000+g)/2]. The old densities and both additive errors beat [−L] using R₃+2l. The zero frequency contribution fits the residual allowance. This proves the required tails.

## 4. Transferring the savings

Initialize the size and normalized label exponents conservatively by

    A=447212+l,   B=236060+2l+e,   λ=489442+447212+236060+2l.

Use [First touches (2)](FIRST_TOUCHES.md#1-first-touches-and-width) with T_i=2(λ+A+B)−3510558−3(a_i+b_i). At step four repeat the A function and indicator tests on the remaining sets or use a direct B indicator, according to the chosen axis. The checks for each target are

    T₄ > max(180000,125000+g+D−a,
             (338000+u+2l+e−a)/2+D−b₄, B/2+L−a₄).

Every unit of ξ above e increases the available budget by two, while the middle cost grows by at most one and either indicator cost by at most one half. Thus the unbounded bin is covered as well. Use the single mean multipliers from [Untouched weights §1](RETAINED_CAPS.md#1-a-single-multiplier) and Markov on the A functions. The density exponents lose at most b₄ on A and a₄ on B with strict slack.

At each subsequent step before the last, test the current indicators for future targets. If the entry size exponent is X and the remaining density saving is d, the indicator norm costs at most [(X−d)/2] up to suppressed factors. Thus 2T_i>X+d preserves the saving in the additive term. The certificate uses the maximum of both final cumulative savings in place of d, which suffices for all targets. A larger actual axis exponent increases the available budget twice as fast as the axis growth. The single multipliers then leave exactly the allowances for future intervals. In particular each interval begins with the required little-oh fractions.

For each axis word subtract b_i,a_i from A,B for the run, replace the restricted axis by T_i and add T_i to λ. All run remainders and T_i are positive. After the last step 2λ>3510558 contradicts terminal width. This completes the intermediate branch.

## Evidence and limitation

The [integer certificate](../experiments/ranked_rows.py) covers 49,392 profiles and 416,416 profile and axis word combinations. [Lean](../Neo/RankedRows.lean) checks the threshold count, the exponent comparison in (1) and the density transfer arithmetic. The path and asymptotic estimates are paper arguments. No priority claim is made.

For a diagnostic at s=.97864 use DELTA=120 and the first profile (l,u,f,g,e)=(120,145,0,13,0). On A then B at steps four and five, T₅=117981 while the certificate requires T₅>118206.5. Even the bare half-size cost is 118149.5. This failure concerns the whole B indicator test at step five. It gives no counterexample to the fixed-q formula. The [variable horizon proof](TAIL_SUPREMUM.md) subsequently covers every s < 2r₁. The [endpoint argument](TAIL_ENDPOINT.md) includes equality. The separate fixed-agreement problem remains open.
