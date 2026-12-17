# 19. Which summaries are optimal?

Continue with $N=2^{2d}=q^2$ equally likely inputs as in [Section 18](18-one-bit.md). A translation in direction $a$ replaces every input $x$ by $x\oplus a$. A direction may change one bit or many bits.

The following conditions on a one-bit summary $e$ are equivalent.

1. Every **nonempty** parity can be predicted with accuracy at least $1/2+1/(2q)$.
2. Every unnormalized coefficient satisfies $C_s^2=N$, **including the empty mask**.
3. For every nonzero direction $a$, translating by $a$ changes $e$ at exactly half of the inputs.

Thus an operational guarantee can be recognized purely from the geometry of labeled pairs. [Section 20](20-mean.md) adds a fourth equivalent condition using mean accuracy.

## Why the empty mask matters

Define $A(a)=\sum_x f(x)f(x\oplus a)$ with $f(x)=(-1)^{e(x)}$. This equals $N$ minus twice the number of changes. In particular, $A(0)=N$. Expanding finite sums and using orthogonality gives

$$
\sum_s C_s^2\chi_s(a)=N A(a),\qquad
\sum_a A(a)\chi_s(a)=C_s^2.
$$

These identities give $2\Leftrightarrow3$. They are the finite Boolean version of the autocorrelation identity. The extra step is that prediction asks for no control at the empty mask. Its label is already known.

Suppose $C_s^2\ge N$ for every $s\ne0$. Put $v_s=C_s^2-N$. Parseval gives $\sum_s v_s=0$, and only $v_0$ may be negative. For each $a\ne 0$ the first identity yields

$$
-2N\ \le\ 2v_0\ \le\ N A(a)=v_0+\sum_{s\ne0}v_s\chi_s(a)\ \le\ 0.
$$

On the other hand, changes under a translation come in pairs, so $A(a)=N-4m$ for some integer $m$. Since $4$ divides $N$, the only possibility in $[-2,0]$ is zero. This proves the implication from nonempty masks to the full geometric condition. The reverse implication follows by copying or complementing the bit according to the sign of its coefficient.

The same reasoning gives a quantitative statement. If $C_s^2\ge N-\delta$ for all $s\ne0$ and $\delta\ge0$, then $-\delta-2\le A(a)\le\delta$ for every $a\ne0$. The error here is measured in squared **unnormalized** coefficients.

## An optimal summary is necessarily biased

The empty coefficient equals the number of zeros minus the number of ones. An optimum must therefore split the inputs into groups of sizes $(N+q)/2$ and $(N-q)/2$.

For $d\ge2$ a balanced summary has $C_0=0$. All its coefficients are multiples of four. In fact $C_s-C_0$ is a multiple of four for any summary because a nonempty parity changes sign at $N/2$ inputs. Since $q$ is also a multiple of four and full optimality is impossible, some nonempty mask must have $|C_s|\le q-4$.

| Four-bit summary | Output counts | Entropy in bits | Best worst-question accuracy |
|---|---:|---:|---:|
| Paired product | 10 and 6 | 0.954434… | 62.5% |
| Any balanced bit | 8 and 8 | 1 | 50% |

The entropy column uses $-p\log_2p-(1-p)\log_2(1-p)$ for the one-bit output. Since the representation is deterministic, it also measures the mutual information between the original input and this output. More retained information alone does not rank these representations for a specified prediction task.

## Evidence

[Translations.lean](../Neo/Geometry/Translations.lean) proves `flat_iff`, `shift_congruence`, `shift_interval`, `flat_of_nonzero`, `optimal_iff_half`, `imbalance`, `balanced_gap` and `four_bit_obstruction`. The entropy interpretation and decimal approximation use the [information identities in the overview](../information-and-geometry.md#what-survives-compression).

[Independent enumeration](question_checks.py) finds 896 optimal four-bit summaries among 65,536 tables. Exactly 448 have six ones and 448 have ten. Each of the 12,870 balanced tables has a nonempty parity at chance. [Section 27](27-quadratics.md) also proves the total of 896 in Lean by classifying the quadratic formulas.

[Overview](../information-and-geometry.md) · [Next, mean accuracy and its equality cases](20-mean.md)
