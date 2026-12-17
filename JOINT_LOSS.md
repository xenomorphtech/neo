# Which divergence losses can occur together?

**A counterexample.** Bound the likelihood ratio between 1/2 and 2. Ask for losses of 0.09 in TV, 0.02 in KL (nats), and 0.006 in squared Hellinger distance. Each of the three pairs can be realized exactly. No single grouping realizes the triple. The obstruction is a linear inequality involving all three measures.

**A characterization.** Every linear direction of the joint region of additive scores has an optimizer with at most four inputs grouped into at most two classes. Four is sharp. Two successive one-dimensional concave envelopes determine the entire region. For logarithmic Rényi losses there is a corresponding feasibility test using the power moments.

## 1. The feasible set

Take finite probability laws P,Q with Q positive, and X = P/Q in I = [l,u], where 0 < l < 1 < u. A deterministic grouping gives Y = E_Q[X | group]. All expectations below use Q. Conversely any finitely supported pair (Y,X) with E[Y]=1 and E[X|Y]=Y gives a grouping. Make one input per atom of mass m, set Q=m and P=mX, and group by Y. Equal X values may label different inputs. This freedom matters in §3.

For continuous generators φ₁,…,φ_d define Δᵢ = E[φᵢ(X)−φᵢ(Y)]. This includes TV, KL, squared Hellinger and Pearson χ² via |x−1|/2, x log x, 1−√x and (x−1)². Normalize squared Hellinger to one minus the affinity. The following also works with distinct input and output scores.

For a function h let C(h) denote its least concave majorant on I. For any vector λ set g = Σ λᵢ φᵢ. The exact support function is

    max λ·Δ = C(C(g) − g)(1).

In particular a proposed vector z is attainable **if and only if** λ·z ≤ C(C(g)−g)(1) for every real λ. Use both positive and negative weights. More generally the maximum of E[a(X)+b(Y)] is C(C(a)+b)(1).

**Proof.** With Y fixed, the largest conditional expectation of a(X) is C(a)(Y). To see this, intersect the convex hull of the graph of a with the vertical line at Y and take its highest point. It lies on the graph or a chord, giving one or two inputs. The same argument for C(a)+b at mean one gives one or two output classes. The selected two conditional splits give a single optimizer using at most four inputs.

For completeness, finite outcomes of fixed mean decompose into mixtures of binary ones. Whenever three weights are positive, perturb them along a nonzero vector preserving total mass and first moment. Move both ways until a weight vanishes, then express the original law as a mixture of the two boundaries. Iterate first within each class and then on class masses. Thus the **entire** additive region is the convex hull of the four-input constructions. Their parameter space is compact, allowing zero weights, with the mean constraints written without division. Its convex hull is compact, so separation gives the membership criterion including the boundary. Carathéodory gives at most 4(d+1) inputs for an arbitrary d-coordinate target. The bound four applies to a linear optimum, not every target.

**Prior work.** This argument specializes finite-horizon martingale concavification as in [Beiglböck and Nutz](https://arxiv.org/abs/1401.4698). The binary convex-hull description for ordinary divergence pairs is related to [Harremoës and Vajda](https://arxiv.org/abs/1007.0097). Here both the pre-grouping and post-grouping laws matter. No claim of novelty is made for the general method or the examples.

## 2. Additional constraints and Rényi orders

One may append input TV, output TV, individual scores, or any continuous a(X)+b(Y) as separate coordinates and intersect the resulting compact convex set with affine constraints. This extends [the two-TV endpoint analysis](LOSS_BOUNDS.md).

Rényi loss at positive finite order α ≠ 1 equals log(E[X^α]/E[Y^α])/(α−1). A proposed loss r is equivalent to the single affine moment constraint

    E[X^α − exp((α−1)r) Y^α] = 0.

Append one such coordinate per order at the proposed targets and test membership with those coordinates set to zero. Order one uses KL. This characterizes simultaneous feasibility for any finite list without assuming convexity in the logarithmic coordinates. The corresponding zero-target tests are exact because both powers have positive expectations.

## 3. A closed-form two-dimensional region and a sharp input count

![Exact TV and Pearson chi-squared loss region](joint-tv-chi.svg)

On [1/2,2] write δ = ΔTV and z = Δχ². The exact region is

    0 ≤ δ ≤ 1/3
    F(δ) ≤ z ≤ U(δ)

    F(t) = 4t²                        for 0 ≤ t ≤ 1/4
         = t / (4(1/2−t))             for 1/4 ≤ t ≤ 1/3
    U(t) = 3t/2 + 9/64                for 0 ≤ t ≤ 7/48
         = 1/2 − F(1/3−t)             for 7/48 ≤ t ≤ 1/3.

Indeed the binary minimum at TV t is t²/[s(1−s)] with s the feasible output reference mass nearest 1/2. Its interval is [t,1−2t]. In [the sharp bounds](LOSS_BOUNDS.md) A = 3/2 and V = 1/3. Maximizing 3w/2−F(w) over w ≤ V−δ picks w = min(3/16,V−δ), giving U. Mixtures fill the vertical intervals.

**Four inputs are necessary.** Maximize z−2δ. The unique maximizing pair is (0,9/64), and equality forces input and output TV both equal to 3/16. The input χ² chord bound forces X in {1/2,1,2} by strict convexity on each side of 1. Equality in the binary lower bound forces Y to be 5/8 or 11/8, each with Q-mass 1/2. Neither is an allowed input ratio at equality. Each therefore needs two distinct inputs. This attains the bound:

| Input | Q | X | Y |
|---|---:|---:|---:|
| 1 | 6/16 | 1/2 | 5/8 |
| 2 | 2/16 | 1 | 5/8 |
| 3 | 5/16 | 1 | 11/8 |
| 4 | 3/16 | 2 | 11/8 |

The two inputs of ratio 1 must remain distinct. The grouping preserves TV perfectly and loses exactly 9/64 of Pearson χ² in absolute units.

## 4. Pairwise feasibility fails to imply joint feasibility

Define a basic construction W(y,a,b) with a<y<b and y≤1. Assign Q-mass 1/(2−y) to the class of mean y, split over a,b with conditional weights (b−y)/(b−a),(y−a)/(b−a). The remaining mass goes to a singleton of ratio 2. Write O for the zero-loss singleton of ratio 1. In the table all three arguments of W are given in **eighths**.

| Requested coordinates | Three constructions | Mixture weights, rounded |
|---|---|---|
| TV .09, KL .02 | O, W(8,7,10), W(8,6,10) | .127060, .458820, .414120 |
| TV .09, H² .006 | O, W(8,6,10), W(8,6,12) | .303084, .627664, .069252 |
| KL .02, H² .006 | W(6,4,9), W(5,4,7), W(5,4,6) | .218129, .274545, .507326 |

The exact weights are barycentric coordinates. Translate the three projected points by subtracting the target. For vectors A,B,C normalize the three numbers det(B,C), det(C,A), det(A,B) by their sum. [The certificate](experiments/joint_certificate.py) proves that all three have the same strict sign for each row. It uses rational bounds on log from 20 terms of the atanh series with geometric remainder and on square roots by integer square root. The resulting weights are positive and the mixtures give the requested pairs exactly.

**Joint exclusion.** Every feasible grouping in this interval satisfies

    ΔTV − 11 ΔKL + 30 ΔH² < 0.04.

The requested triple gives 0.05. Here is a reproducible upper certificate covering all real ratios, including those between grid points.

1. Set g(x)=|x−1|/2−11x log x+30(1−√x). On each side of 1, |g″| ≤ 22+30(0.71)=43.3. Interpolate linearly on the mesh of width 1/64 including 1. The uniform error is at most 43.3/(8·64²) by linear interpolation on each cell.
2. The support value changes by at most twice this error because g is evaluated once at X and once at Y. For piecewise linear data both concave majorants have vertices only at grid points, so the grid calculation for the interpolant is exact.
3. Use rational upper bounds for g at input nodes and for −g at output nodes, independently. The rational hull calculation yields at most 0.035808 before error and less than 0.038451 after error. The executable checks the strict comparison to 1/25 with fractions. No numerical LP verdict is used in this proof.

## 5. Reproduction

Run from the repository root with Python assertions enabled.

- `python3 experiments/joint_certificate.py` checks the rational certificates.
- `.venv/bin/python experiments/joint_lp.py` compares 64 directions with an independent SciPy linear program, checks the pairs and the triple on the grid, and checks three simultaneous Rényi orders. A grid infeasibility result alone cannot exclude the continuum.
- `python3 experiments/joint_plot.py` regenerates the analytic figure.
- `lake build neo` checks [Neo/JointLoss.lean](Neo/JointLoss.lean). Its dual certificate proves an upper bound whenever a(X)+b(Y) ≤ c+d(Y−1)+k(Y)(X−Y) on the atoms. Both correction terms have mean zero. The envelope theorem, sharp support count and counterexample are mathematical arguments with separate computational checks. They have not been formalized in Lean.

[The support solver](experiments/joint_loss.py) returns a value and rows (Q mass, X, Y). For example, from the experiments directory run `python3 -c 'from joint_loss import maximize; print(maximize((-2,0,0,1),16))'`. The coordinate order is TV, KL, squared Hellinger and Pearson χ². The solver uses upper hulls and binary searches. Its floating-point error estimate covers interpolation only. The rational certificate uses the same hull routine with exact fractions.

## 6. A shorter certificate without a grid

For the TV, KL and squared Hellinger example in §4 take

    H(x) = 11 x log x + 30(√x−1) − 26(x−1).

H(1)=H′(1)=0. Its second derivative (11√x−7.5)/x^(3/2) is positive throughout [1/2,2]. The desired linear combination is δ−ΔH, where δ is TV loss and ΔH is the loss for this convex generator.

At a=17/20 and b=23/20 the following two tangent tests suffice:

    H′(a) < −1/2,    H(a)+(1−a)H′(a) > −1/25,
    H′(b) >  1/2,    H(b)+(1−b)H′(b) > −1/25.

They are checked by rational intervals in `tangent_check()` in [joint_certificate.py](experiments/joint_certificate.py). Use the first tangent for x≤1 and the second for x≥1. Convexity gives H(x)>|x−1|/2−1/25 everywhere. The [clipping argument](LOSS_BOUNDS.md) produces a mean-one ratio Z with TV δ and ΔH ≥ E H(Z). Hence δ−ΔH<1/25. The two tangent checks replace all 97 grid nodes and the interpolation error estimate.

See [the hierarchy theorem](LOSS_HIERARCHY.md) for obstructions of arbitrary dimension using power scores.
