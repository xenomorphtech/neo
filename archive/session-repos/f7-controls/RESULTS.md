# Derivation measurements

N = 262,144 secrets; S4 = 16,384 adjacent pairs per construction and round (adjacent). C is the literal raw-hash formula; C-expand is a supplementary keyed-expand measurement, excluded from transfer classification.

## Compression verification and corrected anchors

The supplied coordinator prints OK. Native A and C match the authoritative reference on 588 actual block compressions, every prefix of the actual R=5 last block, all requested output rounds on three fixtures, and reduced/full-round padding boundaries. There was no round-dependent engine defect to fix: the alleged R=5 counterexample was a whole-integer difference interpreted as eight independent word differences. The core compression and padding arithmetic are unchanged; diagnostic entry points and regression checks were added.

The original S3 offset statistic remains int(out(0)) − int(out(1)) modulo 2^256, as specified. Anchor diagnostics separately subtract each of the eight words modulo 2^32, without borrows between words. For example, word offsets (ff000000,0,0,0,ff000000,0,0,0) can produce a whole-integer offset beginning feffffff,ffffffff,ffffffff,ffffffff,00000000; the latter is not a compression-state difference.

| A own R | Equal pairs | Word-wise anchor |
| --- | ---: | --- |
| 4 | 262144 | all eight offsets zero; checked=True |
| 5 | 0 | a=e=ff000000; all other offsets zero; checked=True |
| 6 | 0 | b=f=ff000000; c=d=g=h=0; a,e vary; checked=True |

At A R=6 the word-offset top-1 mass is **625/262,144 = 0.00238419**, compared with 2^-9 = 0.00195312; the whole-integer offset top-1 mass is 319/262,144 = 0.00121689. These are distinct statistics. The word-offset mode is (8043e7fc, ff000000, 00000000, 00000000, 8003e000, ff000000, 00000000, 00000000).

A has a 209-byte final input, four padded blocks, and index offset 208 (last block byte 16, word 4, bit 24). Literal C has a 145-byte final input, three padded blocks, and index offset 144 with the same final-block position. The coordinator fixes its tags at 64 rounds, whereas literal A computes the tags at R; both obey the same word-offset anchors. Old artifacts are preserved under `results/pre-fix/`.

| D own R | Common R | XOR max abs(z) | Offset max abs(z) | AND max abs(z) | Modal XOR |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | 3 | 512.000 | 512.000 | 298.616 | 32,957 |
| 2 | 5 | 512.000 | 257.219 | 299.374 | 1 |

Both D anchors show strong pair structure. Full-round formula comparisons and corrected A-anchor tests pass; the original contradictory C hash-versus-expand assertion is not used as a passing test.

## Thresholds, floors, and transfer

Cells give the largest firing own R / common R; “—” means no sampled round fired. Firing is strict greater-than. “Transfers” means at least one same-R crossing in A, B, and literal C, rather than equality of their largest crossings. C-expand is shown as a diagnostic and cannot cause a classification by itself.

### q999

| Statistic | Cutoff | A | B | C | D | C-expand |
| --- | ---: | --- | --- | --- | --- | --- |
| s1.bit_bias | 3.616832031 | 48 / 48 | 12 / 12 | 32 / 32 | 12 / 32 | 32 / 32 |
| s2.byte_chi2 | 344.908568359 | — | — | — | — | — |
| s3.xor_bias | 3.651738281 | 10 / 10 | 12 / 12 | 64 / 64 | 3 / 8 | 32 / 32 |
| s3.offset_bias | 3.819246094 | 10 / 10 | 12 / 12 | 10 / 10 | 2 / 5 | 12 / 12 |
| s3.xor_modal | 1.000000000 | 6 / 6 | 12 / 12 | 6 / 6 | 1 / 3 | 12 / 12 |
| s3.and_balance | 3.282542998 | 10 / 10 | 48 / 48 | 64 / 64 | 9 / 24 | 64 / 64 |
| s4.xor_bias | 3.701921875 | 10 / 10 | 48 / 48 | 8 / 8 | 1 / 3 | 10 / 10 |
| s4.offset_bias | 3.561625000 | 8 / 8 | 3 / 3 | 8 / 8 | 1 / 3 | 64 / 64 |
| s4.xor_modal | 1.000000000 | 8 / 8 | — | 8 / 8 | — | — |
| s4.and_balance | 4.779161191 | 32 / 32 | 16 / 16 | 32 / 32 | 1 / 3 | 64 / 64 |

| Statistic | Classification | Shared A/B/C firing rounds; otherwise individual firing rounds |
| --- | --- | --- |
| s1.bit_bias | layout-specific | A: 5, 16, 24, 48; B: 12; C: 4, 12, 32; D: 12 |
| s2.byte_chi2 | does not fire | A: none; B: none; C: none; D: none |
| s3.xor_bias | transfers | 2, 3, 4, 5, 6, 7, 8, 10 |
| s3.offset_bias | transfers | 2, 3, 4, 5, 6, 7, 8, 10 |
| s3.xor_modal | transfers | 2, 3, 4, 5, 6 |
| s3.and_balance | transfers | 2, 3, 4, 5, 6, 7, 8, 10 |
| s4.xor_bias | transfers | 2, 3, 8 |
| s4.offset_bias | transfers | 2, 3 |
| s4.xor_modal | layout-specific | A: 2, 3, 4, 5, 6, 7, 8; B: none; C: 2, 3, 4, 5, 6, 7, 8; D: none |
| s4.and_balance | transfers | 2, 3 |

### family_wise

| Statistic | Cutoff | A | B | C | D | C-expand |
| --- | ---: | --- | --- | --- | --- | --- |
| s1.bit_bias | 3.617187500 | 48 / 48 | 12 / 12 | 32 / 32 | 12 / 32 | 32 / 32 |
| s2.byte_chi2 | 344.994140625 | — | — | — | — | — |
| s3.xor_bias | 3.656250000 | 10 / 10 | 12 / 12 | 64 / 64 | 3 / 8 | 32 / 32 |
| s3.offset_bias | 3.820312500 | 10 / 10 | 12 / 12 | 10 / 10 | 2 / 5 | 12 / 12 |
| s3.xor_modal | 1.000000000 | 6 / 6 | 12 / 12 | 6 / 6 | 1 / 3 | 12 / 12 |
| s3.and_balance | 3.283679656 | 10 / 10 | 48 / 48 | 64 / 64 | 9 / 24 | 64 / 64 |
| s4.xor_bias | 3.703125000 | 10 / 10 | 48 / 48 | 8 / 8 | 1 / 3 | 10 / 10 |
| s4.offset_bias | 3.562500000 | 8 / 8 | 3 / 3 | 8 / 8 | 1 / 3 | 64 / 64 |
| s4.xor_modal | 1.000000000 | 8 / 8 | — | 8 / 8 | — | — |
| s4.and_balance | 4.781181917 | 32 / 32 | 16 / 16 | 32 / 32 | 1 / 3 | 64 / 64 |

| Statistic | Classification | Shared A/B/C firing rounds; otherwise individual firing rounds |
| --- | --- | --- |
| s1.bit_bias | layout-specific | A: 5, 16, 24, 48; B: 12; C: 4, 12, 32; D: 12 |
| s2.byte_chi2 | does not fire | A: none; B: none; C: none; D: none |
| s3.xor_bias | transfers | 2, 3, 4, 5, 6, 7, 8, 10 |
| s3.offset_bias | transfers | 2, 3, 4, 5, 6, 7, 8, 10 |
| s3.xor_modal | transfers | 2, 3, 4, 5, 6 |
| s3.and_balance | transfers | 2, 3, 4, 5, 6, 7, 8, 10 |
| s4.xor_bias | transfers | 2, 3, 8 |
| s4.offset_bias | transfers | 2, 3 |
| s4.xor_modal | layout-specific | A: 2, 3, 4, 5, 6, 7, 8; B: none; C: 2, 3, 4, 5, 6, 7, 8; D: none |
| s4.and_balance | transfers | 2, 3 |

The family-wise maximum removes **0** q99.9 crossings in A/B/C/D, of which **0** are isolated from neighboring sampled rounds; it removes 1 supplementary C-expand crossings. Every removed metric/construction/round is listed in the summary.

The q99.9 cutoff linearly interpolates the eight seed maxima. The requested family-wise cutoff maximizes over all seed/round null entries. The null function and inputs contain no round parameter, so each seed table is exactly reused across rounds; `null-rounds.json` explicitly records those entries, and maximizing over rounds cannot raise the cutoff beyond the maximum of the eight seed values. This rule is the requested empirical maximum, not a calibrated family-wise error probability, and isolated high-round crossings may remain.

## Measurement definitions and S4

S1 takes the maximum absolute bit z score over both outputs. S2 takes the maximum Pearson byte chi-square (255 degrees of freedom) over 64 byte positions. S3 takes the maximum per-bit XOR/whole-integer-offset bias, the largest full-XOR value count, and matching-bit AND balance against probability 1/4. Bit-bias z = (count−N/2)/sqrt(N/4); AND z = (count−N/4)/sqrt(3N/16). Output integers and counters are big endian; bit arrays are most-significant-bit first.

S4 fixes sec, replaces the first eight bytes of P by the big-endian counter c, evaluates out_c(0) for c=0 through 16,384, and applies the identical S3 statistics to all 16,384 adjacent overlapping pairs. Its eight nulls are SHAKE-256(prefix || sec || P(c) || byte(0),32), using the same eight prefixes as S1–S3. Overlap is therefore present in both measured and null pairs. All per-bit z arrays, byte chi-square arrays, modes, and configurations are saved in JSON.

## Round mapping and reproduction

Both round-parameterized permutations use their first R rounds. The sponge grid is the deduplicated inverse map round(common·24/64); common values are round(own·64/24), using nearest rounding with ties to even.

| Requested common R | D own R | Actual common R |
| --- | --- | --- |
| 2 | 1 | 3 |
| 3 | 1 | 3 |
| 4 | 2 | 5 |
| 5 | 2 | 5 |
| 6 | 2 | 5 |
| 7 | 3 | 8 |
| 8 | 3 | 8 |
| 10 | 4 | 11 |
| 12 | 4 | 11 |
| 16 | 6 | 16 |
| 24 | 9 | 24 |
| 32 | 12 | 32 |
| 48 | 18 | 48 |
| 64 | 24 | 64 |

```sh
/home/sdancer/neo/.venv/bin/python coordinator_check.py
/home/sdancer/neo/.venv/bin/python verify_engine.py
/home/sdancer/neo/.venv/bin/python run.py self-test
nohup /home/sdancer/neo/.venv/bin/python run.py measure --constructions A B C C-expand D null --s4 adjacent --workers 8 > measurement.log 2>&1 &
/home/sdancer/neo/.venv/bin/python run.py summarize
```

Generated fixtures, runtime versions, and public bytes are recorded in `environment.json`. Secrets are the 32-byte rows of SHAKE-256(sample-secrets-v1,32*N). Native/reference verification details are in `engine-verification.json`. The supplied reference and coordinator files are unchanged.
