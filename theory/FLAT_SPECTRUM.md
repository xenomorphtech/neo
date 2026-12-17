# A bound from the upper tail of the initial spectrum

Use the [active-site partition model](ACTIVE_TRANSFER.md) with the prescribed initial correction, arbitrary depth and individual Gram-preserving changes of representation. Normalize each label Gram to trace one. Let

    r=(√17−1)/2,     0≤t≤.001,
    x=(r−1.5)/(13+26r)−4t/13,     w=3.5+x,
    Q=d^(2/(1+w)),     P=2w/(1+w),     e=42x+12t.

**Theorem.** Write b for the number of initial labels. Suppose that at a fixed positive fraction of these labels the initial Gram G₀ satisfies

    tr (G₀−H b Q^(−2+t) I)₊ ≤ H Q^(−e)                                (1)

for a fixed H>0. Here the trace sums just the excesses of the eigenvalues over the threshold. Then W ≳ d^P with a constant allowed to depend on H, t and the fraction.

At t=0 the exponent is 1.5556689454222… . At t=.001 it still exceeds 4376/2813. This gives a conditional improvement over [the binary bound](LIST_SPECTRUM.md) and applies to arbitrary partition chains satisfying (1). No assumption is made on the orientation of any merger. The cost exponent for unrestricted initial spectra is unchanged.

For example (1) at t=0 holds if all eigenvalues outside a collection of total mass O(Q^(−e)) are O(b/Q²). This allows a large constant eigenvector contribution as in the [Walsh prefix example](WALSH_PREFIX.md). A bound only on the sum of squared eigenvalues does not by itself give this rate of decay at a constant multiple of b/Q².

[Spectral tails after deletion](COARSE_TAIL.md) gives a binary family where even retaining half the entries precludes (1). Its first two charges fit the budget, while the complete binary chain is expensive.

## Proof

Suppose W=o(Q^w). Use [Transfer frontier §§1–3](TRANSFER_FRONTIER.md#1-budget-with-a-vanishing-coefficient). The path selection can include (1). In fact the mean squared norm of the root Grams is at most 1/d+bμ²=o(b/Q²) since the root charge bounds μ by o(1/Q). Markov leaves a fixed positive fraction of roots satisfying both (1) and tr G₀²≤b/Q². Every off-diagonal root entry is at most b/(dQ) eventually. On a selected path the cost and suffix bounds are

    (L n)² h ≲ δ ω³ Q^w,       L² M^r ≲ δ Q^w,       Σω=1,

where δ→0, h includes the tests below, ω denotes the path share and M the quarter-trace rank. The suffix estimate uses the exact r from [Label spectrum](LABEL_SPECTRUM.md). At the root M≳Q²/b by Cauchy (with the rank convention M≥1). Hence b≤Q^.9 eventually since 2r+.9(2−r)>w. Keep all label growth, including zero-cost steps.

Let A be G₀ with eigenvalues capped at H b Q^(−2+t). Use the following tests from [Active transfer §1](ACTIVE_TRANSFER.md#transfer-through-one-child). Let K_j=⌈Q^k⌉ for row j and τ=δ^(1/4) Q^(−p_j). Put p=10x+3t.

| Row | Large merger | Reference | Error exponent E for η | p_j | k |
|---|---|---|---:|---:|---:|
| 1 | first | A | e | 0 | .5+x |
| 2 | first | A | e | p | .5+21x+6t |
| 3 | second | 2K₂ A | p | 0 | .5+5x+t |

At the two large parents use L≥b Q^l, n≳ω Q^z/b and m≳Q^i/b with the following parameters. A step branching at least Q^.21 ways or termination is large. The small-width threshold before it is ω Q^j/b.

| Stage | l | j | z | i | g=2(l+z)−w |
|---|---:|---:|---:|---:|---:|
| 1 | 0 | 1.89 | 2 | 1 | .5−x |
| 2 | .5−x | 1.4 | 1.5−x−t | .5−x | .5−5x−2t |

The tests satisfy

    z−i−g+2p_j ≤ k,        z−i−2g+4p_j ≤ E,        E>p_j.

Indeed at stage one the required second exponent is 2x+4p_j, equal to e for row 2. At stage two it is p. In the [transfer inequality](TRANSFER_FRONTIER.md#2-exact-transfers) these bounds make the error trace o(Q^(−p_j)), including equality cases via the vanishing δ. We justify the parameters in stage order.

* Before the first merger the nuclear change is O(Q^((1.89−2)/2))+O(δ Q^(w−3.78+.21))=o(Q^(−e)) by the [traceless rank split](ACTIVE_TRANSFER.md#before-a-large-step). Together with (1) this gives η≲Q^(−e).
* At stage two the first child has both comparisons from rows 1 and 2. Use row 2 for the same nuclear split. The trace at rank ⌊Q^1.4/b⌋ is at most O(Q^(1.4+.5+21x+7t−2))+o(Q^(−p)). The wide changes cost O(δ Q^(w−2(.5−x+1.4)+.21)). Both are o(Q^(−p)), giving the error for row 3. These strict margins follow from x<.00115 and 13x+4t<.01495.
* At each stage, ranks ⌈Q^s/b⌉ with s=2.245,1.65 respectively capture at least a quarter by 2l+rs>w. The [input count estimate](ACTIVE_TRANSFER.md#3-two-input-size-estimates) uses G₀ at stage one and 2K₁ G₀ at stage two, valid since A⪯G₀ and both errors vanish. The corresponding ranks times the coefficients are o(d). This gives i in the table.
* At rank ⌊2c Q^z/b⌋ for small fixed c, captured trace is below 1/8 by root Cauchy, then by row 1 and the nuclear estimate. Indeed z+.5+x+t=2 at stage two. Since 2(l+.21)+rz>w in both stages, a large child with n<cω Q^z/b or touched mass below ω/32 contradicts the suffix estimate by the [rank and nuclear argument](TRANSFER_FRONTIER.md#3-why-both-stages-are-reached). A zero-cost large step also contradicts it by preserving the Gram. Termination has at least the indicated width by rank and h=1 contradicts the budget. At a merger h≲δ ω Q^(−g), so branching is at least Q^g eventually by the touched mass. This supplies the next l.

The second child therefore has L≥b Q^(1−6x−2t). Row 3 bounds its Gram by 4K₂K₃ A plus a positive error of vanishing trace. Thus M≳Q^(1−26x−8t)/b, whose numerator exponent exceeds .9. Now

    2(1−6x−2t)+r(1−26x−8t)=w

by the definition of x. Since b^(2−r)≥1, the suffix estimate contradicts δ→0. This proves the theorem.

## Checks

[Lean](../Neo/FlatSpectrum.lean) checks transfer identities, ignored-step margins and the endpoint algebra. The [rational checks](../experiments/flat_spectrum.py) enclose r and check the affine tests at the endpoints in t, using the symbolic balance for exact equality. The graph proof remains on paper. No priority claim is made.
