# How long can a single ambiguity survive?

For complex signals on a finite cycle, the occupied frequencies determine the minimum degree of exact translation-invariant Fourier products needed to distinguish signals up to shift. There is an integer generation test for every support. A family of examples shows that even after only **two** possible translation classes remain, the next distinguishing measurement can have arbitrarily high degree.

## The first example

On a cycle of length 121 take the five frequencies $1,3,9,27,81$. Fix any nonzero complex Fourier coefficients on these indices and set every other coefficient to zero. Form a second spectrum by multiplying the coefficient at $k$ by $e^{\pi i k/121}$.

* All invariant products through degree four agree.
* A translation would multiply the first coefficient by a 121st root of unity. Our multiplier raised to the 121st power is $-1$, ruling out a translation.
* The product $F(1)F(3)F(9)F(27)F(81)$ is invariant because the five indices sum to 121. It reverses sign and distinguishes the two signals.

The extra factor of two is invisible to a rank check. The earlier [small-cycle census](census.csv) did not encounter it.

## The exact criterion for arbitrary support

Let $S\subseteq\mathbb Z/N$ be the exact support of the complex DFT. Only cyclic translations are identified. Compare every product with ordinary factors indexed by a list $u$ and conjugated factors indexed by $v$, allowing repetitions. The degree is $|u|+|v|$ and invariance requires equal sums modulo $N$. A frequency outside $S$ makes the product zero.

Write $c(u)$ for the integer vector counting occurrences. Define

$$L_d=\left\langle c(u)-c(v) : u,v\text{ in }S,\quad |u|+|v|\le d,\quad \sum u=\sum v\pmod N\right\rangle_{\mathbb Z}.$$

For $d\ge2$ the measurements separate every pair on $S$ **if and only if** $L_d=L_N$. This also handles $d>N$. The threshold is one for a support consisting only of zero, and zero for the empty support. When a nonzero frequency occurs, degree one cannot see its magnitude.

The [Lean proof](../../Neo/FourierSupport.lean) uses a free abelian group with one generator per frequency. Only supported coordinates occur in the generated subgroups. Cancelling a common frequency in two lists preserves their signed vector, so the list definition is equivalent to bounding the sum of the absolute entries of the vector. Every integer vector of modular weight zero is represented by its positive and negative parts. The theorem `stabilizes` places all such relations in $L_N$.

1. Degree two fixes the magnitudes, so any two candidates differ by unit phases $r_k$. Their measurements agree exactly when $\prod_k r_k^{z_k}=1$ for every $z\in L_d$ (`mixed_act` and `act_of_power`).
2. If $L_d=L_N$, agreement extends through degree $N$. The [finite orbit separation theorem](../../Neo/FiniteSpectrum.lean) gives a shift.
3. Otherwise choose a missing relation and pass to the quotient by $L_d$. A character into the rational circle separates its nonzero class from zero. Embedding that circle into the complex unit circle produces phases that preserve every short measurement and change a longer one. This works for **every** spectrum on the support (`ambiguity`).

This is a fixed-support, mixed-product formulation. For related formulations see [Domokos on separating monomials](https://arxiv.org/abs/1602.06597) and [Blum-Smith et al. on rational invariant degree](https://arxiv.org/abs/2303.05626). The distinction between independent vectors and generating a lattice also appears in [Geometry of numbers and degree bounds for rational invariants](https://arxiv.org/abs/2604.18876). These references motivate the comparison. No priority claim is made here.

## An unbounded gap

Choose any $p\ge5$ and put

$$N=1+3+\cdots+3^{p-1}=\frac{3^p-1}{2},\qquad S=\{3^i:0\le i<p\}.$$

| Frequencies | Cycle length | Classes at degree 4 | First separating degree |
|---:|---:|---:|---:|
| 5 | 121 | 2 | 5 |
| 6 | 364 | 2 | 6 |
| 7 | 1,093 | 2 | 7 |
| 10 | 29,524 | 2 | 10 |
| 20 | 1,743,392,200 | 2 | 20 |

These are evaluations of a general theorem. The regression suite independently enumerates the cases $p=4,5,6$ only.

### Why degree four leaves at most two classes

One degree-four measurement per step suffices to enforce $r_{3k}=r_k^3$, including the last step from $3^{p-1}$ back to 1. Thus $r_k=a^k$ on $S$ and $a^{2N}=1$. There are at most two translation classes because $a^N$ is either $1$ or $-1$, and two choices with the same sign differ by a translation. In integer coordinates the relations $3e_i-e_{i+1}$ with cyclic indices imply $e_i=3^i e_0$ and $2Ne_0=0$ in the quotient. This proves full rank on the supported coordinates by degree four.

### Why all intermediate degrees fail

Take any invariant product of degree $d<p$. Multiply its two lists of frequencies by $3^j$ modulo $N$ and use the least nonnegative representatives. Let $A_j,B_j$ be their ordinary sums. As $j$ runs from zero to $p-1$, each factor visits every supported frequency exactly once, so

$$\sum_{j=0}^{p-1}(A_j+B_j)=dN<pN.$$

For some rotation, $A_j+B_j<N$. The two sums are equal modulo $N$, so they must be equal as integers. Each rotation on $S$ is also multiplication by three modulo $2N$, since $3^p=2N+1$. Undoing the rotation modulo $2N$ shows that the original signed sum is divisible by $2N$. Thus **every** short product survives the phase change $a=e^{\pi i/N}$. There are exactly two classes at every degree from 4 through $p-1$.

### The one measurement that resolves the ambiguity

Multiply all $p$ occupied coefficients together. The sum of their frequencies is $N$, so this product is translation invariant. Its multiplier is $a^N$. Determining its sign relative to either candidate resolves the ambiguity. In particular, power, the neighboring degree-four measurements, and this one degree-$p$ measurement suffice. This last measurement is indispensable in degree, although other degree-$p$ products may also work.

In [the Lean development](../../Neo/FourierTernary.lean), `obstruction` is the rotation argument, `coordinate` and `coordinate_order` give the quotient calculation, and `family` proves existence at every $p\ge5$. Theorems `sign_choice`, `opposite` and `resolve` establish the two signs, their attainability and sufficiency. The proof of `resolve` assumes agreement on all products through degree four or higher. The smaller measurement subset follows from the displayed recurrence.

## Verification and limits

Run from the repository root with the pinned Lean toolchain and SymPy 1.14.0.

```sh
lake build Neo.FourierTernary Neo.FourierBand
.venv/bin/python -B research/finite-spectrum/test_census.py
```

The mathematical criterion and family are checked in Lean. The Python Hermite-normal-form implementation has regression tests and remains outside the verified code. The results assume exact complex coefficients and all invariant products through the cutoff. They give no noise tolerance or sample complexity bound. The support family need not arise from a real or binary signal.
