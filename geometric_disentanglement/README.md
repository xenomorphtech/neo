# Geometric disentanglement on the Boolean cube

**When can one input feature be read from the output, regardless of how the other inputs vary?** If that fails, how many output bits must change to make it true while keeping the output histogram identical?

Consider a table of tile designs. Each row has a shape, a texture and an observed binary pattern. We want the pattern to determine shape for every texture. The pattern may still convey texture. This is a one-sided notion of disentanglement. It does not require recovery of texture or identification of unknown latent factors.

## The main geometric result

Take every m-bit pattern twice. Give half the patterns shape 0 and the others shape 1. Exchange the shapes on one row each at two oppositely labelled patterns u and v. The resulting table has two ambiguous patterns. Every decoder misses at least two rows, and two row changes suffice to restore perfect decoding while preserving pattern frequencies.

**The minimum number of output bit changes is exactly twice the Hamming distance between u and v.** This holds even if the decoder can be completely redesigned. In dimension 8 the same prediction error can therefore cost 2 or 16 bit changes. The proof works for every positive even multiplicity. See [Theorem 4](theorems.md#theorem-4--distance-between-two-ambiguous-outputs).

## Reading guide

- [Foundations and literature](foundations.md) gives an exact criterion for a nonconstant invariant and explains why extra coordinates alone cannot create one.
- [Theorems and proofs](theorems.md) develops the cost of preserving the histogram, an exact finite bound on that cost, and the effect of Hamming geometry.
- [Verification](verify.py) checks the formulas independently on small tables using only Python's standard library. Run `python3 geometric_disentanglement/verify.py` from the repository root. [Results](checks.txt) record the tested sizes.

The proofs are mathematical arguments with finite computational checks. The finite envelope and distance construction were derived for this note. Their publication priority is unknown. The support criterion, majority rule, and matching principles have established precedents. The model assumes a specified target feature and full access to the finite table. It makes no claim about finding an unknown factor from unlabeled samples or efficient recovery in a particular application.

## Open question

For a fixed dimension, even multiplicity at least four and number of ambiguous outputs, what is the largest minimum bit cost when each ambiguous output has exactly one minority row? The parity argument in Theorem 4 gives a lower bound by pairing odd vertices. With more than two vertices, those pairs may disagree with the directions required by the two labels. Determining when the bound is attainable would extend the two-vertex result.
