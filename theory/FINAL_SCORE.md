# Sharp polynomial margin at minimal degree

Let P_d be the supremum of the hidden margin in the [unit-range smooth model](SMOOTH.md) with each of the d polynomials of degree at most d+1. The generators may depend on d. Then

    P_d = Θ(d⁻⁴).

The [degree theorem](NESTED_DEGREE.md) gives the upper bound. We prove the matching lower bound. Our construction uses one fixed sequence up to the penultimate score and chooses a different last score at each dimension. This distinction matters for the open question about a single nested sequence.

## The final score

Use n=d+1≥16, A=1000, B=25000 and s=(4x−5)/3. Write D_j=T_j−2T_{j−2}+T_{j−4}, omitting terms of degree below two. Take

    F₂=T₂,         F_j=T₂+D_j/(24j²)              (3≤j<n),
    F_n=T₂+(T_n−An Σ_{j=3}^{n−1} D_j)/(Bn⁴).

The [curvature calculation](NESTED_DEGREE.md#one-sequence-attaining-exponent-four) gives |D_j″|≤24j². Since |T_n″|≤n⁴ by two applications of Markov's inequality, the last perturbation has curvature at most (1+24A)/B<1. As before all unscaled curvatures in s are between 3 and 5, and unit normalization gives x curvature below 12.

Write T_j=Σ b_{jk}F_k modulo affine functions. For j<n, set a_r=r/2+1 for even r≥0, zero otherwise. Second differences invert to give

    b_{jk}=24 k² a_{j−k}  (3≤k≤j),     b_{j2}=a_{j−2}−Σ_{k=3}^j b_{jk}.

The last row instead satisfies

    b_{nk}=24 k² An  (3≤k<n),     b_{nn}=Bn⁴,      b_{n2}=−Σ_{k=3}^n b_{nk}.

Its unit-range coefficient norm is O(n⁴). Importantly, each interior column is amplified by the same factor An relative to its diagonal. This makes a common probability reserve possible over every deletion.

## Summable changes at the extrema

Use ε=1/100. Increase the unscaled last baseline score by ε/b_{nn}. For deletion k take the functional V killing affine functions with

    V(F_j)=ε(1_{j=n}/b_{nn}−1_{j=k}/b_{nk}).

Then V(T_n)=0. On 2≤j<n its values are linear combinations of the columns a_{j−l} for 2≤l<n with sum of absolute coefficients at most 2ε/(An). For 3≤k<n this follows from the single coefficient −ε/(An), and for k=n the functional vanishes. For k=2 the coefficient sum is

    ε (1+Σ_{l=3}^{n−1}24l²)/(Bn⁴+An Σ_{l=3}^{n−1}24l²) ≤ 2ε/(An).

In particular |V(T_j)|≤2ε/A. Use the [grid and cardinals](EXTREMAL_BASIS.md#a-signed-repair-and-its-missing-constraint) at s_i=cos(iπ/n). The changes u_i=V(L_i) implement V exactly on input minus output masses. At either endpoint |u_i|≤2ε/A by the cardinal expansion.

For an interior node put θ=iπ/n, q=exp(2𝕚θ). A column starting at l has M terms with l+2M equal to n or n+1. Its cosine sum is the real part of

    exp(𝕚lθ) Σ_{r=0}^{M−1}(r+1)q^r
      = exp(𝕚lθ) [(1−q^M)/(1−q)² − M q^M/(1−q)].

The first term costs at most 1/(2 sin²θ). The second has real part of magnitude at most M/2, because exp(𝕚(l+2M)θ) is either (−1)^i or (−1)^i exp(𝕚θ), and 1/(1−q)=𝕚 exp(−𝕚θ)/(2 sin θ), where 𝕚 is the imaginary unit. Thus, writing r_i=min(i,n−i), the cardinal prefactor 2/n gives

    |u_i| ≤ 4ε/(An²) (1/(2 sin²θ)+n/2)
          ≤ (ε/A)(1/(2r_i²)+2/n).

The inverse squares are summable. This is where the last score eliminates the logarithmic reserve in the nested estimate.

## Finite probability laws

Use odd indices strictly below n as outputs O and the other indices as inputs. The main input endpoints are 1 and s_{n−(n mod 2)}. For each interior grid site other than those endpoints reserve

    (4ε/A)(1/n+1/r_i²)

on its assigned side. At the exceptional left input for odd n reserve 3ε/A. The total is below 23ε/A since Σ_{r≥1}1/r²<2 by integral comparison. All changes fit strictly.

Start with idle mass ε/10 split equally at s=±1. Each idle atom forms its own singleton class. Give an additional .1 to the output closest to zero and distribute the remaining output mass between the extreme members of O to reach mean −1/3. This is possible since the extreme outputs straddle [−.9,.9] and assigned mass is below .11.

For each deletion subtract u_i on O and add u_i on the input side. The idle mass and first moment must change by Σ_{i∈O} u_i and Σ_{i∈O} s_i u_i respectively. By the two [cardinal identities](EXTREMAL_BASIS.md#a-signed-repair-and-its-missing-constraint) these are

    −ρ u_n,      −V(T_{n−1})/2+ρ u_n,       ρ=n mod 2.

The absolute values sum to at most 5ε/A, less than the initial idle mass. Thus the two idle weights remain positive after adding half the sum and half the difference of these changes to the positive and negative endpoints respectively.

For baseline and each repair assign every nonidle input other than the main endpoints to the central output. These inputs total less than 46ε/A. The central output has mass at least .1 and absolute coordinate at most sin(π/n)≤.2. Its remaining required mean is between the main endpoints since they straddle [−.9,.9]. Complete this class and all other nonidle outputs by endpoint splits. The main endpoint masses then agree with the prescribed signed changes by uniqueness from total mass and first moment. This uses the same [finite grouping argument](EXTREMAL_BASIS.md#realizing-the-laws) with two idle sites in place of a nearby input.

At baseline the T_n loss falls short of two by at most 2ε/10+6ε/A, from the idle classes and the exceptional left input. The target therefore exceeds the bound by more than ε/2. Each deletion has the required witness and separation gives distance Ω(n⁻⁴) in unit-range coordinates.

## Checks and scope

[Exact certificates](../experiments/final_score.py) use rounded grids with recomputed Lagrange cardinals, the stated reserves and exact rational arithmetic for d=15,16,23,24,31,32. The checks cover idle feasibility, conditional splits, each retained score and the normalized lower bound. The lower theorem is a paper proof. [Lean](../Neo/NestedDegree.lean) checks the curvature-to-margin implication in the upper bound. Priority has not been established.

### Literature comparison

[Harremoës and Vajda](https://arxiv.org/abs/1001.4432) study joint ranges of pairs of divergences. [Guntuboyina, Saha and Schiebinger](https://arxiv.org/abs/1302.0336) optimize one divergence under finitely many constraints on others. Those are relevant benchmarks for projection questions. The present observable is the decrease of each divergence under a common deterministic grouping. A deletion may use its own grouped law, and the objective compares the intersection of all lifted projections with the attainable set itself as the dimension grows. Our rate also optimizes over normalized polynomial generators with a degree and curvature budget. The comparison does not establish novelty in the wider literature on moment bodies.
