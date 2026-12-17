# Output concentration from revealing adjoint values

A single label at the smallest feasible pair overlap cannot have the support counts of the [quadratic cone](PROBE_CONE.md), even if each probe chooses arbitrary output sites. The argument uses neither a specified hyperplane nor an extension-field structure.

## Consequence at the Walsh scale

Let q be a power of two and take d binary linear maps A_i between spaces of cardinality q. Count agreements including the zero input. Suppose distinct maps agree on at most **four** inputs and d/q² tends to infinity, as at the [Walsh scale](WALSH.md) q of order d^(2−p). Four is the smallest possible bound in this regime. Specifying values at two independent inputs gives at most q² patterns, so two indices must agree on their four-point span.

Take any measurement law π with q² max_i π_i=o(1), including the uniform law. Write P_u for the output law at u. Then in either orientation,

    Σ_{u≠0} (Σ_y P_u(y)² − 1/q) ≤ 1/2 + o(1).                     (1)

If N nonzero probes each have **some** set of at most q/Q sites carrying at least m mass, with m fixed positive, Q→∞ and Q=o(q), then

    N ≤ (1/(2m²)+o(1)) q/Q.                                       (2)

In particular the cone's (1+o(1))q/Q probes with support ≤q/Q are impossible. On that many probes even a common captured mass greater than 1/√2 by a fixed amount is impossible. For full support confinement the site counts are independent of the weighting, so one can always use uniform π.

At cap parameter s≥1, call u bad if Σ_y min(P_u(y),s/q)<1/2 as in [probe occupancy](PROBE_OCCUPANCY.md). The nonzero bad count for s=o(q) is at most

    (1+o(1)) q/(4s−2).                                             (3)

These conclusions allow arbitrary exceptional sets and site sets. They say nothing about the Fourier complexity of a thinner set. In particular they do not answer the full single-label question for all constant agreement bounds.

## A finite weighted inequality

More generally let distinct indices agree at most B times, 1≤B≤q. Set ω=max_i π_i. For any integer r≥0 put H=2^r and define

    L_H(P) = Σ_y P(y)²/(1+(H−1)P(y)),
    D_r = min(1,q^r ω).

Then

    1 + H Σ_{u≠0} L_H(P_u) ≤ B + (q−B)D_r.                       (4)

This is symmetric under transposition because the difference of two square maps and its transpose have equal kernel sizes. The bound also works with input size a and output size v if one uses a in place of q in (4) and D_r, with B bounding the number of input agreements. We stick to the square case below.

### Upper bound from agreement

Sample r independent uniform binary linear functionals z_j on the output, allowing zero and repetitions. Reveal all A_iᵀ z_j for an index i drawn from π. Independently draw another index from the posterior given this observation and the functionals. Equivalently sample the observation cell with its π-mass and then draw two independent indices inside the cell.

For fixed functionals the probability of drawing the same index twice is

    Σ_{cells C of positive mass} (Σ_{i∈C} π_i²)/π(C) ≤ q^r ω.

Indeed each summand is at most ω and there are at most q^r observations. Thus the expected number of agreeing inputs is at most the right side of (4). The actual mean diagonal probability can replace D_r throughout.

### Lower bound from the induced output partition

Fix u≠0. For fixed functionals the observation determines the r-bit string (z_j(A_i u))_j. Passing from this string to the full observation can only increase the average collision probability of two posterior outputs, by convexity of the squared Euclidean norm. Conditioning just on the string gives

    Σ_{y:P_u(y)>0} P_u(y)² / M_y,

where M_y is the P_u-mass of the cell of y in the string partition. Every other site matches y with probability 1/H over the functionals. Therefore E M_y=P_u(y)+(1−P_u(y))/H. Jensen's inequality for the reciprocal shows that the expected agreement probability at u is at least H L_H(P_u). At zero the probability is one. Summation proves (4). Only the pairwise string match probability was used.

## Site counts, caps and the four-agreement threshold

The summand t²/(1+(H−1)t) is convex for t≥0, with second derivative 2/(1+(H−1)t)³. Among t₀ sites of total mass m, the contribution to L_H is at least

    m²/(t₀+(H−1)m).

In particular every probe contributes at least 1/(q+H−1). For any set of nonzero probes, subtract that baseline before charging the individual site bounds. Their combined positive excesses cannot exceed

    E_r = (B−1+(q−B)D_r)/H − (q−1)/(q+H−1).                        (5)

For B=4, r=1 and q²ω=o(1) this is 1/2+o(1). Substituting t₀≤q/Q and using monotonicity in m gives (2). A finite version for full confinement on N probes under uniform weights is

    1 + 2 [(q−1−N)/(q+1) + N Q/(q+Q)] ≤ 4 + (q−4)q/d.

For N~q/Q the left side tends to five. Thus **d≤(1+o(1))q²** for any such family with at most four agreements. More generally when d≫q² the same profile forces B≥5−o(1), hence at least eight agreements somewhere by binary linearity. This last conclusion needs no prescribed cone geometry.

For (1) fix any u≠0. Complete it to an independent triple. Its three outputs identify the index, since equality on the triple implies agreement at eight inputs. At fixed first output there are at most q² indices. Consequently every P_u atom is ≤q²ω, and the ordinary collision probability is at most (1+q²ω)L₂(P_u). Use (4) and subtract (q−1)/q. In the notation of [joint energy](JOINT_PROBE.md), (1) bounds the sum over both nonzero axes by (1/2+o(1))q. The earlier small-energy criterion needs a smaller order at the Walsh scale.

For the cap take b=s/q, k=H−1. The scalar inequality

    t²/(1+kt) ≥ 4b(t−b)₊/(1+kb)²

follows for t≥b by clearing denominators and taking the square ((1−kb)t−2b)². For a bad probe the sum of the positive parts exceeds 1/2. Thus the nonzero bad count times

    2b/(1+kb)² − 1/(q+k)

is at most E_r whenever this difference is positive. Taking r=1 gives (3) uniformly along sequences 1≤s=o(q).

## Other overlap regimes

If q^(r+1)ω=o(1) for fixed r and B, the same argument gives N≤((B−1)/2^r−1+o(1))q/(Qm²) under the hypotheses of (2). In particular the full confinement profile N~q/Q requires B≥2^(r+1)+1−o(1), rounding up to 2^(r+2) for the actual maximum. Without confinement the smallest possible bound in that regime is at least 2^(r+1) by prescribing r+1 independent inputs. Revealing more values costs more posterior diagonal mass, which prevents simply increasing r at the Walsh scale.

## Checks and scope

[Exact rational checks](../experiments/probe_slice.py) evaluate the posterior experiment for 3,668 tuples of functionals, including nonuniform priors, two simultaneous observations, and complete polynomial families at q=4,8,16. They also check all sorted site prefixes and three cap parameters. [Lean](../Neo/ProbeSlice.lean) verifies five scalar inequalities. The conditioning argument and asymptotic consequences are paper proofs. The result provides no graph exponent improvement on its own and no claim of novelty.

## A stronger graph conclusion when the maps admit completions

**Theorem.** Let q≥8 be any binary axis size. At each initial label suppose the d measurement indices can be partitioned into at most K≤d^.001 groups. Within each group the maps are distinct and contained in a family of q³ binary linear maps whose distinct pairs agree on at most four inputs. The partition and containing families may vary by label. Then the independently scaled [graph cost](PROBE_BALANCE.md) satisfies W≥c d^p with an absolute c, including pruning all later zero atoms. There is no cross-group agreement hypothesis. The exponent is sharp over this class by the [Walsh example](WALSH.md).

Here a containing family is a maximum rank distance (MRD) matrix code with minimum rank distance n−2 on n=log₂ q bits. The family itself need not be closed under addition. The completion hypothesis is stronger than a four-agreement bound inside a group.

### Energy by orthogonality

Under the uniform law of a containing family the evaluations at any three independent inputs are jointly uniform. Indeed the three outputs distinguish its q³ maps. It follows that at distinct nonzero inputs the two outputs are independent uniform, since distinct nonzero binary vectors are independent and extend to a triple. This last pair property survives any mixture of such laws.

At one label take the equal mixture ν over the containing families of its nonempty groups, and let P be the uniform-index distribution of the maps. In L²(ν), the constant one and all tests

    A ↦ (−1)^⟨z,Au⟩,        u,z≠0

are orthonormal by the pair property and character orthogonality at one input. Each map occurring with multiplicity m in P occurs in at least m of the containing families, counting repeated families. Hence P(A)/ν(A)≤K q³/d. Bessel's inequality for the density P/ν gives

    1 + Σ_{u,z≠0} R(u,z) ≤ Σ_A P(A)²/ν(A) ≤ K q³/d,

where R is the squared mean sign under P. The argument also gives a test for any reference law with the same pair property and a known second moment of the density.

For q≤√(d/K)/16 apply the [joint probe proof](JOINT_PROBE.md) with this energy allowance. We detail the changes because K can grow. The initial bad fraction is at most 1/q+16K q²/d, below 1/8 for large d under the contradiction assumption q>2²⁴ d^x there. The positivity and minimum positive entry d⁻² are unchanged. Section 3 of that proof is independent of total energy. When λ=q/d^x<d^.002, the initial weighted energy in Section 4 satisfies

    E₀ ≤ K λ d^(3x−1) ≤ d^.334,

since 3x−1+.003<.334. Thus the same recurrence, stopping argument and absolute cost bound hold.

### Larger axes by combining the groups

At one label let X_j be the matrix of normalized graph columns in group j, of size d_j. For their concatenation X,

    ‖XᵀX‖F = ‖XXᵀ‖F ≤ Σ_j ‖X_j X_jᵀ‖F
            ≤ Σ_j (√d_j + 4d_j/q) ≤ √(Kd) + 4d/q.

This uses only the within-group agreements and equality of the two Gram Frobenius norms. For q>√(d/K)/16 the effective dimension is at least d/(65² K). The [label spectrum theorem](LABEL_SPECTRUM.md) now gives W≥c′(d/K)^r for r=(√17−1)/2. Since .999r>p this suffices. The initial width and terminal mass give W≥1 for bounded d.

### Literature and proof status

The rank-metric Singleton bound and the use of shortening for general matrix codes are established background. See [Byrne and Ravagnani, introduction and Section 3](https://arxiv.org/pdf/1608.08755). In the conditioning proof, fixing independent adjoint observations gives a fiber that becomes a shortened code after translation and deletion of fixed rows in adapted coordinates. Inequality (4) averages over the fibers with their probability masses and retains information about the individual output distributions. This limited comparison does not establish priority.

The [Lean file](../Neo/ProbeSlice.lean) also proves the finite weighted Bessel inequality. The experiment checks every two-input projection of the complete q=8,16 polynomial families and six mixture inequalities. It does not enumerate nonlinear completions or prove the graph transfer.

[Four agreements alone](FOUR_AGREEMENT.md) gives a strict improvement over 14/9 without any completion, by combining (4) with a spectral estimate after the first compression.
