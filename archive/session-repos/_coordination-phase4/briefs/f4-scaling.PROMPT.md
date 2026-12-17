# Theory task: which exact properties of an ARX compression survive the word-width scaling?

You are a mathematician writing derivations with small exact checks. Work only inside this git
repository; read only files in it: `arx.py` (32-bit reference), `arxw.py` (word-width-parameterised
version, `--selftest`), `WIDTH.md`. Web search is allowed; phrase queries as pure mathematics or
author names (e.g. "T-functions Klimov Shamir", "Lipmaa Moriai signed difference", "toy version ARX
word size scaling"), never with application or product names. Interpreter:
`/home/sdancer/neo/.venv/bin/python`. Commit as you go. Deliverables: `DERIVATION.md`, `checks.py`,
`results/checks.json`. Budget: 60 minutes. Nothing longer than ~5 s in the foreground.

## Object
The Davies–Meyer ARX compression at word width `u` (`arxw.ARX(u, scale)`, rotations scaled as in
WIDTH.md) with the block `B = t ‖ C` (8 free words `t`, 8 public words `C`), from a fixed public
state `S1`. `F_R(t) = compress(compress(S1, t‖C, R), PAD, R)`. The 32-bit object is the one of
interest; the small widths are where everything is enumerable. The question is which exact statements
about `F_R` at `u = 32` have exact analogues at every width, which change, and which have no analogue.

## Known at u = 32 (prove the width statement for each)
1. Rounds 0–7 form a bijection of the eight free words onto the state after round 7 (one word read per
   round, each round invertible in its message word); rounds 8–15 read only public words.
2. The schedule expansion starts at word 16: `w[16] = w[0] + σ0(w[1]) + w[9] + σ1(w[14])`; the first
   dependence of an expanded word on each free word; the first round at which every expanded word read
   depends on all eight free words.
3. Every output bit depends on every input bit at exactly R = 8 (unread `t_7` before 8).
4. The sign-bit law of rotation-XOR projections: `Σ(x ⊕ δ) − Σ(x) = Σ_{i ∈ supp(Σδ)} (1 − 2Σ(x)_i) 2^i`
   with independent fair sign bits; the projection sets of the top bit are {6,20,25} and {9,18,29}.
5. The two-active-round law: support 256 for a top-bit flip of the penultimate word.

## Tasks
1. For each of 1–5: the exact statement at general `u` and `scale ∈ {floor, round}`, proved; the set of
   `(u, scale)` where the u = 32 form holds verbatim; the set where it changes and how (e.g.
   projection sets that overlap, rotations that degenerate to the identity under `floor`, the top bit
   landing on itself). Verify each by exhaustive enumeration at `u = 3, 4` (`checks.py`).
2. **Carry-free structure across widths.** At u = 32 the top bit is carry-free in additions; at
   width u the top bit `u−1` plays the same role. Derive the exact condition on `(δ, u)` under which
   the signed offset of `Σ(x ⊕ δ)` has maximal support `|supp(Σδ)|` (no coincidences between sign
   bits) and the condition under which the two-round output support is exactly
   `2^(|P₁| + |P₀| + 2)`. Tabulate for `u = 3..12` which bits `b` are "carry-free like the top bit at
   32" and which are not.
3. **What width scaling preserves.** State and prove: (i) the bijection statement is width-invariant;
   (ii) the schedule geometry (which round reads which free words) is width-invariant; (iii) the
   number of distinct projection positions is NOT width-invariant and give the classification; (iv)
   any width-invariant quantity `Q(u)` of the exact laws that does not shrink as `2^(−c·u)` with
   `c ≥ 1` is a candidate for a width-32 structure — define "shrinks" precisely for a sequence of
   distributions (in terms of total variation from uniform, `P₂`, and top-1 mass) and prove the
   equivalence you use.
4. **A criterion for extrapolation.** Given exact tables at `u = 3..6`, state a test that a property
   measured there is the same property as at `u = 32` (and not a small-width artefact), in terms of
   the projection sets and the carry-chain law. Apply it to the two-active-round law and to the
   one-active-round law; say which properties in a table of (u, r) → top-1 mass could NOT be
   extrapolated and why.

Label every statement exact / checked-exhaustively / proved. No application or product names.
