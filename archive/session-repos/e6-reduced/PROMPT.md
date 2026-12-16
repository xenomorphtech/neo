# Measurement task: structured input families through a reduced-round ARX map — first-R-null table

You are a numerical-software engineer. Work only inside this git repository; read only files in it
(`reduced_nonce.py` is a vectorised reduced-round implementation of the two-block map with its own
self-test against a reference; `arx.py` is the reference module). Do NOT use web search. Use
`/home/sdancer/neo/.venv/bin/python` (numpy, scipy). Commit as you go. Deliverables: `run.py`,
`RESULTS.md`, `REPORT.md`. Budget: 30 minutes single CPU.

## Object

`reduced_nonce.py` computes, vectorised, the two-block map `F(x, R)` (block 1: 8 free words ‖ 8
fixed public words; block 2: message ‖ padding) with R rounds per block, R = 64 full. Read its
docstring and self-test first; if the self-test fails, stop and report.

## Families (per signer = fixed secret `d` and fixed mask `h`; x = d ⊕ h fixed, message varies)
 F2: one base message of 32 bytes, all 256 single-bit flips, plus lengths 55/56/57/63/64/65 and extensions.
 F3: fixed message, counter in the mask input is NOT available in this model (mask fixed) — instead: fixed message, 2^12 random messages as the "random" control.
 F5: structured secrets: d = 1, weight-32 pattern, 2^128−1, n−1, one word; messages as F2.
 F6: pad-extension pairs: m and m ‖ pad(m) ‖ w for w of length 0, 3, 64.
For each family, 64 signers (F5: one per structured key), N = 2^16 rows per (family, R).

## Tests (same statistics as the phase-1 battery, all with synthetic-null calibration at 8 seeds)
 bit bias (max |z|, χ²), byte χ², rand×t bit-pair max |z|, serial χ² on rand_i ⊕ rand_{i+1},
 stuck bits (min minority), and the within-group statistics of the previous phase: XOR and modular
 difference of k between rows sharing a signer, Fourier bias over Z_n of k_i − k_j (max over
 α ≤ 64), byte Walsh scan of rand vs message bytes. Report per (family, R): the flagged statistics.

## Output
`RESULTS.md`: table family × R ∈ {4, 5, 6, 7, 8, 9, 10, 12, 14, 16} × statistic → flagged or not,
with the first R per family at which nothing is flagged (the per-family floor). `REPORT.md`:
interpretation; which family's floor is lowest and why (schedule geometry: one message word per
round, free words consumed by round 7/15). No external product or protocol names.
