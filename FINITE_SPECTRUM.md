# How much of a finite signal survives translation averaging?

[Lean proofs](Neo/FiniteSpectrum.lean) · namespace `FiniteSpectrum` · run `lake build Neo.FiniteSpectrum`

For a complex sequence on a cycle of length $N>0$, the **worst-case minimum degree is $N$**. If every Fourier coefficient is nonzero and $N\ge3$, **the minimum drops to three**. These are exact identification results up to cyclic translation. The measurements include all permitted products through the stated degree, with repeated frequencies allowed. The degree does not count how many measurements we take.

## What the measurements see

Write $F$ for the unnormalized DFT of $f$. Translation $f(x)\mapsto f(x+t)$ multiplies $F(k)$ by $e^{2\pi i kt/N}$ (`shift_dft`). Hence the product

$$
M_{u,v}(F)=\prod_{i\in u} F(i)\ \overline{\prod_{j\in v} F(j)}
$$

is invariant whenever the two lists have equal sums modulo $N$. Its degree is their combined length. The predicate `mixed d` compares every such product through degree $d$. The predicate `agrees d` uses just the products with an empty second list.

### 1. Equal power can hide different patterns

Take $A=\{0,1,4,6\}$ and $B=\{0,1,3,7\}$ in $\mathbb Z/12$. Their indicators have the same mean and the same pair counts at every lag. No shift or reflected shift relates them. Yet the number of $x$ with $x,x+1,x+4$ all present is **one for A and zero for B**.

The DFT of the pair correlation is $|F(k)|^2$ (`corr_dft`). The two-dimensional DFT of the triple correlation is $F(k)F(l)\overline{F(k+l)}$ (`triple_dft`). Invertibility turns the unequal count into a proof of unequal bispectra. See `Twelve.pairs`, `no_dihedral`, `equal_power`, `witness` and `different_bis` in the same namespace.

### 2. Which order suffices?

| Signal class | Result | Lean declarations |
|---|---|---|
| Arbitrary complex signals | All degrees through $N$ suffice, even without conjugates. Every lower cutoff fails for some pair, even with conjugates. | `complete_iff`, `mixed_iff`, `sharp` |
| Nonvanishing DFT, $N\ge3$ | Power and bispectrum suffice. All mixed products through degree two can still fail. | `dense_iff`, `dense_three`, `dense_lower` |
| One fixed frequency $k$, unit amplitude | The first possible phase distinction is at $q=N/\gcd(N,k)$. | `spike_mixed`, `spike_iff`, Mathlib's `ZMod.addOrderOf_coe` |

**Why $N$ suffices.** Encode a spectrum $H$ as a linear form $L(H)=\sum_k X_k H(k)$ with independent formal variables. For a target spectrum $G$, form the polynomial

$$
P_G(F)=\prod_{t\in\mathbb Z/N}\big(L(\mathrm{phase}_t F)-L(G)\big).
$$

Translating $F$ permutes the factors. Sum the expansion over all translations. Character orthogonality kills every term whose frequencies have nonzero sum. The other terms use at most $N$ factors from $F$. Agreement on those products gives $N P_G(F)=N P_G(G)=0$. The polynomial ring has no zero divisors, so some factor vanishes. Injectivity of $L$ gives the required translation. The proof uses `orbit_sum`, `transfer`, `full_sum` and `form_injective`.

**Why the bound is sharp.** Put all Fourier mass at frequency one. Compare amplitudes $1$ and $e^{\pi i/N}$. Below degree $N$, a nonzero invariant must use equally many ordinary and conjugated copies, so their phases cancel. At degree $N$ the pure powers are $1$ and $-1$. For general $k$, the same counting argument uses the additive order $q$ of $k$. Two amplitudes give translates exactly when their $q$th powers agree. On a 12-cycle, frequencies 1, 3 and 6 have orders 12, 4 and 2.

**Why degree two can fail even with full support.** Compare the all-ones spectrum with the spectrum equal to one at zero and minus one elsewhere. All invariant products through degree two agree. For $N\ge3$, the bispectrum at $(1,1)$ changes sign.

### 3. What survives a change of basis?

A unit impulse occupies one sample and has power one at every Fourier frequency (`spike_dft`, `impulse_flat`). Flat power alone cannot certify randomness. For any invertible complex linear coordinate map $U$, the translated coordinates are acted on by $U T_t U^{-1}$. Whether two signals are translates is preserved under that change (`basis_iff`).

For a concrete random model, draw a uniform cyclic shift of a fixed sequence. Each ordinary Fourier product has expectation zero unless its frequencies sum to zero, in which case it equals the original product. Lean sums over shifts, leaving the common factor $N$ in `moment_formula`. Equality of these moments through degree $N$ is equivalent to equality of translation orbits (`moment_iff`).

### 4. Exactly what ambiguity remains?

Equal power allows independent unit phases $G(k)=r(k)F(k)$ (`power_fiber`). Equal bispectra impose precisely the additional equations

$$
r(x+y)=r(x)r(y)\qquad\text{when } F(x)F(y)F(x+y)\ne0.
$$

This is an equivalence for every support (`fiber`). With full support the equations make $r$ a character, hence a translation. With gaps, the surviving equations describe every remaining ambiguity. The single-frequency example shows how few equations may survive.

## Scope

The results concern exact complex signals and translations. Reflection is checked separately for the example. The general bound need not be sharp for binary or real signals. The uniform-shift model does not settle testing against arbitrary random ensembles, noisy measurements, or finite sample sizes. A further question is how to read the minimum degree directly from an arbitrary prescribed Fourier support.
