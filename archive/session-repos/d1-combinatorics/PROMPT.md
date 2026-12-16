# Pure mathematics task: difference combinatorics for XOR-masked inputs to an ARX compression

You are a mathematician. Work only inside this git repository; read only files in it. Do NOT use
web search. Python with numpy/sympy is at `/home/sdancer/neo/.venv/bin/python`. Commit as you go.
Deliverables: `aux_delta_curve.py` (exact combinatorics, no sampling), `tweak_law.py`,
`results/*.json`, and `REPORT.md` with proofs.

## Setting (abstract)

A 256-bit value `t` is the XOR of a secret `d` with a mask `h(a)` that depends on a 32-byte
auxiliary input `a` through a public function `h`. An adversary may evaluate `h` on `q` chosen
inputs `a_1..a_q` and therefore knows the set `D = { h(a_i) XOR h(a_j) : i < j }` of XOR differences
between masks (|D| ≤ q²/2). For a fixed secret, every `Δ ∈ D` is an XOR difference on the first
256 bits of the input block of a compression function whose remaining 256 bits are a fixed public
constant and whose chaining state is a fixed public constant.

## Task 1 — difference-weight curve `w(q)` (exact)

For `N = 2^256`, `M = q²/2` differences drawn uniformly from `N - 1` nonzero values (treat the
differences as uniform; discuss and bound the deviation from uniformity that the structure
`h(a_i) ⊕ h(a_j)` implies, e.g. by the second-moment method on the number of collisions in `h`).

1. Exact distribution of the minimum Hamming weight `w_min = min_{Δ∈D} wt(Δ)`:
   `P[w_min ≥ w] = ( Σ_{k ≥ w} C(256,k) / (2^256 - 1) )^M`. Compute `w(q) = E[w_min]` and the 5%/95%
   quantiles for `q = 2^20, 2^24, ..., 2^90` (log-precision arithmetic; avoid underflow).
2. Structured versions: (a) Δ confined to a single 32-bit word (7 words zero): the curve `w_1(q)`;
   (b) Δ confined to the low `b` bits of one word (carry-friendly: no bit above `b` in that word);
   (c) Δ with all 8 words nonzero but each word of weight ≤ 2 ("spread"); (d) Δ equal to a single
   32-bit word pattern `ρ` repeated in every word (rotation-symmetric). For each, the exact minimum
   curve and the `q` at which a given weight becomes likely.
3. Reachability of named difference patterns. Define the *reachable set at cost q* as the union of
   (1)–(2). For the following difference families, give the smallest `q` at which the family
   intersects the reachable set with probability ≥ 1/2: (i) single-bit; (ii) one-word, weight 2;
   (iii) low-bits-only with b = 4, 8, 16; (iv) spread with per-word weight 2; (v) the XOR of two
   single-bit differences in adjacent words. State the cost in evaluations of `h`.
4. The "many secrets" version: the adversary also has many secrets (multi-user), each with its own
   `q` evaluations; give the curve when pairs across `u` users are usable (the effective number of
   differences becomes `u² q² / 2`).

## Task 2 — additive tweaks under an XOR mask (exact carry combinatorics)

Let `d` be uniform in `[0, 2^256)` and `δ` a public 256-bit integer. The XOR image of the additive
difference is `κ(d, δ) = (d + δ) XOR d` (mod `2^256` addition).

1. Exact distribution of `wt(κ(d, δ))` for structured `δ`: (a) `δ = 2^k` (single power of two);
   (b) `δ` of Hamming weight 2; (c) `δ` "T-shaped": a 256-bit value with the top bit and a few low
   bits set (as produced by a public key-tweak construction); (d) `δ = n - 2d`-style: the
   complement map `d ↦ n - d` where `n = 2^256 - r` with `r ≈ 2^129` (the even-Y normalisation):
   the law of `(n - d) XOR d`.
   Give exact formulas (carry-chain recurrences), and verify them by exhaustive enumeration at
   word width 8, 12, 16 and by sampling at width 256.
2. For each family: the probability that `κ` stays inside one 32-bit word; that its weight is
   ≤ 8, ≤ 16; that it is carry-free (i.e. `κ = δ`).
3. The combination: the adversary who both chooses `a` (Task 1) and knows `δ` can cancel or
   align differences: the effective difference set is `{ Δ ⊕ κ(d, δ) : Δ ∈ D }`; give the
   minimum-weight curve when `κ` has weight `w_κ` with the probabilities from (2), and the
   `q` at which cancellation (Δ = κ) becomes likely as a function of `w_κ`.

## Style requirements
- Exact formulas with proofs; numerics in log space; every number reproducible by the scripts.
- Label any heuristic step. No external product/protocol names; treat as combinatorics.
