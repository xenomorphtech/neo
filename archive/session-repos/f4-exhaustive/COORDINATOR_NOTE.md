# Coordinator note: the u = 3 full-round tables are the occupancy law of a random Davies–Meyer composition

The session's pipeline was OOM-killed at u = 4, R = 64 (three 2^32-entry histograms ≈ 40 GB); the
coordinator ran the remaining steps (`finish.py`: u = 5 sampled, aggregates, render; the reference
check needs one 16 GB histogram and is pending). `exhaustive.py` render was made tolerant of the
missing u = 4 / R = 64 row.

**Reading of the R = 64 row (exact, all 2^24 secrets).** Output support 6 275 084 / 2^24 = 0.37402,
max load 28, P₂ = 4.003 × uniform, entropy deficit 1.73 bits; the pair-offset law has the same
numbers (support 6 275 062, 0 equal outputs). These equal the occupancy law of the random model for
this shape — the first block is a bijection of the secret, blocks 2–4 are three Davies–Meyer maps
`z ↦ π(z) + z` with permutation cores:

| statistic | random 3-fold DM composition (simulated, N = 2^22; closed form where known) | u = 3, R = 64 (exact, N = 2^24) |
|---|---|---|
| support ratio | 0.3739 (1 − e^(−(1 − e^(−(1 − e⁻¹)))) = 0.37408) | 0.37402 |
| max load | 28 | 28 |
| P₂ / uniform | 4.004 | 4.003 |
| entropy deficit | 1.73 bits | 1.73 bits |

(The session's REPORT sentence "the output law is not uniform" is true of any non-injective map; the
content is that it is *exactly as non-uniform as the random model*.) The "TV from uniform" column
(0.47–0.63) is the plug-in floor of a sparse occupancy histogram, not a deviation.

**Reduced rows reproduce §22 exactly:** R = 6 → support 16, R = 7 → 704, R = 8 → 30 202 = the two-,
three-, four-active-round laws at u = 3 (index byte enters with R − 4 active rounds); from R ≈ 16–24
the occupancy law saturates.

Simulation (numpy): `y = arange(N); for _ in range(3): y = (perm[y] + y) % N` — note `perm[y]`
(lookup by value); `perm + y` is a different, wrong map.

**Addendum — u = 4, R = 64 completed** (the session's surviving suite job, under a 16 GB scope, all
2^32 secrets, 599 s): offset support 1 606 708 339 / 2^32 = **0.37409** (prediction 0.37408), max
load 34, P₂ = **4.000 ×** uniform (simulation 4.004), entropy deficit 1.725 bits (u = 3: 1.726), 0
equal outputs; output law the same. Independent-table reference: support ratio 0.6321 (= 1 − e⁻¹,
one random map), P₂ 2.000 × — exactly the single-map values. The width-independent formula now fits
two exhaustive widths to four digits. The earlier "OOM" was the 3 × 16 GB histogram layout of the
first pipeline; the session's later run fits under 16 GB.
