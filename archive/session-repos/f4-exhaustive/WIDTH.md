# Word-width conventions for `arxw.py` (authoritative; code beats prose)

`arxw.ARX(u, scale)` is the 32-bit reference `arx.py` at word width `u` (3..32). At `u = 32` it is
bit-identical to `arx.py` (`--selftest` checks this when `arx.py` is present).

## Rotation scaling
- `floor` (default): every rotation `r` becomes `floor(r*u/32)`, reduced mod `u`. Shifts `>>3`,
  `>>10` become `>>min(u-1, floor(r*u/32))`.
- `round`: `min(u-1, max(1, round(r*u/32)))` — never the identity, never 0.

Projection sets for the top bit (positions a top-bit flip lands on through `Σ1` / `Σ0`):

| u | floor: Σ1 / Σ0 | round: Σ1 / Σ0 |
|---|---|---|
| 3 | {0,1,2} / {0,1,2} | {0,1} / {0,1} |
| 4 | {0,2,3} / {1,2,3} | {0,2} / {0,1,2} |
| 5 | {1,3,4} / {1,2,4} | {0,2,3} / {1,2,3} |
| 6 | {1,3,4} / {1,3,5} | {0,3,4} / {1,3,4} |
| 8 | {1,5,6} / {2,4,7} | {1,4,5} / {1,4,6} |
| 32 | {6,20,25} / {9,18,29} | {6,20,25} / {9,18,29} |

Round constants, IV and the public state/block are the 32-bit values truncated to the low `u` bits.
The padding block is `[top] + [0]*14 + [32*u]` (a 4-word message).

## Object
Two evaluations from the SAME uniform state `S` with blocks `B` and `B' = B ⊕ ΔB`. The signed modular
output offset is `Δ = compress(S,B,R) − compress(S,B',R) ∈ (Z/2^u)^8` (word-wise mod `2^u`). The
feedforward cancels, so this is a property of `rounds`. "Active rounds" `r = R − j` where `j` is the
schedule word carrying `ΔB` (the difference is injected at round `j`; rounds `j..R−1` are active).
The base block used everywhere is the padding-shaped block `[0]*8 + [top] + [0]*6 + [32*u]`.

## Exact laws known at width 32 (fixtures.json holds the sampled counts; do not hand-type them)
- `r = 1`: `Δ = (T,0,0,0,T,0,0,0)`, `T = 2^(u−1)`, for every state (probability 1).
- `r = 2`, top-bit flip: support exactly 256, equiprobable. Mechanism: for an XOR of rotations
  `Σ(x) = rotr(x,r1)^rotr(x,r2)^rotr(x,r3)` and XOR change `δ`, the SIGNED offset
  `Σ(x⊕δ) − Σ(x) = Σ_{i ∈ supp(Σδ)} (1 − 2·Σ(x)_i)·2^i`; the sign bits are independent fair coins over
  uniform `x`. With `δ = T`: `Σ1` projects onto {25,20,6} (8 values), `Σ0` onto {29,18,9} (8 values);
  `Ch` adds a top bit with probability 1/2 (iff `f_31 ≠ g_31`), `Maj` likewise (iff `b_31 ≠ c_31`).
  Output word `a = t1+t2` carries 3+3+1 independent bits (the two selector top bits coincide mod 2^32)
  = 128 values; word `e = d+t1` carries 3+1 = 16 values; the joint support is 256.
- `r = 2` at other widths: the same construction with the projection sets of the table; support and
  equiprobability change when projections overlap (e.g. u = 3, floor).

## Exact enumeration
`u = 3`: all 2^24 states fit in memory. `u = 4`: 2^32 states in batches of 2^24 (about 5–10 minutes for
3 rounds with `compress_batch`). `u = 5`: 2^40 states — exhaustive only with class counting; otherwise
sample 2^26 states and calibrate against the exact `u ≤ 4` tables. For `r` active rounds the common
prefix before the injection round is a bijection of the uniform state, so start at the injection round
with a uniform state (saves `R − r` rounds).
