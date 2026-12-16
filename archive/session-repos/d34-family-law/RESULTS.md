# Numerical results

The initial state is uniform on all eight words. The main tables use
Ω = 0. The first-step **pair** probabilities and support sizes apply
to any Ω. The XOR modes and later tables use the stated offset.
All exact probabilities below are rounded for display. [results.json](results.json)
stores integer counts and denominators. See [REPORT.md](REPORT.md) for proofs.

## One step, exact

Each top column gives cumulative probability, including ties up to the
specified number of entries. The first pair determines the full vector.

| n | b | Support | Peak | Top 4 | Top 16 | Top 64 |
|--:|--:|--:|--:|--:|--:|--:|
| 6 | 0 | 4096 | 0.006968304515 | 0.02769339085 | 0.1066532135 | 0.3701176643 |
| 6 | 5 | 32 | 0.03125 | 0.125 | 0.5 | 1 |
| 8 | 0 | 65536 | 0.002702063255 | 0.01080825302 | 0.04290649504 | 0.1522969771 |
| 8 | 7 | 128 | 0.0078125 | 0.03125 | 0.125 | 0.5 |
| 10 | 0 | 1048576 | 0.02478459486 | 0.09911444813 | 0.297672909 | 0.5347605555 |
| 10 | 9 | 32 | 0.03125 | 0.125 | 0.5 | 1 |
| 32 | 0 | 18446744073709551616 | 0.001075269034 | 0.004301076134 | 0.01720430454 | 0.06881721815 |
| 32 | 31 | 256 | 0.00390625 | 0.015625 | 0.0625 | 0.25 |

| n | b | One pair mode (A,E), decimal | One XOR mode, hex | XOR peak | Number of XOR modes | Top 65,536 pairs |
|--:|--:|:--|--:|--:|--:|--:|
| 6 | 0 | (17, 29) | `34` | 0.0746560096741 | 1 | 1 |
| 6 | 5 | (23, 17) | `6` | 0.125 | 8 | 1 |
| 8 | 0 | (216, 164) | `cc` | 0.035831333138 | 1 | 1 |
| 8 | 7 | (104, 78) | `22` | 0.0625 | 12 | 1 |
| 10 | 0 | (688, 560) | `80` | 0.167356806352 | 1 | 0.997951591521 |
| 10 | 9 | (328, 264) | `40` | 0.25 | 4 | 1 |
| 32 | 0 | (1142422400, 69205888) | `40080400` | 0.0333333333347 | 1 | 0.631968916882 |
| 32 | 31 | (569114048, 32505792) | `2003fe00` | 0.0625 | 16 | 1 |

For n = 32 and b = 31, the 16 tied XOR modes at Ω = 0 are the four
values `2003fe00`, `20040200`, `201bfe00`, `201c0200` with the top two
bits set arbitrarily. For b = 0 the unique mode is `40080400`.
Lemma 5 covers other offsets.

## Two steps, exact at reduced widths

The new pair is (A₂,E₂). The full vector also carries (A₁,E₁).

### New pair

| n | b | Support | Peak | Top 4 | Top 16 | Top 64 |
|--:|--:|--:|--:|--:|--:|--:|
| 6 | 0 | 4096 | 0.0005493829394 | 0.002149332788 | 0.008201125694 | 0.03137953215 |
| 6 | 5 | 4096 | 0.0005459748209 | 0.002183899283 | 0.008726835251 | 0.03296661377 |
| 8 | 0 | 65536 | 3.83145974e-05 | 0.0001509254786 | 0.0005751212226 | 0.002138459172 |
| 8 | 7 | 65536 | 0.0001064762473 | 0.0004259049892 | 0.001703619957 | 0.00625705719 |
| 10 | 0 | 1048576 | 6.768911823e-05 | 0.0002706358768 | 0.001039046291 | 0.00376942 |
| 10 | 9 | 339968 | 0.0001592338085 | 0.0006369352341 | 0.002547740936 | 0.009764105082 |

### Full vector

| n | b | Support | Peak | Top 4 | Top 16 | Top 64 |
|--:|--:|--:|--:|--:|--:|--:|
| 6 | 0 | 16474752 | 2.244407369e-05 | 8.977629477e-05 | 0.0003576493473 | 0.00133099423 |
| 6 | 5 | 131072 | 3.196299076e-05 | 0.000127851963 | 0.0005114078522 | 0.001993745565 |
| 8 | 0 | 4172306448 | 2.811212996e-06 | 1.109828004e-05 | 4.295204688e-05 | 0.0001499601867 |
| 8 | 7 | 6651904 | 1.18650496e-05 | 4.74601984e-05 | 0.0001898407936 | 0.0007051229477 |
| 10 | 0 | 978705335936 | 2.793957543e-05 | 0.0001117524138 | 0.0004361136948 | 0.001697943081 |
| 10 | 9 | 2719744 | 4.427414387e-05 | 0.0001770965755 | 0.000708386302 | 0.002817213535 |

### Exact 32-bit support results at Ω = 0

Corollary 7.1 constructs outputs directly. These results hold independently
of the observed sample sizes.

| b | New pair support | Full vector support |
|--:|--:|--:|
| 0 | Exactly 2^64 | At least 2^95 |
| 31 | At least 2^50 | At least 2^58 |

## Exhaustive checks

The reference self-test passed before analysis. The width-dependent step
also matched seven successive reference steps at 32 bits. The exhaustive
comparison used Ω = 17, with the six-word counts formed by the Cartesian
product in Lemma 11. Equality of the two factor histograms tests the
entire table at every offset by translation. All bit positions passed.

| Width | Tuples per bit position | Bit positions | Mismatched joint bins |
|--:|--:|:--|--:|
| 6 | 2^36 | 0–5 | 0 |
| 7 | 2^42 | 0–6 | 0 |
| 8 | 2^48 | 0–7 | 0 |
| 9 | 2^54 | 0–8 | 0 |
| 10 | 2^60 | 0–9 | 0 |
| 11 | 2^66 | 0–10 | 0 |
| 12 | 2^72 | 0–11 | 0 |

Through width 10, the checks also explicitly materialized the joint
matrix, sorted its leading 64 counts and compared all XOR mode ties.
The independent two-step integer counter agreed with the faster method
on support and all four top sums for both the pair and vector at widths
2 and 3, all positions, Ω = 0 and 3.

## 32-bit sampling

The same 2,097,152 independent base-state draws were used at both bit
positions, with generator seed 20261216, zero block words, and the first
seven constants from the reference. No fresh state was drawn between
steps. Each row below counts hits on a fixed exact first-step list.
SE denotes the binomial standard error of the sample proportion.

| b | List size | Exact | Hits | Sample | SE | Error in SE |
|--:|--:|--:|--:|--:|--:|--:|
| 0 | 1 | 0.001075269034 | 2346 | 0.001118659973 | 2.2631e-05 | +1.917 |
| 0 | 4 | 0.004301076134 | 9118 | 0.004347801208 | 4.519e-05 | +1.034 |
| 0 | 16 | 0.01720430454 | 36202 | 0.0172624588 | 8.9792e-05 | +0.648 |
| 0 | 64 | 0.06881721815 | 144017 | 0.06867265701 | 0.0001748 | -0.827 |
| 0 | 65536 | 0.6319689169 | 1324928 | 0.6317749023 | 0.00033302 | -0.583 |
| 31 | 1 | 0.00390625 | 8198 | 0.003909111023 | 4.3074e-05 | +0.066 |
| 31 | 4 | 0.015625 | 32763 | 0.01562261581 | 8.564e-05 | -0.028 |
| 31 | 16 | 0.0625 | 131384 | 0.06264877319 | 0.00016715 | +0.890 |
| 31 | 64 | 0.25 | 525070 | 0.2503728867 | 0.00029901 | +1.247 |
| 31 | 65536 | 1 | 2097152 | 1 | 0 | exact |

All nonconstant checks were within two standard errors.

### Second-step and later observations

These are sample counts. Divide hits by 2,097,152 for empirical top
masses. Distinct counts lower-bound population support. The top bins
are selected in the sample, so their frequencies can substantially
overstate population peaks.

| Quantity | b | Distinct | Peak hits | Top 4 hits | Top 16 hits | Top 64 hits | Top 65,536 hits |
|:--|--:|--:|--:|--:|--:|--:|--:|
| New pair at step 2 | 0 | 2097152 | 1 | 4 | 16 | 64 | 65536 |
| Full vector, each D = 1–6 | 0 | 2097152 | 1 | 4 | 16 | 64 | 65536 |
| New pair at step 2 | 31 | 2097140 | 2 | 8 | 28 | 76 | 65548 |
| Full vector, each D = 1–6 | 31 | 2097152 | 1 | 4 | 16 | 64 | 65536 |

Upper bounds for **population** top masses from the sample, with
per-entry failure probability at most 10⁻⁶ under the sampling model,
follow from the lower-tail inversion in the report. The exact support results above come from the construction alone.

| Quantity | b | Peak | Top 4 | Top 16 | Top 64 | Top 65,536 |
|:--|--:|--:|--:|--:|--:|--:|
| New pair at step 2 | 0 | 1.41131e-05 | 1.67734e-05 | 2.62138e-05 | 5.82118e-05 | 0.0318982869 |
| Full vector, each D = 1–6 | 0 | 1.41131e-05 | 1.67734e-05 | 2.62138e-05 | 5.82118e-05 | 0.0318982869 |
| New pair at step 2 | 31 | 1.50224e-05 | 2.00803e-05 | 3.47484e-05 | 6.56501e-05 | 0.0319040677 |
| Full vector, each D = 1–6 | 31 | 1.41131e-05 | 1.67734e-05 | 2.62138e-05 | 5.82118e-05 | 0.0318982869 |

## 32-bit list horizon, exact certificate at Ω = 0

D counts further steps after the one with the public offset. The
bounds here are deterministic and rounded upward. The complete integer
certificates appear under `horizon` in the JSON.

| b | Best mass at D = 0 | Upper bound for D = 1, 2, 3 | Last depth before first failure |
|--:|--:|--:|--:|
| 0 | 0.631968916882 | 0.421956140 | 0 |
| 31 | 1 | 0.186225243 | 0 |

There is no universal last successful depth. Equal later steps can
repeat a permutation and return to the initial successful law infinitely
often. Results for D = 4–6 above concern just the sampled public sequence.

## Uniform candidate masks, exact

For a row with G good masks out of M = 4,294,967,296, the exact probability
of a success in q draws is **1 − ((M − G)/M)^q**. The mean waiting time
is exactly M/G.

| Weight limit | G | M − G | Mean draws, rounded |
|--:|--:|--:|--:|
| 0 | 1 | 4294967295 | 4,294,967,296.000 |
| 1 | 33 | 4294967263 | 130,150,524.121 |
| 2 | 529 | 4294966767 | 8,119,030.805 |
| 4 | 41449 | 4294925847 | 103,620.529 |

For any positive q the probabilities that at least one candidate meets
the **joint peak** threshold are as follows.

| b | At least 2⁻⁴ | At least 2⁻⁸ |
|--:|--:|--:|
| 0 | 0 | 0 |
| 31 | 0 | 1 |

## Reproduction

Run these commands from the repository root. The second command
regenerates `results.json` and checks the integer and sampled calculations.

```sh
/home/sdancer/neo/.venv/bin/python arxref.py
/home/sdancer/neo/.venv/bin/python -B family.py
```
