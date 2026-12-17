# 18. How much can one bit say about every parity?

Take $2d$ independent fair input bits, $d\ge1$. A deterministic encoder sees the input and stores one Boolean value. Afterward a decoder learns the requested parity mask and sees that bit. The encoder and decoder agree in advance on a deterministic rule. There is no other input-dependent information and no shared random seed.

Write $q=2^d$ and $N=q^2$ for the number of inputs. Among **all** such codes the largest possible accuracy guaranteed on every nonempty parity question is

$$
\boxed{\displaystyle \frac12+\frac{1}{2q}}.
$$

| Input bits | States | Correct on the hardest question | Best guaranteed accuracy |
|---:|---:|---:|---:|
| 2 | 4 | 3 | 75% |
| 4 | 16 | 10 | 62.5% |
| 6 | 64 | 36 | 56.25% |
| 8 | 256 | 136 | 53.125% |
| 10 | 1,024 | 528 | 51.5625% |

The empty question always has answer zero and can be included at no cost to the guarantee.

## A construction

Split the input into two $d$-bit words $x,y$. Store their dot product modulo two,

$$
E(x,y)=\bigoplus_{i=1}^d (x_i\land y_i).
$$

The parity mask also splits into $u,v$. The desired answer is $u\cdot x\oplus v\cdot y$. Predict it by returning $E(x,y)\oplus(u\cdot v)$. Thus the decoder either copies or complements the stored bit.

For fixed $x$ the error bit is $(x\oplus v)\cdot y\oplus u\cdot(x\oplus v)$. When $x=v$, all $q$ answers in this row are correct. Each other row has exactly half right. This gives $q+(q-1)q/2=(N+q)/2$ hits. The decoder does not know which row the input occupies. Its advantage comes from averaging over the rows.

## Why no one-bit summary can do better

For a general summary $e$ write $f(x)=(-1)^{e(x)}$ and let $x$ now denote the whole input. Its unnormalized parity coefficients are

$$
C_s=\sum_x f(x)\chi_s(x),\qquad \chi_s(x)=(-1)^{s\cdot x}.
$$

A nonconstant parity is fair. A constant guess is at chance. Copying and complementing the stored bit have opposite signed margins $C_s$ and $-C_s$, where margin means twice hits minus $N$. The best accuracy is therefore $1/2+|C_s|/(2N)$. If the encoder stores one particular parity exactly, [orthogonality](15-capacity.md) gives zero margin on every other nonempty mask.

For any Boolean summary, Parseval gives $\sum_s C_s^2=N^2$. A guarantee strictly better than the claimed one would require integer margins at least $q+1$ on the $N-1$ nonempty masks. But

$$
(q^2-1)(q+1)^2-q^4=2q(q^2-1)-1>0.
$$

This exceeds the entire available sum. The exact optimum depends on using integer counts. The next two sections find all maximizing tables and prove the same optimum for average accuracy.

## What is and is not recovered

The encoder partitions the inputs into two groups. It cannot reconstruct the original state. Its advantage on every parity is small and tends to zero with dimension. In the four-bit case it answers any *one* requested parity correctly on 10 inputs. The ten inputs can differ between questions. There is no simultaneous reconstruction guarantee.

[OneBit.lean](../Neo/Geometry/OneBit.lean) proves `single_focus`, `one_budget`, `one_upper`, `summary_correlations`, `summary_attains` and `one_bit_optimal`. The inner-product function is a classical example of a Boolean function with a flat spectrum, also called a bent function. See [O'Donnell, Definition 6.26 and the example immediately following it](https://arxiv.org/pdf/2105.10386#page=151). The construction is standard. The results here are presented as a verified application to delayed questions.

[Overview](../information-and-geometry.md) · [Next, an exact geometric test](19-translations.md)
