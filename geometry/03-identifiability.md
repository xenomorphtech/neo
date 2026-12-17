# 3. What can the observations identify?

Now the unknown object is the map itself. We ask whether it preserves cube edges. A known map can be invertible even when an observer cannot determine which invertible map generated the data.

## Independent outputs

Draw n independent uniform inputs. Reveal only the ordered outputs. For any event on these outputs, count how many input sequences make the event true. For a finite nonempty alphabet of size m, dividing by mⁿ gives its probability.

For every involution f, applying f coordinate by coordinate pairs each accepting sequence for f with an accepting sequence for the identity. Applying f again reverses the pairing. The counts therefore agree for every event and every finite n.

The identity preserves every cube edge. The twist does not. They give identical answers even to an observer supplied with the entire family of exact event counts. Thus no function of that family can decide edge preservation on all cube maps. Any deterministic transformation of a sample followed by a test is itself one of the covered tests.

With equal prior probabilities on these two candidates, a binary rule choosing the twist with probability p under one candidate also does so with probability p under the other. Its average success is (p + 1 − p)/2 = 1/2.

## A labeled edge

Under the two-candidate promise, revealing the output distance for the input pair (0,1,0) and (1,1,0) suffices. A distance of one identifies the identity and two identifies the twist. Without that promise another map could preserve this edge while stretching others.

[Lean proofs](../Neo/Geometry/Identifiability.lean) establish equality of counts, impossibility of recovery from all counts and the two-candidate labeled decision. The prior calculation is a corollary in prose. The argument depends on uniform independent inputs and does not cover experiments that retain pair labels.

[Next — Discoverability](04-discoverability.md)
