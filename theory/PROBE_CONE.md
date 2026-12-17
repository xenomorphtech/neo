# A quadratic cone defeats the local Fourier test

The [local criterion](PROBE_LOCAL.md) is not a consequence of small initial overlap in the graph model. Even a polynomially sparse exceptional set can force Fourier absolute sum almost as large as the square root of the ambient size. In the example below the occupied outputs themselves give a lower bound on graph cost.

**Scope.** The overlap μ charged by the [graph model](GRAPH_COMPOSITION.md) is the maximum over pairs of their agreement probability averaged over initial labels. This distinction matters here. The example uses multiple labels. It leaves open the case of O(1/q) overlap separately at every label.

## Statement

Write p=1.556595837442… and x=2−p as in the [Walsh schedule](WALSH.md). Let Q be a growing power of two, k≥6 an integer, T=Q^k, q=T² and d=ceil(q^(1/x)). There are d binary linear maps per initial label on an axis of size q, with

    L₀ = k Q⁴ labels,        μ ≤ 16/q.

For fixed k the label order Θ(Q⁴) is optimal among binary linear families satisfying the cone constraint (4) below. At each label in both orientations a common quadratic cone Z of density asymptotic to 1/Q is bad for **every** measurement law at any cap parameter s<Q/2. For the uniform law it is exactly the bad set when 1≤s<Q/2. Here bad means that the sum of min(P(y),s/q) is less than half, for output law P at the probe.

Any nonnegative majorant f of the bad indicator with mean ≤1/2 satisfies

    ‖f̂‖₁ ≥ T/(4Q) = q^(1/2−1/(2k))/4.                             (1)

The cone indicator has norm at most 1+2T/Q. Already the full probe space violates the local bound with θ<.4. For fixed k the exceptional density is polynomially small in d. Taking k large makes the exponent in (1) arbitrarily close to 1/2.

For these initial maps, with independent atom normalization and deletion of zero atoms after the initial correction, the infimum over the prescribed graph continuations satisfies

    L₀² q^(p/x)/(96 Q⁶) ≤ inf W ≤ O(L₀² q^(p/x)).                  (2)

In particular when both k and Q tend to infinity the label count is d^o(1), μ=O(1/q) and the optimum is d^(p+o(1)). In that regime the lower bound still exceeds d^p by a growing factor. Fixed k and growing k give different conclusions about density. No claim of a constant-factor Walsh upper bound is made for this family.

## Cone and Fourier certificate

Use fields E ⊂ F ⊂ K of orders Q,T,q. Write bar u=u^T, denote relative traces by Tr with field subscripts, and use the absolute binary trace of a product to identify K with its dual. Set

    H(u)=Tr_{F/E}(u bar u),         Z={u : H(u)=0}.

Every nonzero element of F has T+1 preimages under the norm, by cyclicity of the multiplicative group. The trace kernel has size T/Q. Hence

    N=|Z|=1+(T+1)(T/Q−1)=(q−(Q−1)T)/Q ≥ q/(2Q).

Let ψ be the absolute sign character on E and χ_w the binary character on K indexed by w. For λ∈E nonzero, summing ψ(λH(u)) over K gives −T by the same norm count. Translating u by bar w/λ completes the square, since the polar cross term after applying the absolute trace is the binary pairing of u and w. Thus

    Σ_u ψ(λH(u)) χ_w(u) = −T ψ(H(w)/λ).

Average over λ including zero. For w≠0 the unnormalized Fourier sum of the cone indicator is −(Q−1)T/Q on Z and T/Q outside Z. This yields the upper norm bound with Fourier normalization 1/q. Under a uniform draw from Z every nontrivial character therefore has expectation of magnitude at most T/N≤2Q/T. Fourier inversion gives

    1 ≤ mean_Z f ≤ mean_K f + (2Q/T) ‖f̂‖₁,

proving (1) whenever the whole cone is bad.

## A family whose outputs detect exactly the cone

Write τ(u)=u^Q. Choose a,b freely in K and c in the additive group

    C = {c∈K : c+bar c∈E},       |C|=TQ.

Take the E-linear maps

    A(u) = a τ^(k+1)(u) + τ^(k−1)(a u)
         + b τ^(k+2)(u) + τ^(k−2)(b u) + c bar u.                 (3)

This uses the [alternating trace construction](MASKED_PROBE.md) with shifts centered around conjugation. The absolute trace adjoint interchanges each pair and replaces c by bar c. After applying τ^(k+2) to a nonzero parameter difference, the powers of τ are 0,1,2,3,4 modulo 2k, with at least one nonzero coefficient. The ordinary polynomial root bound gives at most Q⁴ agreements. Thus the family has q²TQ distinct members, more than d for large Q.

At u≠0, varying a,b gives exactly the E-hyperplane of values y satisfying Tr_{K/E}(u y)=0. Indeed a binary annihilating frequency z must satisfy

    z τ^(k+j)(u) + u τ^(k+j)(z) = 0,        j=1,2.

The ratio z/u is fixed by two consecutive powers of τ, hence belongs to E. Conversely every such z works. The middle term contributes Tr_{K/E}(c u bar u)=(c+bar c)H(u). This proves that a uniform random map has output uniform on the whole space outside Z and on that hyperplane at every nonzero point of Z. The transpose family is identical as a set. Any weighting of any subset has at most q/Q possible outputs on Z, including the trivial output at zero.

## Selecting labels with low averaged overlap

Independently for each label, sample d distinct maps uniformly without replacement in measurement order. With probability tending to one every supported output occurs at every nonzero probe in both directions at every label. For an output with population probability ≥1/q the probability of missing it is ≤(1−1/q)^d. A union bound costs at most 2 L₀ q² such events. To control badness off Z as well, the count X of a given exterior output satisfies

    E 2^(−X) ≤ (1−1/(2q))^d.

For an elementary proof, count misses M=d−X. Each set of r specified draws misses with probability ≤(1−1/q)^r. Expand 2^M as the sum of indicators of all subsets of misses, then divide by 2^d. Consequently Pr(X<d/(2q))≤exp(−(1−ln 2)d/(2q)). The same union bound ensures every exterior site has mass at least 1/(2q), enough for the uniform law at s≥1.

For any pair of measurement indices the difference is a uniform nonzero member of the additive family. The expected kernel size of a uniform member including zero is

    1 + (q−N)/q + (N−1)Q/q ≤ 3.

Conditioning away the zero map only decreases this expectation. To avoid an extra log Q in the label count we also need a second moment.

### Two-input evaluation

Fix λ=c+bar c. Within this fiber differences have c in F and give alternating forms over E. For independent u,v over E the joint evaluation of this difference family has image of size q²/Q³.

To prove this, let (z,w) annihilate the pair of outputs under the binary trace pairing. Varying a,b gives

    z τ^r(u) + u τ^r(z) + w τ^r(v) + v τ^r(w) = 0

for r=k+1,k+2. Applying τ^(2k−r) gives the corresponding negative shifts k−1,k−2. Varying c over F gives the same equation for r=k by taking the relative trace to F. Choose an E-basis e₁=u,e₂=v,…,e_m of the span of u,v,z,w, so m≤4. Substituting expansions gives the same linear combination of τ^r(e_i) equal to zero for five consecutive r. The coefficients must vanish. Indeed the first m rows form an invertible matrix, since a row dependence would yield a nonzero Q-linearized polynomial of degree ≤Q^(m−1) vanishing on the Q^m elements spanned by τ^(k−2)(e_i). For i>2 the resulting equations force both z and w to have zero i-th coordinates. The first two equations now give

    z=αu+βv,        w=βu+γv,         α,β,γ∈E.

Conversely all these choices annihilate the image. The binary annihilator has size Q³ as claimed.

### Concentration over labels

Let X be the kernel size of a uniform map, initially allowing the zero map. In E X² count ordered pairs of kernel elements. Dependent pairs contribute at most 1+(Q+1) E(X−1) since each line contributes Q²−1 pairs other than (0,0). Conditional on λ, each independent pair contributes probability at most Q³/q² by the preceding calculation. With probability 1/Q we have λ=0 and at most q² pairs to consider. Otherwise both must lie on the cone, giving at most q²/Q² possibilities. Thus

    E X² ≤ 1+2(Q+1)+Q²+Q ≤ 4Q².

Again the same upper bound holds after excluding the zero map. In that distribution X≤Q⁴. Put t=ln Q. By the exponential series, for 0≤y≤1 we have exp(ty)≤1+ty+Q y². Hence for sufficiently large Q,

    E exp(t X/Q⁴) ≤ 1+3t/Q⁴+4/Q⁵ ≤ exp(4t/Q⁴).

For a fixed pair the label draws are independent. The probability of average kernel size exceeding 16 is at most exp(−12t L₀/Q⁴)=Q^(−12k). The union bound over fewer than d² pairs tends to zero since 4/x<10. This proves existence together with coverage and the exterior mass bounds.

## A matching label exponent

For fixed k, order Q⁴ labels are necessary even for arbitrary **binary linear** maps satisfying the same relative trace constraint

    Tr_{K/E}(u A(u))=0 whenever H(u)=0.                            (4)

The condition specifies which hyperplane contains each output. Small support alone does not specify it. It is enough to require (4) for pairwise differences, since subtracting a reference map from a label preserves every agreement count.

### Rigidity of the cone constraint

For Q>3, (4) actually forces A to be E-linear. Write Q=2^h. In E-coordinates every binary linear map has a decomposition into additive maps A_j satisfying A_j(tu)=t^(2^j) A_j(u) for t∈E, 0≤j<h. Indeed on each coordinate the h powers of binary Frobenius form an E-basis of the binary linear functions E→E by the polynomial root bound and dimension. At an isotropic u (one with H(u)=0), substitute tu into (4). The exponents 1+2^j are distinct and less than Q, so (4) holds for each A_j separately.

Write B for the polar form of H and ⟨u,y⟩=Tr_{K/E}(uy). Thus B(u,v)=⟨v,bar u⟩ and B is nondegenerate. Fix j>0 and write r=2^j. For isotropic, mutually B-orthogonal u,v, the vector u+tv is isotropic for every t. The coefficients of t and t^r in (4) for A_j give

    ⟨v,A_j(u)⟩=⟨u,A_j(v)⟩=0.

For clarity, the isotropic vectors span the whole space and those in the B-perpendicular space of any nonzero isotropic u span that perpendicular space. To see this, choose an isotropic partner u′ with B(u,u′)=1 by adjusting a partner by a multiple of u. The complementary nondegenerate space W has dimension 2k−2 and contains a nonzero isotropic vector. Indeed any nondegenerate quadratic space of dimension at least four splits into at least two orthogonal nonsingular planes by successively taking paired vectors. Each plane represents every field value by scaling a vector of nonzero value, since squaring is bijective. Adding vectors of equal nonzero value in two planes gives the desired zero. Any space with an isotropic pair e,f of pairing one is spanned by its isotropic vectors, since for each w perpendicular to the pair the vector e+H(w)f+w is isotropic. Apply this first to W and then to the full space, using u-perpendicular = Eu ⊕ W.

It follows that A_j(u)=a_u bar u for every nonzero isotropic u. Choose an independent isotropic v perpendicular to u in W. For every nonzero t, additivity and the same proportionality on u+tv imply

    a_u = t^(r−1) a_v.

As 0<r−1<Q−1 this forces both scalars to vanish. The isotropic vectors span and A_j is semilinear, so A_j=0. Only the E-linear term remains.

Now the quadratic form on the left of (4) must be a scalar multiple of H. Splitting off the plane of u,u′ as above gives coordinates H=xy+R(w) with R nonzero on the orthogonal complement. Any quadratic form vanishing on Z has zero x² and y² coefficients, so is of the form cxy+xL(w)+yM(w)+S(w). Substitute (x,y,w)=(1,t²R(w),tw) for all t∈E. Comparing coefficients gives L=0, S=cR and R M=0. The latter is a polynomial identity because the degree is at most three and Q>3. Thus M=0 as well. Conversely every E-linear map with this scalar identity qualifies. The solution space therefore has E-dimension 1+binom(2k,2), with the alternating forms as the kernel of the scalar map and a representative of scalar one supplied by (3).

### Conditioning on one input

At any one label choose at least d/Q indices with the same scalar. Their differences define alternating bilinear forms under the E-trace pairing. Fix u≠0. The value A(u) has at most q/Q possibilities since the scalar fixes its pairing with u. Retain m≥d/q>q indices agreeing there. For each v outside Eu their values at v have at most q/Q² possibilities. Indeed differences pair to zero with v by alternation and with u by symmetry. Two independent uniform draws from these m indices therefore have expected agreement count at least

    Q+(q−Q)Q²/q = Q²+Q(1−Q²/q),

by Cauchy–Schwarz. If distinct indices agreed at most Q² times this expectation would be at most Q²+(q−Q²)/m, strictly smaller. Some distinct pair has kernel dimension greater than two over E. It is even because the ambient dimension is even and an alternating form has even rank (successively split off nonsingular planes). That pair agrees at least Q⁴ times. Its contribution to the average alone forces

    μ ≥ Q⁴/(L₀ q),        hence L₀ ≥ Q⁴/16 for the target μ≤16/q.

This applies label by label. The pair can vary with the label. The upper construction uses k Q⁴ labels, leaving dependence on k open when k grows.

## Direct graph bound from occupied displacements

Here only complete coverage of the preceding supports is needed. Follow a uniform label history as in the [probe path proof](PROBE_BALANCE.md). Stop after either effective size falls below 2Q, including the crossing step. At a live label let a be the effective input size, v the effective output size, and U the current output probe space of size v. At nonzero input probe u the occupied outputs are the whole effective output group or the annihilator of U∩Eu, by projecting the original support. Either has size at least v/Q.

Let η be the largest fraction of children killing any one nonzero output displacement w. If a drop is possible, choose a maximizing w and extend it to a binary functional on K. The inputs u on which this functional vanishes on all of Eu have index at most Q in the current input probe space, by testing a binary basis of E. At least a/(2Q) such inputs are nonzero since a≥2Q. On each of them every occupied output has its translate by w occupied. Thus every measurement has average maximum partner collision fraction at least η/(2Q) at this label, and the pruned width counts at least av/(2Q²) active sites there. These statements allow arbitrary binary compressions, even though (3) was E-linear.

On a sampled strict drop to size b with C′ children set H₀=(L/L₀)av and h=max(1/C′,1/b), with L the current label count. Use this width and h=1 at live termination, and zero proxies otherwise. For any label admitting a drop, 1/C′≤η. A uniform nonzero displacement is killed by a child dropping to b with probability (v/b−1)/(v−1)≥1/(2b). Hence the conditional expectation of h on drops, counting other children as zero, is ≤3η. At each layer of actual width W₀ and mass α,

    E H₀ ≤ (2Q²/L₀) W₀,        E h ≤ 6Q α.

At live termination all occupied sites count, so the same estimates hold. Hölder gives some history with

    Y=(Σ (H₀²h)^(1/3))³ ≤ 24 Q⁵ W/L₀².

The sum omits the initial block. Set D=q^(1/x). If W were below the left side of (2), then Y<D^p/(4Q). At indexed step j counting just drops and live termination, H₀≥D^n_j with the Walsh exponents n_j, 2n_j=p+t_j. Initially both sizes are D^x. Inductively the label ratio is at least the product of D^t_i over preceding drops and the sorted sizes dominate D^t_{j−1},D^t_{j−2}. The budget forces h<D^(−t_j)/(4Q), excluding termination and giving both C′,b>4Q D^t_j. This preserves the induction since either survivor suffices and no side can cross the stopping threshold. A finite path cannot end. This proves the lower bound. The upper bound uses the [Walsh schedule](WALSH.md) at scale D. Each later width is multiplied by L₀ and the common normalization is available. The initial correction costs ≤16 d²/q=O(D^p).

## Verification and limits

[Integer checks](../experiments/probe_cone.py) enumerate two cones and their entire Walsh spectra, verify all 4,350 nonzero evaluation ranks, test 200 two-input ranks and sample difference ranks and adjoint identities. For Q=4, k=3 the full binary system (4) leaves exactly 32 of 144 dimensions, as predicted. [Lean](../Neo/ProbeCone.lean) verifies four scalar inequalities. The probabilistic selection, Fourier calculation and path proof are paper arguments. The [cone compression](CONE_CHAIN.md) sharpens the upper bound for k=48 and separates the pruned and full-width costs at fixed q. No priority claim is made.

[Adjoint conditioning](PROBE_SLICE.md) excludes even these support counts under at most four agreements at one label, without hypothesis (4).
