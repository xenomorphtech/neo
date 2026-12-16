# Measurement task: provable algebraic-degree bounds for an ARX map on a fixed layout

You are an algebraist with SAT/MILP tooling experience. Work only inside this git repository; read
only `arx.py`. Do NOT use web search. Use `/home/sdancer/neo/.venv/bin/python` (numpy, z3, scipy;
`python-sat` may already be installed — check `import pysat`; if not, do not install, use z3).
Commit as you go. Deliverables: `division.py`, `run.py`, `RESULTS.md`, `REPORT.md`. Budget: 45 minutes.

## Object

`arx.F(x, R)`: `(Z/2^32)^8 → (Z/2^32)^8`, 256 input bits, R rounds per block, two blocks
(R = 64 full). Treat each output bit as a Boolean function of the 256 input bits. Goal: a *provable*
upper bound on its algebraic degree over GF(2), per R, using bit-level division property / monomial
prediction for ARX: modular addition propagates division-property vectors through the carry chain
(known rules: for a + b the output bit vectors are componentwise ORs plus the carry structure;
`Ch`, `Maj` are degree-2 gates; `Σ`, `σ` are linear). Validate every rule exhaustively at word width 4
(all 2^16 input pairs) against the true ANF degree computed by Möbius transform.

## Tasks

1. Toy validation: word width 4, state 8×4 = 32 bits, R = 1..4: compute the exact degree of each
   output bit by Möbius transform over all 2^32 inputs is too expensive — instead compute it over
   random 2^16 sub-cubes? No: use the division-property model to produce a bound, then verify the
   bound is ≥ the degree measured on the *full* truth table at width 3 (8×3 = 24 bits, 2^24 rows)
   for R = 1..3. Report bound vs true degree per output bit.
2. Word-level (coarse) model at full width: degree bound per R for R = 1..16, each output bit;
   the first R at which every output bit's bound reaches 255 (the random-function value).
3. Bit-level refinement for R = 1..8 if the solver permits; the same table.
4. Compare with the measured cube-tester floor of the previous phase (full degree measured from
   R = 8): a certified bound still below 255 at R ≥ 8 would be a statement no black-box test can
   make; report whether one exists.
5. Derive the integral/zero-sum property the bound implies (cube dimension = bound + 1), and verify
   it empirically at the R where predicted (sum over a (bound+1)-dimensional cube is constant) and
   not beyond.

Label every number exact / certified-bound / heuristic. No external product or protocol names.
