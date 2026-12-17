# What can be identified?

Write Y = F(P,S) for a finite observation. A feature is a Boolean function g of P. Exact recovery means that some decoder d satisfies d(F(p,s)) = g(p) on every admissible row. The decoder receives Y alone. If it also received P, returning g(P) would make the question vacuous.

## The Boolean algebra of exact features

Draw a bipartite graph with vertices p and y, including only values that occur. Join p to y whenever some row with that p produces y. Along each edge the two labels g(p) and d(y) must agree. Equality propagates along paths. Conversely any assignment of one bit to each connected component gives a valid pair of functions.

Thus with c components there are exactly 2^c recoverable Boolean functions, including the two constants. They form a Boolean algebra under AND, OR and complement, isomorphic to the subsets of the components. All of P is recoverable exactly when each component contains a single p. For any transformation T of the output, even one adding arbitrarily many coordinates, a decoder of T(Y) composes with T to give a decoder of Y. A bijective change of coordinates preserves the whole algebra.

This is the support graph interpretation of [Gács–Körner common information](https://arxiv.org/abs/1604.03877). Counting functions is distinct from computing the entropy of the component label, which depends on probabilities.

**A rare overlap.** Take one bit P and n independent fair bits S, all uniform. Output P except when P = 1 and S is all zero, when the output is 0. The graph is connected. Even so, reading Y as P makes only one error in 2^(n+1) rows. This example uses unequal output frequencies. The repair theorems address equal frequencies.

## Boolean algebra versus geometry

For a complete cube and a fixed decoder let H(p,s) = d(F(p,s)). In its unique multilinear polynomial over the binary field, H is independent of S exactly when no monomial contains any S variable. Indeed flipping a variable and taking XOR cancels precisely the terms without that variable and strips it from the remaining terms. All these derivatives vanish exactly when H is constant along every S edge. The S cube is connected, so H then depends only on P. One must separately require nonconstancy or equality to the desired g.

The real Walsh expansion gives the analogous statement via zero influence on every S coordinate. Its coefficients and degree differ from the binary polynomial's. See [O’Donnell, Analysis of Boolean Functions, §2.2](https://www.cs.cmu.edu/~odonnell/papers/Analysis-of-Boolean-Functions-by-Ryan-ODonnell.pdf#page=48).

An arbitrary permutation of output words preserves exact recovery and changes which outputs are neighbors. Hamming distance therefore requires a reason to treat the given coordinates as meaningful, such as charging one unit per edited bit.

## Related questions in the literature

| Question | What the source contributes |
|---|---|
| What should a factor mean? | [Higgins et al.](https://arxiv.org/abs/1812.02230) define disentanglement through actions of symmetry groups on separate parts of a representation. Our nuisance flips are one special kind of action. |
| Can unlabeled observations pick the intended decomposition? | [Locatello et al.](https://proceedings.mlr.press/v97/locatello19a.html) establish nonidentifiability without additional assumptions. On the uniform two-bit cube, (X,Y) and (X,X XOR Y) have identical distributions. [Paired observations](https://proceedings.mlr.press/v119/locatello20a.html) can supply information under extra assumptions. |
| When can input variables be summarized before evaluation? | [Boolean functional decomposition](https://www.cambridge.org/core/books/abs/boolean-models-and-methods-in-mathematics-computer-science-and-engineering/decomposition-of-boolean-functions/6DBB2DFF66CE896B556BA1A371BB1056) studies factorizations F(P,S) = H(G(P),S). Recovering G from the output alone is a separate requirement. |
| Can an almost common feature be useful? | [Salamatian, Cohen and Médard](https://arxiv.org/abs/1604.03877) study approximate common information. Here the target is fixed and the observation table itself may be edited subject to an exact histogram constraint. |
| How does distance enter? | [Peyré and Cuturi](https://arxiv.org/abs/1803.00567) survey discrete optimal transport. Our binary matching proof uses the triangle inequality to eliminate intermediate moves. |

These sources motivate the questions. They do not establish publication priority for the particular extremal formulas in this folder.
