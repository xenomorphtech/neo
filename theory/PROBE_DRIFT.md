# How much can a compression concentrate exceptional probes?

Use the [independent graph model and path conventions](PROBE_BALANCE.md) with initial sizes A=V=q, initial charge d²μ, and subsequent widths allowed to delete all zero atoms. The two probe spaces are the original input and the dual of the original output. Fix one probability law π on the measurements. In each space at each initial label let Z contain zero and every probe whose output law under π is farther than 1/8 from uniform in total variation. Supersets are allowed.

**Two bounds.** Write p=1.556595837442… for the [Walsh exponent](WALSH.md).

1. If every Z has density at most 1/2 and the sum of absolute normalized Fourier coefficients of its indicator is at most M≥1, then W ≥ 2⁻²² M^(−1/5) d^p. In particular, a whole hyperplane of exceptional probes still allows the sharp exponent.
2. If q≤√d/16 and every |Z|≤16q³/d, then

       W ≥ 2⁻²² d^(167099/107349).

   This includes **every subset of d distinct Walsh triples** at each initial label in that range. The exponent is 1.556595776392… and its gap to p is between 6.10 and 6.11 times 10⁻⁸. This is an exponent comparison. The constants do not imply a useful crossover at moderate d.

Neither result requires a test on all subspaces in advance. The proof charges the increase of exceptional density along the path actually sampled.

## The local Fourier calculation

At a current label write the maps as S F_i T as in [the path proof](PROBE_BALANCE.md). The current probe subspaces are im T and im Sᵀ, of sizes a and v. Transposition interchanges them. A compression P replaces U=im Sᵀ by U′=im SᵀPᵀ inside it. Equivalently, U identifies with the dual of im S, and U′ is the annihilator of the kernel of P restricted to im S. Use b=|U′|. Once a subspace is chosen it retains its original exceptional set.

Write c(w)=Pr_P[P w=0] for nonzero w in im S and η=max c(w), taking zero for an empty maximum. Let f be the indicator of Z restricted to U, with Fourier coefficients normalized by 1/v. Put m=|Z∩U|. The positive increase Δ in density upon choosing a child satisfies

    Δ = (average over U′ of f − average over U of f)₊
      ≤ Σ_{w≠0} |f̂(w)| 1{P w=0},
    E_child Δ ≤ η ‖f̂‖₁,        ‖f̂‖₁ ≤ √m.

Indeed the average of each character on a subspace is one on its annihilator and zero elsewhere by translation. The last inequality follows from Cauchy–Schwarz and Parseval. Also ‖f̂‖₁≤M in the first theorem, because restriction groups original Fourier coefficients by their restricted characters. In particular the normalized Fourier norm of a subspace indicator is one, regardless of its dimension.

## A path that pays for concentration

Track a uniformly sampled label history until either probe density exceeds 3/4 or the chain terminates. Include the step crossing the threshold. At a live label at least 1/4 of inputs give good probes in im T. For each such input the current output distribution is within 1/8 of uniform on im S. Consequently for any fixed nonzero displacement w the translated output is occupied with probability at least 3/4 under π. Indeed the missing set has uniform measure at most 1/8 and its translate has π-output measure at most 1/4. Testing a displacement attaining η shows that the mean charge at this label is at least γη for γ=3/16. If any child drops rank, a kernel displacement also witnesses at least 3v/4 active outputs on each good input by counting missing points.

For a sampled drop b<v use the proxy width H=L a v with L the current label count, and mass

    s = max(1/C,1/b) + Δ/D,

where C is the number of children and D=M in bound 1 or √m in bound 2. Here m≥1 because zero is exceptional. Use H=L a v and s=1 at live termination and H=s=0 otherwise. The deterministic inequality 1/C≤η holds whenever any child drops. Also

    E_child[1{drop}/b] ≤ 2 E_child[1/b−1/v]
                        = (2/v) Σ_{w≠0} c(w) ≤ 2η.

It follows that E_child s≤4η at a compression. As each live label admitting a drop contributes at least γ a v active coordinates, at a layer of actual width N and independent mass α we have E H≤N/γ and E s≤4α/γ, also true at termination. Hölder and the uniform label marginal therefore give a sampled path satisfying

    (Σ (H²s)^(1/3))³ ≤ (4/γ³) W < 2¹⁰ W.

Index just the drops and live termination along this path by j≥1. Transpositions can interchange the two sides. Steps without a drop leave both subspaces unchanged up to order and can only increase the number of labels. Write w_j for each term's share of the sum inside parentheses. These shares sum to one. In either contradiction argument below assume W < 2⁻²² B d^r, where (B,r) is (M^(−1/5),p) or (1,167099/107349). Then

    H_j² s_j ≤ 2⁻¹² B w_j³ d^r.                                  (1)

## Width induction common to both bounds

Write x=2−r, λ=q/d^x. The initial overlap is at least 1/q since all maps vanish at zero. Thus λ>2²²/B. Use nonincreasing positive exponents t₋₁=t₀=x, t₁,t₂,… satisfying

    n_j = Σ_{1≤i<j} t_i + t_{j−1}+t_{j−2},       2n_j ≥ r+t_j.

In bound 1 use the [Walsh recurrence](WALSH.md), with equality. In bound 2 use the table below.

At step j assign the most recently replaced side role j−1 and the surviving side role j−2, breaking the initial tie arbitrarily. Each side in role i has size at least d^t_i. The label count is at least d^(Σ_{1≤i<j} t_i), with a further factor λ² from step two on. Thus H_j=E d^n_j with E≥λ², initially from q². By (1)

    s_j ≤ 2⁻¹² B w_j³ E⁻² d^(−t_j).                              (2)

This excludes termination and forces both C and b to exceed λ⁴ d^t_j. Whichever side survives, its size is at least d^t_{j−1}, so the next size bounds hold and the label count has the required surplus. It remains to check that the path never stops for excessive exceptional density.

For bound 1, Δ≤M s_j≤2⁻¹² w_j³ since M B λ⁻⁴≤M B⁵=1. The total density increase is below 1/4. Thus a finite path is impossible.

## Counting exceptions instead of assuming a Fourier norm

For bound 2 the table lists integer numerators with denominator 107349. Repeat the last row forever.

| j | t_j | u_j | t_j+u_j |
|---|---:|---:|---:|
| −1, 0 | 47599 | −12151 | 35448 |
| 1 | 23297 | −5573 | 17724 |
| 2 | 21287 | −3563 | 17724 |
| 3 | 11237 | −2375 | 8862 |
| 4 | 9591 | −729 | 8862 |
| 5 | 5381 | −729 | 4652 |
| 6 | 4431 | 0 | 4431 |
| 7 onward | 2973 | 0 | 2973 |

The t's give equality through j=7 by t₁=4x−r and t_{j+1}=5t_j−2t_{j−2} up to that point. Thereafter n_j increases since 2t₇>t₅ and the departing exponents only decrease. The u's are nondecreasing, t+u is nonincreasing and

    (t_{j−2}+u_{j−2})/2 − t_j ≤ u_j ≤ 0.

The choice of x makes the step-six constraint tight, with 2t₆=t₄+u₄. We make no optimality claim for this schedule.

Keep the roles assigned by replacement time, independently of the actual size order. At entry to step j maintain for each role the density bound

    16 λ² d^u₀ + 5·2⁻¹² (Σ_{k<j} w_k³) d^u_i.                    (3)

Initially this follows from 16q²/d=16λ² d^u₀≤1/16. For the side to be compressed write its size as v=F d^t_i, with 1≤F≤E because every other width factor meets its benchmark. Then (3) gives

    m ≤ 25 λ² F d^(t_i+u_i) ≤ 25 λ² F d^(t_{j−2}+u_{j−2}).

Since λ√F≤E², (2) gives Δ≤√m s_j≤5·2⁻¹² w_j³ d^u_j. This proves (3) for the new side in role j. The survivor can take role j−1 because u is nondecreasing.

Both densities stay below 1/16+5·2⁻¹²<3/4. Again the path cannot stop. This finishes the second proof.

## Why arbitrary Walsh triples satisfy the count

Take π uniform on any d distinct triples (a,b,c) over the field of size q. For nonzero u,z use the binary character of the coefficient triple given by

    (a,b,c) ↦ (−1)^(z·(au+bu²+cu⁴)).

These (q−1)² characters are distinct. Indeed, with a fixed nonzero binary functional φ, write z·y=φ(zy) after identifying the dual with the field by the nondegenerate multiplication pairing. The first two coefficients of the character are zu and zu², whose ratio recovers u and then z. Parseval on coefficient space bounds the sum of squared π-means of these characters by q³/d. At fixed u the sum over nonzero z equals q times the squared Euclidean deviation of the output law from uniform. The same identity holds with u and z interchanged for the transpose. By Cauchy–Schwarz a TV deviation above 1/8 uses more than 1/16 of this energy. Including the zero probe also works, since the omitted constant character accounts for one unit. Hence each exceptional set has size at most 16q³/d.

## A family with half the dual probes exceptional

Take q≥16 and include all maps b(u²+u)+wu for b in the field and w in {0,1}. Extend to d measurements by adding distinct maps

    b(u²+u)+c(u⁴+u)+e(u⁸+u)+wu,      w in {0,1}.

This permits 2q≤d≤2q³. Give π uniform weight on the original 2q maps. For u outside {0,1} varying b gives uniform outputs. On the dual side the b-term for any nonzero z is uniform on the annihilator of 1, by the argument in [the earlier example](PROBE_BALANCE.md). The w-term fills both cosets exactly when z·1=1. Thus take the exceptional sets {0,1} and the hyperplane z·1=0. Every weighting fails the original TV test on this hyperplane since every map sends 1 into {0,1}. Both exceptional sets are subspaces, so bound 1 applies with M=1. In particular the earlier half-good subspace criterion would need a cutoff at least q/2.

Taking q from the Walsh schedule gives the matching upper order for this example. Distinct polynomials agree on at most eight inputs, only doubling the first block estimate. The succeeding steps use the same binary linear graph identity and compression bounds. Thus an entire exceptional hyperplane can coexist with the sharp exponent.

## Verification and limitations

[Exact experiments](../experiments/probe_drift.py) verify the schedule and cubic bracket, 16,384 restrictions of indicators, character separation at three field sizes and the hyperplane example at q=16. [Lean](../Neo/ProbeDrift.lean) checks the weighted collision estimate, surplus inequality and a recurrence implication. The main results are paper proofs. Priority remains unaudited.

The count bound alone leaves a positive gap. For arbitrary Walsh triple subsets with q≤√d/16, [joint Fourier energy](JOINT_PROBE.md) closes it by coupling the two probe directions. Larger fields, arbitrary graph chains and unrestricted identity decompositions remain open.
