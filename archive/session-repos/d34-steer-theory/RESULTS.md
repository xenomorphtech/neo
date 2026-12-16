# Reproduction and coverage

Run from the repository root with assertions enabled. The transcript
below uses the requested interpreter. The reference self-test also
passed before any edits. Initially the standalone addition checker raised
`UnboundLocalError` on `checked`. The transcript uses the repaired
counter initialization. The function `lm_weight` is unchanged.

## Interpretation

- **Proved by finite witnesses at 32 bits.** For each of 32 positions
  and 53 round counts, each of eight coordinates differs between at
  least two of the three specified states with a common fixed base
  block. All prefixes are cross-checked against scalar and array code.
  The local step shares the constants and schedule with the reference.
- **Exhaustive over the stated domains.** The support check propagates
  all allowed equality patterns in a relaxation, testing the terminal
  input separately. The printed counts are reachable patterns after each
  step before requiring agreement. The relaxation's acceptance at eight
  steps gives no existence result. The carry check uses every six-bit
  input. At each reduced width the shift slice enumerates h, w and i,
  with the other words derived in `check_step`. The terminal check
  exhausts Δd, Δh, Δw for each i given the six equal words. Input
  masks use every word and position. The two marginal checks separately
  enumerate every triple (a,b,c) and (e,f,g) for each i, comparing
  direct Boolean evaluation with the submask sums. No full eight-word
  state enumeration is claimed.
- **Addition counts.** For each selected input mask pair, every operand
  pair and output mask is tested. All input masks are used at widths
  1…5. The standalone checker uses strides (3,5) and (5,7) at 6 and 7.
  The width checker uses equal strides 3,5,9 at widths 6,7,8. The
  histogram key None counts impossible triples.
- **Exhaustive on relevant bits at 32 bits.** The high-bit check covers
  all 28 run masks with starting position ≥ 25. The top-bit law uses
  seven relevant rotation-input bits and two Boolean-input bits for each
  marginal. The padding check uses one payload per allowed length.
- **Sampled at 32 bits.** Seed 145 gives eight state and block pairs
  per bit position. The round-nine law and its shifted coordinates at
  round ten are compared with the scalar reference. These trials test
  identities without estimating rare probabilities. The checks use
  fewer than 2^20 full-width evaluations including the self-test.

## Captured output

```text
$ /home/sdancer/neo/.venv/bin/python -B arxref.py
arxref.self_test: all assertions passed
$ /home/sdancer/neo/.venv/bin/python -B lmrule.py
n=1: 8 (a,b,g) triples checked, mismatches=0, weight histogram={0: 4, None: 4}
n=2: 64 (a,b,g) triples checked, mismatches=0, weight histogram={0: 4, None: 36, 1: 24}
n=3: 512 (a,b,g) triples checked, mismatches=0, weight histogram={0: 4, None: 316, 1: 48, 2: 144}
n=4: 4096 (a,b,g) triples checked, mismatches=0, weight histogram={0: 4, None: 2724, 1: 72, 2: 432, 3: 864}
n=5: 32768 (a,b,g) triples checked, mismatches=0, weight histogram={0: 4, None: 23164, 1: 96, 2: 864, 3: 3456, 4: 5184}
n=6: 18304 (a,b,g) triples checked, mismatches=0, weight histogram={0: 1, None: 13702, 3: 623, 2: 106, 4: 1743, 5: 2118, 1: 11}
n=7: 63232 (a,b,g) triples checked, mismatches=0, weight histogram={0: 1, None: 49256, 3: 551, 4: 2277, 5: 5488, 6: 5572, 2: 81, 1: 6}
RULE OK
$ /home/sdancer/neo/.venv/bin/python -B width_check.py
Q3 relaxed support counts R=1..8 [4, 16, 64, 248, 252, 254, 255, 256] first allowed terminal input at R=8
Local carry and AND identities: all 64 bit tuples passed
n=4 shift slice=1024, terminal triples=4096, input masks=64 passed
n=4 two marginal tables, each 16384 triples, support sizes by bit [(16, 16), (8, 16), (4, 12), (2, 8)]
n=4: 4096 (a,b,g) triples checked, mismatches=0, weight histogram={0: 4, None: 2724, 1: 72, 2: 432, 3: 864}
n=5 shift slice=5120, terminal triples=32768, input masks=160 passed
n=5 two marginal tables, each 163840 triples, support sizes by bit [(32, 32), (20, 16), (10, 8), (8, 4), (4, 2)]
n=5: 32768 (a,b,g) triples checked, mismatches=0, weight histogram={0: 4, None: 23164, 1: 96, 2: 864, 3: 3456, 4: 5184}
n=6 shift slice=24576, terminal triples=262144, input masks=384 passed
n=6 two marginal tables, each 1572864 triples, support sizes by bit [(64, 64), (62, 64), (56, 48), (30, 24), (32, 12), (8, 4)]
n=6: 30976 (a,b,g) triples checked, mismatches=0, weight histogram={0: 1, None: 23127, 2: 156, 3: 1107, 4: 2835, 5: 3726, 1: 24}
n=7 shift slice=114688, terminal triples=2097152, input masks=896 passed
n=7 two marginal tables, each 14680064 triples, support sizes by bit [(128, 128), (128, 127), (96, 95), (96, 47), (48, 23), (22, 11), (8, 4)]
n=7: 86528 (a,b,g) triples checked, mismatches=0, weight histogram={0: 1, None: 67292, 3: 730, 2: 91, 4: 3099, 5: 7883, 6: 7422, 1: 10}
n=8 shift slice=524288, terminal triples=16777216, input masks=2048 passed
n=8 two marginal tables, each 134217728 triples, support sizes by bit [(256, 256), (166, 256), (136, 256), (137, 224), (108, 192), (60, 136), (40, 64), (16, 8)]
n=8: 215296 (a,b,g) triples checked, mismatches=0, weight histogram={0: 1, None: 173991, 4: 2190, 2: 43, 3: 416, 5: 8718, 6: 16718, 7: 13212, 1: 7}
n=32 local/scalar/vector prefixes agree: 6336 state/block/prefix triples
R=12..64 nonconstant coordinates witnessed: 13568 of 13568
n=32 sampled word-8 changes: 256 block pairs at R=9 and R=10 passed
n=32 all 28 high-bit run masks passed for both rotation sums
n=32 top bit: 512 relevant assignments per marginal, 256 equal-mass pairs
Padding: all 56 lengths passed for payloads bytes(range(length))
All assertions passed
```
