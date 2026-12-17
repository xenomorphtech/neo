# 21. A single changed label

Let $e$ be any optimal one-bit summary on $N=q^2=2^{2d}$ inputs. Choose a state $z$ and reverse just its stored bit, giving a new table $g$. Reoptimize the decoder for every question. Accuracy is always over uniform inputs. Means use nonempty parity questions.

| Quantity | Original | After the change |
|---|---:|---:|
| Absolute coefficient for each mask | $q$ | $q-2$ or $q+2$ |
| Worst-question accuracy | $1/2+q/(2N)$ | $1/2+(q-2)/(2N)$ |
| Inputs whose label changes under any fixed nonzero shift | $N/2$ | $N/2-2$ or $N/2+2$ |
| Loss in mean accuracy | 0 | $(q-1)/(N(N-1))$ or $(q+1)/(N(N-1))$ |

A single edit destroys exact optimality. The loss on the hardest question is $1/N$. The mean loss is of order $N^{-3/2}$. The changed value can help particular questions even while both global objectives decline.

## What changes

Use $f(x)=(-1)^{e(x)}$ and write the new coefficients as $C'_s$. One summand changes sign, giving

$$
C'_s=C_s-2 f(z)\chi_s(z).
$$

For any nonzero direction $a$ only the two terms involving $z$ change in the translation correlation. The new value is $-4 f(z)f(z\oplus a)$. Thus every nonzero direction violates the [half-change criterion](19-translations.md). Since all new magnitudes are $q\pm2$, some nonempty mask must take the lower value. Otherwise the new table would still be optimal.

For the mean calculation, $q\ge2$ guarantees

$$
q(q-|C'_s|)=2 f(z) C_s\chi_s(z).
$$

Sum over all masks and use $\sum_s C_s\chi_s(z)=N f(z)$. The loss in the full sum of magnitudes is $2q$. Removing the empty mask leaves loss $q+|C'_0|$, which equals $2q-2$ or $2q+2$. Divide by $2N(N-1)$ to convert that loss to mean accuracy.

## Four input bits

An optimal table has 150 correct answers across the 240 nonempty question and input pairs. Changing a majority label to a minority label moves the output histogram closer to 8–8 and leaves 147 correct. The other edit leaves 145. Both put the weakest question at 9 out of 16.

[Defects.lean](../Neo/Geometry/Defects.lean) proves `changed_shift`, `changed_coefficient`, `changed_not_flat`, `changed_worst`, `level_change` and `changed_mean`. [Enumeration](question_checks.py) checks all 14,336 edits from the 896 optimal four-bit tables. There are 8,960 edits with the smaller mean loss and 5,376 with the larger one. Edits are counted with their starting table and changed location.

[Overview](../information-and-geometry.md) · [Next, how many labels must be inspected?](22-discovery.md)
