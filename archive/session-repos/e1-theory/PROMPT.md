# Pure mathematics task: two inputs to a Davies–Meyer compression from one secret state differing in one block

You are a mathematician. Work only inside this git repository; read only files in it (`arx.py` is the
reference module; `bip-0327.mediawiki` is a specification whose algorithm at line 384 is the object of
Task 0). Do NOT use web search. Python (numpy/sympy) at `/home/sdancer/neo/.venv/bin/python`. Commit
as you go. Deliverable: `REPORT.md` with numbered lemmas and proofs, plus `checks.py` (exact
enumerations at small width) and `schedule_weight.py` (Task 1).

## Setting

`arx.py`: compression `compress(s, B, R) = rounds(s, B, R) + s` (Davies–Meyer feedforward, wordwise
mod 2^32) on a 256-bit state and 512-bit block, R rounds; message schedule `w[t] = w[t-16] + s0(w[t-15])
+ w[t-7] + s1(w[t-2])` with `s0, s1` XOR-linear in rotations/shifts plus the modular additions.

Object: two evaluations from the **same** state `S` (unknown, uniformly random) with blocks `B` and
`B' = B ⊕ ΔB`: `compress(S, B, R)` vs `compress(S, B', R)`. This is the geometry of the nonce hash of
the specification at line 384 (`k₁, k₂` are the outputs for two inputs identical except one final
byte `i−1 ∈ {0,1}`), and of any iterated hash processing a secret chaining value followed by a final
block.

## Task 0 — layout (exact, from line 384)

Parse `NonceGen`: inputs `rand (32) ‖ bytes(1,len pk) ‖ pk (33) ‖ bytes(1,len aggpk) ‖ aggpk (32)
‖ m_prefixed ‖ bytes(4,len extra_in) ‖ extra_in ‖ bytes(1, i−1)`, with `m_prefixed = bytes(2, ...)` or
`bytes(1,1) ‖ bytes(8,len m) ‖ m`. Give: total length L as a function of len(m), len(extra_in); the
block index and byte offset of the differing byte `i−1` for every residue class of L mod 64; which
blocks are fully shared by the two evaluations (hence identical chaining state at the start of the
first differing block); and which words of the differing block are attacker-influenced (through m and
extra_in) versus fixed (the `i−1` byte and the padding/length). State exactly what an external party
who chooses m and extra_in controls in the differing block.

## Task 1 — expanded-schedule offset weight (exact)

For a block offset `ΔB` supported on the free words (words 0–7 for a one-block message of 32 bytes
with padding in words 8–15; words 0–15 for a fully free block; a single bit `2^(8(3−p mod 4)·…)` at
byte position p for the spec's one-byte case), compute the expanded offset `ΔW_0..ΔW_63` (the XOR
difference of the schedule, which is linear in the `ΔB` words and nonlinear through the modular
additions — compute the *exact* XOR difference for a fixed base block or, where the base matters,
the XOR-linear image of ΔB in the schedule ignoring carries, stated as such). Deliver: the minimum
Hamming weight of `(ΔW_0..ΔW_63)` over all `ΔB` of the layout (a linear-code minimum-weight problem:
exact for low weights by enumeration/ISD-style search, otherwise bounds), the minimum for the
one-byte case at every byte position p ∈ {0..63}, and the minimum for the `ΔB` that are themselves
single words. `schedule_weight.py` must reproduce every number.

## Task 2 — probability of a prescribed modular output offset

Let `S` be uniform, `ΔB` fixed. For a prescribed signed modular output offset `Δ ∈ (Z/2^32)^8`,
give `p_Δ = Pr[compress(S,B,R) − compress(S,B',R) = Δ]` as a sum over intermediate offset paths, and
prove: (a) at R = 1 the output offset is a deterministic function of ΔB (no carry, since `S` cancels
in the feedforward: `compress(S,B,1) − compress(S,B',1) = rounds(S,B,1) − rounds(S,B',1)`; show which
words are exactly known and which depend on `S` through the two selectors); (b) at R = 2 which words
are still deterministic; (c) a rigorous lower bound on `−log₂ p_Δ` for R ≥ 3 via the counting of
Lipmaa–Moriai-type addition rules (state the rule, verify it exhaustively at width 4–7 in `checks.py`),
and the per-round cost of the two selectors for the offsets that reach them; (d) the first R at which
the bound exceeds 128 and 256. Label rigorous vs heuristic steps.

## Task 3 — independence statement and the comparison with HMAC

State precisely the assumption under which `compress(S,·,R)` for uniform `S` behaves as an
independent uniform function on each *distinct* block — the standard secret-prefix-MAC assumption —
and explain in what sense the two-evaluation setting (same S, related blocks) is a "related-message"
version of it, exactly parallel to HMAC-SHA-256's ipad/opad pair, whose two key blocks differ in
every byte (weight 8 per byte, 0x36 ⊕ 0x5c = 0x6a). Write the comparison as a lemma about the two
difference families (weights, positions), not as prose. State the reduction: "output difference
predictable with probability p for the spec's pair ⇒ the compression is not a PRF under
one-block related-message queries from a uniform state" with the exact quantitative link (advantage
≥ p − 2^-256).

## Style
Numbered lemmas with proofs; `checks.py` enumerates all states at word width 4 and all blocks at
width 3 to confirm every finite claim. No external product or protocol names except the attached
specification file.
