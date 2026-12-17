# 27. All optimal summaries on four input bits

The one-bit problem has exactly **896 optima** on the four-dimensional cube. Each optimum is quadratic. We will use the classification to learn an unknown table from a subset of its labels.

Write $x=(x_0,x_1,x_2,x_3)$, and use arithmetic modulo two throughout the polynomial formulas. An optimum has the unique form

$$
e(x)=c+\ell\cdot x
 +u_0x_0x_1+u_1x_0x_2+u_2x_0x_3
 +v_0x_2x_3+v_1x_1x_3+v_2x_1x_2,
\qquad u\cdot v=1.
$$

Here $c$ is a bit, $\ell$ has four bits, and $u,v$ each have three. The six degree-two coefficients are arranged in pairs of disjoint edges on the four coordinate indices. An odd number of the three pairs must have both edges present.

## Why this test works on quadratics

A constant or a linear term only changes signs or permutes the parity coefficients. Write $Q$ for the six-term quadratic part. Translation by $a$ changes the output according to

$$
Q(x+a)+Q(x)=Q(a)+(Ma)\cdot x,\qquad
M=\begin{pmatrix}
0&u_0&u_1&u_2\\
u_0&0&v_2&v_1\\
u_1&v_2&0&v_0\\
u_2&v_1&v_0&0
\end{pmatrix}.
$$

A nonconstant affine function is balanced. A constant is never balanced. By [Section 19](19-translations.md), optimality is equivalent to $Ma\ne0$ for every nonzero $a$. Expanding the determinant gives $(u\cdot v)^2$. Lean checks the equivalent finite condition directly on the 64 coefficient choices and 16 shifts.

## Why there can be no higher terms

A flat table has each unnormalized coefficient equal to $4$ or $-4$. In particular, the full cube contains 6 or 10 ones. For coordinate $i$, restrict to the eight inputs with $x_i=0$. The sum of signs on that face is $(C_0+C_{e_i})/2$, where $e_i$ is the unit vector at $i$. This is $-4$, $0$ or $4$. The face has 6, 4 or 2 ones, respectively.

We now have five parity checks. The whole cube and each of the four coordinate faces through zero have an even number of ones. Every quadratic also passes those checks. On any such face a monomial of degree at most two is true an even number of times. The formal proof also establishes a useful stronger fact. Every quadratic is the XOR of two optimal tables. On the six cross terms this reduces to finding, for each shape $h$, a valid shape $k$ with $k+h$ valid. The finite check covers all 64 cases. The constant and linear terms may be assigned to either side.

**The checks force a unique completion from the eleven points of weight at most two.** Each face through zero has just one undetermined vertex of weight three. Its even parity fixes that vertex. The full-cube parity then determines the sole vertex of weight four.

The eleven given labels also determine a quadratic polynomial. Read $c=e(0)$, then $\ell_i=e(e_i)+c$. The coefficient of $x_ix_j$ is

$$
e(0)+e(e_i)+e(e_j)+e(e_i+e_j).
$$

This polynomial agrees at all eleven points. It passes all five parity checks, so a table satisfying those checks agrees with it everywhere. This proves both necessity and uniqueness.

## Counting the choices

There are seven nonzero $u$ and exactly four choices of $v$ with $u\cdot v=1$ for each. There are two constants and sixteen linear parts. The count is $7\cdot4\cdot2\cdot16=896$. The [384 row constructions](23-output-law.md) form a proper subset.

## Evidence

This is the four-variable instance of a classical degree restriction on Boolean functions with flat spectra. See [Rothaus, On “bent” functions, 1976](https://doi.org/10.1016/0097-3165%2876%2990024-8). The finite proof and its application to identification are developed here without assuming a classification theorem.

- [FourSpace.lean](../Neo/Geometry/FourSpace.lean) proves `polar_identity`, `rank_check`, `flat_quad`, `covers` and `good_count`.
- [Faces.lean](../Neo/Geometry/Faces.lean) proves `face_coefficient`, `flat_checks`, `as_difference` and `low_injective`.
- [Interpolation.lean](../Neo/Geometry/Interpolation.lean) proves `interpolate`, `checks_iff`, `classification` and `optimal_count`. These count the functions, so different formulas for the same function cannot inflate the result.
- [Independent enumeration](learning_checks.py) compares the parity scores with the polynomial family and checks all 65,536 tables against the five parity conditions. Exactly 2,048 pass the five checks. The extra condition $u\cdot v=1$ selects the optima.

[Overview](../information-and-geometry.md) · [Next, learn the whole table](28-learning.md)
