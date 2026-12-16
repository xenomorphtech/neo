# Measurement task: counting solutions of round-by-round modular equations for an ARX map

You are a numerical-software engineer. Work only inside this git repository; read only `arx.py`
(code and constants authoritative). Do NOT use web search. Use `/home/sdancer/neo/.venv/bin/python`
(numpy, z3 installed). Commit as you go. Deliverables: `paths.py`, `run.py`, `RESULTS.md`,
`REPORT.md`. Budget: 40 minutes single CPU.

## Object

`arx.py` defines a round chain on 8 words of 32 bits: per round, three modular additions
(mod 2^32), two bitwise selector functions `Ch`, `Maj`, and rotations. The two-block map
`F(x, R) = compress(compress(S1, x ‖ C, R), PAD, R)` has R rounds per block (R = 64 full).

Take two inputs `x` and `x'` that differ in exactly the last word `x_7` by a single-bit toggle
`2^b`. The last word is read at round 7. For a fixed base input the *modular offset* of that word
is exactly `+2^b` or `−2^b` (depending on bit b of the base), which is known.

## Task

Represent, for each round, the vector of 8 modular offsets (integers mod 2^32) of the state words.
For one round, given input offsets (Δa..Δh) and the message-word offset Δw, the output offsets are
determined except through the carries of the three additions and through the two selectors; a
"transition" is a choice of (Δe ↦ Δt1, Δa ↦ Δt2) that is consistent with the round equations for
at least one base state. Its solution count is the number of base states (for the fixed input
offsets) realising it.

1. Build the per-round transition table for input offsets of signed weight ≤ 2 (at most 2 nonzero
   words, each in {±2^b}) and message-word offset 0 (block 2 uses a constant PAD); for block 1
   rounds 7..R the message-word offset is ±2^b at round 7 and 0 afterwards until the schedule
   expansion (index 16) — list which rounds 16..63 get a nonzero message-word offset for the given
   single-bit toggle of x_7 (the schedule is XOR-linear in the block words, so these offsets are
   determined). Compute solution counts exactly by enumerating the relevant low bits when the
   offset is a single bit (exact formulas exist for a modular addition with single-bit offsets:
   the count is 2^32 / 2^k for a carry chain of length k); otherwise sample 2^14 base states.
2. Find the sequence of transitions from the fixed starting offset at round 7 of block 1 through
   the end of block 1 and all R rounds of block 2 that maximises the product of its solution
   fractions (beam search over states of signed weight ≤ 3), for R ∈ {8, 9, 10, 12, 14, 16, 20, 24}.
   Report −log₂ of that product per R and the signed-weight profile of the best sequence; verify
   with Z3 (bit-vectors, `Solver().set("timeout", 20000)`) that the best sequence is realised by at
   least one base input for R ≤ 12 (report timeouts as unknown).
3. Controls: a variant with `Ch` replaced by `e ^ f ^ g`, and one with both rotations of `S0` set
   to 2 — their best-sequence exponents must be strictly lower at every R (state the table).
4. For comparison, a sequence with fraction p is visible to paired statistics at N = 2^19 only if
   p ≥ 2^-18.4; give the first R at which the best exponent exceeds 18.4, 32, 64, 128.

Label every number exact / sampled / heuristic. No external product or protocol names.
