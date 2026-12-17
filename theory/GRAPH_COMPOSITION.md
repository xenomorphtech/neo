# Sharp graph costs and composition across stages

Write W for the [cost of a specified decomposition](FACTORIZATION.md), and take p = 1.556595837442… from the [Walsh schedule](WALSH.md).

* Every graph chain defined below costs **W ≥ d^p** for d ≥ 2. The Walsh upper bound therefore gives order Θ(d^p) in this class.
* For compatible polynomial chains, k factors can share one chain with positive semidefinite remainders and **W ≤ 8 Π_i W_i**. The constant is independent of depth and k. The construction preserves each individual operation's diagonal response.

The first result excludes finite counterexamples to the Walsh exponent in this model. The second permits products within a subclass. Neither settles the unrestricted exponent.

## Which costs are charged

A state X has L labels and two binary vector spaces of sizes A,V. Measurement i has a binary linear map f_li per label and column entries

    X[(l,u,y),i] = 1{y=f_li(u)} / √(LA).

Start with arbitrary such graphs. Charge I−XᵀX at width d with right factor I and mass μ = ‖I−XᵀX‖max. At any stage the Walsh transpose in [the construction](WALSH.md) may swap A,V for free. Compress the current V to B<V using C binary linear maps P_lh into the smaller space for each label. Each coordinate (l,u,y) goes to (l,h,u,P_lh y) with weight 1/√C for each h. Call this matrix H. The new label count is LC. The two sizes become A,B up to order.

At width N=LAV charge the correction as [Xᵀ(I−HᵀH)]X with one common normalization. End at any finite depth with XᵀX at current width and mass one. Each remaining sum is a Gram matrix. Costs combine as W = (Σ (N²a)^(1/3))³. Arbitrary refactorization, separate rescaling of individual atoms, and changes of basis beyond the specified graph operations are outside the theorem.

The compression mass is exactly

    a = √(LA) ‖Xᵀ(I−HᵀH)‖max
      = max_{l,z≠0} #{h : P_lh z=0}/C
      ≥ max(1/C, (V/B−1)/(V−1)) ≥ max(1/C, 1/(2B)).

Indeed each (l,u) contributes one occupied output per measurement. Testing a coordinate displaced from that output by z realizes every collision fraction. Each kernel has size at least V/B ≥ 2, giving both the single-map bound and the average over nonzero z.

## Lower bound at every dimension

All initial maps agree at zero, so μ ≥ 1/A. At any fixed label and input, the d measurements occupy V outputs. The sum of squared occupancies is at least d²/V. Subtract the d diagonal pairs and average over labels and inputs to obtain μ ≥ (d/V−1)/(d−1).

Use x=2−p, t₋₁=t₀=x and the root R from [Walsh](WALSH.md). Set

    t_j = (5−R)t_{j−1} + (2/R)t_{j−2},
    n_j = Σ_{1≤i<j} t_i + t_{j−1} + t_{j−2}       (j≥1).

The positive coefficients sum to less than one. Comparing successive updates shows the t's are nonincreasing and positive. The schedule identity is 2n_j=p+t_j.

Suppose W ≤ d^p. Write r=(d²μ/d^p)^(1/3). Then 0<r<1 since a terminal block remains. Initially

    A ≥ d^x/r³,       V ≥ d/(1+(d−1)μ) ≥ d^x/2,
    N₁ ≥ d^n₁/(2r³).

For the next block, including the possibility of immediate termination, its cube root cost is at most (1−r)d^(p/3). Thus

    a₁ ≤ 4r⁶(1−r)³ d^(−t₁) ≤ d^(−t₁)/16,

using r²(1−r) ≤ r(1−r) ≤ 1/4. Termination is impossible. The first compression therefore has C ≥ 16d^t₁ and B ≥ 8d^t₁.

Before block j≥2 maintain the following bounds on the labels and sorted sides

    L ≥ 4 d^(Σ_{1≤i<j} t_i),
    smaller ≥ d^t_{j−1}/2,       larger ≥ d^t_{j−2}/2.

They hold at j=2 whichever side survived. They imply N_j ≥ d^n_j and hence a_j ≤ d^(−t_j) < 1. Again this must be a compression. It has C ≥ d^t_j and B ≥ d^t_j/2. The surviving old side is at least d^t_{j−1}/2. Sorting proves the next bounds independently of which side was replaced. No finite chain can terminate under the assumed budget. In fact W>d^p for each chain, with no uniform strict gap claimed for the infimum.

## What survives independent scaling

Keep the same correction factors and full widths, but normalize each left column separately as in [independent scaling](ROW_CONCENTRATION.md). Write α for this mass. At each (l,u) let p_y be the empirical fraction of measurements at y, and put ρ=E_{l,u} Σ_y p_y². This is the mean entry of XᵀX, invariant under Walsh transposition. Then

    α ≥ 1/B − ρ,          Cα ≥ 1 − √(Bρ).

To see this, write c(y,y′) for the collision fraction at the given label and set c(y,y)=0. The independent charge is exactly

    α = max_i E_{l,u} max_{y′ occupied} c(f_li(u),y′).

Indeed the column maximum of the left factor is the inner maximum divided by √(LA), and the right factor samples the occupied coordinate with weight 1/√(LA). Averaging over i and replacing the inner maximum by the empirical mean bounds α below by the increase of ρ under compression. After compression ρ is at least 1/B by Cauchy–Schwarz.

For the second inequality fix one h at each label. At most B occupied outputs are alone in their compression fiber among occupied outputs. Their combined probability is at most √(B Σ_y p_y²). All other occupied outputs incur at least 1/C in the inner maximum. Average and apply Cauchy–Schwarz once more.

Thus when Bρ≤1/4 both lower bounds used in the graph induction survive up to constants. In particular for chains satisfying this condition at every compression, W ≥ d^p/4. Indeed, assuming W < d^p/4, the initial bounds give A,V ≥ d^x/2 and A ≥ 4d^x. Before the first compression the width is at least d^n₁. Inductively a width at least d^n_j forces α < d^(−t_j)/4, excluding termination and forcing C,B ≥ 2d^t_j. The surviving side is at least d^t_{j−1}/2 and the new side at least 2d^t_j, so the next width is at least d^n_{j+1}. The terminal mass stays one under independent scaling. This proves the conditional bound.

Since ρ starts at most 1/d+μ and increases by at most α per step, any cheaper chain must somewhere have B(1/d+μ+Σ_{earlier} α)>1/4. A compression retaining a large output space relative to the occupied distribution is the case left open for the sharp exponent. The [symmetric correction estimate](FIBER_CHARGE.md) gives the unconditional lower exponent 14/9 for these independently scaled graph chains.

## A simultaneous choice of coordinates

Let K have size Q, a power of two, and E be its degree-k extension. Fix a K-basis e_i and nonzero K-linear functional φ on E. Encode parameters as H=Σ e_i h_i. The local operation on data (c_{i,*},c_{i,0},…,c_{i,m}) is

    c_{i,*} + Σ_{s=0}^m c_{i,s} h_i^(2^s).

Assume Q>m+2 and Q>2^m. We seek a degree ≤2^m polynomial over E where each input data vector contributes exactly its local operation in its own output coordinate, for every parameter tuple. Other output coordinates may also receive contributions.

The pairing φ(wz) is nondegenerate since multiplication by nonzero w is bijective. For each s, the e_j^(2^s) form a K-basis since Frobenius acts bijectively on E and K. Choose dual elements d_{i,s} so φ(d_{i,s} e_j^(2^s))=δ_ij.

Choose w_i successively so the w's and each list z_{i,s}=d_{i,s}/w_i are bases. Avoid the span of earlier w's and, for each s, the nonzero w for which d_{i,s}/w belongs to the span of earlier z's. Inversion followed by multiplication permutes nonzero elements. At most (m+2)Q^(i−1)<Q^k values are forbidden, including zero.

Decode by ψ(Z)_i=φ(w_i Z), a K-linear isomorphism. Use

    C_* = ψ⁻¹((c_{i,*})_i),      C_s = Σ_i z_{i,s} c_{i,s},
    ψ(C_* + Σ_s C_s H^(2^s)).

Frobenius additivity and duality give the claimed contribution from i to i. Each coefficient encoding is injective, so a nonzero data difference gives a nonzero polynomial and at most 2^m roots.

## Composing compatible schedules

Take k≥2 factors with d_i≥2 measurements, identical side choices and sizes at each stage, and the following operations.

1. Start each with one label and A=V=q≥8. Use distinct triples defining a u+b u²+c u⁴ over the field of size q.
2. At each compression take C=B≥16. Encode the current output y injectively by a binary linear map to the coefficient tuple above over the field of size B, with m≤3. Evaluate at the label h. Encoders may depend on the factor and preceding local label history.

The Walsh order is attainable under these conditions. In the rounding proof stop at the first t_j log₂ d < 2j+6, giving b_j≥j+6 on executed steps. The same ratio bound allows at most five chunks. Use powers 0,1,2,4,8 for the chunks, replacing the ordinary polynomial convention there. The degree bound becomes eight and the terminal estimate becomes 2^(10−2K) d^p at stopping index K. Both changes preserve the order for sufficiently large d.

Index measurements by tuples. Apply the field construction first with parameter u, m=2 and zero constant. Distinct measurement tuples agree at most 4 times among q^k inputs. At each compression apply it again with parameter h and data from the tuple of current outputs. Each nonzero output difference collides for at most 8 of B^k labels. All resulting graph maps are binary linear in their graph inputs. Use product binary coordinates for each transpose. The diagonal response holds separately for each primitive operation. Contributions can return through other coordinates on subsequent steps, so this gives no identity of entire restricted trajectories.

The resulting widths are exactly the products of local widths. Each initial local mass is at least 1/q and each local compression mass at least 1/B. The global mass at each block j is thus at most 8 Π_i a_ij, including the terminal block. With u_ij=(N_ij² a_ij)^(1/3),

    W^(1/3) ≤ 2 Σ_j Π_i u_ij ≤ 2 Π_i Σ_j u_ij.

The last product includes every matching choice of indices. This proves the cost claim without accumulating constants along the chain. Repeating a fixed design gives at most 8 W_base^k, which can still have a worse exponent than p.

## Verification and scope

[Exact tests](../experiments/graph_composition.py) check both independent scaling inequalities on 350 small cases, then check coordinate bases and all single-coordinate responses for three field extensions. A small two-stage example uses B=4 and m=0, satisfying the field lemma directly. It checks collisions and normalized Gram invariance through 256 label histories. [Lean](../Neo/GraphComposition.lean) checks the forbidden-set count, sorted sizes, collision inequality and first-block budget. The full induction and composition theorem are paper proofs. The [Walsh references](WALSH.md) identify standard ingredients. Priority for these results remains unaudited.

The [initial probe theorem](PROBE_BALANCE.md) gives the sharp exponent p under independent scaling for the standard Walsh ordering, even after deleting zero atoms. It only tests distributions before the first compression.
