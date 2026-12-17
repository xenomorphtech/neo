# 4. How many inspections does discovery require?

Consider N indexed squares. On each square, a hidden bit chooses either the identity or the reversible map sending (a,c) to (a,c XOR a). Inspecting a square returns whether its designated bottom edge from (0,0) to (1,0) stretches. Its output length is exactly one plus the hidden bit. Every assignment of stretch flags is therefore geometrically realizable.

**Question.** Does any designated edge stretch? A deterministic algorithm may choose its next square based on earlier replies. Each inspection costs one. The algorithm must always answer correctly.

**Sharp result.** The optimal worst-case cost is N, even with adaptive queries.

For the lower bound, follow the path where every reply is negative. If a square is omitted, change only its flag. Every reply along the path remains unchanged, so the algorithm reaches the same answer on two instances requiring different answers. Consequently this path visits every square. Counting distinct indices gives the lower bound even if the algorithm repeats queries.

For the upper bound, scan the indices once and stop at the first positive reply. This also handles N = 0, where the correct answer is negative without any inspection.

[Lean proofs](../Neo/Geometry/Discoverability.lean) establish reversibility and the distance formula, then prove the matching bounds for binary decision trees on arbitrary flags. The lower bound is on the all-negative input itself. The upper bound holds on every input.

**Why this differs from the cube example.** There one known edge separated two candidates. Here every one of the N squares can independently be the sole exception. Both problems are identifiable given all labeled observations. Their costs differ because the sets of possible maps differ. The bound measures exact deterministic queries. It gives no bound on approximate inference, runtime with an explicit formula, or problems with coupled flags.

[Overview](../information-and-geometry.md)
