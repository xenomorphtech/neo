# 2. Which features survive?

Suppose f maps inputs to observations and g is the desired feature. Exact recovery means there exists a decoder d such that d(f(x)) = g(x) for every possible x. Take the input domain to be the support when only possible outcomes matter.

**Criterion.** Exact recovery is equivalent to g being constant on each fiber of f. Necessity follows because a decoder receives the same observation for any two inputs in one fiber. For sufficiency, select one representative of each occupied fiber and return its feature. A nonempty feature type supplies a default value for unused observations. This is an existence argument using choice and gives no runtime bound.

Three consequences follow.

- Taking g to be the identity shows that exact reconstruction is equivalent to injectivity for nonempty inputs. A smaller finite output alphabet rules this out.
- Any decoder that works after a deterministic transformation can be composed with that transformation. Postprocessing cannot restore exact recovery of a feature already lost.
- Dropping the last bit of a triple preserves the parity of the first two. The triples 000 and 001 demonstrate why no decoder recovers the third bit on the entire cube.

[Lean proofs](../Neo/Geometry/Retention.lean) cover the criterion and all three consequences. The smaller-alphabet claim concerns the number of available outputs. Variable-length lossless coding can shorten common messages while still assigning distinct codes.

**Relation to entropy.** For finite random variables, conditional entropy H(g(X) | f(X)) vanishes exactly when the conditional feature distribution at each occupied observation is a point mass. This gives the same fiber criterion on the support. The entropy interpretation is explanatory. The formalization uses exact functions and cardinalities. See [Stanford EE376A on conditional entropy](https://web.stanford.edu/class/ee376a/files/scribes/lecture3.pdf).

[Next — Identifiability](03-identifiability.md)
