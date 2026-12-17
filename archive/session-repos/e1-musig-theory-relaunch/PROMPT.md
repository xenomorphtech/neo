# Pure mathematics task: algebraic consequences of a known affine relation between two secret scalars in a linear-combination share

You are a mathematician. Work only inside this git repository; read only files in it (`protocol.md` is
the abstract scheme; everything is in mathematical notation). Do NOT use web search. Python
(numpy/sympy) at `/home/sdancer/neo/.venv/bin/python`. Commit as you go. Deliverables: `REPORT.md` with
numbered lemmas and proofs, `checks.py` (exhaustive enumerations in small fields confirming every finite
claim), `cost_model.py` (the table of Task C). Budget: 45 minutes. No lattice reductions need to be run.

## Setting

See `protocol.md`. Cyclic group of prime order `q`, `λ = log₂ q`. Share of party 1 in an instance:
`s = k₁ + b·k₂ + c·a₁·x₁`. *Linked* instance: party 2 knows `Δ` with `k₂ = k₁ + Δ`; `k₁` is otherwise
unknown with known point `R₁`.

## Task A — reduction of a linked share to the one-scalar form

A1. Show that for `b ≠ −1`, `(s − bΔ)·(1 + b)⁻¹ = k₁ + c̃·a₁·x₁` with `c̃ = c·(1 + b)⁻¹`; the point of the
    unknown scalar is `R₁`, which does not depend on `b`. Include the public sign σ (both `k`'s multiplied
    by σ): give the exact formula for the rewritten share from `(s, b, c, Δ, σ)`.
A2. Show that the constant-target modular-sum structure of the one-scalar variant (protocol.md, "Known
    structure") applies verbatim to linked instances with lists of `c̃^{(j)}` values: write the exact
    expression of the resulting valid pair `(R*, S*)` from `ℓ` linked instances, and state precisely
    which quantities are constant with respect to party 2's choices and which are sampleable.
A3. Show that **without** the relation there is no constant target. Prove: if a linear combination
    `Σ_j α_j s₁^{(j)}` is to have its unknown-scalar part equal to a scalar multiple of a *fixed* point
    combination — i.e. `Σ_j (α_j k₁^{(j)} + α_j b_j k₂^{(j)})` must equal the discrete log of a point that
    party 2 can compute from public data without knowing any `k` — then the point is
    `Σ_j (α_j R₁^{(j)} + α_j b_j R₂^{(j)})`, which depends on `b_j`; a value independent of `b_j` for
    generic `R₂^{(j)} ≠ O` would force `α_j = 0`. State this as a lemma with a clean hypothesis (generic
    group; party 2's choices change `b_j`). Also treat the alternative `Σ_j α_j s₁^{(j)} / (something)`,
    i.e. show that dividing by `b_j` or `(1+b_j)` does not help when `k₂` is an independent unknown.
A4. Probability of `b = −1`: `1/q`; state the loss.

## Task B — what is NOT determined (the secret `x₁`)

B1. For `ℓ` linked instances, write the system `s̃^{(j)} = k₁^{(j)} + c̃^{(j)} a₁ x₁` (unknowns
    `k₁^{(1..ℓ)}, x₁`). Prove: for every candidate `x ∈ Z_q` there is exactly one tuple of `k₁^{(j)}`
    solving the system; in a generic group each such tuple is equally consistent with the public points
    (the points only say `R₁^{(j)} = k₁^{(j)}·G`, which the honest tuple satisfies and no other tuple can
    be checked against without a group-order search). Hence the share data of linked instances is
    consistent with every `x₁`, and nothing in the linear algebra singles out the true one. Verify in
    `checks.py` by exhaustive enumeration over `Z_q` for `q = 101` and `q = 1009`: count the `(k₁, x)`
    consistent with one and two linked instances' share data (give the exact counts).
B2. Contrast 1 (single party, repeated secret state): if the *same* party with the *same* secret `x`
    publishes two values `s₁ = k₁ + c₁x`, `s₂ = k₂ + c₂x` where `k₂ = k₁ + Δ'` with known `Δ'`, then
    `x = (s₁ − s₂ − Δ')/(c₁ − c₂)` whenever `c₁ ≠ c₂`. One pair determines `x`. (In the scheme of
    `protocol.md` the secret scalars are fresh per instance, so this case does not arise.)
B3. Contrast 2 (state reuse inside the two-scalar scheme): if party 1 uses the *same* `(k₁, k₂)` in two
    instances with `(b₁, c₁) ≠ (b₂, c₂)`, then (i) without the relation the system
    `s_i = k₁ + b_i k₂ + c_i a₁ x₁` (`i = 1, 2`) has exactly `q` solutions `(k₁, k₂, x₁)`;
    (ii) with the relation `k₂ = k₁ + Δ` known, the system has a unique solution whenever
    `(1+b₂)c₁ ≠ (1+b₁)c₂`; give the closed form. So the relation turns a single state reuse from
    "underdetermined" into "determined". Verify both counts exhaustively in `checks.py`.
B4. State the conclusion as a theorem: the relation yields valid pairs (Task A) but does not determine
    `x₁` (Task B1); determining `x₁` needs either a secret scalar itself or a state reuse (B2/B3).

## Task C — counting model

Let `p` be the probability that an instance is linked. To obtain `ℓ` linked instances, sample `ℓ/p`
instances. Each linked instance needs a list of `L(λ, ℓ) = ⌈2^{λ/(1+⌊log₂ ℓ⌋)}·κ⌉` samples
(`κ` a small safety factor, take κ = 2), each sample = two function evaluations + one group operation +
one field inversion. Total samples `T(λ, ℓ) = ℓ·L(λ, ℓ)`.
C1. Tabulate `T(256, 2^m)` for `m = 0..16` and report the minimiser.
C2. Same for λ = 128.
C3. Express the expected number of *ordinary* instances as `ℓ/p` and give, for `p = 2^{−8}, 2^{−16},
    2^{−32}`, the total samples and instances at the optimal `ℓ`.
C4. The "polynomial regime": from your own knowledge (flag it as recalled, not verified — no web search),
    state what is known about solving the `ℓ`-list modular-sum problem in polynomial time when `ℓ > λ`
    (lattice methods on the relation lattice), and what that would mean for `T`. If unsure, say so and
    bound what you can prove.
C5. For the demonstration regime `λ = 56` (a small group used for an end-to-end numerical check), give
    `L`, `T` for `ℓ = 4, 8, 16, 32` so that the check can be sized.

## Task D — the two-query comparison (assumption statement)

Let `C : {0,1}^{256} × {0,1}^{512} → {0,1}^{256}` be a compression with a 256-bit chaining value and a
512-bit block. Two evaluations from the *same* uniform secret chaining value `S` with blocks `B`, `B ⊕ D`.
D1. State the assumption "C is a PRF under related-block queries from a uniform secret state" for a
    difference family `𝒟` (`D ∈ 𝒟`), and prove the transfer: if for some `D ∈ 𝒟` some function
    predicts the word-wise modular output offset `C(S,B) − C(S,B⊕D)` with success `p` over uniform `S`,
    then there is a distinguisher for the two-query related-block experiment with advantage
    ≥ `p − 2^{−256}` (give the exact experiment and the exact constant).
D2. Two difference families: (a) the single-bit family `D = 2^{8j+i}` in one byte of the last block
    (j = 0..63, i = 0..7); (b) the two-mask family `{0x36^{64}, 0x5c^{64}}` of the standard
    secret-prefix construction, whose XOR difference is `0x6a` in every byte (256 bits of Hamming
    weight). Write the comparison as a lemma about the two families (weights, positions, number of
    elements), not as prose.
D3. The scalar conversion: outputs are reduced mod `q` (prime, `2^{255} < q < 2^{256}`). Given a
    word-wise modular offset `δ ∈ (Z/2^{32})^8` of the two outputs, list the possible values of
    `(int(out₂) mod q) − (int(out₁) mod q)` and prove there are at most 4 candidates (the mod-2^{256}
    wrap and the two mod-q reductions), each with its probability bound. So a predictor of the word-wise
    offset gives a predictor of the scalar offset with at most 4 guesses.

## Style

Numbered lemmas with proofs; `checks.py` enumerates exhaustively and asserts every finite claim;
`cost_model.py` prints the Task C tables. No product or protocol names; everything is the abstract
scheme of `protocol.md`.
