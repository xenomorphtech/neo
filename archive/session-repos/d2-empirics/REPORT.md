# Structure in the observer-view residues

The experiment compares six datasets with independent uniform residues. Each of
eight controls per family preserves the observed row count, parity labels,
group labels, length labels, row order and R5 block positions. The three residue
columns are redrawn independently. The stated support excludes zero for k.
The controls test the measured properties against uniformity and independence
at the level of these statistics.

Reproduce the tables from this repository with
`/home/sdancer/neo/.venv/bin/python -B run.py`. The runner configures one BLAS
thread and uses the same seeds on each run.
The main six-family measurement took about 20 minutes and 21 seconds on
one CPU. The supplemental controls took a few seconds more.

## Findings by family

**F2, F5, and F6 contain exact row repetitions.** The three residue columns
have the same equality classes in each of these families, with parity also
constant within each repeated class. The independent-row controls give zero
tied k pairs in all eight replicates of each family. Under independent
uniform k, a union bound places the probability of any equal pair at
binom(N,2)/(n−1) or less, below 1.9 × 10^−68 at every observed family size.

- **F1 and F3** have no tied residues and three and two primary tail flags,
  respectively. The flags are isolated Fourier or parity excursions.
- **F2** has one sevenfold repeated residue triple at length 32 in each of
  its 64 groups. The repeats account for all 1,344 zero differences in R2.
  The measured rows establish equality of the outputs. The inputs would
  be needed to identify why those rows repeat.
- **F4** has no tied residues. Its largest bit-pair z is 5.309 at k bit 224
  and e bit 95. Conditioning on the bit margins gives an exact two-sided
  hypergeometric tail of 1.13 × 10^−7 for that pair. Bonferroni correction
  gives bounds of 0.0074 for the F4 bit-pair scan and 0.0443 across the six
  families’ bit-pair scans. This is suggestive within R3. The wider battery
  adds other searches, including F4's flagged R2 Fourier maximum.
- **F5** has 257 repeated pairs spanning groups 0 and 3. Those two groups
  contain the same ordered sequence of residue triples. R2 stays within a
  group, and each R5 block spans only 16 consecutive rows, so both scans
  miss these cross-group copies. The supplemental all-row collision audit
  captures them. The R5 k-only minimum is 0.638 against a lower control
  quantile of 0.642, a small excursion at the generic relation scale.
- **F6** has 1,024 short-member triples of equal rows, with four triples in
  every group. All 3,072 extended rows are distinct, and each extended row
  differs from its marked short partner. The within-group R2 scan sees
  3,072 ties in 70,656 pairs, while the 3,072 marked pairs yield zero ties.
  The exact repeats contribute 3,072/70,656 ≈ 0.0435 to the real part of
  every within-group difference coefficient. Their average contribution to
  a downward XOR one-probability shift is half that amount.

For F6, the supplemental controls keep the observed multiplicities while
redrawing the residue triples. Those weights give the marginal Fourier
mean an effective sample size of 6,144²/(1,024 × 3² + 3,072) = 3,072. Against
the supplemental controls, the k and s Fourier maxima, the bit-pair and
joint Fourier maxima, and all marked-pair statistics are within the
calibrated ranges. The e Fourier maximum, byte Walsh maximum, and three
k parity statistics still flag. The largest residual parity excursion is
the between-stratum Fourier contrast (0.1212 against 0.0905). The Walsh
maximum exceeds its interpolated quantile by only about 0.000011. These
repeat-matched flags retain the same eight-control resolution as the
primary flags. The exact repeats are the clearest departure.

## How to read the calibration

Each control contributes one statistic per table row. For scans, that
statistic already includes the search over frequencies, bit or byte indices,
or row blocks. The 99.9th and 0.1st percentiles are linear interpolants of eight
numbers and sit very near the largest and smallest controls, respectively.
With eight controls, the smallest one-sided rank-test p-value is 1/9. A tail
flag therefore marks an excursion beyond the interpolated control range. With
many table rows, even data drawn from the reference distribution can produce
several flags. The rows also share data and can flag together.

### R1–R4

- **R1** scans frequencies 1 through 64, then 127, 257, 4093 and 65537. It
  reduces each frequency–residue product exactly before conversion to a phase.
  Under independent uniform rows, the two Cartesian components at one
  nonzero frequency each have asymptotic variance 1/(2N). The magnitude then
  has approximately the Rayleigh tail exp(−Nt²). The leading-order maximum
  scale for M independent such magnitudes is √(ln M/N). The simulated
  maxima account for the actual frequency set.
- **R2** takes later minus earlier in file order for every unordered
  within-group pair. For F6 it also takes extended minus short over the
  consecutive marked pairs, separately. Each phase zⱼ contributes zⱼ times
  the conjugate of the prefix sum of phases at earlier rows in its group.
  The XOR one count at a bit is t(g−t) in a group of size g with t ones.
  Exact circular ranks count positive, negative and zero differences. These
  identities account for every pair and retain the measured orientation.
  Simulating the rows preserves pair overlap in the control statistics.
- **R3** reports the largest magnitude of √N times the Pearson bit
  correlation across all 256 × 256 positions. The byte Walsh scan takes
  the largest absolute mean of the sign of a masked XOR parity, encoding
  even as +1 and odd as −1. It uses 32 × 32 byte pairs and 255 nonzero masks,
  with the same mask applied to both bytes. Mask zero is the constant
  coefficient. The joint Fourier scan uses α = 1,…,4 and β = ±1,…,±4.
- **R4** reports maxima inside each fixed parity stratum and maxima of the
  between-stratum contrasts. The Fourier contrast takes a difference of
  complex coefficients before taking its magnitude. The bit and mean
  contrasts take differences of probabilities and means. Within each group,
  the matched comparison zips the two parity lists in file order, retains
  min(g₀,g₁) pairs, and orients each difference as parity 1 minus parity 0.
  Its Fourier, XOR and sign statistics use the R2 definitions.

## R5. Short relations in batches

Write b = 16 and let A be the one-row k residue matrix, or the two-row matrix
with k and e. The coefficient lattice is

```text
L = { c ∈ Z^b : A c = 0 mod n },     det(L) = n^rank(A mod n).
```

Eliminating the pivot columns modulo n gives an exact row basis with n on
the pivot diagonals and free-coordinate rows adjusted to satisfy the
congruences. The generators nI plus the k row describe n times the dual of
the one-equation coefficient lattice. For the two-equation case, the rows
(kᵢ, eᵢ, N unitᵢ), together with the two leading-coordinate modular shifts,
generate an embedded lattice. Its vectors with both leading coordinates zero
are (0, 0, Nc) for c in the common kernel. R5 reduces that section in
coefficient coordinates. Including the N scaling multiplies the measured
norm and Gaussian-heuristic radius by the same factor.

The scan uses exact fraction-free LLL with δ = 0.99. It measures the
shortest reduced basis row and verifies the reported vector against the
congruences. If V_b = π^(b/2)/Γ(b/2+1) is the unit-ball volume, the reported
ratio is the measured norm divided by r_GH = (det(L)/V_b)^(1/b). The
statistic is the minimum ratio among B scanned blocks. The default scans all
disjoint blocks when there are at most 128. Otherwise it chooses 128 evenly
spaced complete blocks from the available floor(N/b), including the first
and the last. Controls use the same indices. The table names the winning
block by its one-based inclusive row indices.

F2 and F6 have the same minima of 1.97 × 10^−5 for k and 3.01 × 10^−10 for
the common kernel. In the winning blocks, two rows share both residues,
and coefficients +1 and −1 on those rows give a vector of norm √2. The
ratios differ because the rank-two Gaussian radius is much larger. The
other families’ block minima are all between 0.638 and 0.800, near their
seed-level control ranges.

A random lattice generically contains relations with norms of order r_GH.
Under a Poisson volume approximation, a radius t r_GH encloses about t^b
nonzero lattice vectors on average per block, or about t^b/2 unoriented
pairs. Across B blocks, the expected number of such pairs is about B t^b/2.
To make a chance relation unlikely at a heuristic probability scale p, a
structural relation would need norm on the order of

```text
r ≲ r_GH (2p/B)^(1/b).
```

For an exhaustive disjoint scan B = floor(N/b). For the capped scan, B is
the reported number of tested blocks. A scan of overlapping windows would
need its own calibration. For b = 16 and B = 128, the approximation gives
ratios of about 0.77 for a chance count of order one, and 0.50 for p = 0.001.
The Poisson estimate concerns true short vectors and can be rough in
dimension 16. LLL returns a basis, so its shortest row can overestimate
the true shortest norm. The seed-level minimum gives the algorithm-specific
comparison. A convincing excess would sit substantially below that
comparison and below the generic extreme-value scale, or recur with a
consistent relation across independent blocks.

## R6. Information and reduction heuristics for known high bits

Suppose m rows share a uniform hidden scalar and their multipliers are
independent and uniform in the model. Knowing the top ℓ bits of each k fixes
an interval of width at most W = 2^(256−ℓ). For a fixed wrong scalar, each
predicted residue is uniform modulo n under the multiplier model. The
probability it satisfies every interval is approximately (W/n)^m. The
expected number of surviving wrong scalars is about

```text
(n−1)(W/n)^m ≈ 2^(256−mℓ).
```

The same expression upper-bounds the probability of any wrong survivor by
the union bound, up to the residue-space and interval-width approximations.
The information threshold is about m = 256/ℓ, with further samples needed
for high-probability uniqueness. For example, an expected wrong-survivor
count at most 2^(−h) calls for roughly mℓ ≥ 256+h. It is the known ℓ bits per
row that contribute information. The quantity 256−ℓ controls the size of
the residual uncertainty interval.

A geometric heuristic compares the residual radius with the spacing of
unrelated candidates. The candidate residue vectors form an affine copy of
a line with n points in the n^m residue space when at least one multiplier
is nonzero. The associated integer lattice has covolume n^(m−1), so the
volume of an admissible box in units of this covolume is W^m/n^(m−1),
recovering the counting scale. Centered uniform residuals have typical
Euclidean radius approximately R = W√(m/12), and a Gaussian estimate for
the unrelated-candidate radius is r = n^(1−1/m) V_m^(−1/m).

Let G(D,δ) ≥ 1 denote the effective separation factor required by the
reduction in dimension D. A sufficient separation in this heuristic is
G(D,δ)R ≲ r. Taking base-two logs gives

```text
mℓ ≳ 256 + m log₂ G(D,δ) + m log₂(√(m/12) V_m^(1/m)).
```

The shape term comes from comparing a box-distributed residual with a ball.
The gap factor depends on the reduction and on the dimension of its lattice
representation. For scale, the worst-case LLL first-vector approximation to
the shortest vector in dimension D grows as
(δ−1/4)^(−(D−1)/2), for δ > 1/4. Inserting that growth as an illustrative gap
model yields an overhead of m(D−1) log₂(1/(δ−1/4))/2 plus the shape term.
The shortest-vector approximation guarantee concerns a homogeneous lattice.
The gap model and the Gaussian spacing estimate for this shifted problem
are heuristics. Their combination gives an estimated separation scale.

For a fixed parity on the bits of independent k values, write
Pr(parity = 1) = 1/2 + ε. The sampling standard deviation of the estimated
probability bias near the null is 1/(2√N). Its Walsh coefficient has
magnitude 2|ε| and sampling standard deviation 1/√N. A fixed significance
and power target requires N proportional to 1/ε² for a specified parity.
Searching many masks increases the required signal, and the measured masks
cover specific byte-level and bit-pair parities. At N = 2^16, a single
parity's one-SD probability-bias scale is 2^−9. A 2^−11 bias is a quarter
of one SD even before scanning masks. The stronger proposed detection floor
is unsupported for single-row parity bias at this sample size. The prefix
model supplies exact per-row interval constraints, whereas a parity bias
describes a population frequency. The corresponding sample thresholds
measure different quantities.
