# A spectral bound along one label history

**Consequence for Walsh triples.** For every binary field size q and every d distinct triples per initial label, the [independently scaled graph cost](PROBE_BALANCE.md) satisfies

    W ≥ c d^p,            p = 1.556595837442… .

This removes the field-size restriction in [the joint energy theorem](JOINT_PROBE.md). For q≥√d/16 the stronger estimate is W ≥ c′ d^r with

    t = (5−√17)/2,         r = 2−t = (√17−1)/2 = 1.5615528128… .

Both constants are absolute. The [Walsh construction](WALSH.md) attains order d^p with smaller fields. Thus the infimum over fields and triple choices has sharp order Θ(d^p). This does not assert matching upper bounds separately for each field, nor exclude a finite example below d^p.

## General spectral theorem

Use the graph model with arbitrary linear initial maps and L₀ initial labels. Retain the prescribed factors with independent normalization, allowing every atom with a zero factor to be removed. On an individual label l let A_l be the Gram matrix made from that label alone, normalized to diagonal one. For a positive semidefinite matrix A of trace d write

    Φ(A,k) = (sum of its k largest eigenvalues)/d,

extending by one for k≥d. Define m(A) to be the largest integer k≤d with Φ(A,k)≤1/4, or one if none exists. Then

    W ≥ 2⁻¹⁷ L₀² (average_l m(A_l)^(r/3))³.                      (1)

In particular put D(A)=d²/‖A‖F², the effective dimension given by the inverse squared mass of normalized eigenvalues. Cauchy–Schwarz gives Φ(A,k)≤√(k/D(A)), so m(A)≥D(A)/32. A constant fraction of labels with D(A_l)≥c d^s therefore forces W=Ω(L₀² d^(rs)). The criterion can also use m directly when a few large eigenvalues obscure the remaining spectrum.

For the triple family, two distinct polynomials agree at most four times. Hence

    D(A_l) ≥ d/(1+16(d−1)/q²).

For q≥√d/16 this is at least d/4097, proving the large-field assertion. For q≤√d/16 use the joint energy theorem. More generally the large-field proof works whenever each pair on a fixed positive fraction of initial labels has overlap O(1/√d). It uses no Fourier assumptions.

## The cost of one sampled transition

At a layer with L labels choose a label uniformly and then one of C children uniformly. Repeating this rule preserves the uniform marginal at every layer. At the chosen label let A be the current one-label Gram and B the child's one-label Gram. Both have trace d. Transposition preserves these individual Gram matrices.

For each input u, the current Gram contribution is the equality matrix of the d occupied outputs, and a compression merges some equality classes. The actual Gram is the uniform average over inputs. For measurement i let h_ui be the maximum over other occupied output values of the fraction of children that merge that value with i's value, using zero for an empty maximum. Set a=average_{u,i} h_ui. Its label average is at most the independent mass α because the latter maximizes over i after averaging inputs and labels. Let n be the number of active coordinates on this label, counting an occupied output at u precisely when it participates in some merger. Then Σ_l n_l≤N for the actual charged width N.

For Δ=B−A we have

    rank Δ ≤ n,          ‖Δ‖*/d ≤ 2C a,          E_child ‖Δ‖F²/d² ≤ a.        (2)

The rank follows since at each input only the active output classes contribute distinct nonzero columns. A measurement touched by this child at an input has h_ui≥1/C. The difference there is supported on the square of the touched set, and the two restricted equality matrices are positive semidefinite with trace the touched count. This gives the nuclear norm bound after averaging. For the last inequality each entry of Δ lies in [0,1], so its square is at most itself. For each pair the child average at input u is bounded by the corresponding h_ui. This proves (2) even if most coordinates are inactive.

Give this path step proxy width Ln and mass b=a+‖Δ‖F²/d². At termination n counts all occupied coordinates of the label and b=1. Put

    V = (Σ ((Ln)² b)^(1/3))³

on the sampled path, excluding the initial identity correction. Hölder and the label marginal yield

    E V^(1/3) ≤ Σ N^(2/3) (2α)^(1/3) ≤ (2W)^(1/3).

We prove V≥2⁻¹⁶ L₀² m(A_start)^r for every path. Taking expectations gives (1). The label chosen at the start may have a highly atypical spectrum.

## How much trace can move into a small subspace?

The variational characterization of Φ is the maximum normalized trace against an orthogonal projector of rank at most k, by diagonalizing A. For a transition with (2),

    Φ(B,k) ≤ Φ(A,k+n),
    Φ(B,k) ≤ Φ(A,k) + min(2C b, √(k b)).                          (3)

For the first bound enlarge a maximizing subspace for B by the range of Δ. This costs at most n dimensions. The enlarged projector pairs to zero with Δ because Δ has trace zero. Positivity of B allows enlargement. For the second bound use nuclear norm duality or Frobenius Cauchy–Schwarz on the original projector. At termination rank A≤n since the occupied rows realize A.

## The rank schedule

Let m=m(A_start). If m=1 the terminal width suffices. Otherwise assume V<2⁻¹⁶ L₀² m^r, omit zero steps (retaining any label growth), and give each step weight w=((Ln)²b/V)^(1/3), so Σw=1. Use stages indexed by j≥0 with

    M_j = m^(t^j),       P_j = Π_{i=1}^j M_i,       k_j = ceil(M_j/2).

Here P₀=1. The quadratic t²−5t+2=0 gives the exact identity

    (P_j M_j)² / M_{j+1} = m^r.

At stage j maintain L≥2^j L₀ P_j. A step with n < w M_j/8 is called narrow. All narrow steps of this stage together consume at most M_j/8 ranks in the first bound of (3). They consume none for M_j<8 by integrality. For M_j≥8,

    k_{j+1} ≤ √M_j/2+1 ≤ k_j−M_j/8.

Thus an upper bound on Φ at rank k_j at stage entry still controls rank k_{j+1} after all narrow steps, with additive changes from the other steps. More explicitly decrease the tracked rank by n at each narrow step. The remaining rank is always at least k_{j+1}, so a narrow termination is impossible as long as the tracked bound is below one.

At every other step the budget and the label lower bound give

    b ≤ 2⁻¹⁰ 4^(−j) w / M_{j+1}.                                (4)

This excludes termination since its mass is one. If C<2M_{j+1}, remain at this stage. The nuclear estimate in (3) adds at most 2⁻⁸ w to the tracked fraction. Otherwise pass to stage j+1. The label count multiplies by at least 2M_{j+1}, preserving its lower bound. Track the new rank k_{j+1} and apply the Frobenius estimate in (3). Since k_{j+1}≤M_{j+1} for M_{j+1}≥1, this adds at most 2⁻⁵ 2^(−j). There is at most one such passage out of each stage.

The starting fraction is at most 1/4. The total including both kinds of increases is at most 1/4+2⁻⁸+2⁻⁴<1. No finite path can terminate under the assumed budget. This proves (1).

## Corollary for arbitrary linear initial maps with zero atoms removed

The lower bound W≥2⁻¹⁰⁰ d^(14/9) in [the fiber argument](FIBER_CHARGE.md) holds for graph chains even if the widths **never** have to cover the current Gram rank. The initial identity correction still has width d. No restriction on field size or initial linear family is needed. The [active-site transfer theorem](ACTIVE_TRANSFER.md) subsequently improves the general exponent to 1.555556 and its [endpoint calculation](TRANSFER_FRONTIER.md) reaches 1.555588145596945…. The sharp exponent p remains open for all families.

**Dichotomy at the initial graph.** Write A=average_l A_l. Suppose W<2⁻¹⁰⁰ d^(14/9). Then d≥512 by W≥1, and ‖I−A‖max ≤ W/d² ≤ f=d^(−4/9). Since the terminal cost is at least L₀², we can assume L₀<d/2¹⁴. Put k=floor(d/(2¹⁴ L₀))≥d/(2¹⁵ L₀).

If at least half the labels have Φ(A_l,k)≤1/4, (1) gives

    W ≥ 2⁻²⁰ L₀² k^r ≥ 2⁻⁵⁰ d^r,

a contradiction since 14/9<r<2. Otherwise the span of the leading k eigenvectors of all labels has dimension at most d/2¹⁴ and captures at least d/8 of the trace of A. Thus the top spectral part A_H of A of rank at most d/2¹⁴ also has trace sd with s≥1/8.

**Partial spectral stability.** For any current graph realization X with B=XᵀX and ‖B−A‖*≤d/64 we claim

    max_i ‖X[:,i]‖₁ ≥ 1/(32√f).

Use the [polar alignment](GRAM_STABILITY.md) Z=Q√A with ‖X−Z‖F≤√d/8, padding with zero rows if needed. Set Z_H=Q√A_H. Then

    ⟨Z_H,X⟩ ≥ sd − d√s/8 ≥ d/16.

This uses orthogonality of the spectral parts of Z. For each row of Z_H, the heavy-entry estimate in the same lemma uses only the bound ‖(A_H)_SS‖op≤1+f|S|, valid because 0≤A_H≤A in positive semidefinite order. Thus entries with squared magnitude at least 2f have total squared mass at most 2 rank A_H. Their contribution to the inner product is at most √(2 rank A_H)√d≤d/64. The other entries contribute at most √(2f) d max_i ‖X[:,i]‖₁. This proves the claim.

**Closing the argument.** Start the [projected small-rank argument](FIBER_CHARGE.md) immediately at A. It uses tr A=d and ‖A‖F≤2df, both valid here. The only use of low rank of the reference in that argument was to force the column sum bound inside the projected neighborhood. The new estimate gives R≥1/(1024 f) there, where R is the current number of label-input pairs. With exactly the same cutoff m₀=2⁻⁴⁰/f² and tolerance δ=2⁻¹⁸ the coefficient in the cubed estimate becomes

    2048 f W² / m₀³ < 2⁻⁶⁹ < δ³.

The projected Gram matrix therefore cannot reach zero. This proves the corollary.

## Scope and checks

The same exponent appears in the [nonnegative projection theorem](POSITIVE_BARRIER.md). Here signed transposes are allowed because they preserve the individual label Gram matrices. The price is the dependence on the starting spectrum. The proof uses the partition representation within each label, uniform branching and the prescribed charge. It does not apply to arbitrary signed Gram decompositions.

[Checks](../experiments/label_spectrum.py) verify 1,400 one-label transitions, 20,000 rank allowances and the schedule identity at five logarithmic scales. Counts and the averaged squared Frobenius bound use integer arithmetic. Eigenvalue, rank and real-power calculations are numerical diagnostics. [Lean](../Neo/LabelSpectrum.lean) checks the touch implication, rank allowance algebra, charge conversion, exponent identity and light-entry estimate. The spectral and path arguments are paper proofs. Priority remains unaudited.
