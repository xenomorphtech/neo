# A strict improvement on 14/9 from four agreements alone

The [cap renewal argument](RENEWAL.md) improves the following exponent to 1.55611 under the same hypotheses.

**Theorem.** Use the [independently normalized binary graph model](PROBE_BALANCE.md) with both initial sizes q and the prescribed width-d initial correction. Suppose at each initial label any two distinct measurement maps agree on at most four inputs, counting zero. Then for an absolute c>0,

    W ≥ c d^P,         P = 14/9 + 1/50000 = 1.555575555… .

This allows arbitrary depth, label-dependent binary compressions, either orientation and deletion of every zero atom in subsequent corrections. No extension to a larger matrix code is assumed. The [general bound](LABEL_SPECTRUM.md) is 14/9. The [completion theorem](PROBE_SLICE.md) gives the stronger Walsh exponent 1.556595837442… under additional assumptions. The gap here is still about .00102028.

The key distinction after the first strict compression is between the two probe axes. The newly restricted axis may contain many probes with nonuniform outputs. On the opposite axis almost all probes still see nearly uniform outputs. The latter fact prevents a sequence of cheap changes on both axes. A spectral estimate handles the case in which the first restriction leaves too many probes for that argument.

## 1. Initial estimates

It suffices to rule out W≤d^P for all sufficiently large d, since W≥1. For d≤256q², the individual label Gram matrices have effective dimension at least d/(1+16d/q²), so the [label spectrum theorem](LABEL_SPECTRUM.md) gives Ω(d^r) with r=(√17−1)/2>P. Hence assume d>256q². The zero input gives W≥d²/q, so q≥d^(2−P) and

    W ≤ q^w,        w=3.50021 > P/(2−P).

All measurements have uniform weight. At each initial label use the joint matrix

    R(u,z) = (mean_i (−1)^⟨z,F_i u⟩)².

In either orientation set g(0)=0 and at nonzero probes set g(u) equal to its row sum over nonzero opposite probes. Thus g(u)=q Σ_y P_u(y)²−1 by Parseval, with P_u the initial output law. By [adjoint conditioning](PROBE_SLICE.md), with one observation, and the maximum atom bound q²/d there,

    Σ_{u≠0} Σ_y P_u(y)² ≤ (1+q²/d)(3+(q−4)q/d)/2 < 1.51.

Consequently Σ g≤.52q for large q. The mean total variation from uniform including the zero probe is at most 1/q + √(.52)/2 < .37. Transposes satisfy the same four-agreement hypothesis.

## 2. History and charges

Use the uniform label history and effective probe spaces of the [path proof](PROBE_BALANCE.md). Each step restricts a probe space U of size v to a child subspace of size b and leaves the other one unchanged, tracking the original axes through swaps. A drop means b<v. At a label with C children let η be the largest probability that a nonzero effective output displacement is killed. Let a₀ be the average over input and measurement of the maximum probability of merging the output with one distinct occupied partner. Its label mean is at most the layer mass α. Occupied sites with such a partner for some child count toward pruned width N.

Here are the two ways we charge a step. Write H=L times the two effective sizes, L the current label count. On a charged drop use h starting at max(1/C,1/b), adding test errors as below. At live termination use H and h=1. Other steps have zero proxies.

* **Mean variation at most .45 on the input side.** Charge every drop. For a displacement realizing η, averaging the overlap of the output law with its translate gives at least 1−2(.45)=.1. Thus a₀≥.1η. If any drop is possible, at least .1 of the effective product counts toward width, since the number of occupied sites with an occupied translate at each input is at least v times one minus twice its total variation from uniform. The mean of the starting h over drops, counting other children as zero, is at most 3η. Indeed η≥1/C if any drop occurs and the fraction of nonzero displacements killed on a drop is at least 1/(2b). For any fixed test f on U we may add

      (mean_child f − mean_U f)₊ / M,       M ≥ ‖f̂_U‖₁,

  to h, omitting zero tests. Here mean_child means the average on the selected subspace. The expected addition is at most η by [Fourier restriction](PROBE_DRIFT.md). We can take M=√(Σ_U f²) by Parseval.

* **Capped mass on the input side.** Use this only after the first drop, with s=q^.0005 and δ=(log₂ q)⁻². At least one quarter of inputs must have a fixed retained submeasure of mass ≥1/2 and output cap s/v, dominated by the uniform measurement law. Charge a drop if the retained weight touched by the child, averaged over input, is ≥δ. A touched output merges with a distinct occupied output. If any such child exists at least δ/s of the effective product counts toward width. The conditional mean of the starting h over charged children is at most (32+(4s+1)/δ)a₀ by [occupancy charging](PROBE_OCCUPANCY.md). For one nonnegative test f add

      (mean_child f − 2s mean_U f)₊ / M,        M ≥ ‖f̂_U‖₁,

  only on charged drops. The expected addition is at most 16s a₀ by [smoothed restriction](PROBE_REACH.md). This estimate works for the present δ since the charging calculation holds for any positive threshold. At termination all occupied sites count and the retained mass suffices for the same width bound.

The choice of rule and tests is made at the parent. Use only a bounded number of tests. Before and including the first drop use the first rule. In the main case after that drop multiply both proxies by δ/s, including at live termination. In the easier case below keep them unscaled. Stop after a failed test of the required input hypotheses, retaining the crossing step, or after the fourth charged drop. At each layer the scaled proxies satisfy E H_scaled=O(N) and E h_scaled=O(α). By Hölder the expected sum of (H_scaled² h_scaled)^(1/3) is O(W^(1/3)).

Simultaneously include the cube root of the [label spectral path cost V](LABEL_SPECTRUM.md) on the full history. Its expectation is also O(W^(1/3)). Thus there is one history with V=O(W) and, on every charged step or live termination,

    H² h ≤ O(W) before and including the first drop,
    H² h ≤ q^(.0015+o(1)) W after it in the main case.              (1)

The spectral bound is deterministic on every suffix of this history. If a state has label count L and one-label Gram G, then V≥2⁻¹⁶ L² m(G)^r, where m(G) is the largest rank whose leading eigenvalues sum to at most d/4, with default one. The suffix uses the actual label counts and its cost is at most V.

## 3. When d<q^2.24

Here W≤q^3.485. At every drop test the original total variation function on the restricted axis with M=√q. Stop on either restricted mean exceeding .45. Quotienting outputs cannot increase total variation from uniform on the effective output, so the first rule applies while live. Use unscaled proxies throughout this case.

Put t=.514. At the first three indexed steps (drops or live termination) H is at least q², q^(1+2t), q^(4t) respectively by induction. In each case (1) forces h<q^(−t), excluding termination and giving C,b>q^t. The test increases are ≤q^(.5−t), so stopping cannot occur. At the fourth step H≥q^(5t) forces h<1/q, impossible since b≤q. A finite history cannot continue.

## 4. The first drop when d≥q^2.24

Use the following constants from now on.

    σ=.0005,   s=q^σ,    t=.49978,    u=.4963,    v₀=.480.

Name the first restricted axis B and the opposite axis A. Before the first drop both sizes are q. Test on the axis to be restricted

* the indicator of Z_B consisting of zero and the probes with g>s/8,
* g itself.

These are parent tests, with the appropriate original orientation. Since |Z_B|=O(q/s) and max g≤q³/d≤q^.76, the test costs can be taken as O(√(q/s)) and O(q^.88) respectively, using Σ g≤.52q. By (1), h≤O(q^(w−4))<q^(−t). Live termination is excluded and C and the surviving size b of B both exceed q^t. On this surviving space,

    density Z_B ≤ O(1/s + q^(.5−σ/2−t)) = o(1),
    mean g ≤ O(1+q^(.88−t)).                                       (2)

Every B probe outside Z_B has collision probability ≤(1+s/8)/q. Removing output sites of mass above s/q loses at most (1+s/8)/s<1/2 for large q. Fix the resulting submeasure at this probe. It retains cap s/a on quotienting the opposite output to any size a, by equal fibers. Use zero weight for Z_B.

### A spectral cutoff for b

Transpose the current graph if necessary to view its effective inputs as the b surviving B probes. Its Gram is the mean of the equality matrices over these probes, since transposition preserves the Gram. Delete the summands from Z_B without renormalizing to obtain G₀. The removed positive part has trace o(d). For a distinct pair of indices at most three retained nonzero inputs agree by the initial hypothesis, as the opposite axis is still full. Thus

    ‖G₀‖F²/d² ≤ 1/d + (3/b²) Σ_{retained probes} Σ_y P_u(y)²
               ≤ 1/d + 3(1+s/8)/(b q).

Every rank-j projection captures at most √j ‖G₀‖F plus the removed trace from the actual Gram. Hence m(G)≥c b q/s for an absolute c, since d≥q^2.24. If b≥q^.604 the spectral suffix estimate with L≥q^t gives

    V ≥ c′ q^(2t+r(1.604−σ)),       2t+1.56155(1.604−σ)>w.

This contradicts the choice of history. Therefore b<q^.604.

### The opposite probes

By (2) the sum of R over nonzero surviving B probes and all nonzero A probes is O(q^(.604+.88−t))=o(q^.985). Define Z_A to include zero and all A probes whose sum over these nonzero B probes exceeds 1/16. Thus |Z_A|≤q^.985 for large q. Every A probe outside Z_A gives total variation ≤1/8 on the current output by Parseval and Cauchy–Schwarz. This bound persists under every further restriction of B.

## 5. Keeping both tests valid

From here stop at the first time either exceptional density exceeds 1/4. On a restriction of B, the inputs are A probes, whose mean total variation is ≤1/4+1/8<.45. Charge every such drop with the first rule and test the indicator of Z_B on the current B space, of Fourier norm at most q^.302. On a restriction of A use the second rule with the retained B weights. Test the indicator of Z_A restricted to the current A space, with

    M ≤ min(q^.4925, √a),       a=current A size.

One may use the displayed upper bound as the divisor. The exceptional sets are fixed after the first step.

Between charged steps only A can strictly shrink. In such a run its size decreases by a factor less than K=16s. Indeed the B input space is fixed. There are at most log₂ q strict drops, so the average retained mass touched at least once is at most δ log₂ q=o(1). If a run starting at size a reached a/K, the untouched output classes at each input would occupy at most a/K starting sites and have retained mass ≤s/K. This contradicts initial average retained mass ≥(3/4)(1/2). The argument includes a possible stopping step. Thus a run can amplify the Z_A density by at most K and leaves the Z_B density unchanged. This one-sided run estimate is why the two different tests matter.

### Remaining width budgets

Index the charged steps or live termination, starting with the first drop already considered. The next three width bounds and forced mass bounds from (1) are

| Index | Lower bound on H | Upper bound on h |
|---|---|---|
| 2 | q^(2t+1)/K | < q^(−u) |
| 3 | q^(2t+2u)/K² | < q^(−v₀) |
| 4 | q^(t+2u+2v₀)/K³ | < 1/q |

Indeed at step two L≥q^t and the axis sizes are at least q^t and q/K. Each bound excludes termination and forces both the new size and the child count above the reciprocal threshold. Before step three the two sizes thus dominate q^t and q^u up to the run losses. Before step four they dominate q^u and q^v₀. Either survivor suffices and only A incurs the cumulative K factors. Numerically the strict margins are

    2(2t+1)−w−5σ > u,      2(2t+2u)−w−7σ > v₀,
    2(t+2u+2v₀)−w−9σ > 1.

The final bound is impossible. To justify getting that far, check the tests through the first three steps and the following runs. On B each charged increase is at most q^(.302−v₀), so the density remains o(1). On A the initial density is ≤q^−.015. At step two the additive error after the factor 2s is at most q^(.4925−u). At step three, if a≤q^.64, the error is at most q^(.32−v₀). Otherwise the step-three width has at least the extra factor q^(.64−t) over the table since the other size is at least q^u/K². The h bound improves by its square and the error is at most q^(.5−v₀−2(.64−t)). Each of these estimates tends to zero even with all subsequent amplifications. In detail the initial term has at most three factors K and two factors 2s, and the step-two error has at most two factors K and one factor 2s. We have .015>5σ and u−.4925>3σ. This excludes stopping and completes the contradiction.

## Scope and checks

The [rational and integer checks](../experiments/four_agreement.py) verify the numerical margins and the trimmed Gram and reverse energy identities on every binary subspace in two small examples. [Lean](../Neo/FourAgreement.lean) checks four component inequalities. The full path argument is a paper proof. This lower bound is specific to the prescribed graph model, with the four-agreement bound at every initial label. It gives no new unrestricted smooth-margin bound. Priority has not been established.
