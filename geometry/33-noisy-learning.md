# 33. One wrong label removes the advantage of adaptation

An optimal four-bit table is changed at **at most one fixed input**. A deterministic learner asks for entries, choosing each location after seeing earlier answers. Reading a corrupted entry again gives the same incorrect answer. The learner must identify the original table in every allowed case.

**Exactly fifteen inspections are necessary and sufficient.** [Section 32](32-errors.md) gives a fixed fifteen-label decoder. The lower bound holds even if the learner is told that exactly one error occurred. It also allows different numbers of inspections on different answer paths.

Simply counting possibilities does not settle the question. After padding a successful strategy with distinct unused queries to length 14, each original table requires at least 15 records, corresponding to one error at a queried position or no visible error. The resulting $896\cdot15=13{,}440$ records would fit within $2^{14}$. The obstruction comes from which locations the learner can inspect.

## A plane that supplies alternatives

For three distinct inputs $a,b,c$, the fourth vertex completing the affine plane is $w=a\oplus b\oplus c$. Fix a baseline optimum $e$. Call the triple even when

$$
P_e(a,b,c)=e(a)\oplus e(b)\oplus e(c)\oplus e(w)=0.
$$

In that case flipping the four plane entries gives another optimum. Indeed, after adding any parity, the four labels on this plane still have even parity. Their four signs sum to $0$ or $\pm4$. The change in the corresponding full coefficient is therefore $0$ or $\pm8$. Its original magnitude was four, so its new magnitude is at least four. Parseval forces every magnitude back to four.

This provides an alternative that, with one error at $w$, differs visibly from $e$ at just $a,b,c$. A suitable baseline exists. For $e(x)=x_0x_1\oplus x_2x_3$ use the origin and the unit vectors at coordinates zero and two.

## A lower bound for a hidden pair

Consider $m$ remaining locations. The answers follow a known baseline or differ from it in a pair of locations joined by an edge. Require at least one edge. For every edge, each third vertex must be adjacent to at least one endpoint. We need to distinguish the baseline from any edge and to distinguish any two edges sharing a vertex. No condition on disjoint pairs is needed.

This takes at least $m-1$ queries in the worst case.

- If an edge remains after deleting the queried vertex, answer with the baseline and apply the same argument to the remaining graph. The condition on a third vertex is inherited.
- Otherwise all edges touch the queried vertex. The third-vertex condition forces it to be joined to every other vertex. Give the opposite answer. We now have to find a single changed entry among the other $m-1$ locations, requiring at least $m-2$ further inspections.

With no queries, an edge and the baseline are indistinguishable. A repeated query outside the remaining set preserves the lower bound. This proves the claim by induction.

## Forcing the hidden-pair experiment

Keep the baseline answers as long as an even triple remains among the unqueried vertices. Suppose $x$ is the first query whose removal leaves none. Just before it there was an even triple, so at least one included $x$. Give the opposite of $e(x)$.

On the remaining vertices join $a,b$ exactly when $P_e(x,a,b)=0$. The resulting graph has the required third-vertex property. Quadraticity gives the identity

$$
P_e(x,a,b)\oplus P_e(x,a,c)\oplus P_e(x,b,c)=P_e(a,b,c).
$$

The right side is one for distinct remaining vertices. If the first term is zero, exactly one of the two other terms is zero.

There are now two kinds of possible history.

- The original is $e$, with its one error at $x$.
- The original is obtained from $e$ by flipping the plane through $x,a,b$ for an allowed edge. Its one error is at the fourth vertex. Relative to the first history, only $a,b$ change in the remaining answers.

Edges sharing a vertex give distinct originals. Otherwise their common plane would contain a remaining even triple. Thus a correct learner solves the hidden-pair experiment. It can save at most one inspection overall. Stopping earlier while an even triple remains would leave the two histories indistinguishable.

## Evidence

[PlaneEdit.lean](../Neo/Geometry/PlaneEdit.lean) proves `flat_neighbor`, `neighbor_ne` and `different_neighbors`. [Triangles.lean](../Neo/Geometry/Triangles.lean) proves `four_faces` and `linked`. [PairGame.lean](../Neo/Geometry/PairGame.lean) proves `one_hidden` and `hidden_pair`. [NoisyLower.lean](../Neo/Geometry/NoisyLower.lean) combines the cases in `triangle_lower` and `noisy_lower`. [Correction.lean](../Neo/Geometry/Correction.lean) proves the exact equivalence `correction_cutoff`. The budget is required only on realizable observations.

The [independent search](learning_checks.py) checks a smaller question. After zero answers at inputs 0, 1 and 2, no tree of depth eleven can identify every original with at most one wrong entry. The general lower bound above is a separate Lean proof.

[Overview](../information-and-geometry.md) · [Next, classify the closest optimal tables in every even dimension](34-nearest.md)
