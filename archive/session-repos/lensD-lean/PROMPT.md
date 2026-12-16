# Formal-methods task: Lean 4 proofs for a masked two-step random-function construction

You are a formal-methods mathematician. Work only inside this git repository; read only
files in this repository. Do NOT use web search. Commit your work as you go
(`git add -A && git commit`).

Toolchain: Lean 4 (v4.37.0) is installed via elan. The binaries are at `~/.elan/bin/lean`
and `~/.elan/bin/lake` (add `export PATH="$HOME/.elan/bin:$PATH"` to every shell command
that needs them). Start with `lake init MaskedOracle` in this directory, then iterate
with `lake build` until the project compiles with zero errors. Use ONLY Lean core + Std
(no Mathlib, no other dependencies; do not modify the lakefile to add requirements).

Deliverables: `MaskedOracle/Basic.lean` (definitions + theorems), `REPORT.md`.

## What to formalize

Represent 256-bit words as `BitVec 256` (from core) or `Fin 256 -> Bool`; pick whichever
makes the proofs shortest. Model "a uniformly random function from a finite type to a
finite type" by counting over the function Fintype: for a finite type `α` and an event
`E : α -> Prop`, define `P E := #(filter E univ) / #α` as a rational, or work directly
with `Finset.card` equalities divided by `Fintype.card` (prefer whichever is simplest;
avoid measure theory).

Definitions:
    xor   : D -> D -> D              pointwise XOR (BitVec.xor or pointwise Bool.xor)
    twoStep (H : D -> D) (d a : D) : D := H (xor d a)
    -- H plays the role of the second hash for a fixed public part; `a` plays the role
    -- of the mask derived from the auxiliary randomness.

Sample space: `Ω := D × (D -> D)` with `(a, H)` uniform (so `#Ω = #D * #D^#D`).

Theorems (complete proofs; no `sorry` where at all possible; if a proof cannot be
completed, isolate the remaining step as a named lemma with `sorry`, and explain in a
comment exactly what is missing):

 T1 (one-time pad, bijection form): for every fixed `d : D`, `fun a => xor d a` is a
    bijection `D -> D`. Consequence: for every `y : D`, `#{a : D | xor d a = y} = 1`.
 T2 (uniform random function evaluation): for uniformly random `H : D -> D`, every
    fixed `x : D` and every `y : D`, `#{H : D -> D | H x = y} = #D ^ (#D - 1)`, hence
    `P[H x = y] = 1 / #D`.
 T3 (composition): for uniform `a` and uniform `H`, independent, and every `d y : D`,
    `P[H (xor d a) = y] = 1 / #D`. The distribution does not depend on `d`.
 T4 (pairwise independence on distinct inputs): for fixed distinct `x x' : D` and all
    `y y' : D`, `P[H x = y ∧ H x' = y'] = 1 / #D^2`.
 T5 (modulo reduction distance): for a parameter `n` with `0 < n <= 2^256`, let
    `k = (BitVec.toNat y) % n` for `y` uniform on `D`. Prove the exact counting formula
    `#{y : D | (BitVec.toNat y) % n = k} = (2^256 - k + n - 1) / n`  (i.e. ceil((2^256 - k)/n)),
    then the exact total-variation distance
    `TV = (1/2) * Σ_k |P[k] - 1/n| = (2^256 % n) / 2^256 * (1 - 1/n)`,
    or derive the correct closed form yourself if that one is wrong, and prove it.
    Evaluate the distance numerically for `n = 2^256 - (2^129 + 2^32 + 977)` using
    `#eval` / `native_decide` / `norm_num`-style reasoning; state the result as a
    theorem if feasible, otherwise as an `#eval` plus a comment.

Also write `REPORT.md`: the formalization choices, what is proved (with theorem names),
what has `sorry`, and the remaining steps.

## Style requirements
- Each theorem preceded by a comment stating it in plain mathematics.
- Keep proofs readable: prefer `simp`, `omega`, `decide`, `Finset.card` lemmas over long
  manual term proofs.
- Self-contained: treat everything as abstract finite mathematics.
