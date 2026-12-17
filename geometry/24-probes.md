# 24. A four-probe test for an unknown summary

No reference table is required. We control which labels to inspect. Choose a nonzero shift $a$ uniformly at random and two independent uniform inputs $x,y$. The inputs may coincide. Observe the four stored bits at

$$
x,\quad x\oplus a,\quad y,\quad y\oplus a.
$$

Keep a single agreement flag. It is one if the shift changes the output at both starting points or at neither. This design can also be run with a fixed nonzero direction. Testing all directions through the average requires the stated uniform choice of $a$.

## What the agreement rate measures

Let $A(a)=\sum_x (-1)^{e(x)\oplus e(x\oplus a)}$ and $R=\sum_{a\ne0} A(a)^2$. The conditional and overall rates are

$$
P(\text{agree}\mid a)=\frac12+\frac{A(a)^2}{2N^2},\qquad
P(\text{agree})=\frac12+\frac{R}{2(N-1)N^2}.
$$

For fixed $a$, if $m$ locations change, then $m^2+(N-m)^2$ of the $N^2$ ordered starting pairs agree. This proves the formula because $A(a)=N-2m$.

The **population** agreement rate is always at least half. It equals half precisely when every nonzero shift changes the output on half the states. By [Section 19](19-translations.md), that is equivalent to optimal one-bit prediction in even dimension. The result is about the exact population rate. An empirical proportion of 50% alone cannot certify optimality.

## A quantitative bridge

The shift correlations and the squared parity coefficients are transforms of each other. Removing the zero shift and applying Parseval gives

$$
\sum_s (C_s^2-N)^2=N R.
$$

Each term is nonnegative. Hence if $m\ge0$, $m^2\le N$ and $N R\le (N-m^2)^2$, then $|C_s|\ge m$ for every question. This certifies at least $1/2+m/(2N)$ accuracy on every nonempty question. The condition is sufficient and can be conservative. It uses a total squared error to bound an individual error.

## Why estimating this rate can be expensive

For any [one-entry change to an optimum](21-defects.md), every nonzero shift has $|A(a)|=4$. Thus the agreement rate is $1/2+8/N^2$ regardless of the defect's location or which nonzero shift was used. On 16 states the rate changes from $128/256$ to $136/256$. For 64 states it changes from 50% to about 50.1953%.

The classical four-point product is related to the uniformity norm $U^2$ and the fourth moment of the Boolean Fourier coefficients. Here we exclude the zero shift, whose agreement is automatic. See [Chen's notes on the Gowers norm and testing Boolean functions](https://people.csail.mit.edu/victor/files/testing.pdf). The counts and normalization for the particular experiment above are proved in [FourProbes.lean](../Neo/Geometry/FourProbes.lean) as `agreement_identity`, `total_identity`, `four_probe_test`, `energy_scatter`, `guarantee_of_scatter` and `changed_probe`.

[Overview](../information-and-geometry.md) · [Next, exact trial counts](25-trials.md)
