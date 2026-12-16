# Measurement task: minimum-weight difference paths for a Davies–Meyer ARX iteration with a prescribed input state difference and freely chosen block differences (R = 8..16), with Monte-Carlo validation

You are a numerical-software engineer. Work only inside this git repository; read only files in it
(`arxref.py` is the reference module; its code and constants are authoritative over any prose here.
Run `python arxref.py` first; it must print `arxref.self_test: all assertions passed`). Do NOT use
web search. Python: `/home/sdancer/neo/.venv/bin/python` (numpy, scipy, sympy, z3, python-sat
installed; a `cadical` binary is at `/home/sdancer/.elan/toolchains/leanprover--lean4---v4.37.0/bin/cadical`);
do not install anything. Commit as you go. Treat everything as computation about the given map; no
external product, protocol or standard names. Total compute budget: 4 CPU-hours; prefer exact
results at small R over heuristics at large R, and say explicitly what is exact, what is a bound,
what is an estimate.

## Object

`arxref.compress(S, B, R) = rounds(S, B, R) + S` (word-wise mod 2^32) is a Davies–Meyer compression on a
state S of 8 words keyed by a 16-word block B, with R rounds of the add–rotate–xor step
(Σ0, Σ1, Ch, Maj, 64 additive constants; message schedule from word 16 on). `rounds(·, B, R)` is a
bijection of the state for fixed B.

## Two related computations

Copy 1 of the input state differs from copy 0 by a prescribed sparse difference
    ΔS = (α, 0, 0, 0, α, 0, 0, 0),   α = 2^b  (mod 2^32, word-wise; take b = 0 first, then b = 31),
which is exactly what a +α difference in word 7 of a preceding block produces after R = 8 rounds
(self-test). Copy 0 compresses block B, copy 1 compresses block B'. The base state S is uniform and
unknown to an "operator" who chooses only B and B'.

## Agreement event

    A := [ compress(S + ΔS, B', R) = compress(S, B, R) ].

Since `rounds(·, B, R)` is a bijection, A is impossible for B' = B. So the operator uses B' ≠ B. A
block is a payload of L bytes (0 ≤ L ≤ 55; words 0..⌈L/4⌉−1) followed by padding: the byte 0x80,
zeros, and the bit length (128 + L)·8 in word 15 (`payload_block`). Two layouts matter:

* V1 (same length): B and B' share words 8..15; their words 0..7 (and 8..13 if L > 32) may differ freely.
* V2 (different lengths): additionally word 8 of one copy may hold a payload byte where the other has
  0x80000000, and word 15 differs (the two lengths); words 9..14 stay zero in both.

Define P_R := sup over (B, B') of Pr_{S uniform}[A].

## Task 1 — the additive-difference rule (self-check, 20 min)

File `lmrule.py` (provided) states a rule for XOR differences through addition mod 2^n: for x' = x ⊕ a,
y' = y ⊕ b, z = x + y, z' = x' + y', the output XOR difference g has probability 2^−W over uniform (x, y)
(W from a carry-difference recursion; invalid ⇒ 0). Run `python lmrule.py` (exhaustive check up to n = 7).
Use `lm_weight` as the oracle for every addition in the model below; never use the heuristic
"2^−popcount(a & b)".

## Task 2 — exact difference model of R rounds (CNF), objective = total weight

Variables: the XOR differences (32 bits each) of a_r, b_r, c_r, d_r, e_r, f_r, g_r, h_r for r = 0..R, of the
block words w_t for t = 0..min(R,16)−1, and auxiliary difference words where a sum has more than two
addends (chain the additions pairwise: h + S1, then + Ch, then + K (difference 0), then + w).

* Rotations and XORs are linear (XOR clauses).
* Every modular addition uses Task 1's rule: introduce the carry-difference bits d_i, the validity
  implications, and one weight literal per position with cost 1 (the i = n−1 position has no condition).
* Ch and Maj are nonlinear in values; use the exact identities
      δ(e & f)   = δe & f ⊕ δf & e ⊕ δe & δf
      δ(¬e & g)  = δe & g ⊕ δg & ¬e ⊕ δe & δg
      δMaj       = δa & (b ⊕ c) ⊕ δb & (a ⊕ c) ⊕ δc & (a ⊕ b) ⊕ δa & δb ⊕ δa & δc ⊕ δb & δc
  with fresh "value" bits (f ⊕ g, e, a ⊕ c, …) per bit position; attach one weight literal per bit
  position whose output difference depends on a value bit (independence approximation; state it).
* Input: δa_0 = δe_0 = α, all other δ·_0 = 0. Block differences δw_0..δw_7 free (V1); in V2 also δw_8
  and δw_15 free with the layout constraints above; δw_9..δw_14 = 0.
* Output: all eight words of `rounds(S+ΔS, B', R) + (S+ΔS)` equal those of `rounds(S, B, R) + S`;
  word 0 and word 4 are additions with input differences (δa_R, α), resp. (δe_R, α) and output
  difference 0 (Task 1's rule); the other six additions have (δ·_R, 0) → 0, i.e. δb_R = δc_R = δd_R =
  δf_R = δg_R = δh_R = 0.

Objective: minimise the total weight W (number of cost-1 literals satisfied). Report, per R ∈ {8, 9, …, 16}
and per (b, layout): the optimum if proved, otherwise the best lower bound and the best witness, the
time, the witness's δw pattern (hex words) and the per-round number of active state-difference bits.
Use python-sat (Cadical) or z3; incremental solving or a linear/binary search on W. Budget: 20 min per
cell, stop a cell when solved to optimality or when the budget is spent (then report the bound).

Controls (report each explicitly): (i) δw ≡ 0 (same block): the model must give probability 0 for every
R (bijection); (ii) α = 0: weight 0 trivially; (iii) R = 8 with only δw_7 free (re-injection at the last
round) and all other δw_t = 0: report the weight — this is the natural "difference rides through the shift
register and is re-injected at round 7" path; (iv) R = 8 with all δw_0..δw_7 free (the full problem).

## Task 3 — Monte-Carlo validation (numpy uint32, vectorised over S)

For the smallest-weight witness at (R = 8, b = 0), and for (R = 9, 10) if W ≤ 20 there: fix the δw
pattern, draw a payload B at random (respecting the layout), set B' = B ⊕ δw, draw N up to 2^22
uniform states S, count A. Report the count with a binomial 95% interval and compare with 2^−W.
Also report the baselines at R = 8, N = 2^20: B' = B (must be 0), and 2^16 random pairs (B, B') each
tested on 2^10 states (expected 0). Finally, for every agreement you observe, store the instance
(S, B, B') in `instances.json` and re-verify it with the scalar `arxref.compress`.

## Deliverables

`encode.py` (the model), `search.py` (driver), `mc.py`, `run.py` (reproduces everything),
`RESULTS.md` (tables per R: optimum/bound, witness weight, time, measured probability, interval),
`REPORT.md` (what is exact / bound / estimate; where the weight grows fastest; the sparsest patterns
in words), `results.json`. Deterministic seeds.
