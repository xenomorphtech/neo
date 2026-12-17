# Separated changes of sign inside spectral intervals

Use the [tail trace setup](TAIL_ALTERNATION.md). Let g be the matrix cost or smooth extraction budget divided by n^(3/2). Suppose g≤K(log n)^(1/4) for fixed K. The [general bound](TRACE_FILTER.md) gives g≍(log n)^(1/4). Choose **any** of the [sweep weights](TAIL_ALTERNATION.md#1-a-uniform-estimate-at-the-bottom-of-the-spectrum) and any entrywise unit-bounded replacements W_i of the middle left factors. Let M denote the resulting weighted coefficient matrix, and write

    B_W = F + Σ W_i V_i,     v(x)=tr(P_x (B_W−I)),

where F is the narrow tail and P_x projects onto the entire eigenspace at x. The signs below concern v, the trace relative to the identity. In particular they apply to F alone by taking W_i=0.

**Theorem.** Set G=C₂g⁴ as in the tail test. For a sufficiently large fixed D depending on K and the budget constants, take any open interval

    (a,b),    b=Da≤1/2,    a≥G^(−2),    w=G√a.

Given 0<δ<a, the interval contains an increasing list of distinct eigenvalues, starting at a positive v and alternating signs, with consecutive differences at least δ and length at least

    c min(w, log(a/δ)).                                           (1)

The constant can depend on D. The conclusion persists if the list of traces in the interval is perturbed by total absolute error ≤n/(8 exp(C_D w)) for a suitable C_D.

In particular, keeping b=1/2 gives Ω(log n) sign changes above a **fixed positive** eigenvalue cutoff, improving the [earlier centered count](TAIL_ALTERNATION.md#2-roots-and-robustness). For every fixed η>0 this order holds even with spacing n^(−η), with constants depending on η. Spacing 1/log n guarantees Ω(log log n) changes. These conclusions about centered traces do not establish the same rates for the uncentered traces.

## 1. Local trace and variation estimates

We recall the bounds for I=E+Σ U_i V_i+F in the [tail proof](TAIL_ALTERNATION.md#1-a-uniform-estimate-at-the-bottom-of-the-spectrum). In particular rank M≤n/8, rank F≤m≤n/256, ‖E‖max≤f, f√m≤1/16, and S=Σ a_i √(N_i/h_i)≤G/32. Here a_i is the maximum absolute column sum of V_i and h_i its block weight. Also ‖B_W−I‖max≲g⁵/√n. The spectrum of M lies in [0,1].

For any real spectral multiplier R supported on the spectrum, with ‖R‖op≤1 and ‖M^(1/2)R‖op≤z, we have

    |tr(B_W R)| ≤ m+nf√m+2nSz.                                  (2)

Indeed project onto the column space of F by Q. Expand tr(F R)=tr(Q R)−tr(Q E R)−Σ tr(Q U_i V_i R). The first two terms cost at most m and nf√m. The [middle estimate](TRACE_FILTER.md#paying-for-the-middle-blocks) costs nSz for the last sum using RQ, and another nSz for the replacements using R. Choosing R to be the signs of v in (a,b) and zero elsewhere gives

    Σ_{a<x<b} |v(x)| ≤ n(1+G√b).                                 (3)

Let p be a real polynomial with p(0)=1 and absolute coefficient sum ≤n^(1/4). Require |p(x)|≤1 and √x |p(x)|≤1/G outside (a,b) in [0,1]. Then

    Σ_{a<x<b} p(x)v(x) ≥ n/4.                                   (4)

In fact R=p(M) restricted to the complement of the interval has trace at least n−2 rank M≥3n/4. By (2), |tr(B_W R)|≤n/4. On the full spectrum |tr((B_W−I)p(M))|≤n/8 eventually, since the induced 1-norm of M is ≤1 and g is polylogarithmic. Subtraction gives (4).

## 2. Paying for arbitrary roots inside the interval

Let d=⌊w⌋ and q be any product of at most d factors 1−x/r with r∈[a,b], allowing repetitions. We construct p satisfying (4), equal on the interval to q times a nonnegative multiplier bounded by (7D)^k. This is the step that permits tests at fixed positive eigenvalues. Use h_j=H_j/j from the [triple-angle recurrence](TRACE_FILTER.md#constructing-the-test). Take the smallest power of three k≥w and the largest power of three L≤1/√b. Put

    A=(63D)^(k+d),       j=⌈log(6G√b A)/(2√b)⌉,
    p(x)=q(x) h_k(x/a)² h_L(x)^(2(k+d)+1)
          · C_j((1+b−2x)/(1−b))/C_j((1+b)/(1−b)),

where C_j denotes the first-kind Chebyshev polynomial. The last ratio is in [0,1] below b and bounded in magnitude by 2 exp(−2j√b) above b by the [shift estimate](FILTER_WINDOW.md#polynomial).

* For x≤a, all factors have magnitude ≤1 and √x |h_k(x/a)|≤√a/k≤1/G.
* On (a,b), h_L(x)≥0 by the sine representation, since L arcsin √x≤π/2. The coefficient estimate for H_k and its degree at most (k−1)/2 give |h_k(x/a)|²≤(7D)^k. Thus the multiplier has the required sign and bound.
* For x≥b, we have |h_k(x/a)|²≤(7x/a)^k, |q(x)|≤(x/a)^d and h_L(x)²≤9b/x. Pairing these factors leaves magnitude ≤A times one spare |h_L(x)|≤3√b/√x. The Chebyshev ratio reduces this to 1/(G√x)≤1.

The absolute coefficient sum is bounded by

    (7/a)^k (1+1/a)^d 7^(L(k+d+1)) 11^j.

Its logarithm is O(G log D/√D) with an absolute constant. Indeed k≤3w, L≤1/√b, log(6G√b A)=O(w log D), and √a log(7/a)=O(log D/√D) for a≤1/(2D), D≥4. As G=O_K(log n), choose D large enough that this is at most (log n)/4. In the interval |p|≤A≤exp(C_D w), for instance C_D=4 log(63D).

## 3. Turning polynomial tests into spacing

Let z be a perturbed list with Σ|z−v|≤n/(8A) on the interval. Start with the first x with z(x)>0. Then take the first negative entry at least δ farther along, then the first positive entry at least δ farther, and continue. Write r₁,…,r_s for the selected eigenvalues. An empty list contradicts (4) with q=1.

If s>d/4 we already have (1) since d≥w/2. Otherwise take the largest odd integer h≤d/s, so h≥d/(2s). Use

    q(x)=∏_{i=1}^s (1−x/r_i)^h.

Outside the union of [r_i,r_i+δ), p(x)z(x)≤0 by the greedy choice and odd multiplicities. Inside the union, one factor before taking its power has magnitude at most δ/a, and all others are bounded by D. Thus |p(x)|≤A (δ/a)^h there. By (3) and (4),

    n/8 ≤ Σ p(x)z(x) ≤ A (δ/a)^h n(2+G√b).

Taking logarithms gives

    (d/(2s)) log(a/δ) ≤ log(8A(2+G√b)) ≤ C'_D w.

This proves (1). The argument permits arbitrary eigenvalue multiplicities. It counts distinct spectral locations.

## 4. How many directions may be discarded?

For any fixed 0<ε<1 we may choose D still larger so A≤n^(ε/4) on every tested interval, since log A≤4G log(63D)/√(2D). Write each v(x) as the sum of diagonal entries of B_W−I in an arbitrary orthonormal eigenbasis of M. Removing any n^(1−ε) of those entries, then summing again at each eigenvalue, changes the list in total absolute value by at most

    n^((1−ε)/2) ‖B_W−I‖F ≲ n^(1−ε/2) g⁵ ≤ n/(8A)

eventually. So (1) still holds, even under adversarial deletions. In the fixed interval this yields Ω(n^(1−ε)/log n) disjoint chains of eigenbasis directions with alternating individual diagonal signs and spacing n^(−η). Take a chain of the guaranteed length Θ(log n), select one remaining direction of the indicated sign per location and remove just those directions before repeating. Different chains may reuse an eigenvalue. This deletion test concerns a fixed matrix pair, not a new grouping experiment with fewer scores.

The [sign approximation test](SIGN_RIGIDITY.md) applies the rescaled filter to the residual after a low-rank change of the coefficient rows.

## Scope and verification

[Exact tests](../experiments/trace_spacing.py) check 6,177 nonempty greedy root lists, 303 low interval responses, nine coefficient bounds and 297 evaluations of the combined interval polynomial. [Lean](../Neo/TraceSpacing.lean) checks the response rescaling, short-interval factor, degree allocation and trace arithmetic. The analytic proof and asymptotic conclusions remain paper arguments. The result supplies necessary conditions and leaves attainability and priority open.
