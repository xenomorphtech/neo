# 34. Which minimum edits preserve optimality?

Take $2d$ input bits with $d\ge1$ and write $N=2^{2d}=q^2$. We continue to use a deterministic one-bit summary for later parity questions under the uniform input law. The optimal tables are exactly the [flat tables](19-translations.md). Two distinct optima disagree on [at least $q$ inputs](23-output-law.md).

Fix an optimum $e$ and a set $A$ of exactly $q$ inputs. Reverse every label in $A$. **The result is optimal if and only if both of the following hold.**

1. The locations form an affine subspace. For every $x,y,z\in A$, the point $x\oplus y\oplus z$ belongs to $A$.
2. The labels on that subspace agree with a single parity or its complement. For some bit $b$ and mask $t$, every $x\in A$ satisfies $e(x)=b\oplus(t\cdot x)$.

The second condition depends on the particular table. On four input bits, for example, a four-point plane works precisely when its four labels have even parity. For $e(x)=x_0x_2\oplus x_1x_3$, fixing $x_0=x_1=0$ gives four zero labels. Fixing $x_1=x_3=0$ instead leaves the product $x_0x_2$, with just one label equal to one. Flipping the first plane preserves optimality. Flipping the second destroys it.

## Detecting an affine subspace from parity counts

Write $\chi_s(x)=(-1)^{s\cdot x}$ and $B_s=\sum_{x\in A}\chi_s(x)$. A nonempty set is affine exactly when every $B_s$ belongs to $\{0,|A|,-|A|\}$. This says every parity on the set is constant or balanced.

For the forward direction, if two points disagree on a parity, translation by their XOR permutes the set and reverses that parity. The signs cancel in pairs.

Conversely, parity orthogonality gives the inversion formula

$$
N\,\mathbf{1}_A(w)=\sum_s B_s\chi_s(w).
$$

For each nonzero coefficient $B_s$, the sign $\chi_s$ is constant on $A$. At $w=x\oplus y\oplus z$ with $x,y,z\in A$ this sign is the product of three copies of the constant, hence unchanged. The inversion sum at $w$ is the same as at $x$. This places $w$ in $A$.

## Comparing the coefficients before and after the edit

Write $g$ for the edited table and $C_e(s)=\sum_x(-1)^{e(x)}\chi_s(x)$. Then

$$
C_e(s)-C_g(s)=2L_s,\qquad L_s=\sum_{x\in A}(-1)^{e(x)}\chi_s(x).
$$

If both tables are optimal, both coefficients are $\pm q$. Every $L_s$ is therefore zero or $\pm q$. At least one $L_t$ is nonzero, since identical coefficients would give identical tables by inversion. Its magnitude $q=|A|$ forces all its terms to agree. This gives the parity formula for $e$ on $A$.

After substituting that formula, $L_s=(-1)^bB_{s\oplus t}$. Thus all the $B_s$ satisfy the affine-set test above.

For the converse, the two conditions again force $L_s$ to be zero or $\pm q$. Subtracting $2L_s$ from $\pm q$ leaves magnitude at least $q$. Parseval fixes the sum of all $N$ squared coefficients at $N^2=Nq^2$, so every magnitude must be exactly $q$.

## Evidence

The minimum-distance characterization is classical. See [Natalia Tokareva, *Bent Functions*, Chapter 11](https://www.oreilly.com/library/view/bent-functions/9780128025550/B978012802318100011X.xhtml). The argument above is formalized directly from the finite sums.

- [AffineSets.lean](../Neo/Geometry/AffineSets.lean) proves `plane_inversion` and `affine_iff_extreme`.
- [Nearest.lean](../Neo/Geometry/Nearest.lean) proves `local_difference`, `affine_restriction`, `flat_of_all`, `nearest_iff` and `nearest_geometry`.
- [Independent checks](affine_checks.py) compare both sides of the criterion for all $896\cdot140=125{,}440$ optimal table and plane combinations on four input bits.

[Overview](../information-and-geometry.md) · [Next, which locations can hide a pair of optima?](35-boundary.md)
