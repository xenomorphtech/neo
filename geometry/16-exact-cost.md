# 16. Exact reads at every input

Fix any bijection $e$ of the $n$-bit cube. Each of the $N=2^n$ input parity questions has an adaptive tree which is correct **on every input**. For a stored word $y$, let $c_s(y)$ be the number of reads made by the tree for $s$. Repeated reads count.

$$
\frac1N\sum_s c_s(y) \ge \frac n2 \qquad\text{for every }y.
$$

The average is over the questions. The input can be selected adversarially. **Equality at even one word forces the whole encoding to be affine** over the binary field. Conversely, every affine bijection admits a family of trees with equality simultaneously everywhere.

An affine encoding here has each stored coordinate equal to the XOR of some input bits, possibly complemented. It may mix many bits. [Section 7](07-distortion.md) concerns the more restrictive case of distance preservation, which permits only signed coordinate permutations.

## The lower bound

For a fixed $y$, look at the $n$ neighboring stored words. Under $e^{-1}$, the two endpoints of each edge correspond to distinct original words. Exactly half of the input masks give different parities on those two words. Every tree answering one of those masks must inspect the changed coordinate on its path at $y$. Otherwise the two paths would be identical. Counting the required reads over all edges gives $nN/2$.

## Why local equality has a global consequence

For a mask $s$, let $\Delta(s)$ be the $n$-bit vector indicating which stored edges at $y$ change its answer. Equality requires every decoder to read precisely its changing coordinates at this word.

1. The map $\Delta$ respects XOR. If two masks shared the same vector, their XOR would have no changing coordinate and require zero reads at $y$. A zero-read path is a constant tree. Only the empty parity is constant, so the two masks coincide.
2. Injectivity on the finite cube gives surjectivity. For every coordinate $i$ there is a mask whose only changing direction is $i$. Its decoder reads one bit at $y$, namely $i$.
3. All words with the same value at $i$ must receive the same answer. This is half the cube. A nonempty parity under a bijection is balanced, so the entire opposite half receives the opposite answer. Thus stored bit $i$ is the original parity or its complement, everywhere.

Conversely, an affine bijection permutes the parity questions up to signs. Read exactly the selected stored bits. Each coordinate occurs in half the masks, giving equality.

For three bits the minimum total cost over all eight questions is 12 at each word. A nonlinear bijection requires at least 13. The [finite checks](question_checks.py) independently minimized the number of bits that certify a single answer at a specified word. This local optimum can be attained at that word by reading the certificate first and scanning further if it fails. Different words may need different trees to attain their respective local optima.

## Evidence

[ExactReads.lean](../Neo/Geometry/ExactReads.lean) contains the edge count, the necessary-read inclusion and both equality directions in `mean_lower`, `changes_injective`, `single_certificate`, `affine_of_equality`, `affine_attains` and `nonlinear_gap`. The sensitivity concept in the proof is standard in [Boolean function complexity](https://www.math.toronto.edu/swastik/courses/rutgers/topics-S20/lec3.pdf). The conclusion needs exact decoders for the entire parity family. It says nothing against saving reads on particular selected questions.

[Overview](../information-and-geometry.md) · [Next, the three-bit accuracy frontier](17-three-bits.md)
