# Structured inputs through the reduced-round map

F3 and F6 share the lowest observed floor at **R = 5**. F2 and F5 first clear at **R = 14**. [Full flag table](RESULTS.md)

## Round schedule

Each compression consumes one original block word per round in the tested grid. With zero-based round indices, index 7 consumes the last of the eight free words in the first input block and the last word of a 32-byte message in the next block. Index 15 consumes the last word of a full 16-word block. A change in a word beyond the current cutoff has no effect in that compression. A change in the last few consumed words has few rounds to propagate before feed-forward. The tested grid ends before any expanded schedule word enters a round.

F3 draws fresh variation in the earliest message words, so its observed statistics clear even at five rounds, when the compression has consumed only words 0 through 4. F6 likewise draws a fresh random base for each pair. The two members share the first padded message block, and the extension processes one or two further blocks to produce its output. At R = 4, Walsh flags in both families. The serial XOR, paired XOR, and paired difference also flag for F3. These four statistics clear for both families at R = 5.

The F2 base and one-bit variants often share the whole consumed prefix at low rounds. Many of its longer messages also share prefixes and vary in later words. At R = 12, the F2 marginal bit and byte tests have cleared and the serial XOR, paired XOR and difference, and Walsh tests still flag. F5 retains a Walsh flag at R = 12, with a score of 21.44 against a cutoff of 7.26. Its other statistics clear at that round. Comparing F2 and F5 involves changes in the signer count, rows per signer, and mask as well as the secret structure.

## Sampling

Each family uses 65,536 rows at every tested round count. The sweep holds each signer's secret, mask, and free input fixed across rows and across round counts. The eight public input words are common to all families and signers. The generator uses input seed 620216.

| Family | Signers | Message construction per signer |
|---|---:|---|
| F2 | 64 | A common 32-byte base, its 256 one-bit variants, and six messages formed by appending random bytes to reach lengths 55, 56, 57, 63, 64, and 65. The remaining rows cycle through fresh suffixes at those six lengths and extensions of the initial 55-, 56-, and 65-byte messages to 72, 96, and 128 bytes, respectively. |
| F3 | 64 | One row with the fixed 32-byte base and 1,023 distinct 32-byte messages from a shared bank of 4,096 random messages. Successive signers use successive slices of a shuffled bank, wrapping at its end. |
| F5 | 5 | The F2 design. The five secrets are 1, the 32-byte pattern with value 1 in each byte, 2¹²⁸−1, n−1, and one nonzero 32-bit word in word position 5 (zero-based). The masks are zero to preserve the structured free inputs. The first signer supplies 13,108 rows and the other four supply 13,107 each. |
| F6 | 64 | 512 adjacent pairs per signer. Each pair starts with a fresh random 32-byte message. Its partner appends that message's padding followed by a suffix of 0, 3, or 64 random bytes, cycling through the three suffix lengths. The embedded padding length field counts the 128 bytes already processed before the message. |

F2, F3, and F6 draw the fixed secrets and masks independently. The runner processes every padded message block for the longer inputs. The supplied self-test passed its bundled scalar-compression comparison. The optional full-round cross-check requires a reference outside this checkout. The runner also checked variable-length processing against the bundled scalar reference at all measured round counts and at 64 rounds, and checked agreement with the supplied vector path for 32-byte messages.

## Statistics and calibration

The earlier battery and the reference filename in the brief are absent from the checkout. The runner uses the bundled scalar reference and implements these definitions.

| Statistic | Definition |
|---|---|
| Bit max, Bit χ² | Maximum absolute bit z-score against a fair bit and sum of squared bit z-scores over the 256 output positions. |
| Byte χ², Serial χ² | Sum of the 32 per-position Pearson χ² statistics against uniform bytes. The serial input is the XOR of consecutive outputs in emitted row order. |
| Rand × t | Maximum absolute centered bit correlation between the output and the signer's fixed 256-bit free input, scaled by √(N−1) for N rows. The scan uses bit pairs with variance on both sides. |
| Stuck | Minimum minority count over every signer and output bit. |
| XOR χ², Diff χ² | The same byte χ² statistic on the big-endian bytes of the XOR and modular difference of paired values. Each value is the integer output reduced modulo n. |
| Fourier | Maximum modulus of the mean complex phase of the paired differences over integer frequencies 1 through 64 in Zₙ. |
| Walsh | Maximum absolute centered parity correlation over all pairs of output and available message-byte positions and all nonzero byte masks on both sides. Each position uses rows where the message byte exists. The scan uses parities with variance on both sides and scales by √(N−1) for N participating rows. |

Paired statistics use the base against each one-bit variant for F2 and F5, then disjoint adjacent pairs of the remaining rows. They use disjoint adjacent rows within each signer for F3 and the constructed pairs for F6.

Each family's eight null replicates replace the outputs with independent uniform 256-bit strings and preserve the actual messages, free inputs, row order, signer boundaries, and pairings. The null seeds are 620300 through 620307 and are reused across round counts. For each statistic, the cutoff is the most extreme null result extended by one observed null range in the flagging direction. Scores above that cutoff flag, except for the minority count, where scores below it flag. This rule defines a screening threshold from eight draws. A clear row records the outcome of this battery at this sample size.

## Reproduction

Run the sweep from the repository root to regenerate the table and print the observed scores and calibration cutoffs.

```sh
/home/sdancer/neo/.venv/bin/python -B run.py
```
