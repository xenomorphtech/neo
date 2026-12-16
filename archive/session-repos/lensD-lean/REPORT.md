# Masked two-step random function

All five results are proved in [MaskedOracle/Basic.lean](MaskedOracle/Basic.lean)
under the `MaskedOracle` namespace. The project uses Lean 4.37.0 and imports only
`Std`. There are no `sorry` proofs, added axioms, or remaining proof obligations.

## Finite model

A word `D` is a `BitVec 256`, and $N=2^{256}$. The function `xor` uses bitwise
XOR. For fixed $d$, `twoStep H d a` evaluates $H(d \mathbin{\oplus} a)$.

Core and Std lack Mathlib's `Fintype` and `Finset`. The local structure
`Space α` stores an exhaustive list with a proof that it has no duplicates.
`Space.card` is its length. For a decidable event, `Space.count_filter`
identifies `Space.count` with the filtered length. `Space.prob` divides that
count by the cardinality in `Rat`. All sample spaces used for probabilities
in the theorems are nonempty.

`Space.tables` enumerates functions from `Fin m` by adjoining a first value
to each shorter table. The empty domain has one table. The bijection
between words and `Fin N` turns these tables into actual functions on words.
`Space.card_tables`, `card_words`, and `card_functions` give the sizes
$b^m$, $N$, and $N^N$, respectively. The product enumeration `samples`
includes each pair in $\Omega=D\times(D\to D)$ exactly once. This models
independent uniform choices of $a$ and $H$. Theorem `card_samples` gives
$|\Omega|=N\cdot N^N$.

The large enumerations are marked `noncomputable` to keep Lean from
materializing them at program startup. Their definitions and the proofs of
exhaustiveness and uniqueness remain available to the kernel.

## Theorems

| Task | Lean results | Statement |
| --- | --- | --- |
| T1 | `xor_twice`, `xor_bijective`, `xor_count` | XOR by $d$ is its own inverse and each target has exactly one preimage. |
| T2 | `eval_count`, `eval_prob` | Exactly $N^{N-1}$ functions satisfy $H(x)=y$, with probability $1/N$. |
| T3 | `twoStep_count`, `twoStep_prob`, `twoStep_independent` | Exactly $N\cdot N^{N-1}$ pairs yield $y$. The probability is $1/N$ for every $d$. |
| T4 | `pair_count`, `pair_prob` | For $x\ne x'$, each ordered output pair has probability $1/N^2$, including when $y=y'$. |
| T5 | `words_toNat`, `residue_count_split`, `residue_count`, `scaled_error`, `totalVariation_eq` | The residue counts and the exact distance follow from the quotient and remainder below. |

For T2, XOR by a fixed output difference gives an involution of the
function space that exchanges any two target events. For T4, one XOR
difference is used at $x$ and another everywhere else, including $x'$.
`Space.count_involution` preserves counts, and `Space.balanced` converts
equal counts into a cardinality identity by summing over the outputs.
T3 sums the T2 count over masks.

## Residue counts and total variation

Write $N=qn+r$ with $0\le r<n$. For $0<n\le N$ and $0\le k<n$,
the first $q$ complete blocks each contribute one preimage of $k$.
The last block contributes one precisely when $k<r$. Hence

$$
c_k=q+\mathbf{1}_{k<r}
=\left\lfloor\frac{N-k+n-1}{n}\right\rfloor.
$$

The restriction $k<n$ matters because larger values cannot occur as
remainders. For each of the first $r$ residues the absolute probability
error is $(n-r)/(Nn)$. For each of the other $n-r$ residues it is $r/(Nn)$.
The definition `totalVariation` uses the rational sum of absolute differences.
Theorem `totalVariation_eq` proves that it equals `tvFormula` for every $n>0$.

$$
\mathrm{TV}
=\frac12\sum_{k=0}^{n-1}\left|\frac{c_k}{N}-\frac1n\right|
=\frac{r(n-r)}{Nn}
=\frac rN\left(1-\frac rn\right).
$$

The proposed factor $1-1/n$ needs to be $1-r/n$ because the final
block contains $r$ residues. For example, $n=6$ gives $r=4$ here, so the
two factors are $5/6$ and $2/6$, respectively.

## Numerical result and verification

For $n=2^{256}-(2^{129}+2^{32}+977)$, `example_parameters` proves that
$n$ is in range and $r=2^{129}+2^{32}+977$. Theorem `example_exact` gives
the exact rational fraction. Theorem `example_bounds` certifies

$$
5.877471754111437\times10^{-39}
<\mathrm{TV}<
5.877471754111438\times10^{-39}.
$$

Both numerical proofs use `decide +kernel` after rewriting by proved
equalities. No floating-point approximation enters the proofs. Checking
the main results with `#print axioms` showed only `propext`,
`Classical.choice`, and `Quot.sound` across the results.

Run the following commands to build the project and print the modulus and
exact fraction.

```sh
export PATH="$HOME/.elan/bin:$PATH"
lake build
lake exe maskedoracle
```
