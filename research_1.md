# Research 1 — Computational distinguishability of tagged SHA-256 digests

## Objective

Given 100,000 independently generated test digests, estimate how many more than 50,000 tags a computationally bounded classifier can identify correctly from the digest alone. Determine whether the measured advantage over 50% is consistent with sampling noise.

## Assumptions

For each sample, choose one of two fixed, distinct public byte strings, `tag_a` or `tag_b`, independently with equal probability. Draw a fresh, independent, uniformly random 32-byte suffix R. The classifier receives only the full 256-bit digest `SHA256(tag || R)`, where `||` denotes byte concatenation. The suffix and selected tag remain hidden.

## Measurement and interpretation

For a fixed classifier, let K be the number of correct predictions. Report K, accuracy, the estimated advantage in percentage points, and a 95% confidence interval for the advantage.

- Accuracy equals K / 100,000.
- Estimated advantage equals 100 × (K / 100,000 − 0.5) percentage points.
- Under chance performance, K follows a binomial distribution with 100,000 trials and success probability 0.5.

Treat all 100,000 samples as held-out observations. Specify the computational budget and decision rule before evaluation. Count a positive advantage as evidence above chance only if the confidence interval lies entirely above zero after accounting for any multiple comparisons.

The result applies to the evaluated classifier and resource budget. An inconclusive result leaves open the possibility of a smaller advantage or a different classifier performing better.
