# CORRECTION to PROMPT.md — read before using any "bijection" statement

The round chain `rounds(·, B, R)` is a bijection of the state, but the Davies–Meyer compression
`compress(S, B, R) = rounds(S, B, R) + S` is **not** injective in general (already at R = 1 the `b` word of
the output is `2·b`). Consequences for the brief:

* Agreement with the **same** block (B' = B) is therefore **not impossible**; it is the event
  `rounds(S+ΔS, B, R) − rounds(S, B, R) = −ΔS`, i.e. a fixed-block collision with a prescribed input
  difference. It is expected to have probability ≈ 2^−256 for R ≥ 8 (no freedom), but that is an
  expectation, not a theorem of the bijection.
  - steer-theory: do **not** try to prove the first sentence of Q1 (it is false in general). Prove the
    rest of Q1 (the exact +α laws) and Q2 (the characterisation). If cheap, give the exact same-block
    weight of the model at R = 8 (see next item) and compare with 2^−256.
  - steer-search: control (i) (δw ≡ 0) is **not** expected to give probability 0 in the model; report the
    weight the model gives (it is the weight of a fixed-block collision path, i.e. of the event
    `rounds(S+ΔS,B,R) − rounds(S,B,R) = −ΔS` over random S). The comparison that matters is
    W(same block) versus W(free block difference).
  - rig: Task 3 (a) must give 0 counts at R ≥ 8 in practice (sampling floor); a nonzero count is not a
    bug but an event to be recorded with its instance.
* Everything about B' ≠ B is unaffected. The point of the free block difference is that it raises the
  agreement probability from ≈ 2^−256 to 2^−W.
* Proved exactly on `arxref` (self-test): the block-1 output difference for R = 8 is exactly
  ΔS = (α,0,0,0,α,0,0,0); for 8 ≤ R ≤ 11 the words (R−8) and (R−4) of that difference are exactly +α
  and all other words agree at R = 8; from R = 12 on no word is determined.
