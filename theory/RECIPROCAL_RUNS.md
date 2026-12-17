# What a cheap first compression must retain

Use the [all-count hypotheses](ALL_COUNTS.md) with one common measurement law π and mean normalized collision at most H on both axes at each initial label. All probabilities below sample a uniform initial label and then uniform children. Let T=log log q with natural logs and q sufficiently large depending on H.

A drop touches a measurement at an input if it merges its output with a distinct occupied value. Take the first drop touching at least δ₀ of the mass (uniform input times π), or termination if earlier. Use δ₀ from [Collision runs §1](COLLISION_RUNS.md) for H. Call this the first principal step. At a drop let B be the axis just restricted, of new size b, and A the opposite axis. For x in B write p_x for the probability of equal outputs of two independent π measurements at x **on the original map** in the orientation with x as input. Include zero. Define

    M = 1 + mean_B √(q p_x),      X = {x in B : p_x > q^(−2/5)},
    Q = 1 + Σ_X √p_x,             F = b/√q.

**Theorem.** There is c_H>0 such that, writing U=W/(L₀² q^(7/2)),

    Pr(first termination or [b ≤ q^.65 and M Q ≤ c_H T²]) ≲_H (U/T)^(1/3).    (1)

In particular for 1≤D≤T²,

    Pr(first termination or b ≤ D√q) ≲_H (U √D/T)^(1/3).                    (2)

Thus a fixed positive probability of b=O(√q) costs at least order L₀² q^(7/2) log log q. At bounded U, b exceeds D√q with probability tending to one for every D=o(T²). Moreover M is tight on first drops, so with probability tending to one either b>q^.65 or Q exceeds any prescribed o(T²). Since Σ_X p_x≤H, Cauchy gives |X|≥(Q−1)²/H. Consequently the probability of b≤q^.65 with |X|≤J tends to zero for every J=o(T⁴). A bounded list of exceptional probes cannot explain this branch, even if each is completely concentrated. Large first outputs remain possible under these estimates. The subsequent [size-weighted estimate](SQUARED_RESTRICTION.md) handles those outputs and proves U≳_H T².

## 1. A bound for a run of small drops

Write R(x,w) for the squared π-average of the binary sign pairing x and w through the original maps. Orthogonality gives mean over original w of R(x,w) equal to p_x. On current axes the normalized collision c_B(x) is the sum over current w of R(x,w), and likewise for c_A(w). In particular c_B(x)≤q p_x. For fixed x the Fourier coefficients of R(x,·) form a probability law by taking two independent measurements.

Freeze X after the first principal drop, even when some of its probes later disappear. Use the test

    g(w) = Σ_X R(x,w)/√p_x.

At entry to any subsequent run write M′=1+mean over current B of √(q p_x), G=mean over current A of g and S=1+Q+G. For P_x the mean of R(x,·) on this A,

    Σ_X √P_x ≤ S

by 2√P_x≤√p_x+P_x/√p_x. Assume that off a fixed exceptional set E of A probes the sum over the first surviving B outside X is at most one. Thus c_A≤1+g there.

Put r=√(S/M′). Take i₀ the least integer ≥1 with r 2^i₀≥32, and set

    m = i₀ + 1 + ceil(256(r M′ + S/r)),
    K = max(4^m, r 2^m),       δ = K⁻³.

Then K≤exp(C√(M′S)), since M′,S≥1 and the logarithms of either parameter are bounded by a constant times √(M′S). Suppose E has entry density at most 1/(8K). In a run of drops each touching less than δ, neither cumulative index h on A or k on B can reach K.

Indeed stop at the first crossing of K. Through that step there are at most 2 log₂ K+1 drops. For each i from i₀ to m take the first drop reaching h≥4^i or k≥r 2^i. A drop can receive many levels. At each crossing the input side still has index less than K. On those surviving inputs the union of measurements touched by drops of the crossing orientation up to and including this step has average mass ≤Kδ(2 log₂ K+1)<1/8. This follows by restriction from each earlier input space. Intervening drops on the input side preserve output equalities there. On at least half the inputs at least half the mass remains untouched. The entry classes carrying this mass inject into the new outputs, so Cauchy gives entry c at least a quarter of the crossed index.

* At an A crossing mark those B inputs. Their entry fraction is at least 1/(2r 2^i), and √(q p_x)≥2^i/2 there. Summing the marked weights 2^i costs at most 4√(q p_x) per input by geometric summation. Thus at most 8r M′ levels cross on A.
* At a B crossing at least a quarter of surviving A inputs are both good and outside E. Here entry c_A≥r 2^i/4, so the sum from X is at least r 2^i/8. The surviving mean of this sum is at most Σ_X min(1,4^i P_x), since h<4^i. Divide by 2^i and sum. Each x costs at most 4√P_x by summing min(2^i P_x,2^(−i)) on the two sides of its crossover. Thus at most 128 S/r levels cross on B.

The counts contradict the choice of m. The complementary thresholds 4^i and r 2^i allow the square root on B to pay for the full sequence of crossings.

## 2. Simultaneous history budget

Use the [stopped history argument](PROBE_REACH.md) at the first three principal steps. For the first use the original bounded-mean run with constant K₀ depending on H. For each of the next two use §1 with freshly computed K and threshold δ. Charge termination as principal. At a principal parent write L for the label count and n,v for effective input and output sizes. Use width Lnv and mass h consisting of

* max(1/C,1/new size) for C children, or one at termination,
* for each specified test f on the restricted axis, the positive excess of its new mean over a fixed polynomial in K times its old mean, divided by a Fourier absolute sum bound,
* at the third drop, the increase in output collision probability averaged over inputs under π.

Use just mass one at termination. The increase is nonnegative with conditional mean at most the parent mean maximum partner charge, by averaging over independent partners.

Here are details ensuring uniform constants for variable K. Require entry sizes above K and E density at most K⁻⁶. At a parent before the next principal step, the means of √(q p_x) and g grow by at most K from entry, hence are at most K². By Markov on either axis c>K²⁰ has fraction at most δ/4, using also E density ≤K⁻⁵. On good inputs trimming probabilities above 4K²⁰/v retains at least 3/4 mass. A principal child touches at least δ/2 mass on good inputs. Cauchy gives at least nv δ²/(4K²⁰) active coordinates there, with the analogous occupied bound at termination. The [occupancy argument](PROBE_OCCUPANCY.md#charging-large-drops) applies with s=4K²⁰, using the full touched mass for the small reduction case. The [smoothing inequality](PROBE_REACH.md#a-smoothed-restriction-inequality) uses this same current trim. Thus dividing width and mass separately by sufficiently large fixed polynomials in K makes their layer expectations at most N and α respectively. For step one use [Collision runs §2](COLLISION_RUNS.md) with H-dependent constants. Set proxies to zero outside principal steps, stopping before any failed entry or parent check and after the third step. All divisors are chosen before drawing the child.

Also use the entire spectral path cost V from [Label spectrum](LABEL_SPECTRUM.md), with each Gram conjugated by diag(√(d π_i)). Trace remains d, rank cannot increase under conjugation and the touched trace is now d times touched π-mass. The normalized squared Frobenius change is the π×π mean squared entry change before conjugation. This proves the same transition estimates with π-weighted partner charge. Its label mean is bounded by α by the common law. The projector proof therefore applies to every suffix with its starting label count.

Let Z be the cube of the sum of the normalized principal cube-root costs and V^(1/3), divided after cubing by L₀² q^(7/2). Layerwise Hölder gives

    E Z^(1/3) ≲_H U^(1/3),
    h ≲_H K^O(1) Z q^(7/2) / ((L/L₀)nv)².                            (3)

The second estimate is pathwise. Adaptivity costs no factor because each normalized estimate holds conditionally at the parent before averaging over uniform labels.

## 3. Three steps suffice

At step one nv≳_H q². Test √(q p_x) and q p_x times the indicator of p_x≤q^(−2/5) on either possible restricted axis. Their Euclidean norms bound their Fourier absolute sums by √(Hq) and √H q^.8 respectively, since Σ p_x≤H. Their parent means are O_H(1). Thus M≲_H 1+Z on first drops, proving tightness for bounded U.

Suppose Z≤T. Termination is impossible at step one and b,C₁≳_H √q/T. Assume both smallness conditions inside (1). The second test gives

    Σ_{B outside X} q p_x ≲_H b(1+T q^.3) ≤ q^(.95+o(1)).

Take E where the sum of R from these rows exceeds one. Summing over original A gives |E|≤q^(.95+o(1)). Carry its indicator with Fourier bound q^(.475+o(1)) by Parseval. The g test has bound Σ_X 1/√p_x ≤ q^.4 Q. At entry to run two its mean is ≤K₀ Q by comparison with original A. Hence

    K₂ ≤ exp(C_H √(M Q)) ≤ exp(C_H √c_H T).

Choose c_H sufficiently small as detailed below. The entry checks hold since A still has size ≳_H q. At parent two, L/L₀≳_H √q/T and nv≳_H q^(3/2)/(T K₂²). Therefore

    h₂ ≤ q^(−1/2) (K₂ T)^O_H(1).

This excludes termination and gives C₂ and the new size at least √q/(K₂ T)^O_H(1). Carry √(q p_x) on B and g and the E indicator on A, testing whichever axis is restricted. The means before this step grow at most K₂ times their entry values. Multiplying the Fourier bounds by h₂ and adding the polynomial multiples of the old means gives

    M′, S ≤ (K₂ T)^O_H(1),       density of E ≤ q^(−.025+o(1)).

These bounds also cover an unchanged axis. In particular log K₃≤(K₂ T)^a for a fixed a depending only on H, independent of c_H≤1. Choose a C_H √c_H<1/2. Then log K₃=o(log q). Both entry sizes are at least q^(.5−o(1)), so the run and parent checks still hold.

At parent three L/L₀≥q^(1−o(1)) and nv≥q^(1−o(1)), in either orientation. Thus h₃≤q^(−.5+o(1)). Termination is impossible and the child has L/L₀≥q^(1.5−o(1)).

For this last transition discard inputs with parent c>K₃²⁰ log² q. Their fraction is o(1) by the same Markov estimates and the vanishing E density. On the others the old collision probability is ≤q^(−.5+o(1)) since v≥q^(.5−o(1)). The mean increase on all inputs is at most h₃. In the child Gram keep only good inputs with their original weights. Before conjugation each entry lies in [0,1], so after conjugation its squared Frobenius norm divided by d² is at most the weighted mean overlap q^(−.5+o(1)). The discarded positive part has trace o(d). Projector Cauchy therefore gives m≥q^(.5−o(1)) in the notation of Label spectrum, by taking rank a sufficiently small constant times the reciprocal overlap bound. The spectral suffix costs at least

    V ≥ const · L₀² q^(3 + (3/2)(1/2) − o(1)),

using only that the spectral exponent exceeds 3/2. This contradicts Z≤T. Markov on (3) now proves (1).

Finally Q≤1+F(M−1). For F≤D and D≥1 we have M Q≤D M². If D≤c′_H T² and Z≤c″_H T/√D, sufficiently small constants ensure M Q≤c_H T² and Z≤T, again impossible. This gives (2). For larger D the [all-count lower bound](ALL_COUNTS.md) gives U≳_H 1, so the estimate follows by increasing the constant.

## Checks and scope

[Lean](../Neo/ReciprocalRuns.lean) checks the dyadic sum, frozen-weight inequality, combination of level counts and final exponent slack. The [finite checks](../experiments/reciprocal_runs.py) include nonuniform laws with zero weights. The run, stopping and spectral arguments remain paper proofs. The gain concerns the distribution of the first principal output. A candidate matching family at bounded U must explain how the large Q branch is reached or avoid the size cutoff. No external priority claim is made.
