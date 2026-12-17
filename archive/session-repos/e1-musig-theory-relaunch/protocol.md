# Two-party linear-combination scheme (abstract form)

All scalars live in `Z_q`, `q` prime, `λ = log₂ q` (think 256). `G` generates a cyclic group of order `q`
written additively. `H₁, H₂` are public functions into `Z_q` (modelled as independent uniform values on
distinct inputs).

**Keys.** Party 1 holds `x₁` with public point `X₁ = x₁·G`; party 2 holds `x₂` with `X₂ = x₂·G`.
Public coefficients `a₁, a₂ ∈ Z_q` derived from `(X₁, X₂)` by a public function. Aggregate point
`Q = a₁X₁ + a₂X₂`.

**Instance** (message `m`, public). Each party `i` draws two secret scalars `k_{i,1}, k_{i,2}` and
publishes the points `R_{i,1} = k_{i,1}·G`, `R_{i,2} = k_{i,2}·G`. With all points public,

    b = H₁(R_{1,1}, R_{1,2}, R_{2,1}, R_{2,2}, Q, m)
    R = (R_{1,1} + R_{2,1}) + b·(R_{1,2} + R_{2,2})
    c = H₂(R, Q, m)

Party `i` then publishes its **share**

    s_i = k_{i,1} + b·k_{i,2} + c·a_i·x_i .

(There is a public sign σ = ±1 depending on a public bit of `R`; both `k`'s of a party are multiplied by σ.
It is folded into `c` below and can be ignored unless stated.)

The sum `S = s₁ + s₂` satisfies `S·G = R + c·Q`.

**Valid pair.** A pair `(R*, S*)` with a message `m*` is *valid* if `S*·G = R* + c*·Q` with
`c* = H₂(R*, Q, m*)`.

**Question studied.** Which valid pairs, and which of the secret scalars, are computable from the public
data of `ℓ` instances in which party 2 chose its own scalars and messages and knows `m*`? ("Computable"
means: by the linear algebra below, without inverting the group.)

## Known structure (one-scalar variant)

In the variant with a single secret scalar (`s_i = k_i + c·a_i·x_i`, `R = R₁ + R₂`), there is a
*constant-target modular-sum structure*:

* fix `R* = Σ_j R₁^{(j)} + r*·G` (`r*` party 2's own scalar), so `c* = H₂(R*, Q, m*)` is **constant**
  with respect to party 2's later choices;
* in instance `j`, every choice of party 2's own scalar gives a new value `c^{(j)}`; collect lists `L_j`;
* a tuple with `Σ_j c^{(j)} = c*` exists with constant probability once `|L₁|···|L_ℓ| ≈ q` (expected
  count `|L₁|···|L_ℓ|/q`); balanced lists of size `2^{λ/(1+⌊log₂ ℓ⌋)}` are the usual choice (Wagner's
  `ℓ`-list modular-sum solver finds such a tuple in time `≈ ℓ·2^{λ/(1+⌊log₂ ℓ⌋)}` by level-wise
  merging);
* for such a tuple, `Σ_j s₁^{(j)} = r_v + c*·a₁·x₁` where `r_v = Σ_j k₁^{(j)}`, so
  `S* = Σ_j s₁^{(j)} + r* + c*·a₂·x₂` gives the valid pair `(R*, S*)`.

In the two-scalar variant, `Σ_j s₁^{(j)} = Σ_j k₁^{(j)} + Σ_j b_j k₂^{(j)} + a₁x₁ Σ_j c^{(j)}`, and the point
of the unknown part, `Σ_j R₁^{(j)} + Σ_j b_j R₂^{(j)}`, depends on the `b_j`, which change whenever party 2
changes its own scalars (because `b` hashes all points). Hence there is no constant `R*` and no constant
`c*`: the modular-sum structure has no constant target. This is the published rationale for the second
scalar.

## The relation studied here

Suppose that in some instances party 2 **knows** `Δ` with `k_{1,2} = k_{1,1} + Δ` (and can check it:
`R_{1,2} − R_{1,1} = Δ·G`). Call these *linked* instances. Nothing else about `k_{1,1}` is known.
