# Pure mathematics: steering a prescribed sparse state difference to equal outputs of a Davies–Meyer ARX iteration when the block difference is free

You are a mathematician. Work only inside this git repository; read only files in it (`arxref.py` is the
reference module; run `python arxref.py` first — it must pass its self-test; `lmrule.py` states and
verifies the additive-difference rule). Do NOT use web search. Python:
`/home/sdancer/neo/.venv/bin/python` (numpy, sympy). Commit as you go. No reductions, lattice
computations or long searches need to be run: small exhaustive checks at reduced word width (write a
width-parametrised copy of the step, n = 4..8 bits) and sampling at 32 bits (≤ 2^20 evaluations) are
enough. Treat everything as mathematics about the given map; no external product, protocol or
standard names.

## Object

`arxref.compress(S, B, R) = rounds(S, B, R) + S` (word-wise mod 2^32): a Davies–Meyer compression on a
state S = (a, b, c, d, e, f, g, h) of 8 words keyed by a 16-word block B, R rounds of the add–rotate–xor step

    S1 = e▷6 ⊕ e▷11 ⊕ e▷25      Ch = (e ∧ f) ⊕ (¬e ∧ g)      t1 = h + S1 + Ch + K_r + w_r
    S0 = a▷2 ⊕ a▷13 ⊕ a▷22      Maj = (a∧b) ⊕ (a∧c) ⊕ (b∧c)   t2 = S0 + Maj
    (a,b,c,d,e,f,g,h) ↦ (t1 + t2, a, b, c, d + t1, e, f, g)          (all sums mod 2^32; ▷ = rotate right)

The round chain `rounds(·, B, R)` is a bijection of the state for fixed B.

## Two related computations and the agreement event

Copy 1 of the input state is S + ΔS with the prescribed difference ΔS = (α, 0, 0, 0, α, 0, 0, 0), α = 2^b,
b ∈ {0, …, 31} (this is exactly what a +α change of word 7 in a preceding block produces after R = 8
rounds — verify). Copy 0 compresses block B, copy 1 compresses block B'. The base state S is uniform and
unknown to an "operator" who chooses only B and B'. A block is a payload of L ∈ [0, 55] bytes followed by
padding (0x80, zeros, bit length in word 15; `payload_block`). Agreement:
    A := [ compress(S + ΔS, B', R) = compress(S, B, R) ],      P_R := sup_{B,B'} Pr_{S}[A].

## Questions

Q1 (same block; shift facts). Prove that A is impossible for B' = B. Prove: after a +α change of word 7
in a preceding block, the modular output difference of that block has exactly +α in words (0,4) for
R = 8, in words (1,5) for R = 9, in words (2,6) for R = 10, in words (3,7) for R = 11, and all other
words equal for R = 8; and that from R = 12 on no word is determined for all base states.

Q2 (feed-forward compensation). Show A ⟺ rounds(S+ΔS, B', R) − rounds(S, B, R) = −ΔS. Derive the
necessary form of the state difference before the last round at R = 8 (which words must be zero, which
word may be free, the required last block-word difference), and the analogous form for general R.

Q3 (minimum rounds). For which R do S, B, B' with A exist? Prove infeasibility for all R ≤ k for the
largest k you can (the shift argument gives small R; find the true threshold), and give an explicit
construction for the smallest feasible R (choose S, B, B' freely; verify with `arxref`).

Q4 (weight of the best path). Work with XOR differences. Additions follow the rule in `lmrule.py`
(probability 2^−W); AND/XOR follow δ(x ∧ y) = δx ∧ y ⊕ δy ∧ x ⊕ δx ∧ δy (exact); rotations are linear.
Derive the minimum-weight difference path from δS_0 = (α, 0,0,0, α, 0,0,0) to agreement at R = 8, b = 0,
with δw_0..δw_7 free (V1) — list the conditions on the base state and give W = −log₂ p under the usual
independence assumption; compare with the restricted path where only δw_7 = α is used ("the difference
rides through the shift register and is re-injected at the last round"). Then derive the marginal cost
of each additional round (R = 9, 10, …) as far as you can; if an exact value is out of reach, give a
lower bound of the form "each extra round adds ≥ c conditions" with its mechanism.

Q5 (more freedom). How do different payload lengths (word 8 of one copy holding a payload byte where
the other has 0x80000000; word 15 differing) and several payload blocks (all 16 words of a non-final
block free) change the minimum weight? Give the structure of the best paths and the growth of P_R.

Q6 (second entry). For R ≥ 9 the words 8..15 of the preceding block are read; a public XOR difference
ω in word 8 enters at round 8. Derive which words of the preceding block's output difference are still
exactly +α at R = 9 and 10, and on which bits of the base state the remaining words depend at R = 9;
list the possible difference vectors with their probabilities.

## Deliverables

`REPORT.md` (numbered lemmas with proofs; every computational claim cross-checked and marked as
proved / checked exhaustively at width n / sampled), `width_check.py` (reduced-width exhaustive checks of
the Q1–Q4 claims), `RESULTS.md` (check outputs), `paths.md` (the explicit best paths, in words and bits).
