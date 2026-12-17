# 38. From possible ambiguity to actual recovery

Erase four locations uniformly at random from an optimal four-bit table and observe the other twelve labels without error. The learner knows which four locations are missing. Three probabilities answer three different questions.

| Question | Probability |
|---|---:|
| Could some pair of optimal tables agree at all observed locations? | $140/1820=1/13$ |
| For a particular optimal original, does a second optimum agree with it? | $60/1820=3/91$ |
| With an independent uniform prior on the 896 originals, how often must the best decoder err? | $3/182$ |

The second line holds separately for **every** optimal original. The third describes average error under the stated prior. The best success probability is **$179/182$, about 98.35%**.

## Counting the alternatives to a given table

Fix the original $e$. If an alternative agrees everywhere visible, it must differ at all four missing locations by the minimum-distance theorem. The alternative is unique whenever it exists. Its disagreement set must be a plane on which the XOR of the four original labels is zero.

Fix two distinct points $x,y$. Translation by $a=x\oplus y$ gives a balanced change bit $e(z)\oplus e(z\oplus a)$. Exactly eight values of $z$ have the same change bit as $x$. Two of them are $x,y$. The other six come in pairs $\{z,z\oplus a\}$, each completing one of the required planes through $x,y$.

Thus **every pair of points is in exactly three planes that work for $e$**. Counting incidences with unordered pairs gives

$$
\frac{3\binom{16}{2}}{\binom{4}{2}}=60.
$$

This count uses the balanced-change property of an optimum directly. It applies to every original without assuming that the optima are interchangeable by symmetry.

## Counting records for a given erasure pattern

For any fixed plane $P$, its indicator is quadratic by the [five parity checks](27-quadratics.md). The [overlap bound](30-fixed-accuracy.md) shows at least 384 optima stay optimal when that indicator is added. Count the incidences between originals and their admissible planes.

$$
896\cdot60=140\cdot384.
$$

Consequently **every** plane attains the lower bound. Since each record allows at most two candidates, erasing a plane leaves 512 originals uniquely identified and 384 in pairs. These give $512+384/2=704$ distinct records. For each of the other 1,680 erasure patterns there are 896 distinct records.

Under a uniform prior a decoder can get one original right for each distinct record. Choosing one representative per record achieves that upper bound. With independent uniform locations, the optimal success probability is

$$
\frac{140\cdot704+1680\cdot896}{1820\cdot896}
=\frac{1{,}603{,}840}{1{,}630{,}720}
=\frac{179}{182}.
$$

For a decoder with a nonuniform prior, the preferred representative depends on the prior. The geometric counts are unchanged.

## Evidence

[LocalPlanes.lean](../Neo/Geometry/LocalPlanes.lean) proves `only_other`, `alternative_iff`, `phase_count`, `through_pair` and `sixty`. [ErasedRecords.lean](../Neo/Geometry/ErasedRecords.lean) proves `double_count`, `class_count`, `record_count`, `records_total` and `random_erasure_score`. The last theorem gives both the universal upper bound and existence of a decoder attaining it.

[Independent checks](affine_checks.py) verify the three-plane count for all 120 pairs and each of the 896 originals. They also project all originals onto the visible locations for each of the 1,820 patterns and count how many records have one or two explanations.

[Overview](../information-and-geometry.md) · [Verification record](verification.md)
