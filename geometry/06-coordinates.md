# 6. Can a change of coordinates remove nonlinearity?

**Sometimes.** Two maps on the same eight vertices give opposite answers. A coordinate swap in disguise can be made linear. The twist from [Section 1](01-existence.md) cannot even be made affine.

## What counts as a coordinate change?

Use one bijection e to rename states. The new rule is $e f e^{-1}$. Equivalently, applying f and then renaming gives the same answer as renaming and then applying the new rule. The requirement to use one labeling on both ends matters. With independent labelings any bijection could be turned into the identity just by undoing it at the output.

This correspondence carries the entire trajectory, including every return time. For finite permutations it gives a complete classification. Two permutations on the same state space are equivalent under unrestricted relabeling exactly when their multisets of cycle lengths agree. The proof of `classified` reduces to [Mathlib's cycle-type theorem](https://leanprover-community.github.io/mathlib4_docs/Mathlib/GroupTheory/Perm/Cycle/Type.html#Equiv.Perm.isConj_iff_cycleType_eq). Mathlib omits cycles of length one. Their count follows from the space size.

For general self-maps, return times of periodic points alone do not classify the map. Points outside cycles can feed into them in different ways. The classification above only covers permutations.

## Two maps with different answers

Write $T(a,b,c)=(a,b,c ⊕ (a ∧ b))$ and $S(a,b,c)=(c,b,a)$. Let $B=T S T$, with the rightmost operation applied first.

| Rule | Fixed vertices | Can a common relabeling make it affine? |
|---|---:|---|
| S | 4 | Yes. It already preserves XOR. |
| B | 4 | Yes. Use T, which is its own inverse. |
| T | 6 | No. Every relabeling has six fixed vertices. |

For B, look at 001 and 010. Their images are 100 and 010. Their sum 011 maps to 111, whereas the sum of the images is 110. B fixes 000, so that failure of additivity also rules out an affine offset. Applying T on each side gives S back.

For T, a stronger obstruction works. An affine map over the binary field preserves ternary sums. Pick a fixed vertex p and a moved vertex q. Translating any fixed vertex x by the sum of p and q gives a moved vertex. Indeed, the image of that translated vertex replaces q by its unequal image. Translation is injective. Consequently a nonidentity affine map with a fixed vertex has at most as many fixed as moved vertices. Six fixed and two moved violate this bound. The count survives every bijective relabeling.

## Interpretation

Nonlinearity in a named coordinate system and existence of linearizing coordinates are different questions. A cycle invariant settles the negative example without a search through coordinate systems. Finding a relabeling under extra geometric or computational constraints is another problem. [Section 7](07-distortion.md) checks the metric cost on these same vertices.

[Lean proofs](../Neo/Geometry/Coordinates.lean) include `returns`, `fixed_card`, `classified`, `straighten`, `bent_not_affine`, `affine_fixed_bound` and `twist_cannot_straighten`.

[Overview](../information-and-geometry.md)
