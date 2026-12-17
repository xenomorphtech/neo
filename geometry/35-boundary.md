# 35. Which missing locations can hide two optimal tables?

There are $N=2^{2d}=q^2$ possible inputs. Suppose $E$ is a known set of erased locations and at most $t$ other labels may be wrong. Call $E$ **ambiguous at budget $t$** if some two distinct optimal tables could produce the same visible record. The allowed wrong labels may differ between the two explanations.

The [uniform guarantee](32-errors.md) ends at $2t+|E|=q$. At this exact boundary we can give a test for an individual pattern.

$$
E\text{ is ambiguous at budget }t
\quad\Longleftrightarrow\quad
E\text{ lies in an affine subspace of size }q.
$$

For pure erasures $|E|=q$, so **the erased set itself must be affine**. With four input bits, hiding one row of a $4\times4$ table allows ambiguity. Hiding the origin and three independent unit vectors guarantees a unique answer for any optimal original. Both experiments reveal twelve labels.

## Realizing every candidate set of disagreements

[Section 34](34-nearest.md) proves that a specified table must satisfy a restriction on the set where its labels change. When we can choose the two tables, every affine $q$-point set $A$ is realizable.

Choose an origin $a\in A$ and translate $A$ to the linear subspace $H=a\oplus A$. Define the set of masks

$$
H^\perp=\{s:\ s\cdot h=0\text{ for all }h\in H\}.
$$

For fixed $s$ the sum of $\chi_s$ on $H$ equals $|H|$ if $s\in H^\perp$ and zero otherwise. Summing over $s$ first instead leaves just $N$ from the origin. Thus $|H||H^\perp|=N$ and both have size $q$.

1. Partition the inputs into the $q$ translates of $H$. Partition the masks into the $q$ translates of $H^\perp$.
2. Match these two collections bijectively. In each input class $R$, choose a mask $m_R$ from the corresponding mask class.
3. Set $e(x)=m_R\cdot x$ on $R$. For any question $s$, the contribution of $R$ to $C_e(s)$ is the sum of $\chi_{s\oplus m_R}$ on $R$. It vanishes unless $s$ belongs to the class matched to $R$.

Exactly one class contributes for each mask and its contribution is $\pm q$. The resulting table is optimal. Since $A$ is one of these input classes, $e$ is affine there. Toggling $A$ produces a second optimum that disagrees exactly on $A$.

## Why containment is necessary and sufficient

Let $D$ be the disagreement set of two distinct optima explaining one observation. Outside $E$, each disagreement costs an error in at least one explanation. At the boundary,

$$
q\le |D|\le 2t+|D\cap E|\le 2t+|E|=q.
$$

All inequalities are equalities. Hence $|D|=q$ and $E\subseteq D$. The nearest-table theorem makes $D$ affine.

Conversely, given such an affine set $D$, construct the pair above. There are $2t$ visible disagreements. Divide them into two equal groups. Reverse the first table on one group and the second table on the other. The resulting records coincide at every visible position.

This criterion concerns the existence of an ambiguous record. [Section 38](38-erased-records.md) counts how often ambiguity affects the original table and how often a decoder actually errs.

## Evidence

[BinarySpaces.lean](../Neo/Geometry/BinarySpaces.lean) proves `row_partition`, `row_count` and `annihilator_count`. [Realization.lean](../Neo/Geometry/Realization.lean) proves `row_sum`, `matched_flat`, `flat_on_affine_set` and `realized_iff`. [CriticalErasures.lean](../Neo/Geometry/CriticalErasures.lean) proves `critical_pair`, `split_errors`, `critical_iff` and `critical_erasure`.

[Independent checks](affine_checks.py) construct an optimal witness and its partner for every affine set of the required size on two, four and six input bits. They verify both tables against every parity by direct scoring.

[Overview](../information-and-geometry.md) · [Next, how rare are ambiguous erasures?](36-counts.md)
