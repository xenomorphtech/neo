# An upper spectral tail that survives deletion

The [upper tail theorem](FLAT_SPECTRUM.md) uses a power bound on excess eigenvalue mass. Can we get that hypothesis by deleting a small exceptional set? The answer is negative even for binary linear maps with a fixed bound on agreements, small initial charge and two affordable mergers. This does not settle whether a cheap **complete** chain would force the hypothesis. The examples have expensive continuations.

## 1. A finite certificate

For a positive semidefinite Gram G and cutoff λ≥0 write

    E_λ(G) = tr (G−λI)₊ = Σ_j max(λ_j(G)−λ,0).

Let X be a graph with m inputs, d measurement columns and one nonzero 1/√(md) per input and column. Suppose the output at each input is grouped into coarse classes of at most a values each. Form a matrix W by repeating the indicator of each coarse class over its fine outputs, using the same normalization as X. Equivalently W fills in every output in the class containing the actual answer. Suppose rank W≤k.

For any real matrix Z of the same shape,

    ⟨W,Z⟩² ≤ a (E_λ(ZᵀZ) + k λ).                                     (1)

Indeed ‖W‖F²≤a. For the projector P onto its row span, W=WP and ⟨W,Z⟩=⟨W,ZP⟩. Apply Cauchy and bound tr(P ZᵀZ) by kλ plus the trace of the positive part above λ.

In particular if Z retains a fraction ρ of the nonzero entries of X and zeros the rest, ⟨W,Z⟩=ρ. Thus

    E_λ(ZᵀZ) ≥ ρ²/a − kλ.                                             (2)

This allows a different deletion decision at every measurement and input. It includes deleting entire rows, inputs or measurements. Normalizing a nonzero masked Gram back to trace one can only increase the excess at the same cutoff. For an arbitrary perturbation, (1) also applies with ρ replaced by the positive part of 1−‖Z−X‖₁/√(md), where the norm sums the absolute values of all entries. The assertion concerns the displayed graph coordinates, with no intervening change of factorization.

## 2. A family for all cutoffs in the upper tail theorem

Use q=2^(100n), d=q^(9/4), a=q^.02, b=q^.98. Here a,b are block sizes and there is one initial label. Split both axes into a product of fields of sizes a and b. As in the [common-subspace construction](PROBE_CONVOLUTION.md#3-an-obstruction-to-further-mass-estimates), take maps

    f_i(u,v) = (S_i u, T_i v).

In the small field take the first d distinct coefficient tuples for linearized polynomials with powers 2^j for 0≤j<113. In the large field take the first d triples with 0≤j<3. Use base-field-size enumeration with the linear coefficient fastest, and pair by index. Both capacities exceed d. For large n, distinct pairs agree on at most J=2^114 inputs by the nonzero polynomial root bound in each block. This fixed constant is large. The same agreement count holds after transposition.

For either orientation at the root, group by the large output. The coarse answer depends only on v and has at most b values. Consequently W has at most b² different rows and the class size is a. This uses no statistical independence between the blocks.

For 0≤t≤.001 use the parameters of [Flat spectrum](FLAT_SPECTRUM.md),

    r=(√17−1)/2,     x=(r−1.5)/(13+26r)−4t/13,
    w=3.5+x,     Q=d^(2/(1+w))=q^u,     u=4.5/(4.5+x),     e=42x+12t.

**Theorem.** For every fixed H>0, in either orientation, if the masked root satisfies

    E_λ(ZᵀZ) ≤ H Q^(−e),       λ=H Q^(−2+t),

then its retained fraction is O_H(q^(−.0075)). In particular no deletion retaining a fixed positive fraction suffices. The constants can be chosen uniformly over this interval of t.

In fact (1) gives

    ρ² ≤ H [ q^(.02−ue) + q^(1.98−u(2−t)) ].

Both exponents are below −.015 since .00084<x<.00115. The large modes are visible through the coarse answers on the retained entries themselves.

### After the first merger

Let B=√q. Split a q-element output in two binary blocks of size B and hash by P_h(s,z)=s+h z over the field of size B for all B choices of h. A nonzero displacement is killed by at most one hash. At most a−1 hashes fail to be injective on the small output block, by a union bound over its nonzero displacements.

For each of the other hashes, group the hashed output by cosets of the image of the small block. These classes have size a and there are B/a cosets. The coset of the actual output depends only on v. Hence k≤b B/a, and (1) with λ'=H Q^(−1.5+t) gives

    ρ² ≤ a E_(λ')(ZᵀZ) + H q^(1.48−u(1.5−t)).

The second exponent is below −.017. Thus the analogous Q^(−e) excess bound at the new scale would again require ρ=O_H(q^(−.0075)). This statement is for the compressed graph before transposing. It holds with probability at least 1−(a−1)/B over the first branch, for either starting orientation.

### Charges and the limit of the counterexample

Pay the initial correction, perform the above compression, transpose and apply the same family of hashes to the new q-element output. Both merger widths including labels are at most q² and both masses at most 1/B, by the [Walsh hash calculation](WALSH.md#one-compression-and-transpose). The initial charge costs at most Jd²/q. Thus the combined cost through the second merger is O_J(q^3.5)=o(Q^w), since uw>3.5. The unmasked root also has rank at most q² and squared Frobenius norm at most 1/d+J²/q².

This prefix does not disprove the cost lower bound. In the initial enumeration each small nonzero input is uniform because the linear coefficient cycles. At any two distinct nonzero large inputs the first two coefficients give a bijection onto the pair of outputs, conditional on the third coefficient. Complete cycles occur since a and b² divide d. The [coupled block theorem](BLOCK_ENERGY.md) therefore gives the sharp fixed-q Walsh order for full binary chains from this initialization. That theorem does not control arbitrary partition continuations.

## 3. How close is the certificate to the general upper bound?

Fix 0<t≤.001 and H>0. For any q-element input family with at most J agreements per pair, masking only decreases the nonnegative Gram entries. The scalar inequality (s−λ)₊≤s²/(4λ) for s≥0, λ>0 gives

    E_λ(ZᵀZ) ≤ (1/d+J²/q²)/(4λ).                                    (3)

The following variant attains this order for λ=H Q^(−2+t), uniformly over **all** masks keeping at least half the mass, with a fixed agreement limit depending on t.

Take q=2^n for even n, d=2^⌊(n−n^(2/3))(1+w)/2⌋, and Q=d^(2/(1+w)). Take a to be the smallest power of two at least 8λ q² and b=q/a. Thus

    8λ q² ≤ a < 16λ q²,         log_q a = t+o(1).

Repeat the direct sum construction using ⌈log_a d⌉ small coefficients and three large coefficients. The first count is bounded for fixed positive t, and b³≥d eventually. The polynomial argument gives a constant agreement bound J_t. The initial charge is o(Q^w) since Q/q→0, and the same two mergers cost O(q^3.5)=o(Q^w). The coarse rank at the root is at most b², so a b²λ≤1/8. By (2), for ρ≥1/2,

    E_λ(ZᵀZ) ≥ 1/(8a) > 1/(128λ q²).

This matches (3) up to constants because d≫q². Since Q/q=Q^(−o(1)), the resulting excess is Q^(−t−o(1)). A better power than t cannot follow just from the fixed agreement bound, even allowing entry deletions and requiring both local cost budgets.

At t=0 the same choice of sizes gives log₂ a=2n^(2/3)+O_H(1) and O(n^(1/3)) small coefficients. The agreement limit now grows as 2^O(n^(1/3)), still small enough for J Q/q→0. This gives a subpower lower bound on the excess, without a constant agreement limit. Alternatively a fixed arbitrarily small positive block exponent gives a fixed agreement limit and an arbitrarily small positive exponent of decay at t=0. No uniform constant-factor sharpness at t=0 for a prescribed J is asserted.

## Checks and research direction

[Lean](../Neo/CoarseTail.lean) checks the finite Cauchy estimate, retention algebra, scale inequalities and scalar upper envelope. [Exact and numerical checks](../experiments/coarse_tail.py) test the exponents and 240 individual masks on ten graphs in two orientations, including hashes. The small instance tests the witness only. It does not implement the asymptotic agreement construction. The graph argument is a paper proof.

The [coarse transfer](COARSE_TRANSFER.md) exploits the row covariances for a random linear coupling of the blocks. It remains open whether large excess must be organized into a small number of such coarse partitions. Merely removing exceptional sites in the initial representation cannot resolve this example.
