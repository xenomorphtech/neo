# 20. Maximizing average accuracy also protects the hardest question

Choose **uniformly among the $N-1$ nonempty parity questions**. Independently draw a uniform input. For one-bit deterministic summaries in even dimension, the optimal mean accuracy is $1/2+1/(2\sqrt N)$. A summary attains it exactly when it is optimal for the worst question.

This agreement is special. [Section 17](17-three-bits.md) has reversible three-bit encodings with the same optimal mean and different worst accuracies.

## The missing coefficient

Let $q=\sqrt N$. For any summary, define $L=\sum_{s\ne0}|C_s|$ using the unnormalized coefficients in [Section 18](18-one-bit.md). With the optimal decoder, mean accuracy is

$$
\frac12+\frac{L}{2N(N-1)}.
$$

Including the empty coefficient would make the familiar bound $\sum_s |C_s|\le N\sqrt N$ available directly. Dropping the empty coefficient gives a different optimization problem. Cauchy–Schwarz alone only gives $L\le N\sqrt{N-1}$. The sharp answer is $L\le(N-1)q$.

## Proof using odd integers

Let $v_s$ be a sign chosen so that $v_s C_s=|C_s|$ for $s\ne0$. Set $v_0=1$. Introduce the integer function

$$
U(x)=\sum_{s\ne0} v_s\chi_s(x).
$$

Every $U(x)$ is odd because it sums $N-1$ signs. Orthogonality gives $\sum_x U(x)^2=N(N-1)$, and changing the order of summation gives $\sum_x U(x)f(x)=L$. Subtract the even integer $q f(x)$ at each state. The residual $R(x)=U(x)-qf(x)$ is odd, so $R(x)^2\ge1$. Expanding its squared length now gives

$$
N \ \le\ \sum_x R(x)^2 = N+2q\big((N-1)q-L\big).
$$

This proves the sharp bound. Any flat summary attains it.

## Why equality forces every question to be equally easy

At equality, every $R(x)$ is $+1$ or $-1$. The complete transform of $v$ is $U(x)+1$. Its coefficients are congruent modulo four, using the same count as in [Section 19](19-translations.md). Also $q f(x)$ has a fixed residue modulo four because $q$ is even. The two signs $+1$ and $-1$ differ modulo four, so the residual must be constant.

The complete transform of $v$ thus equals $q f(x)$ plus a constant. Transform once more and consider any nonempty mask $s$. The constant disappears. The identity $N v_s=q C_s$ forces $|C_s|=q$ on every such mask. The [translation argument](19-translations.md) also forces $|C_0|=q$. Consequently every mean-optimal summary admits a decoder with the same optimal accuracy on **each** nonempty question.

## Evidence and scope

[AverageBit.lean](../Neo/Geometry/AverageBit.lean) proves `mass_bound`, `mass_attained`, `residual_energy`, `mean_max`, `residual_constant`, `mean_iff_flat`, `average_iff_worst` and `average_optimal`. See [O'Donnell's discussion of Fourier coefficients and flat spectra](https://arxiv.org/pdf/2105.10386#page=151) for context. The proof uses integer parity and congruence in addition to the usual full-spectrum bound.

In the four-bit enumeration the same 896 summaries attain the highest aggregate score, 150 correct pairs out of 240. Question weights matter. If the only requested parity is known before encoding, storing it directly yields 100% on that question and 50% on each other nonempty question.

[Overview](../information-and-geometry.md) · [Next, the cost of a single changed label](21-defects.md)
