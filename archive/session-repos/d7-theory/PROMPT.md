# Pure mathematics task: three finite-probability statements about a masked two-step construction

You are a mathematician. Work only inside this git repository; read only files in it. Do NOT use web
search. Python (numpy/sympy) at `/home/sdancer/neo/.venv/bin/python`. Commit as you go. Deliverable:
`REPORT.md` with numbered lemmas and complete proofs over finite counting measure, plus `checks.py`
confirming each finite claim by exact enumeration at small width (w = 2, 3).

## Setting

Words are `W = {0,1}^w`, N = 2^w. A single uniform random table `H : Word → Word` (all N^N tables
equally likely). Two distinct public constants `pa ≠ pn` in W select two "slices": the auxiliary
value `Aux_H(a) := H(pa ⊕ a)` hmm — model the slice restriction simply as two *independent* tables
`H₁, H₂` for parts 1–2 (this is justified elsewhere), and part 3 uses a single table.

Masked two-step nonce: `N_H(d, a) := H(d ⊕ H(a))` for secret `d`, auxiliary `a`, with `H` uniform.

## Part 1 — adaptive bound (the missing positive statement)

Let an adversary make `q` oracle queries to `H` *before* choosing `a`: the queries are at points
`z₁..z_q` chosen adaptively as functions of earlier answers; then `a = A(z₁..z_q, H(z₁)..H(z_q))`,
and the nonce is `H(d ⊕ H(a))`. Let `Q = {z₁..z_q}` (the set of queried points, |Q| ≤ q).
Claim to prove: for all `y`, all `d₀`, all adversary strategies,
`| P[ N_H(d, a) = y ∧ d = d₀ ] − 1/N² | ≤ q/N² · (something small)` — more precisely the clean
statement is on predicting the nonce: for any guess function `g` of the transcript,
`P[ g(transcript) = N_H(d, a) ] ≤ 1/N + 2q/N`, and on the joint law
`|P[N_H(d,a) = y ∧ d = d₀] − 1/N²| ≤ 2q/N²`.
Proof outline to make rigorous: condition on the transcript. Case A: `a` (hence `H(a)`'s query
point `a`) was not queried — then `H(a)` is uniform given the transcript; the nonce point
`d ⊕ H(a)` is then uniform over W given the transcript and `d`, hits the queried set Q with
probability ≤ q/N, and outside Q the value `H(d ⊕ H(a))` is uniform given the transcript. Case B:
`a ∈ Q` — then `H(a)` is known; the nonce point `d ⊕ H(a)` is injective in `d`, so at most q values
of `d` make it land in Q; for the others the value is uniform. Combine, carefully handling that
`a` may be randomised (use the pair `(a, coin)` as the choice). State the exact constants and the
conditioning argument in full (finite spaces; conditional probabilities as ratios of fibre counts).
Also state the `q = N` degenerate case (adversary reads everything: the bound becomes vacuous, and
indeed the width-2 counterexample in the literature shows dependence).

## Part 2 — law of the final scalar with even-output normalisation

The signer computes `k' = int(rand) mod n` (`n` odd, `n < N`), then sets `k = k'` if a public parity
bit `π(k')` is 0 and `k = n − k'` otherwise, where `π(k')` is a balanced function of `k'` (think:
the y-parity of an elliptic-curve point; model it as an independent fair bit `π` given `k'` — and
also treat the deterministic balanced alternative `π(k') = k' mod 2`). Give the exact law of `k`
on `Z_n` for uniform `rand`: `P[k = x]` for `x ≠ 0`, the fibre identity
`{k' : k' = x or k' = n − x}`, the total-variation distance from uniform, and what an observer
learns about `k'` from the public bit: prove `π` and `k` are independent in the independent-bit model,
and in the deterministic model compute the bias `|P[k = x | π = 0] − P[k = x | π = 1]|`.
(Reference fact you may use: for `x < n`, `#{v < N : v mod n = x} = 1 + [x < N − n]`.)

## Part 3 — multi-slice joint law with the birthday term

`r` distinct slices `(Pᵢ, mᵢ)` give `r` nonce inputs; in the single-table model with domain separation
the `r` points are distinct, so by multi-point uniformity the vector of values is uniform on `W^r`
(this is proved elsewhere). State and prove the *variable-points* version needed for multi-user
security: the `r` inputs are `x_i = d_i ⊕ h_i` with `(d_i, h_i)` arbitrary but the points are only
pairwise distinct with probability `1 − C(r,2)/N` over the random `h_i`; give the joint law
(`P[N_1 = y₁ ∧ … ∧ N_r = yr]`), the exact TV distance from `N^-r`, and the bound
`TV ≤ C(r,2)/N`.

## Style
Numbered lemmas with full proofs; `checks.py` enumerates all tables at w = 2, 3 to confirm every
finite identity exactly (e.g. the adaptive bound at q = 1, 2 for all adversaries represented as
functions of the transcript — enumerate all such functions at w = 2).
