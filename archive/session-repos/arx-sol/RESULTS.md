# ARX measurement results

The run used seed `20261216` and one CPU. All sample counts are per round unless specified. Words and bits are numbered from zero, with bit zero least significant. Run `/home/sdancer/neo/.venv/bin/python -B run.py` to regenerate the default tables. Sample-derived values are deterministic for a given seed. Times and peak memory are measurements of this execution.

## M1 — Affinity

Each bit was tested on 16,384 random triples in 64-lane bit slices. Constant candidates are included among affine candidates. Sample survivors give upper bounds. The early constant and translated words supply exact proofs for their surviving bits. A failed test supplies an exact witness of non-affinity or non-constancy.

First tested R with zero candidates in both columns **3**.

| R | Affine candidates | Constant candidates | Status | Time (s) |
| --- | --- | --- | --- | --- |
| 1 | 136 | 128 | exact | 0.025 |
| 2 | 6 | 0 | exact | 0.027 |
| 3 | 0 | 0 | exact | 0.030 |
| 4 | 0 | 0 | exact | 0.031 |
| 5 | 0 | 0 | exact | 0.034 |
| 6 | 0 | 0 | exact | 0.036 |
| 7 | 0 | 0 | exact | 0.039 |
| 8 | 0 | 0 | exact | 0.042 |
| 9 | 0 | 0 | exact | 0.045 |
| 10 | 0 | 0 | exact | 0.047 |
| 11 | 0 | 0 | exact | 0.050 |
| 12 | 0 | 0 | exact | 0.057 |
| 13 | 0 | 0 | exact | 0.059 |
| 14 | 0 | 0 | exact | 0.067 |
| 15 | 0 | 0 | exact | 0.067 |
| 16 | 0 | 0 | exact | 0.069 |
| 20 | 0 | 0 | exact | 0.085 |
| 24 | 0 | 0 | exact | 0.103 |

## M2 — Word dependency

Each input word was independently resampled in 4,096 pairs. Each output-word column represents 32 rows of the dependency matrix, in increasing bit order. A hex byte gives the input words witnessed to affect that bit. Its least significant bit corresponds to input word zero. A suffix such as `×32` repeats the preceding byte. Ones are exact witnesses. Zeros mean the experiment found no witness.

First tested R with all dependencies witnessed **8**.

| R | Witnessed / 2,048 | Out 0 | Out 1 | Out 2 | Out 3 | Out 4 | Out 5 | Out 6 | Out 7 | Time (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 128 | `01×32` | `01×32` | `00×32` | `00×32` | `01×32` | `01×32` | `00×32` | `00×32` | 0.001 |
| 2 | 448 | `03×32` | `03×32` | `03×32` | `01×32` | `03×32` | `03×32` | `03×32` | `01×32` | 0.002 |
| 3 | 768 | `07×32` | `07×32` | `07×32` | `07×32` | `07×32` | `07×32` | `07×32` | `07×32` | 0.002 |
| 4 | 1024 | `0f×32` | `0f×32` | `0f×32` | `0f×32` | `0f×32` | `0f×32` | `0f×32` | `0f×32` | 0.003 |
| 5 | 1280 | `1f×32` | `1f×32` | `1f×32` | `1f×32` | `1f×32` | `1f×32` | `1f×32` | `1f×32` | 0.003 |
| 6 | 1536 | `3f×32` | `3f×32` | `3f×32` | `3f×32` | `3f×32` | `3f×32` | `3f×32` | `3f×32` | 0.004 |
| 7 | 1792 | `7f×32` | `7f×32` | `7f×32` | `7f×32` | `7f×32` | `7f×32` | `7f×32` | `7f×32` | 0.004 |
| 8 | 2048 | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | 0.005 |
| 9 | 2048 | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | 0.006 |
| 10 | 2048 | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | 0.006 |
| 11 | 2048 | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | 0.007 |
| 12 | 2048 | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | 0.007 |
| 13 | 2048 | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | 0.008 |
| 14 | 2048 | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | 0.009 |
| 15 | 2048 | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | 0.009 |
| 16 | 2048 | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | 0.010 |
| 20 | 2048 | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | 0.012 |
| 24 | 2048 | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | `ff×32` | 0.015 |

## M3 — Output-difference weight

Each of the 256 one-bit input differences was tested at 4,096 random starts, then refined from its best start by steepest descent over all 256 one-bit moves until no strict improvement or a zero weight. Both summaries are min / median / max across the 256 differences and are componentwise upper bounds on the corresponding true summaries. The improved column is an exact count of improvements made by this search.

| R | Random upper bounds | Refined upper bounds | Improved | Time (s) |
| --- | --- | --- | --- | --- |
| 1 | 0 / 0 / 15 | 0 / 0 / 15 | 6 | 0.017 |
| 2 | 0 / 0 / 68 | 0 / 0 / 68 | 15 | 0.030 |
| 3 | 0 / 0 / 103 | 0 / 0 / 103 | 24 | 0.045 |
| 4 | 0 / 39 / 103 | 0 / 39 / 102 | 10 | 0.059 |
| 5 | 0 / 97 / 104 | 0 / 96 / 104 | 7 | 0.073 |
| 6 | 0 / 98 / 104 | 0 / 98 / 104 | 5 | 0.092 |
| 7 | 0 / 99 / 105 | 0 / 99 / 105 | 11 | 0.102 |
| 8 | 87 / 99 / 104 | 87 / 99 / 104 | 6 | 0.118 |
| 9 | 85 / 99 / 103 | 85 / 99 / 103 | 7 | 0.135 |
| 10 | 91 / 99 / 104 | 91 / 99 / 104 | 13 | 0.143 |
| 11 | 90 / 99 / 104 | 90 / 99 / 104 | 19 | 0.163 |
| 12 | 92 / 99 / 104 | 92 / 99 / 104 | 9 | 0.179 |
| 13 | 88 / 99 / 104 | 88 / 99 / 104 | 16 | 0.193 |
| 14 | 90 / 99 / 103 | 90 / 99 / 103 | 12 | 0.214 |
| 15 | 88 / 99 / 104 | 88 / 99 / 104 | 18 | 0.228 |
| 16 | 90 / 100 / 104 | 90 / 99 / 104 | 13 | 0.254 |
| 20 | 85 / 100 / 105 | 85 / 99.5 / 105 | 10 | 0.295 |
| 24 | 91 / 100 / 105 | 91 / 100 / 105 | 17 | 0.380 |

## M4 — Linear masks

Each scan uses 1,048,576 inputs shared across 64 random nonzero 256-bit input masks. The Walsh–Hadamard transform enumerates all 255 nonzero output masks on bits 0–7 of output word 0. The eligible count excludes input masks using an unread word. The primary maximum is a selected sample estimate. Its estimated standard error is the sample standard deviation of 8 independent full scans with the same masks. The signed confirmation and its pointwise standard error use another 1,048,576 independent inputs. Input mask indices are zero-based.

The identical pooled scan on 32 synthetic uniform-output datasets gave mean maximum **0.00407356**, standard deviation **0.00022380** and range **0.00346184–0.00447655**. The null mean of the maxima taken one input mask at a time was **0.00298482**. The single-mask leading approximation is **0.00325217**. Scan setup took 6.079 s and calibration took 2.234 s. Per-round time includes all scans and confirmation.

| R | Primary max absolute correlation | Max SE | Input index / output hex | Eligible masks | Confirmation | Confirmation SE | Time (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.00355530 | 0.00032922 | `56:a4` | 0 | +0.00075340 | 0.00097656 | 0.830 |
| 2 | 0.00394440 | 0.00027786 | `31:ae` | 0 | +0.00000572 | 0.00097656 | 1.139 |
| 3 | 0.00424385 | 0.00024851 | `12:ef` | 0 | -0.00120163 | 0.00097656 | 1.427 |
| 4 | 0.00455666 | 0.00033198 | `44:db` | 0 | +0.00034523 | 0.00097656 | 1.698 |
| 5 | 0.00408554 | 0.00032868 | `46:09` | 0 | -0.00013924 | 0.00097656 | 1.951 |
| 6 | 0.00401306 | 0.00025314 | `38:80` | 0 | +0.00045776 | 0.00097656 | 2.152 |
| 7 | 0.00411034 | 0.00016565 | `35:48` | 0 | -0.00081825 | 0.00097656 | 2.416 |
| 8 | 0.00379944 | 0.00016448 | `61:51` | 64 | +0.00000954 | 0.00097656 | 2.660 |
| 9 | 0.00424767 | 0.00019782 | `14:28` | 64 | -0.00085258 | 0.00097656 | 2.931 |
| 10 | 0.00448799 | 0.00025190 | `56:44` | 64 | +0.00082779 | 0.00097656 | 3.193 |
| 11 | 0.00414276 | 0.00016376 | `40:f6` | 64 | +0.00045586 | 0.00097656 | 3.396 |
| 12 | 0.00411224 | 0.00023496 | `39:5a` | 64 | +0.00014687 | 0.00097656 | 3.722 |
| 13 | outside M4 range | — | — | — | — | — | — |
| 14 | outside M4 range | — | — | — | — | — | — |
| 15 | outside M4 range | — | — | — | — | — | — |
| 16 | outside M4 range | — | — | — | — | — | — |
| 20 | outside M4 range | — | — | — | — | — | — |
| 24 | outside M4 range | — | — | — | — | — | — |

## M5 — Boolean differential trails

The prefix beam keeps 64 paired candidates per injection word and tries 4 common values for each other free word. At injection it tries all 32 single-bit differences in that word. The search follows the first chain's round updates and generated words. Each winning prefix has an injected nonzero difference. The modeled score is a local lower-bound estimate in bits from independent gate probabilities. The schedule subtotal belongs to the winning prefix. The best found score upper-bounds the minimum of this score model. The certified lower bound applies to the negative log probability of the winning prefix with uniformly random base inputs and a fixed input difference. This bound uses only fresh input-word carries. Per-round times are incremental for a single prefix pass.

| R | Best modeled score | Modeled schedule subtotal | Certified lower bound | Input bit | Time (s) |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | 0 | 0 | 31 | 0.0014 |
| 2 | 0 | 0 | 0 | 63 | 0.0013 |
| 3 | 0 | 0 | 0 | 95 | 0.0015 |
| 4 | 0 | 0 | 0 | 127 | 0.0019 |
| 5 | 0 | 0 | 0 | 159 | 0.0020 |
| 6 | 0 | 0 | 0 | 191 | 0.0020 |
| 7 | 0 | 0 | 0 | 223 | 0.0021 |
| 8 | 0 | 0 | 0 | 255 | 0.0022 |
| 9 | 41 | 0 | 0 | 255 | 0.0012 |
| 10 | 144 | 0 | 0 | 255 | 0.0011 |
| 11 | 311 | 0 | 0 | 255 | 0.0011 |
| 12 | 504 | 0 | 0 | 255 | 0.0011 |
| 13 | 695 | 0 | 0 | 255 | 0.0011 |
| 14 | 900 | 0 | 0 | 255 | 0.0011 |
| 15 | 1103 | 0 | 0 | 255 | 0.0011 |
| 16 | 1302 | 0 | 0 | 255 | 0.0011 |
| 20 | 2098 | 0 | 0 | 255 | 0.0015 |
| 24 | 2957 | 25 | 0 | 255 | 0.0015 |

The complete prefix pass through R=24 took 0.035 s.

## Planted-variant detection

M1 entries give sampled affine / constant counts and candidate-mask differences. The schedule probes use the M2 witness rule with a specified input bit flip and report the OR of the observed differences at the first generated word. The M5 diagnostic gives the minimum local schedule score among those same pairs. The final M2 number is the count of full-output word dependencies witnessed at R=17. The reference and both schedule plants use the same operations through R=16, by construction.

| Plant | Detection metric | Expected R | Reference | Plant | Check |
| --- | --- | --- | --- | --- | --- |
| Linear `Ch = e ^ f ^ g` | M1 on full output | 1–2 | R1 136/128, R2 6/0, R3 0/0 | R1 132/128 (4 changed candidates), R2 5/0 (3 changed candidates), R3 0/0 (0 changed candidates) | Pass |
| Schedule `s0` rotations `(7, 7)` | M2 bit-flip probe at `w[16]` | 17 | `ffffc000`, score 7, M2 2048 | `00000000`, score 0, M2 2048 | Pass |
| XOR schedule | M2 bit-flip and M5 carry probes at `w[16]` | 17 | `00000fff`, score 3, M2 2048 | `00000001`, score 0, M2 2048 | Pass |

Planted controls took 0.197 s.

Elapsed wall time **40.001 s**. Peak resident memory **780.3 MiB**.
