# Theory task: exact signed-offset laws of a Davies–Meyer ARX compression at two and three active rounds

You are a mathematician who writes exact derivations together with a numerical verifier that checks
them. Work only inside this git repository and read only files in it: `arx.py` (32-bit reference),
`arxw.py` (the same object at word width u, with `--selftest`), `WIDTH.md`, `fixtures.json`. The code
and the fixture values are authoritative over any prose here. Web search is allowed; phrase queries as
pure mathematics (technique or author names, e.g. "Lipmaa Moriai modular addition", "carry chain
transfer matrix", "T-function addition rotation"), never with application, product or protocol names.
Interpreter: `/home/sdancer/neo/.venv/bin/python` (numpy, scipy, sympy, z3). Commit as you go.
Deliverables: `exact_law.py`, `law3.py`, `DERIVATION.md`, `results/law2_width32.json`,
`results/law3_small_width.json`. Budget: 75 minutes, up to 6 CPUs.

## Object
`compress(s, B, R) = rounds(s, B, R) + s` on 8 words. Two evaluations from the SAME state `S`
(uniform) with blocks `B` and `B' = B ⊕ ΔB`. The quantity is the signed modular output offset
`Δ = compress(S,B,R) − compress(S,B',R) ∈ (Z/2^u)^8`, as a random variable over `S`. "Active
rounds" `r` = number of evaluated rounds from the injection of `ΔB` to the end.

## What is known (WIDTH.md §"Exact laws"; verify it, do not trust it)
`r = 1` is deterministic. `r = 2` with a top-bit `ΔB` has support exactly 256, equiprobable, by the
sign-bit law of rotation-XOR projections plus two selector bits. The transition-count heuristic that
the earlier search used assigns the same event a score of 35 bits instead of 8 — it cannot see sign
bits. Your task is to turn this into a general theory and push it to `r = 3`.

## Tasks
1. `exact_law.py`. Implement the `r = 1, 2` laws exactly at width 32 (enumerate sign bits and
   selector bits; produce the full 256-entry distribution with probabilities) and verify against
   (a) exhaustive enumeration of ALL states at `u = 4, 5` through `arxw.py` (for `u = 5` use class
   counting: with the difference in the penultimate word, the prefix is a bijection, so the state
   entering the last round is uniform — enumerate only what the last round reads), with BOTH
   scalings; (b) the width-32 sampled counts in `fixtures.json` (check each observed count against
   the Poisson 95% interval of your predicted count; report the intervals). Write
   `results/law2_width32.json`.
2. General sign-bit law (DERIVATION.md §1). For an XOR of rotations `Σ(x) = ⊕_r rotr(x, r)` and a
   general XOR change `δ`: prove the signed offset is `Σ_{i ∈ supp(Σδ)} (1 − 2·Σ(x)_i)·2^i`, that the
   sign bits are independent fair coins for uniform `x` (they are bits of a linear map at distinct
   positions), and compute the signed-offset distribution's support size and repeat probability
   `P₂` as a function of `δ`. Give the addition law (signed offset of an additive term is `δ` itself)
   and the selector law: for `Ch(e,f,g)` and `Maj(a,b,c)` with an arbitrary XOR change `β` on the
   first argument only, the signed offset as an exact function of the other two words (per bit:
   which positions can change, and what the signed contribution at position `i` is in terms of the
   selector's bits). This is the piece that is no longer a constant once `β` has more than one bit.
3. `law3.py` — the exact law at `r = 3` (DERIVATION.md §2). The state entering the third round has
   additive offsets `(δ_a, T, 0, 0, δ_e, T, 0, 0)` with `(δ_a, δ_e)` over the 256 pairs of Task 1,
   and the sign bits that generated them are linear functionals of the round-2 input state — so
   the entering state is NOT independent of its offsets. Through a rotation-XOR an additive offset
   `δ_e` becomes the XOR change `e ⊕ (e + δ_e)`, which depends on the bits of `e` through carry
   chains (one chain per set bit of `δ_e`, propagating through 1s). Derive, for a fixed `δ`, the exact
   distribution over uniform `e` of the XOR change `e ⊕ (e+δ)` as a transfer matrix over bit
   positions; then compose with the sign-bit and selector laws of §1 to get the exact conditional
   output-offset distribution at `r = 3` given the round-2 conditioning; then the mixture over the
   256 conditionings, taking the linear constraints between the sign bits and the entering state into
   account. At width 32 produce at least: the exact modal mass, the exact support size, `P₂`, and the
   full distribution if it is enumerable. Where a quantity is not exactly computable, give a proved
   bound (upper and lower) and say which step blocked exactness. Check everything against exhaustive
   enumeration at `u = 4` (all 2^32 states, batched) and `u = 5` by class counting, both scalings.
4. Carry-free and rotation-aligned positions (DERIVATION.md §3). Classify every `(word j, bit b)` of
   `ΔB` at width 32 by the size of the projection sets `supp(Σ1 δ)` and `supp(Σ0 δ)`: where are they
   singletons (the `r = 2` offset is deterministic in that word), where maximal? Find all `δ` with
   `wt(δ) ≥ 2` for which `supp(Σδ)` has size 1 or 2 (overlapping rotations) — these are the positions
   where multi-bit input changes keep a simple signed law. Table at width 32 and at `u = 4..8`.
5. What the law says about the heuristic (DERIVATION.md §4). State exactly which term of the
   transition-count model the sign-bit structure corrects, and derive the corrected score for the
   `r = 2` top-bit event (it must give 8, not 35).

Label every number exact / derived-bound / sampled. State plainly what you could not derive.
No external product or protocol names anywhere in the repository.
