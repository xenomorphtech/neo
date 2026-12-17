# Prescribing the ambiguity of finite Fourier measurements

**Any finite abelian group can survive from degree three through any prescribed finite degree.** The construction uses a single cyclic signal. Its support depends on the group and the desired duration. At each of these degrees every signal on the chosen support has the prescribed ambiguity, modulo translations.

For example, consider two independent binary choices on a cycle of length 4,840. Below are the results of enumerating the signed relations on the combined cycle and computing their Smith normal form.

| All measurements through degree | Remaining ambiguity | Translation classes |
|---:|---|---:|
| 3 | Two independent signs, $C_2\times C_2$ | 4 |
| 4 | One sign, $C_2$ | 2 |
| 5 | Trivial | 1 |

Counting four classes at degree three would leave open the possibility of a cyclic group of order four. The two invariant factors distinguish these possibilities.

## Setting and theorem

Take complex signals on $\mathbb Z/N$ and the [mixed Fourier products](SUPPORT.md) of total degree at most $d$. Only translations are identified. Degree two fixes the powers. For two spectra on the same exact support, write their ratio as $r_k$ on each occupied frequency. The unit-valued ratios preserving all measured products form an abelian group under pointwise multiplication. The ambiguity group is its quotient by the translation phases. This explains both the restriction to abelian groups and why the result is independent of magnitudes.

Given positive integers $q_1,\ldots,q_s$ and a finite $D\ge3$, there is a cycle and a support for which the ambiguity group is

$$C_{q_1}\times\cdots\times C_{q_s}\qquad(3\le d\le D).$$

[FourierAmbiguity.lean](../../Neo/FourierAmbiguity.lean) proves the result in terms of an additive label map. Its image is exactly the tuples of circle elements killed by their corresponding $q_i$, with all unused entries zero. Its kernel consists exactly of translations. Thus two candidates represent the same translation class if and only if their labels agree, by applying the kernel statement to their ratio. Each coordinate group is the group of $q_i$th roots of unity. The passage from cyclic factors to arbitrary finite abelian groups uses the [finite abelian group structure theorem](https://leanprover-community.github.io/mathlib4_docs/Mathlib/GroupTheory/FiniteAbelian/Basic.html). The Lean statement takes the list of cyclic orders as input.

## One cyclic factor with an exact cutoff

Fix $q\ge2$, $p\ge4$, $b=q+1$ and

$$N=1+b+\cdots+b^{p-1},\qquad S=\{t b^i\bmod N:1\le t\le q,\ 0\le i<p\}.$$

The intermediate frequencies with $t>1$ lower the degree needed to propagate phases. Every step $k+tk=(t+1)k$ uses a degree-three product. The step with $t=q$ reaches the next power of $b$. The last step returns to frequency one because $b^p=qN+1$.

Writing $a=r_1$, the steps force $r_{t b^i}=a^{t b^i}$ and $a^{qN}=1$. Here $t b^i$ in the exponent is the **unreduced integer**. The surviving label is $a^N$. It ranges over all $q$th roots of unity, and it equals one exactly for shifts. The point requiring proof is that no other relation of degree below $p$ can reduce this range.

### Why no shorter product helps

Represent the ordinary and conjugated factors as two lists of digits $(t,i)$. Rotate every index by $j$ modulo $p$ and sum the unreduced values $t b^{(i+j)\bmod p}$ separately on the two sides. Call their absolute difference $D_j$. Every $D_j$ is a multiple of $N$. If any $D_j=0$, the original sums agree modulo $qN$, since the same rotation is multiplication by $b^j$ modulo $qN$ and $b^p=1\pmod{qN}$.

Otherwise $D_j\ge N$ throughout. Write $M=qN$ and let $h_j$ count the factors on both sides whose exponent wraps during the next step. Each wrapping factor subtracts $tM$ from its rotated value, so

$$b D_j\le D_{j+1}+q h_j M.$$

Set $P_j=\lfloor(D_j-N)/M\rfloor$. Then $P_j+1\le P_{j+1}+h_j$. Indeed, if $h_j>P_j$ this is immediate. Otherwise substitute $D_j\ge N+P_j M$ into the preceding bound to get $D_{j+1}\ge N+(P_j+1)M$.

Summing around the cycle cancels the $P_j$ terms and gives $p\le\sum_j h_j$. Each factor wraps exactly once, making the sum equal to the degree. Consequently every relation of degree less than $p$ lifts to equality modulo $qN$. This proves sufficiency of the phase assignments above, including consistency whenever a frequency has more than one description.

At degree $p$, the product of the coefficients at $1,b,\ldots,b^{p-1}$ has multiplier $a^N$. It distinguishes every remaining class. Thus the first separating degree is exactly $p$ for $q\ge2$.

## Combining independent factors

Choose pairwise coprime block lengths $N_i$ and place each support on its own coordinate axis in the Chinese remainder representation of $\mathbb Z/(\prod_i N_i)$. A relation splits into a relation on each axis, each of degree no larger than the original. Conversely every block relation is present in the combined system. This applies equally to all-degree relations, so it respects the quotient by translations.

For a new block choose $p$ prime and larger than both $D$ and the product of earlier lengths. If a prime $r$ divided both the earlier product and the new length, $b^p=1\pmod r$ would force the order of $b$ to divide both $p$ and $r-1$. Thus $b=1\pmod r$, and the new length would be $p\pmod r$, impossible. This proves existence. The recipe can produce very large cycles. Any shorter block lengths satisfying the same coprimality conditions also work.

In the example, $(q,p)=(2,4)$ and $(2,5)$ give lengths 40 and 121. The two supports are placed on the axes by multiplying their coordinates by 121 and 4,720, respectively, modulo 4,840. These multipliers have residues $(1,0)$ and $(0,1)$.

## Verification

| Lean theorem | Content |
|---|---|
| `lift_short` | Every relation of degree below $p$ lifts to the larger cycle. |
| `plateau`, `single`, `single_kernel` | Full phase description, attainable labels and their kernel. |
| `collapse` | Agreement through degree $p$ implies agreement at every degree. |
| `join_iff`, `fresh`, `realize` | Independent composition, coprime lengths and finite lists of factors. |
| `phase_test`, `fourier` | Translation from indexed phase equations to mixed measurements on actual Fourier supports. |

Run from the repository root with the pinned Lean toolchain and SymPy 1.14.0.

```sh
lake build Neo.FourierAmbiguity
.venv/bin/python -B -m unittest discover -s research/finite-spectrum -v
```

[Independent tests](test_ambiguity.py) check cyclic orders 2 through 5 at $p=4$ and the two-sign example. They include relations mixing the two blocks. The Python code is outside the Lean proof. These results concern exact complex signals. They leave open questions about the smallest possible cycle, robustness to noise, and restrictions to real or binary signals. No claim of publication priority is made.
