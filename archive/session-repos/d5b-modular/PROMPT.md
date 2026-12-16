# Measurement task: algebraic and statistical properties of a mod-2^32 ARX map over R = 1..32

You are a numerical-software engineer. Work only inside this git repository; read only files in
it (`arx.py` is the reference module; its code and constants are authoritative over any prose
here). Do NOT use web search. Use `/home/sdancer/neo/.venv/bin/python` (numpy, scipy, z3, sympy
installed); do not install anything; `cc`/`gcc` may exist (check; if so you may build a small
helper into the repo dir via ctypes). Commit as you go. Deliverables: `analyze.py`, `run.py`,
`RESULTS.md`, `REPORT.md`. Total runtime budget: 40 minutes on one CPU (bitsliced numpy, 64
inputs per uint64 word).

## Object

`arx.F(x, R)` is a map `(Z/2^32)^8 -> (Z/2^32)^8` (an add-rotate-xor round chain, see the module
docstring) with R rounds; R = 64 is the full map. Phase 1 classified its output *bits* as
GF(2)-affine functions of the input bits and found none beyond R = 3. That is the wrong algebra
for an add-rotate-xor map. Redo the classification over Z/2^32 and add the statistical
descriptions below, each compared against four modified variants of the map that serve as
controls with known structure (rule: a descriptor that does not separate a control from the
reference at a higher R than the GF(2) descriptor did (R = 3) is not an improvement — say so).

## Descriptors (per R in 1..32; if too slow at some R, skip it explicitly, never subsample silently)

 A1 (affine over Z/2^32). For each output word i: is `F(x)_i = c + Σ_j a_j x_j (mod 2^32)`?
     Decide exactly: solve for the 8 unknowns on 9 random inputs by Gaussian elimination with
     Hensel lifting on the odd part (if the system is singular, try another random input set,
     up to 3 times), then verify on 2^12 further inputs. Report per R the number of affine
     words and the first R with none. (Expected: words b and f at R = 1.)
 A2 (low-order bit structure). For each output word i and each bit position k: is bit k of
     `F(x)_i` an affine function of input bits? Three-point test on 2^12 random triples.
     Report the number of affine bits per R and compare with the GF(2) result.
 S1 (differences, mod-2^32 and signed). For each single-bit input change e_i (256 of them) and
     2^12 random x: the per-word modular difference `F(x⊕e_i)_i - F(x)_i mod 2^32`; report per R
     the minimum over samples of the max over words of the signed-bit weight, and the median.
     Compare with XOR weights.
 S2 (higher-order derivatives / sub-cube balance). For cube dimensions d = 4, 8, 12, 16 over the
     256 input bits (random index sets), for each output bit and for each output word's parity
     bit: (a) the balance `|Σ (-1)^f| / 2^d` of the sum over the cube, (b) the number of output
     bits whose cube sum is constant over 2^8 random bases, (c) whether the cube sum is affine in
     the non-cube bits (three-point test), (d) the largest d with a nonconstant cube sum.
     Report the first R at which every cube descriptor is indistinguishable from that of a uniform
     random table (calibrate on numpy uniform random outputs), per d.
 S3 (single-bit influence). For each input bit i and output bit b at R: the correlation
     `|P[f_b(x⊕e_i) = f_b(x)] - 1/2|` on 2^14 samples; report the number of input bits with
     correlation above the 99.9% quantile of the same statistic on uniform random outputs, per R.
 S4 (quadruple sums). For R ≤ 12: for 64 random pairs (α, β) of input changes, count 4-tuples
     x, x⊕α, x⊕β, x⊕α⊕β over 2^16 random bases whose four outputs XOR to zero; compare with the
     uniform-table expectation.

## Controls (mandatory)

V1: `Ch` replaced by `e ^ f ^ g`; V2: no message expansion (w[t] = w[t-16]); V3: the two rotation
constants of `s0` both set to 7; V4: round constants K removed. For each variant and descriptor:
the highest R at which the descriptor separates the variant from the reference (calibrated).
Produce the table descriptor × variant × max R separated.

## Output

`RESULTS.md`: tables per descriptor (rows = R), the control table, timings, memory.
`REPORT.md`: interpretation — on which algebra structure is visible, at which R each descriptor
loses power, and which numbers are exact, which statistical with calibration, which heuristic.
Deterministic seeds; everything reproducible by `run.py`. Treat everything as computation about
the given map; no external product, protocol or standard names.
