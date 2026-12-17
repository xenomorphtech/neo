# 32. How much damage can the optimal family tolerate?

Now transmit the labels of an optimal one-bit table. The unknown input to the learning problem is the **whole table**. Each observed location carries one bit. An erasure hides a location and tells us which location is missing. An error reverses a bit without telling us where. Errors persist across repeated inspections.

Let $N=2^{2d}=q^2$ denote the number of input states, with $d\ge1$. The receiver can uniquely identify the original table for **every** pattern of up to $t$ errors and $u$ erasures if and only if

$$
2t+u<q.
$$

The table is assumed optimal before the damage. The inequality quantifies over all possible erased sets of the allowed size. [Section 35](35-boundary.md) considers one specified set.

## Why a wrong bit costs twice as much as a missing bit

Compare two candidate tables at Hamming distance $D$. Suppose both can lead to exactly the same visible labels. Every disagreement is either erased, repaired by changing a bit of the first candidate, or repaired by changing a bit of the second. Thus $D\le u+2t$.

Conversely, if $D\le u+2t$, partition the disagreements into two parts of size at most $t$ and a remainder of size at most $u$. Change the first candidate on the first part and the second candidate on the second part. Erase the remainder. The receiver sees identical data.

The [minimum distance](23-output-law.md) of the optimal family is exactly $q$, including a construction attaining it. Substitution gives the criterion above. This is the standard minimum-distance principle for errors and erasures. See [Madhow, Introduction to Communication Systems, Chapter 7](https://wcsl.ece.ucsb.edu/sites/default/files/f/intro_comm_systems_madhow_jan2014b_0.pdf#page=377).

## An explicit decoder with one omission and one possible mistake

On four input bits the minimum distance is four. Pick **any** input $s$ to omit. Observe the other fifteen labels. For each bit position $i$ compute

$$
b_i=\bigoplus_{x:\,x_i\ne s_i} y(x),\qquad z_i=s_i\oplus b_i.
$$

None of these four checks uses the omitted value. Each opposite half-cube has even parity on a quadratic table. If a visible entry at $z$ is wrong, the failed checks identify exactly the coordinates where $z$ differs from $s$. If every check passes, $z=s$ and no visible entry needs correction.

Flip the indicated visible entry, if any. Set the missing value to the XOR of the corrected visible bits, making the total parity even. This works on all 2,048 quadratic four-bit tables. The result does not require a search among the 896 optima.

With no errors, [ten adaptive or eleven fixed labels](28-learning.md) suffice. With one possible error, [even adaptation requires fifteen](33-noisy-learning.md).

## Evidence

[Erasure.lean](../Neo/Geometry/Erasure.lean) proves `confusable_iff` for arbitrary finite binary tables, `handles_iff` for a family of known minimum distance, and `correction_radius` for even-dimensional optima. [Correction.lean](../Neo/Geometry/Correction.lean) constructs the actual inspection sequence. [Repair.lean](../Neo/Geometry/Repair.lean) proves `locate_clean`, `locate_error`, `locate_outside`, `fill_correct`, `decode_fifteen` and `decode_quadratic`. The function `restoreRecord` takes the omitted point and the list of fifteen answers.

An [independent implementation](learning_checks.py) checks every quadratic, each choice of the omitted point, and seventeen possibilities for the error including no error. This gives 557,056 checks, including errors at an omitted location.

[Overview](../information-and-geometry.md) · [Next, the adaptive lower bound](33-noisy-learning.md)
