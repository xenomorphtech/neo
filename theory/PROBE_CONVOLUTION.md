# Testing sums of surviving probes

**Theorem.** In the [equal-size binary graph model](SECOND_COMPRESSION.md), with the prescribed width-d initial correction, independent atom normalization, arbitrary depth and removal of later zero atoms, suppose each pair of distinct indices agrees on at most **2³⁵ inputs** at every initial label, counting zero. Then

    W ≥ c d^1.555557.

The previous bound at this exponent allowed 2¹⁷ agreements. The new argument uses closure of the surviving probes under addition. It halves the loss from a large first surviving size in the estimate on light collision mass.

## 1. A restriction test

On a binary vector space of size q take a nonnegative function p with Σp≤D and max p≤τ. Use the ordinary counting convolution and normalized Fourier coefficients. Set

    F(z) = q Σ_x p(x) p(z+x).

Its mean is (Σp)². For each character χ,

    F̂(χ) = (Σ_x p(x) χ(x))² ≥ 0,
    ‖F̂‖₁ = F(0) = q Σ_x p(x)² ≤ q τ D.

On every subspace B of size b the mass satisfies

    (Σ_{x∈B} p(x))² ≤ (b/q) mean_B F.                                (1)

Indeed every ordered pair from B contributes to the sum over B. Equivalently the right side is the sum of squared masses of all cosets of B. No independence hypothesis on the selected probes is needed.

Apply this to [Heavy sites, §1](HEAVY_SITES.md) with J=2³⁵, k=36, τ=q^−λ. Let p(0)=0 and at x≠0 let p(x) be the sum of the squared probabilities of the light sites alone. Thus g=q p in that proof, D=J+q/d suffices, and the total heavy mass is at most 2J for sufficiently large q by the same tuple count.

At the first principal step replace the g test by F, keeping all indicator tests. Use the [smoothed restriction bound](PROBE_REACH.md) with the norm bound q τ D. Restricting F to the bounded-index parent increases the mean by at most a constant factor and groups its Fourier coefficients, so these estimates apply even after ignored initial drops. The original path selection gives ρ=o(q^−t) and

    mean_B F = O_J(1+q^(1−λ−t)).

Write b=q^(t+β). Since 1−λ>t in both regimes, (1) gives

    Σ_{x∈B} p(x) = O_J(q^((β−λ)/2)),
    Σ_{x∈B} g(x) = O_J(q^(M+β/2)),             M=1−λ/2.             (2)

Direct testing of g gave exponent M+β. The square root in (1) is useful precisely because the excess size b/q^t now enters under that root.

## 2. Closing the two branches

Use the parameters in [Second compression, §1](SECOND_COMPRESSION.md) with **κ=.56172** and **36λ** equal to 2.239 or 1.999 in the respective rows. They satisfy τ d^(1/36)→∞. For d≤q² the earlier spectral proof applies unchanged. Otherwise use exactly the same branch decision, extra indicator and preliminary cutoff .62.

* For b≥q^κ, the second compression proof gives z≥.621618 and both rank exponents at least .804912. In particular 2(t+z)+1.56155·.804912>w. This branch is excluded.
* For b<q^κ, the exceptional A set in Heavy sites has size O_J(q^(M+β/2)) by (2) and the same heavy mass bound. Its density after five factors O(s) tends to zero since M+(κ−t)/2+5σ<1. At step two the square root of the exceptional count now costs O_J(q^(M/2+β/4)). After the factor s and the mass bound o(q^(−u−2β)), this gives O_J(q^(M/2+σ−u−7β/4)). The inequality M/2+4σ<u still covers the three later factors. All remaining estimates in [Heavy sites, §§4–6](HEAVY_SITES.md) use only those density bounds, the retained weights and the unchanged schedule.

The [rational check](../experiments/second_compression.py) runs both budgets and all eight axis schedules with the modified slope. At the tighter budget the density exponent is −121/18000000. The constants and asymptotic threshold may be very large.

## 3. An obstruction to further mass estimates

There is a limit to what one can prove by forcing the left side of (1) to vanish. Take q=2^(100n), d=q^2.25, and split the binary input and output spaces into X and Y of dimensions 6n and 94n respectively. Identify each block with a field of its size. On X use distinct linearized polynomials

    x ↦ Σ_{j=0}^{39} c_j x^(2^j)

and on Y use distinct linearized polynomials with j from 0 through 2. In each block take the first d coefficient tuples in base field-size order with c₀ varying fastest, using a fixed enumeration of field elements. Both tuple counts exceed d. Pair by index to form block diagonal maps. For sufficiently large n the polynomial root bound gives at most 2³⁹·2²=2⁴¹ agreements. At each nonzero x in X the output is uniform on X because c₀ cycles completely for each higher coefficient pattern. Thus for the light threshold with λ=2.239/42 all these sites are light and

    Σ_{x∈X} p(x) = 1−1/|X|.

Now compress the output of the transposed maps. Split the annihilator of X as U⊕V of dimensions 44n and 50n. Embed U linearly in V and view V as a field. For each c∈V choose the kernel

    D_c = {(u,cu) : u∈U}.

Different kernels meet only at zero. There are q^.5 children, each surviving B=D_c^⊥ has size q^.56 and contains X. Each nonzero displacement is hit with probability at most q^−.5. The first compression therefore has width at most q² and mass at most q^−.5, within the limiting q^3.5 budget. The initial width-d correction also costs O(q^3.5) in cubed units by the agreement bound. Yet the light collision mass stays bounded below at every child.

The [coupled block theorem](BLOCK_ENERGY.md) determines the sharp graph cost for this initialization. This is an obstruction to a particular intermediate estimate. It gives no cheap complete chain. In fact the contribution of X minus zero to the reverse light energy is |X|−1 on the annihilator of X and zero elsewhere, by uniformity. The contribution has constant mean and is supported on only q^−.06 of the probes. A promising next question is whether the upper tail of reverse energy can be controlled directly even when its mean stays positive.

## Verification and scope

[Lean](../Neo/ProbeConvolution.lean) checks the pair inclusion inequality, the character square identity, the pointwise cap estimate and the tighter density margin. [Finite tests](../experiments/probe_convolution.py) check 100 measures on all 67 subspaces of a four-dimensional binary space and a smaller instance of the common-subspace kernel construction. The graph proof and asymptotic example are analytic. The [fixed agreement theorem](FIXED_AGREEMENT.md) gives a power gain at every fixed limit. The sharp exponent remains open. No priority claim is made.
