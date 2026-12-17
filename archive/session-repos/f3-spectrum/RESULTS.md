All M1 and M3 entries below are ratios to 1/√N; M2 entries are maximum absolute z-scores. The exact width-4 reference uses N=2^32, so magnitude one has ratio 65536; this is a reference scale and not uncertainty in an exhaustive result. The width-32 sample uses N=2^20 and magnitude one has ratio 1024. Raw moments and all individual multiplier/word/bit/parity entries are in the JSON files. Multiplier classes overlap; the random class contains up to sixteen reproducible distinct nonzero residues and can overlap another class. Values m=2^k±1 are reduced modulo 2ᵘ and zero is omitted; k ranges from 1 through u.

The experiment uses injection word 0 and r active rounds, with every within-word bit at width 4, and bits 31 and 1 at width 32. At width 32 both scaling rules coincide. See REPORT.md for the indexing ambiguity, deterministic maxima, corrected two-round law, and interpretation of the normalization.

| u | scaling | r | flip bit | moment / multiplier class | maximum ratio | (word, m or α) | M2 max abs z |
|---:|:---|---:|---:|:---|---:|:---|---:|
| 4 | floor | 1 | 0 | M1 / small | 65536 | (0, 2) | 65536 |
| 4 | floor | 1 | 0 | M1 / power_pm1 | 65536 | (0, 3) | 65536 |
| 4 | floor | 1 | 0 | M1 / random | 65536 | (0, 2) | 65536 |
| 4 | floor | 1 | 0 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 1 | 0 | GF(2) / weight 1 | 65536 | (0, 1) | — |
| 4 | floor | 1 | 0 | GF(2) / weight 2 | 65536 | (0, 3) | — |
| 4 | floor | 2 | 0 | M1 / small | 65536 | (1, 2) | 65536 |
| 4 | floor | 2 | 0 | M1 / power_pm1 | 65536 | (1, 3) | 65536 |
| 4 | floor | 2 | 0 | M1 / random | 65536 | (1, 2) | 65536 |
| 4 | floor | 2 | 0 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 2 | 0 | GF(2) / weight 1 | 65536 | (1, 1) | — |
| 4 | floor | 2 | 0 | GF(2) / weight 2 | 65536 | (1, 3) | — |
| 4 | floor | 3 | 0 | M1 / small | 65536 | (2, 2) | 65536 |
| 4 | floor | 3 | 0 | M1 / power_pm1 | 65536 | (2, 3) | 65536 |
| 4 | floor | 3 | 0 | M1 / random | 65536 | (2, 2) | 65536 |
| 4 | floor | 3 | 0 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 3 | 0 | GF(2) / weight 1 | 65536 | (2, 1) | — |
| 4 | floor | 3 | 0 | GF(2) / weight 2 | 65536 | (2, 3) | — |
| 4 | floor | 4 | 0 | M1 / small | 65536 | (3, 2) | 65536 |
| 4 | floor | 4 | 0 | M1 / power_pm1 | 65536 | (3, 3) | 65536 |
| 4 | floor | 4 | 0 | M1 / random | 65536 | (3, 2) | 65536 |
| 4 | floor | 4 | 0 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 4 | 0 | GF(2) / weight 1 | 65536 | (3, 1) | — |
| 4 | floor | 4 | 0 | GF(2) / weight 2 | 65536 | (3, 3) | — |
| 4 | floor | 5 | 0 | M1 / small | 18368.5 | (7, 1) | 65536 |
| 4 | floor | 5 | 0 | M1 / power_pm1 | 18368.5 | (7, 1) | 6656 |
| 4 | floor | 5 | 0 | M1 / random | 18368.5 | (7, 1) | 65536 |
| 4 | floor | 5 | 0 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 5 | 0 | GF(2) / weight 1 | 6656 | (7, 8) | — |
| 4 | floor | 5 | 0 | GF(2) / weight 2 | 25088 | (7, 12) | — |
| 4 | floor | 6 | 0 | M1 / small | 3745.5 | (7, 4) | 65536 |
| 4 | floor | 6 | 0 | M1 / power_pm1 | 1727.4 | (6, 7) | 5184 |
| 4 | floor | 6 | 0 | M1 / random | 3745.5 | (7, 4) | 65536 |
| 4 | floor | 6 | 0 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 6 | 0 | GF(2) / weight 1 | 1088 | (7, 2) | — |
| 4 | floor | 6 | 0 | GF(2) / weight 2 | 5184 | (7, 3) | — |
| 4 | floor | 1 | 1 | M1 / small | 65536 | (0, 1) | 65536 |
| 4 | floor | 1 | 1 | M1 / power_pm1 | 65536 | (0, 1) | 65536 |
| 4 | floor | 1 | 1 | M1 / random | 65536 | (0, 1) | 65536 |
| 4 | floor | 1 | 1 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 1 | 1 | GF(2) / weight 1 | 65536 | (0, 1) | — |
| 4 | floor | 1 | 1 | GF(2) / weight 2 | 65536 | (0, 3) | — |
| 4 | floor | 2 | 1 | M1 / small | 65536 | (1, 1) | 65536 |
| 4 | floor | 2 | 1 | M1 / power_pm1 | 65536 | (1, 1) | 65536 |
| 4 | floor | 2 | 1 | M1 / random | 65536 | (1, 1) | 65536 |
| 4 | floor | 2 | 1 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 2 | 1 | GF(2) / weight 1 | 65536 | (1, 1) | — |
| 4 | floor | 2 | 1 | GF(2) / weight 2 | 65536 | (1, 3) | — |
| 4 | floor | 3 | 1 | M1 / small | 65536 | (2, 1) | 65536 |
| 4 | floor | 3 | 1 | M1 / power_pm1 | 65536 | (2, 1) | 65536 |
| 4 | floor | 3 | 1 | M1 / random | 65536 | (2, 1) | 65536 |
| 4 | floor | 3 | 1 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 3 | 1 | GF(2) / weight 1 | 65536 | (2, 1) | — |
| 4 | floor | 3 | 1 | GF(2) / weight 2 | 65536 | (2, 3) | — |
| 4 | floor | 4 | 1 | M1 / small | 65536 | (3, 1) | 65536 |
| 4 | floor | 4 | 1 | M1 / power_pm1 | 65536 | (3, 1) | 65536 |
| 4 | floor | 4 | 1 | M1 / random | 65536 | (3, 1) | 65536 |
| 4 | floor | 4 | 1 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 4 | 1 | GF(2) / weight 1 | 65536 | (3, 1) | — |
| 4 | floor | 4 | 1 | GF(2) / weight 2 | 65536 | (3, 3) | — |
| 4 | floor | 5 | 1 | M1 / small | 32768 | (7, 8) | 65536 |
| 4 | floor | 5 | 1 | M1 / power_pm1 | 9950.54 | (7, 7) | 32768 |
| 4 | floor | 5 | 1 | M1 / random | 32768 | (7, 8) | 65536 |
| 4 | floor | 5 | 1 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 5 | 1 | GF(2) / weight 1 | 32768 | (7, 1) | — |
| 4 | floor | 5 | 1 | GF(2) / weight 2 | 8192 | (7, 9) | — |
| 4 | floor | 6 | 1 | M1 / small | 1740.36 | (7, 2) | 65536 |
| 4 | floor | 6 | 1 | M1 / power_pm1 | 1528.12 | (6, 7) | 1920 |
| 4 | floor | 6 | 1 | M1 / random | 1740.36 | (7, 2) | 65536 |
| 4 | floor | 6 | 1 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 6 | 1 | GF(2) / weight 1 | 1920 | (7, 4) | — |
| 4 | floor | 6 | 1 | GF(2) / weight 2 | 1270 | (6, 9) | — |
| 4 | floor | 1 | 2 | M1 / small | 65536 | (0, 1) | 65536 |
| 4 | floor | 1 | 2 | M1 / power_pm1 | 65536 | (0, 1) | 65536 |
| 4 | floor | 1 | 2 | M1 / random | 65536 | (0, 1) | 65536 |
| 4 | floor | 1 | 2 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 1 | 2 | GF(2) / weight 1 | 65536 | (0, 1) | — |
| 4 | floor | 1 | 2 | GF(2) / weight 2 | 65536 | (0, 3) | — |
| 4 | floor | 2 | 2 | M1 / small | 65536 | (1, 1) | 65536 |
| 4 | floor | 2 | 2 | M1 / power_pm1 | 65536 | (1, 1) | 65536 |
| 4 | floor | 2 | 2 | M1 / random | 65536 | (1, 1) | 65536 |
| 4 | floor | 2 | 2 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 2 | 2 | GF(2) / weight 1 | 65536 | (1, 1) | — |
| 4 | floor | 2 | 2 | GF(2) / weight 2 | 65536 | (1, 3) | — |
| 4 | floor | 3 | 2 | M1 / small | 65536 | (2, 1) | 65536 |
| 4 | floor | 3 | 2 | M1 / power_pm1 | 65536 | (2, 1) | 65536 |
| 4 | floor | 3 | 2 | M1 / random | 65536 | (2, 1) | 65536 |
| 4 | floor | 3 | 2 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 3 | 2 | GF(2) / weight 1 | 65536 | (2, 1) | — |
| 4 | floor | 3 | 2 | GF(2) / weight 2 | 65536 | (2, 3) | — |
| 4 | floor | 4 | 2 | M1 / small | 65536 | (3, 1) | 65536 |
| 4 | floor | 4 | 2 | M1 / power_pm1 | 65536 | (3, 1) | 65536 |
| 4 | floor | 4 | 2 | M1 / random | 65536 | (3, 1) | 65536 |
| 4 | floor | 4 | 2 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 4 | 2 | GF(2) / weight 1 | 65536 | (3, 1) | — |
| 4 | floor | 4 | 2 | GF(2) / weight 2 | 65536 | (3, 3) | — |
| 4 | floor | 5 | 2 | M1 / small | 32768 | (7, 4) | 65536 |
| 4 | floor | 5 | 2 | M1 / power_pm1 | 4538.12 | (6, 7) | 32768 |
| 4 | floor | 5 | 2 | M1 / random | 32768 | (7, 4) | 65536 |
| 4 | floor | 5 | 2 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 5 | 2 | GF(2) / weight 1 | 32768 | (7, 2) | — |
| 4 | floor | 5 | 2 | GF(2) / weight 2 | 32768 | (7, 3) | — |
| 4 | floor | 6 | 2 | M1 / small | 4538.12 | (7, 7) | 65536 |
| 4 | floor | 6 | 2 | M1 / power_pm1 | 4538.12 | (7, 7) | 4608 |
| 4 | floor | 6 | 2 | M1 / random | 4538.12 | (7, 7) | 65536 |
| 4 | floor | 6 | 2 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 6 | 2 | GF(2) / weight 1 | 4096 | (7, 8) | — |
| 4 | floor | 6 | 2 | GF(2) / weight 2 | 4096 | (7, 9) | — |
| 4 | floor | 1 | 3 | M1 / small | 65536 | (0, 1) | 65536 |
| 4 | floor | 1 | 3 | M1 / power_pm1 | 65536 | (0, 1) | 65536 |
| 4 | floor | 1 | 3 | M1 / random | 65536 | (0, 1) | 65536 |
| 4 | floor | 1 | 3 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 1 | 3 | GF(2) / weight 1 | 65536 | (0, 1) | — |
| 4 | floor | 1 | 3 | GF(2) / weight 2 | 65536 | (0, 3) | — |
| 4 | floor | 2 | 3 | M1 / small | 65536 | (0, 8) | 65536 |
| 4 | floor | 2 | 3 | M1 / power_pm1 | 65536 | (1, 1) | 65536 |
| 4 | floor | 2 | 3 | M1 / random | 65536 | (0, 8) | 65536 |
| 4 | floor | 2 | 3 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 2 | 3 | GF(2) / weight 1 | 65536 | (0, 1) | — |
| 4 | floor | 2 | 3 | GF(2) / weight 2 | 65536 | (1, 3) | — |
| 4 | floor | 3 | 3 | M1 / small | 65536 | (1, 8) | 65536 |
| 4 | floor | 3 | 3 | M1 / power_pm1 | 65536 | (2, 1) | 65536 |
| 4 | floor | 3 | 3 | M1 / random | 65536 | (1, 8) | 65536 |
| 4 | floor | 3 | 3 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 3 | 3 | GF(2) / weight 1 | 65536 | (1, 1) | — |
| 4 | floor | 3 | 3 | GF(2) / weight 2 | 65536 | (2, 3) | — |
| 4 | floor | 4 | 3 | M1 / small | 65536 | (2, 8) | 65536 |
| 4 | floor | 4 | 3 | M1 / power_pm1 | 65536 | (3, 1) | 65536 |
| 4 | floor | 4 | 3 | M1 / random | 65536 | (2, 8) | 65536 |
| 4 | floor | 4 | 3 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 4 | 3 | GF(2) / weight 1 | 65536 | (2, 1) | — |
| 4 | floor | 4 | 3 | GF(2) / weight 2 | 65536 | (3, 3) | — |
| 4 | floor | 5 | 3 | M1 / small | 65536 | (3, 8) | 65536 |
| 4 | floor | 5 | 3 | M1 / power_pm1 | 1628.64 | (5, 7) | 65536 |
| 4 | floor | 5 | 3 | M1 / random | 65536 | (3, 8) | 65536 |
| 4 | floor | 5 | 3 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 5 | 3 | GF(2) / weight 1 | 65536 | (3, 1) | — |
| 4 | floor | 5 | 3 | GF(2) / weight 2 | 65536 | (7, 6) | — |
| 4 | floor | 6 | 3 | M1 / small | 8192 | (7, 4) | 65536 |
| 4 | floor | 6 | 3 | M1 / power_pm1 | 1628.64 | (6, 7) | 8192 |
| 4 | floor | 6 | 3 | M1 / random | 8192 | (7, 4) | 65536 |
| 4 | floor | 6 | 3 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | floor | 6 | 3 | GF(2) / weight 1 | 8192 | (7, 2) | — |
| 4 | floor | 6 | 3 | GF(2) / weight 2 | 8192 | (7, 3) | — |
| 4 | round | 1 | 0 | M1 / small | 65536 | (0, 2) | 65536 |
| 4 | round | 1 | 0 | M1 / power_pm1 | 65536 | (0, 3) | 65536 |
| 4 | round | 1 | 0 | M1 / random | 65536 | (0, 2) | 65536 |
| 4 | round | 1 | 0 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 1 | 0 | GF(2) / weight 1 | 65536 | (0, 1) | — |
| 4 | round | 1 | 0 | GF(2) / weight 2 | 65536 | (0, 3) | — |
| 4 | round | 2 | 0 | M1 / small | 65536 | (1, 2) | 65536 |
| 4 | round | 2 | 0 | M1 / power_pm1 | 65536 | (1, 3) | 65536 |
| 4 | round | 2 | 0 | M1 / random | 65536 | (1, 2) | 65536 |
| 4 | round | 2 | 0 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 2 | 0 | GF(2) / weight 1 | 65536 | (1, 1) | — |
| 4 | round | 2 | 0 | GF(2) / weight 2 | 65536 | (1, 3) | — |
| 4 | round | 3 | 0 | M1 / small | 65536 | (2, 2) | 65536 |
| 4 | round | 3 | 0 | M1 / power_pm1 | 65536 | (2, 3) | 65536 |
| 4 | round | 3 | 0 | M1 / random | 65536 | (2, 2) | 65536 |
| 4 | round | 3 | 0 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 3 | 0 | GF(2) / weight 1 | 65536 | (2, 1) | — |
| 4 | round | 3 | 0 | GF(2) / weight 2 | 65536 | (2, 3) | — |
| 4 | round | 4 | 0 | M1 / small | 65536 | (3, 2) | 65536 |
| 4 | round | 4 | 0 | M1 / power_pm1 | 65536 | (3, 3) | 65536 |
| 4 | round | 4 | 0 | M1 / random | 65536 | (3, 2) | 65536 |
| 4 | round | 4 | 0 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 4 | 0 | GF(2) / weight 1 | 65536 | (3, 1) | — |
| 4 | round | 4 | 0 | GF(2) / weight 2 | 65536 | (3, 3) | — |
| 4 | round | 5 | 0 | M1 / small | 48336.3 | (7, 1) | 65536 |
| 4 | round | 5 | 0 | M1 / power_pm1 | 48336.3 | (7, 1) | 50688 |
| 4 | round | 5 | 0 | M1 / random | 48336.3 | (7, 1) | 65536 |
| 4 | round | 5 | 0 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 5 | 0 | GF(2) / weight 1 | 45568 | (7, 8) | — |
| 4 | round | 5 | 0 | GF(2) / weight 2 | 50688 | (7, 12) | — |
| 4 | round | 6 | 0 | M1 / small | 20872.8 | (7, 1) | 65536 |
| 4 | round | 6 | 0 | M1 / power_pm1 | 20872.8 | (7, 1) | 25792 |
| 4 | round | 6 | 0 | M1 / random | 20872.8 | (7, 1) | 65536 |
| 4 | round | 6 | 0 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 6 | 0 | GF(2) / weight 1 | 25408 | (7, 8) | — |
| 4 | round | 6 | 0 | GF(2) / weight 2 | 8896 | (7, 6) | — |
| 4 | round | 1 | 1 | M1 / small | 65536 | (0, 1) | 65536 |
| 4 | round | 1 | 1 | M1 / power_pm1 | 65536 | (0, 1) | 65536 |
| 4 | round | 1 | 1 | M1 / random | 65536 | (0, 1) | 65536 |
| 4 | round | 1 | 1 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 1 | 1 | GF(2) / weight 1 | 65536 | (0, 1) | — |
| 4 | round | 1 | 1 | GF(2) / weight 2 | 65536 | (0, 3) | — |
| 4 | round | 2 | 1 | M1 / small | 65536 | (1, 1) | 65536 |
| 4 | round | 2 | 1 | M1 / power_pm1 | 65536 | (1, 1) | 65536 |
| 4 | round | 2 | 1 | M1 / random | 65536 | (1, 1) | 65536 |
| 4 | round | 2 | 1 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 2 | 1 | GF(2) / weight 1 | 65536 | (1, 1) | — |
| 4 | round | 2 | 1 | GF(2) / weight 2 | 65536 | (1, 3) | — |
| 4 | round | 3 | 1 | M1 / small | 65536 | (2, 1) | 65536 |
| 4 | round | 3 | 1 | M1 / power_pm1 | 65536 | (2, 1) | 65536 |
| 4 | round | 3 | 1 | M1 / random | 65536 | (2, 1) | 65536 |
| 4 | round | 3 | 1 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 3 | 1 | GF(2) / weight 1 | 65536 | (2, 1) | — |
| 4 | round | 3 | 1 | GF(2) / weight 2 | 65536 | (2, 3) | — |
| 4 | round | 4 | 1 | M1 / small | 65536 | (3, 1) | 65536 |
| 4 | round | 4 | 1 | M1 / power_pm1 | 65536 | (3, 1) | 65536 |
| 4 | round | 4 | 1 | M1 / random | 65536 | (3, 1) | 65536 |
| 4 | round | 4 | 1 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 4 | 1 | GF(2) / weight 1 | 65536 | (3, 1) | — |
| 4 | round | 4 | 1 | GF(2) / weight 2 | 65536 | (3, 3) | — |
| 4 | round | 5 | 1 | M1 / small | 34961.5 | (7, 1) | 65536 |
| 4 | round | 5 | 1 | M1 / power_pm1 | 34961.5 | (7, 1) | 40960 |
| 4 | round | 5 | 1 | M1 / random | 34961.5 | (7, 1) | 65536 |
| 4 | round | 5 | 1 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 5 | 1 | GF(2) / weight 1 | 40960 | (7, 8) | — |
| 4 | round | 5 | 1 | GF(2) / weight 2 | 40960 | (7, 9) | — |
| 4 | round | 6 | 1 | M1 / small | 7440.68 | (7, 1) | 65536 |
| 4 | round | 6 | 1 | M1 / power_pm1 | 7440.68 | (7, 1) | 8192 |
| 4 | round | 6 | 1 | M1 / random | 7440.68 | (7, 1) | 65536 |
| 4 | round | 6 | 1 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 6 | 1 | GF(2) / weight 1 | 8192 | (7, 4) | — |
| 4 | round | 6 | 1 | GF(2) / weight 2 | 9216 | (7, 12) | — |
| 4 | round | 1 | 2 | M1 / small | 65536 | (0, 1) | 65536 |
| 4 | round | 1 | 2 | M1 / power_pm1 | 65536 | (0, 1) | 65536 |
| 4 | round | 1 | 2 | M1 / random | 65536 | (0, 1) | 65536 |
| 4 | round | 1 | 2 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 1 | 2 | GF(2) / weight 1 | 65536 | (0, 1) | — |
| 4 | round | 1 | 2 | GF(2) / weight 2 | 65536 | (0, 3) | — |
| 4 | round | 2 | 2 | M1 / small | 65536 | (1, 1) | 65536 |
| 4 | round | 2 | 2 | M1 / power_pm1 | 65536 | (1, 1) | 65536 |
| 4 | round | 2 | 2 | M1 / random | 65536 | (1, 1) | 65536 |
| 4 | round | 2 | 2 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 2 | 2 | GF(2) / weight 1 | 65536 | (1, 1) | — |
| 4 | round | 2 | 2 | GF(2) / weight 2 | 65536 | (1, 3) | — |
| 4 | round | 3 | 2 | M1 / small | 65536 | (2, 1) | 65536 |
| 4 | round | 3 | 2 | M1 / power_pm1 | 65536 | (2, 1) | 65536 |
| 4 | round | 3 | 2 | M1 / random | 65536 | (2, 1) | 65536 |
| 4 | round | 3 | 2 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 3 | 2 | GF(2) / weight 1 | 65536 | (2, 1) | — |
| 4 | round | 3 | 2 | GF(2) / weight 2 | 65536 | (2, 3) | — |
| 4 | round | 4 | 2 | M1 / small | 65536 | (3, 1) | 65536 |
| 4 | round | 4 | 2 | M1 / power_pm1 | 65536 | (3, 1) | 65536 |
| 4 | round | 4 | 2 | M1 / random | 65536 | (3, 1) | 65536 |
| 4 | round | 4 | 2 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 4 | 2 | GF(2) / weight 1 | 65536 | (3, 1) | — |
| 4 | round | 4 | 2 | GF(2) / weight 2 | 65536 | (3, 3) | — |
| 4 | round | 5 | 2 | M1 / small | 32768 | (7, 4) | 65536 |
| 4 | round | 5 | 2 | M1 / power_pm1 | 16384 | (7, 1) | 32768 |
| 4 | round | 5 | 2 | M1 / random | 32768 | (7, 4) | 65536 |
| 4 | round | 5 | 2 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 5 | 2 | GF(2) / weight 1 | 32768 | (7, 2) | — |
| 4 | round | 5 | 2 | GF(2) / weight 2 | 32768 | (7, 3) | — |
| 4 | round | 6 | 2 | M1 / small | 16384 | (7, 8) | 65536 |
| 4 | round | 6 | 2 | M1 / power_pm1 | 8192 | (7, 1) | 16384 |
| 4 | round | 6 | 2 | M1 / random | 16384 | (7, 8) | 65536 |
| 4 | round | 6 | 2 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 6 | 2 | GF(2) / weight 1 | 16384 | (7, 1) | — |
| 4 | round | 6 | 2 | GF(2) / weight 2 | 8192 | (7, 5) | — |
| 4 | round | 1 | 3 | M1 / small | 65536 | (0, 1) | 65536 |
| 4 | round | 1 | 3 | M1 / power_pm1 | 65536 | (0, 1) | 65536 |
| 4 | round | 1 | 3 | M1 / random | 65536 | (0, 1) | 65536 |
| 4 | round | 1 | 3 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 1 | 3 | GF(2) / weight 1 | 65536 | (0, 1) | — |
| 4 | round | 1 | 3 | GF(2) / weight 2 | 65536 | (0, 3) | — |
| 4 | round | 2 | 3 | M1 / small | 65536 | (0, 8) | 65536 |
| 4 | round | 2 | 3 | M1 / power_pm1 | 65536 | (1, 1) | 65536 |
| 4 | round | 2 | 3 | M1 / random | 65536 | (0, 8) | 65536 |
| 4 | round | 2 | 3 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 2 | 3 | GF(2) / weight 1 | 65536 | (0, 1) | — |
| 4 | round | 2 | 3 | GF(2) / weight 2 | 65536 | (1, 3) | — |
| 4 | round | 3 | 3 | M1 / small | 65536 | (1, 8) | 65536 |
| 4 | round | 3 | 3 | M1 / power_pm1 | 65536 | (2, 1) | 65536 |
| 4 | round | 3 | 3 | M1 / random | 65536 | (1, 8) | 65536 |
| 4 | round | 3 | 3 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 3 | 3 | GF(2) / weight 1 | 65536 | (1, 1) | — |
| 4 | round | 3 | 3 | GF(2) / weight 2 | 65536 | (2, 3) | — |
| 4 | round | 4 | 3 | M1 / small | 65536 | (2, 8) | 65536 |
| 4 | round | 4 | 3 | M1 / power_pm1 | 65536 | (3, 1) | 65536 |
| 4 | round | 4 | 3 | M1 / random | 65536 | (2, 8) | 65536 |
| 4 | round | 4 | 3 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 4 | 3 | GF(2) / weight 1 | 65536 | (2, 1) | — |
| 4 | round | 4 | 3 | GF(2) / weight 2 | 65536 | (3, 3) | — |
| 4 | round | 5 | 3 | M1 / small | 65536 | (3, 8) | 65536 |
| 4 | round | 5 | 3 | M1 / power_pm1 | 5065.87 | (5, 1) | 65536 |
| 4 | round | 5 | 3 | M1 / random | 65536 | (3, 8) | 65536 |
| 4 | round | 5 | 3 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 5 | 3 | GF(2) / weight 1 | 65536 | (3, 1) | — |
| 4 | round | 5 | 3 | GF(2) / weight 2 | 65536 | (7, 6) | — |
| 4 | round | 6 | 3 | M1 / small | 8192 | (7, 4) | 65536 |
| 4 | round | 6 | 3 | M1 / power_pm1 | 5065.87 | (6, 1) | 8192 |
| 4 | round | 6 | 3 | M1 / random | 8192 | (7, 4) | 65536 |
| 4 | round | 6 | 3 | GF(2) / weight 0 | 65536 | (0, 0) | — |
| 4 | round | 6 | 3 | GF(2) / weight 1 | 8192 | (7, 2) | — |
| 4 | round | 6 | 3 | GF(2) / weight 2 | 8192 | (7, 3) | — |

| u | scaling | r | flip bit | moment / multiplier class | maximum ratio | (word, m or α) | M2 max abs z |
|---:|:---|---:|---:|:---|---:|:---|---:|
| 32 | floor | 2 | 31 | M1 / small | 1024 | (1, 1) | 1024 |
| 32 | floor | 2 | 31 | M1 / power_pm1 | 1024 | (1, 1) | 1024 |
| 32 | floor | 2 | 31 | M1 / random | 1024 | (1, 37948205) | 1024 |
| 32 | floor | 2 | 31 | GF(2) / weight 0 | 1024 | (0, 0) | — |
| 32 | floor | 2 | 31 | GF(2) / weight 1 | 1024 | (0, 1) | — |
| 32 | floor | 2 | 31 | GF(2) / weight 2 | 1024 | (0, 3) | — |
| 32 | floor | 3 | 31 | M1 / small | 1024 | (2, 1) | 1024 |
| 32 | floor | 3 | 31 | M1 / power_pm1 | 1024 | (2, 1) | 1024 |
| 32 | floor | 3 | 31 | M1 / random | 1024 | (2, 37948205) | 1024 |
| 32 | floor | 3 | 31 | GF(2) / weight 0 | 1024 | (0, 0) | — |
| 32 | floor | 3 | 31 | GF(2) / weight 1 | 1024 | (1, 1) | — |
| 32 | floor | 3 | 31 | GF(2) / weight 2 | 1024 | (1, 3) | — |
| 32 | floor | 4 | 31 | M1 / small | 1024 | (3, 1) | 1024 |
| 32 | floor | 4 | 31 | M1 / power_pm1 | 1024 | (3, 1) | 1024 |
| 32 | floor | 4 | 31 | M1 / random | 1024 | (3, 37948205) | 1024 |
| 32 | floor | 4 | 31 | GF(2) / weight 0 | 1024 | (0, 0) | — |
| 32 | floor | 4 | 31 | GF(2) / weight 1 | 1024 | (2, 1) | — |
| 32 | floor | 4 | 31 | GF(2) / weight 2 | 1024 | (2, 3) | — |
| 32 | floor | 5 | 31 | M1 / small | 1019.06 | (7, 2) | 1024 |
| 32 | floor | 5 | 31 | M1 / power_pm1 | 2.46674 | (6, 2147483649) | 1024 |
| 32 | floor | 5 | 31 | M1 / random | 168.225 | (7, 2480489352) | 1024 |
| 32 | floor | 5 | 31 | GF(2) / weight 0 | 1024 | (0, 0) | — |
| 32 | floor | 5 | 31 | GF(2) / weight 1 | 1024 | (3, 1) | — |
| 32 | floor | 5 | 31 | GF(2) / weight 2 | 1024 | (3, 3) | — |
| 32 | floor | 6 | 31 | M1 / small | 466.97 | (7, 16) | 1024 |
| 32 | floor | 6 | 31 | M1 / power_pm1 | 2.51041 | (0, 33554433) | 899.928 |
| 32 | floor | 6 | 31 | M1 / random | 6.44808 | (7, 2354238364) | 1024 |
| 32 | floor | 6 | 31 | GF(2) / weight 0 | 1024 | (0, 0) | — |
| 32 | floor | 6 | 31 | GF(2) / weight 1 | 899.928 | (7, 1) | — |
| 32 | floor | 6 | 31 | GF(2) / weight 2 | 900.182 | (7, 48) | — |
| 32 | floor | 8 | 31 | M1 / small | 2.59627 | (4, 62) | 1024 |
| 32 | floor | 8 | 31 | M1 / power_pm1 | 2.51041 | (2, 33554433) | 4.41602 |
| 32 | floor | 8 | 31 | M1 / random | 2.13927 | (5, 3097580209) | 1024 |
| 32 | floor | 8 | 31 | GF(2) / weight 0 | 1024 | (0, 0) | — |
| 32 | floor | 8 | 31 | GF(2) / weight 1 | 2.98633 | (0, 64) | — |
| 32 | floor | 8 | 31 | GF(2) / weight 2 | 7.68945 | (7, 6144) | — |
| 32 | floor | 10 | 31 | M1 / small | 2.6696 | (1, 25) | 1024 |
| 32 | floor | 10 | 31 | M1 / power_pm1 | 2.77535 | (0, 1048577) | 4.41602 |
| 32 | floor | 10 | 31 | M1 / random | 2.30087 | (0, 2682086054) | 1024 |
| 32 | floor | 10 | 31 | GF(2) / weight 0 | 1024 | (0, 0) | — |
| 32 | floor | 10 | 31 | GF(2) / weight 1 | 2.98633 | (2, 64) | — |
| 32 | floor | 10 | 31 | GF(2) / weight 2 | 3.61719 | (0, 1073741952) | — |
| 32 | floor | 12 | 31 | M1 / small | 2.6696 | (3, 25) | 1024 |
| 32 | floor | 12 | 31 | M1 / power_pm1 | 2.77535 | (2, 1048577) | 3.67773 |
| 32 | floor | 12 | 31 | M1 / random | 2.30087 | (2, 2682086054) | 1024 |
| 32 | floor | 12 | 31 | GF(2) / weight 0 | 1024 | (0, 0) | — |
| 32 | floor | 12 | 31 | GF(2) / weight 1 | 3.1875 | (4, 2147483648) | — |
| 32 | floor | 12 | 31 | GF(2) / weight 2 | 4.05664 | (1, 132096) | — |
| 32 | floor | 16 | 31 | M1 / small | 2.78019 | (1, 5) | 1024 |
| 32 | floor | 16 | 31 | M1 / power_pm1 | 2.78019 | (1, 5) | 4.40039 |
| 32 | floor | 16 | 31 | M1 / random | 2.20125 | (3, 37948205) | 1024 |
| 32 | floor | 16 | 31 | GF(2) / weight 0 | 1024 | (0, 0) | — |
| 32 | floor | 16 | 31 | GF(2) / weight 1 | 3.37305 | (0, 1024) | — |
| 32 | floor | 16 | 31 | GF(2) / weight 2 | 4.18945 | (0, 1114112) | — |
| 32 | floor | 2 | 1 | M1 / small | 1024 | (1, 1) | 1024 |
| 32 | floor | 2 | 1 | M1 / power_pm1 | 1024 | (1, 1) | 1024 |
| 32 | floor | 2 | 1 | M1 / random | 1024 | (1, 37948205) | 1024 |
| 32 | floor | 2 | 1 | GF(2) / weight 0 | 1024 | (0, 0) | — |
| 32 | floor | 2 | 1 | GF(2) / weight 1 | 1024 | (1, 1) | — |
| 32 | floor | 2 | 1 | GF(2) / weight 2 | 1024 | (1, 3) | — |
| 32 | floor | 3 | 1 | M1 / small | 1024 | (2, 1) | 1024 |
| 32 | floor | 3 | 1 | M1 / power_pm1 | 1024 | (2, 1) | 1024 |
| 32 | floor | 3 | 1 | M1 / random | 1024 | (2, 37948205) | 1024 |
| 32 | floor | 3 | 1 | GF(2) / weight 0 | 1024 | (0, 0) | — |
| 32 | floor | 3 | 1 | GF(2) / weight 1 | 1024 | (2, 1) | — |
| 32 | floor | 3 | 1 | GF(2) / weight 2 | 1024 | (2, 3) | — |
| 32 | floor | 4 | 1 | M1 / small | 1024 | (3, 1) | 1024 |
| 32 | floor | 4 | 1 | M1 / power_pm1 | 1024 | (3, 1) | 1024 |
| 32 | floor | 4 | 1 | M1 / random | 1024 | (3, 37948205) | 1024 |
| 32 | floor | 4 | 1 | GF(2) / weight 0 | 1024 | (0, 0) | — |
| 32 | floor | 4 | 1 | GF(2) / weight 1 | 1024 | (3, 1) | — |
| 32 | floor | 4 | 1 | GF(2) / weight 2 | 1024 | (3, 3) | — |
| 32 | floor | 5 | 1 | M1 / small | 916.193 | (7, 16) | 1024 |
| 32 | floor | 5 | 1 | M1 / power_pm1 | 818.565 | (7, 2147483647) | 962.182 |
| 32 | floor | 5 | 1 | M1 / random | 341.731 | (7, 1986110927) | 1024 |
| 32 | floor | 5 | 1 | GF(2) / weight 0 | 1024 | (0, 0) | — |
| 32 | floor | 5 | 1 | GF(2) / weight 1 | 962.182 | (7, 1) | — |
| 32 | floor | 5 | 1 | GF(2) / weight 2 | 1023.88 | (7, 6291456) | — |
| 32 | floor | 6 | 1 | M1 / small | 514.972 | (7, 32) | 1024 |
| 32 | floor | 6 | 1 | M1 / power_pm1 | 146.868 | (7, 2147483647) | 338.977 |
| 32 | floor | 6 | 1 | M1 / random | 3.12891 | (7, 2354238364) | 1024 |
| 32 | floor | 6 | 1 | GF(2) / weight 0 | 1024 | (0, 0) | — |
| 32 | floor | 6 | 1 | GF(2) / weight 1 | 338.977 | (7, 1) | — |
| 32 | floor | 6 | 1 | GF(2) / weight 2 | 714.268 | (7, 192) | — |
| 32 | floor | 8 | 1 | M1 / small | 2.9476 | (3, 40) | 1024 |
| 32 | floor | 8 | 1 | M1 / power_pm1 | 2.82684 | (4, 536870913) | 3.75977 |
| 32 | floor | 8 | 1 | M1 / random | 2.40827 | (4, 1105626070) | 1024 |
| 32 | floor | 8 | 1 | GF(2) / weight 0 | 1024 | (0, 0) | — |
| 32 | floor | 8 | 1 | GF(2) / weight 1 | 3.07031 | (5, 67108864) | — |
| 32 | floor | 8 | 1 | GF(2) / weight 2 | 3.67969 | (6, 33280) | — |
| 32 | floor | 10 | 1 | M1 / small | 2.24858 | (0, 2) | 1024 |
| 32 | floor | 10 | 1 | M1 / power_pm1 | 2.97871 | (5, 1048577) | 3.66016 |
| 32 | floor | 10 | 1 | M1 / random | 2.40827 | (6, 1105626070) | 1024 |
| 32 | floor | 10 | 1 | GF(2) / weight 0 | 1024 | (0, 0) | — |
| 32 | floor | 10 | 1 | GF(2) / weight 1 | 3.07031 | (7, 67108864) | — |
| 32 | floor | 10 | 1 | GF(2) / weight 2 | 3.85742 | (4, 536870944) | — |
| 32 | floor | 12 | 1 | M1 / small | 2.52382 | (0, 27) | 1024 |
| 32 | floor | 12 | 1 | M1 / power_pm1 | 2.97871 | (7, 1048577) | 4.0957 |
| 32 | floor | 12 | 1 | M1 / random | 2.25105 | (0, 1986110927) | 1024 |
| 32 | floor | 12 | 1 | GF(2) / weight 0 | 1024 | (0, 0) | — |
| 32 | floor | 12 | 1 | GF(2) / weight 1 | 2.58203 | (6, 4194304) | — |
| 32 | floor | 12 | 1 | GF(2) / weight 2 | 4.2168 | (5, 4194432) | — |
| 32 | floor | 16 | 1 | M1 / small | 2.56928 | (6, 47) | 1024 |
| 32 | floor | 16 | 1 | M1 / power_pm1 | 2.51709 | (5, 1023) | 4.20703 |
| 32 | floor | 16 | 1 | M1 / random | 2.24822 | (4, 790801571) | 1024 |
| 32 | floor | 16 | 1 | GF(2) / weight 0 | 1024 | (0, 0) | — |
| 32 | floor | 16 | 1 | GF(2) / weight 1 | 2.83984 | (3, 33554432) | — |
| 32 | floor | 16 | 1 | GF(2) / weight 2 | 3.65625 | (7, 335544320) | — |

Whole-state M3, in the order m=1, 3, 2ᵘ−1, 2ᵘ+1. The packed offset uses word zero as the least significant word. The small multipliers can yield moments close to one when the high words have constant offsets; that follows from the positional character, rather than eight independent word tests.

| u | scaling | r | flip bit | m=1 ratio | m=3 ratio | m=2ᵘ−1 ratio | m=2ᵘ+1 ratio |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 4 | floor | 1 | 0 | 65536 | 65536 | 65536 | 65536 |
| 4 | floor | 2 | 0 | 65536 | 65536 | 65535.1 | 65534.8 |
| 4 | floor | 3 | 0 | 65534.9 | 65526.5 | 65298.3 | 65230.8 |
| 4 | floor | 4 | 0 | 65265.5 | 63131.5 | 22132.9 | 14823.9 |
| 4 | floor | 5 | 0 | 18370.8 | 5842.14 | 752.364 | 100.032 |
| 4 | floor | 6 | 0 | 820.39 | 321.716 | 223.697 | 660.456 |
| 4 | floor | 1 | 1 | 65536 | 65536 | 65536 | 65536 |
| 4 | floor | 2 | 1 | 65536 | 65536 | 65534.8 | 65534.4 |
| 4 | floor | 3 | 1 | 65534.6 | 65523.3 | 65218.9 | 65128.9 |
| 4 | floor | 4 | 1 | 65175.3 | 62338.6 | 13129.6 | 7446.8 |
| 4 | floor | 5 | 1 | 9829.2 | 3580.42 | 2281.76 | 2389.22 |
| 4 | floor | 6 | 1 | 850.958 | 370.468 | 514.962 | 621.572 |
| 4 | floor | 1 | 2 | 65536 | 65536 | 65536 | 65536 |
| 4 | floor | 2 | 2 | 65536 | 65535.9 | 65534.6 | 65534.2 |
| 4 | floor | 3 | 2 | 65534.4 | 65521.8 | 65182.4 | 65082 |
| 4 | floor | 4 | 2 | 65133.7 | 61965.9 | 4828.63 | 3893.01 |
| 4 | floor | 5 | 2 | 258.612 | 576.838 | 1807.57 | 3075.27 |
| 4 | floor | 6 | 2 | 3859.55 | 650.397 | 566.774 | 273.591 |
| 4 | floor | 1 | 3 | 65536 | 65536 | 65536 | 65536 |
| 4 | floor | 2 | 3 | 65536 | 65536 | 65534.8 | 65534.5 |
| 4 | floor | 3 | 3 | 65534.7 | 65524.1 | 65239.9 | 65155.8 |
| 4 | floor | 4 | 3 | 65199.1 | 62529.5 | 5950.58 | 5840.98 |
| 4 | floor | 5 | 3 | 56.6315 | 402.371 | 193.581 | 201.252 |
| 4 | floor | 6 | 3 | 87.0181 | 101.565 | 998.747 | 1539.74 |
| 4 | round | 1 | 0 | 65536 | 65536 | 65536 | 65536 |
| 4 | round | 2 | 0 | 65536 | 65535.9 | 65534.7 | 65534.3 |
| 4 | round | 3 | 0 | 65534.4 | 65522 | 65187.8 | 65089.3 |
| 4 | round | 4 | 0 | 65139.9 | 62105.6 | 46608.2 | 48961.3 |
| 4 | round | 5 | 0 | 47930.7 | 21827.4 | 26790.8 | 14384.4 |
| 4 | round | 6 | 0 | 20291.7 | 2727.63 | 9148.66 | 927.531 |
| 4 | round | 1 | 1 | 65536 | 65536 | 65536 | 65536 |
| 4 | round | 2 | 1 | 65536 | 65536 | 65535 | 65534.7 |
| 4 | round | 3 | 1 | 65534.8 | 65525.6 | 65276.8 | 65203.3 |
| 4 | round | 4 | 1 | 65241.2 | 62942.7 | 34844.4 | 34051.2 |
| 4 | round | 5 | 1 | 34316.2 | 4158.55 | 14008.8 | 2745.01 |
| 4 | round | 6 | 1 | 7364.74 | 3226.91 | 2421.11 | 812.951 |
| 4 | round | 1 | 2 | 65536 | 65536 | 65536 | 65536 |
| 4 | round | 2 | 2 | 65536 | 65536 | 65535 | 65534.7 |
| 4 | round | 3 | 2 | 65534.9 | 65525.9 | 65283.4 | 65211.7 |
| 4 | round | 4 | 2 | 65248.7 | 62983.1 | 20109.7 | 12727.2 |
| 4 | round | 5 | 2 | 16293.3 | 15421.5 | 1042.24 | 975.744 |
| 4 | round | 6 | 2 | 8333.1 | 7572.35 | 1872.31 | 3082.09 |
| 4 | round | 1 | 3 | 65536 | 65536 | 65536 | 65536 |
| 4 | round | 2 | 3 | 65536 | 65535.9 | 65534.3 | 65533.8 |
| 4 | round | 3 | 3 | 65534 | 65518.3 | 65093.3 | 64967.8 |
| 4 | round | 4 | 3 | 65032.5 | 61094 | 2624.6 | 1927.8 |
| 4 | round | 5 | 3 | 216.481 | 741.686 | 261.959 | 558.31 |
| 4 | round | 6 | 3 | 361.911 | 1071.76 | 9299.2 | 3401.21 |
| 32 | floor | 2 | 31 | 1024 | 1024 | 1024 | 1024 |
| 32 | floor | 3 | 31 | 1024 | 1024 | 1024 | 1024 |
| 32 | floor | 4 | 31 | 1024 | 1024 | 1.92772 | 1.92772 |
| 32 | floor | 5 | 31 | 1.92772 | 1.91201 | 1.15743 | 1.22358 |
| 32 | floor | 6 | 31 | 2.0515 | 2.31087 | 0.782083 | 0.422111 |
| 32 | floor | 8 | 31 | 1.62889 | 0.477304 | 0.672387 | 1.58306 |
| 32 | floor | 10 | 31 | 0.417083 | 1.06995 | 0.882314 | 0.850849 |
| 32 | floor | 12 | 31 | 1.3621 | 0.35045 | 1.79303 | 0.907886 |
| 32 | floor | 16 | 31 | 0.933109 | 1.05511 | 0.586499 | 0.866605 |
| 32 | floor | 2 | 1 | 1024 | 1024 | 1024 | 1024 |
| 32 | floor | 3 | 1 | 1024 | 1024 | 1024 | 1024 |
| 32 | floor | 4 | 1 | 1024 | 1024 | 816.554 | 816.554 |
| 32 | floor | 5 | 1 | 816.554 | 479.146 | 102.149 | 102.218 |
| 32 | floor | 6 | 1 | 104.039 | 58.5513 | 16.6065 | 17.59 |
| 32 | floor | 8 | 1 | 0.283662 | 0.413162 | 0.663765 | 0.731346 |
| 32 | floor | 10 | 1 | 0.386294 | 0.849073 | 0.384504 | 1.31615 |
| 32 | floor | 12 | 1 | 0.765573 | 0.334707 | 0.717275 | 0.257712 |
| 32 | floor | 16 | 1 | 1.45765 | 1.30086 | 0.19779 | 1.10282 |

Width curves: raw M1 values (E=exhaustive, S=sampled, T=trivial reduced character). Each row fixes the winning width-32 word and integer multiplier; the detailed points, null ratios, widthwise maxima, and fits are stored in moments_w32.json.

| flip | r | scaling | (word, m₃₂) | u=3 | u=4 | u=5 | u=6 | u=7 | u=8 | c |
|:---|---:|:---|:---|---:|---:|---:|---:|---:|---:|---:|
| top | 2 | floor | (1, 1) | 1E | 1E | 1E | 1E | 1E | 1E | 0 |
| top | 2 | round | (1, 1) | 1E | 1E | 1E | 1E | 1E | 1E | 0 |
| top | 3 | floor | (2, 1) | 1E | 1E | 1E | 1E | 1E | 1E | 0 |
| top | 3 | round | (2, 1) | 1E | 1E | 1E | 1E | 1E | 1E | 0 |
| top | 4 | floor | (3, 1) | 1E | 1E | 1E | 1E | 1E | 1E | 0 |
| top | 4 | round | (3, 1) | 1E | 1E | 1E | 1E | 1E | 1E | 0 |
| top | 5 | floor | (7, 2) | 0E | 0.707107E | 0.707107E | 0E | 0E | 0E | 0 |
| top | 5 | round | (7, 2) | 0E | 0.707107E | 0E | 0E | 0E | 0E | — |
| top | 6 | floor | (7, 16) | 1T | 1T | 0.5E | 0E | 0.106694E | 0.438015E | 0.457092 |
| top | 6 | round | (7, 16) | 1T | 1T | 0E | 0.125E | 0.106694E | 0.00519917E | 1.39127 |
| top | 8 | floor | (4, 62) | 0.000434875E | 0.000597447S | 0.000632336S | 0.00145832S | 0.000799293S | 0.000662447S | -0.15718 |
| top | 8 | round | (4, 62) | 0.000442028E | 0.000414648S | 0.00176018S | 0.00152729S | 0.00114428S | 0.00143374S | -0.362188 |
| top | 10 | floor | (0, 1048577) | 0.000507762E | 0.000317576S | 0.000762111S | 0.000518573S | 0.00081002S | 0.00164567S | -0.342267 |
| top | 10 | round | (0, 1048577) | 0.000224304E | 0.0012894S | 0.00017909S | 0.000960078S | 0.00102542S | 0.000451288S | -0.18497 |
| top | 12 | floor | (2, 1048577) | 0.000507762E | 0.000317576S | 0.000762111S | 0.000518573S | 0.00081002S | 0.00164567S | -0.342267 |
| top | 12 | round | (2, 1048577) | 0.000224304E | 0.0012894S | 0.00017909S | 0.000960078S | 0.00102542S | 0.000451288S | -0.18497 |
| top | 16 | floor | (1, 5) | 0.000129313E | 0.0013473S | 0.00066935S | 0.000802234S | 0.000454685S | 0.00130867S | -0.350163 |
| top | 16 | round | (1, 5) | 0.000481528E | 0.000936559S | 0.000296293S | 0.000740056S | 0.00136164S | 0.000960659S | -0.226353 |
| bit1 | 2 | floor | (1, 1) | 1E | 1E | 1E | 1E | 1E | 1E | 0 |
| bit1 | 2 | round | (1, 1) | 1E | 1E | 1E | 1E | 1E | 1E | 0 |
| bit1 | 3 | floor | (2, 1) | 1E | 1E | 1E | 1E | 1E | 1E | 0 |
| bit1 | 3 | round | (2, 1) | 1E | 1E | 1E | 1E | 1E | 1E | 0 |
| bit1 | 4 | floor | (3, 1) | 1E | 1E | 1E | 1E | 1E | 1E | 0 |
| bit1 | 4 | round | (3, 1) | 1E | 1E | 1E | 1E | 1E | 1E | 0 |
| bit1 | 5 | floor | (7, 16) | 1T | 1T | 0.499002S | 0.00124008S | 0.178175S | 0.469125S | 0.616519 |
| bit1 | 5 | round | (7, 16) | 1T | 1T | 0.24859S | 0.00129001S | 0.178175S | 0.525426S | 0.56281 |
| bit1 | 6 | floor | (7, 32) | 1T | 1T | 1T | 0.000301361S | 0.000872758S | 0.0107798S | 2.13886 |
| bit1 | 6 | round | (7, 32) | 1T | 1T | 1T | 0.00123405S | 0.000872758S | 0.0648956S | 1.71078 |
| bit1 | 8 | floor | (3, 40) | 1T | 0.00114059S | 0.00138687S | 0.000813238S | 0.00149221S | 0.00112112S | 1.38889 |
| bit1 | 8 | round | (3, 40) | 1T | 3.05176e-05S | 0.000905142S | 0.00148069S | 0.000587618S | 0.00058122S | 1.14947 |
| bit1 | 10 | floor | (5, 1048577) | 0.000153501E | 0.00189576S | 0.00126631S | 0.000921372S | 0.00105673S | 0.000848302S | -0.266954 |
| bit1 | 10 | round | (5, 1048577) | 0.000103589E | 0.00158637S | 0.00036944S | 0.000494217S | 0.000898492S | 0.000624552S | -0.311974 |
| bit1 | 12 | floor | (7, 1048577) | 0.000153501E | 0.00189576S | 0.00126631S | 0.000921372S | 0.00105673S | 0.000848302S | -0.266954 |
| bit1 | 12 | round | (7, 1048577) | 0.000103589E | 0.00158637S | 0.00036944S | 0.000494217S | 0.000898492S | 0.000624552S | -0.311974 |
| bit1 | 16 | floor | (6, 47) | 8.85033e-05E | 0.00073862S | 0.00075039S | 0.00117615S | 0.000579223S | 0.000530666S | -0.357606 |
| bit1 | 16 | round | (6, 47) | 0.000136563E | 0.000881246S | 0.00126527S | 0.000679386S | 0.000748172S | 0.000723807S | -0.297843 |

Exact zero and nonzero multipliers for the top-bit, two-round cell are listed below for each variable word; every multiplier is nonzero in the remaining words.

| scaling | word | exactly zero m | nonzero m | largest m (all ties) |
|:---|---:|:---|:---|:---|
| floor | 0 | 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15 | 8 | 8 |
| floor | 4 | 1, 3, 4, 5, 7, 9, 11, 12, 13, 15 | 2, 6, 8, 10, 14 | 8 |
| round | 0 | 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15 | 8 | 8 |
| round | 4 | 1, 3, 4, 5, 7, 9, 11, 12, 13, 15 | 2, 6, 8, 10, 14 | 8 |

Verification: {"continuation_parity": "OK", "counter_reference_parity": "OK", "fixture_support_parity": "OK", "max_whole_abs_error": 2.6351676143234855e-13, "sampled_histogram_parity": "OK", "seed": 20261216, "selftest": "OK", "three_round_marginal_max_integer_error": 0, "u3": {"class_count_max_integer_hist_error": 0, "class_count_max_whole_complex_error": 3.006593234699285e-11, "corrected_top_bit_complex_law_max_abs_error": 0, "corrected_top_bit_law_max_abs_error": 0, "projections": []}, "u4": {"class_count_max_integer_hist_error": 0, "class_count_max_whole_complex_error": 6.803314684576842e-11, "corrected_top_bit_complex_law_max_abs_error": 2.220446049250313e-16, "corrected_top_bit_law_max_abs_error": 2.220446049250313e-16, "projections": [{"effective": [[0, 2, 3], [1, 2, 3]], "scale": "floor", "supplied": [[0, 2, 3], [1, 2, 3]], "u": 4}, {"effective": [[0], [0, 1, 2]], "scale": "round", "supplied": [[0, 2], [0, 1, 2]], "u": 4}]}, "whole_high_word_consistency_max_abs_error": 4.3887542362683244e-09, "whole_integer_product_parity": "OK", "zero_criterion_all_small_multipliers": "OK"}
