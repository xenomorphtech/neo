# A sparse collision tail can lower the fixed-size graph cost

**Counterexample.** Use the [graph model with pruning](PROBE_BALANCE.md) and the prescribed initial width-d correction. There are single-label binary families with equal axis sizes q, d=q^2.2, and the following properties under the uniform measurement law, in both orientations.

* The normalized collision rate c has mean at most three. At all but at most q^(95/96) probes the output law is exactly uniform.
* The complete cost with zero atoms removed satisfies

      inf W ≤ O(q^(337/96) log q) = o(q^(p/x)),

  where p/x=3.51055… is the [Walsh power](WALSH.md) and 337/96=3.5104166… .
* The initial charge d²μ is O(q^(413/120)). The example therefore contradicts the formula Θ(d²μ+q^(p/x)) if the exceptional-count hypothesis in the [strip moment theorem](STRIP_MOMENTS.md) is weakened to O(q^(95/96)).

This answers the question about replacing .94 by **any** fixed exponent below one. The construction exploits a first restriction whose entire image in the dual is exceptional. This makes the second correction narrower. The example has growing pair agreement and does not beat the bound d^p. It gives no counterexample under fixed pair agreement.

## 1. A single label with exact output laws

Take Q=2^(25n), k=48, T=Q^k and q=T². All displayed schedule powers are then binary sizes. Use the fields E⊂F⊂K of orders Q,T,q and the [quadratic cone construction](PROBE_CONE.md#cone-and-fourier-certificate). Write bar u=u^T, τ(u)=u^Q, and

    H(u)=Tr_{F/E}(u bar u),         Z={u : H(u)=0}.

Identify the dual by the absolute binary trace of a product. For a,b in K and c₀ in K with c₀+bar c₀ in E, use

    u ↦ a τ^(k+1)(u) + τ^(k−1)(a u)
       + b τ^(k+2)(u) + τ^(k−2)(b u) + c₀ bar u.

For each λ in E choose exactly q^.2/Q distinct c₀ with c₀+bar c₀=λ. There are T choices in each fiber. Use all pairs a,b with each chosen c₀. This gives d=q^2.2 distinct maps. The earlier [root bound and annihilator calculation](PROBE_CONE.md#a-family-whose-outputs-detect-exactly-the-cone) give at most Q⁴ input agreements for each distinct pair. At each nonzero u, the a,b terms give a uniform element of the hyperplane Tr_{K/E}(uy)=0. The last term shifts its defining scalar by λH(u). The transpose exchanges c₀ with bar c₀ and preserves the uniform λ distribution. Hence in both orientations c equals one off Z, Q on Z minus zero, and q at zero.

Since |Z|=(q−(Q−1)T)/Q, the asserted tail and mean bounds follow. Also d²μ≤d²Q⁴/q=q^(413/120). For comparison, same-λ pairs necessarily have unbounded agreements in this family. Fix a nonzero input, and pigeonhole the more than q maps with that λ by their output. Two agreeing maps agree on its entire E-line by E-linearity.

## 2. Compression onto the cone

Put B=T/Q=q^(47/96). Inside F take W₀=ker Tr_{F/E}. This subspace has size B and lies in Z, since on F the form H is the square of the trace. Let U be the norm-one group in K, of size T+1. For α in U the spaces αW₀ partition the nonzero cone after zero is deleted. Indeed, given nonzero z in Z, its norm has a unique square root w in F. Then Tr_{F/E}(w)=0 and α=z/w has norm one. Both choices are forced.

For each α compress the output to the dual of αW₀ by restriction of functionals. The kernel is (αW₀)^⊥. For a displacement v≠0 write n_v for the number of these kernels containing it. Character orthogonality gives the exact formula

    B n_v = (T+1) + Σ_{z∈Z, z≠0} χ_v(z) = T + Σ_{z∈Z} χ_v(z).

The [cone spectrum](PROBE_CONE.md#cone-and-fourier-certificate) gives the last character sum as −(Q−1)B on Z and B outside Z. Thus n_v is **one on the nonzero cone and Q+1 outside**.

Choose B rotations independently and uniformly with replacement. For each nonzero v the hit count X has mean at most B(Q+1)/(T+1)≤2. In fact E[2^X]≤exp(2), by multiplying the Bernoulli generating functions. The probability that any count exceeds 3 log₂ q is at most q exp(2) q^−3<1 for large q. Fix a list satisfying the bound. Repeated maps are allowed as separate children. The first correction therefore has width at most q² and mass at most 3(log₂ q)/B by the maximum displacement bound.

The size B is maximal even among binary subspaces inside this cone for Q>2. For such a subspace S, averaging the indicator of Z on S and using its positive nontrivial Fourier coefficients gives 1≤1/Q+B/|S|. Thus |S|<2B, so |S|≤B by integrality of binary dimension. This argument also explains why a large negative Fourier coefficient need not obstruct the compression.

## 3. Spending the width saving

After the free Walsh transpose there are B labels with B inputs each. The transpose of the first compression embeds the inputs as αW₀. Each nonzero input therefore has at most q/Q occupied output sites among all d measurements by §1, and zero has one. The second correction can delete every unoccupied right coordinate. Its width is at most

    B (1+(B−1) q/Q) ≤ B² q/Q.

For the next three steps use the [polynomial evaluation compressions](WALSH.md#one-compression-and-transpose), transposing after each. For a new size q^t take q^t children. The mass is O(q^−t) since the ratios of old to new bit lengths are bounded. Deleting zero atoms leaves the same correction and cannot increase the available mass bound. All subsequent widths can be charged in full.

Here are the exponents in base q. The first mass has the additional logarithmic factor above. Set a=47/96, b=.445, c=.23, e=.17, and δ=1/96.

| Correction | Width exponent | Mass exponent | Exponent of width² times mass |
|---|---:|---:|---:|
| Initial | 2.2 | ≤−1+4δ | ≤413/120 |
| Cone restriction | 2 | −a | 337/96 |
| Second | 1+2a−δ | −b | 1397/400 |
| Third | 2a+2b | −c | 421/120 |
| Fourth | a+2b+2c | −e | 4211/1200 |
| Terminal | a+b+2c+2e | 0 | 4163/1200 |

All are at most 337/96. The six cube roots sum and cube to O(q^(337/96) log q). If R is the Walsh cubic root then R>4.91728 and p/x=R−2/R−1>337/96. This proves the strict asymptotic separation.

The same continuation works at each label of the [averaged-overlap cone example](PROBE_CONE.md#selecting-labels-with-low-averaged-overlap) for k=48, since the support inclusion holds for every subset. Multiply continuation costs by L₀² and retain its original d²μ term. Even at d=⌈q^(1/x)⌉ that term is O(q^(p/x)) and is absorbed by L₀² q^(337/96) for L₀=48Q⁴. This improves the earlier upper bound at this fixed k. The label factor prevents a dimension-exponent improvement there.

## 4. Comparison and checks

For the very same initialization, the [full-width common-normalization model](GRAPH_COMPOSITION.md#lower-bound-at-every-dimension) has cost Θ(q^(p/x)). In its width induction use D=q^(1/x) as the scale in place of d. Both starting sizes equal D^x, so under W<cD^p each compression forces both child count and new size at least (2c)^−1 times their scheduled values, from the two mass bounds. With c<1/2 termination is impossible since the scheduled squared width always exceeds D^p. The rounded Walsh construction gives the upper bound. The narrower second correction alone suffices for the improvement above.

[Exact computations](../experiments/cone_chain.py) check all rotation kernels on two smaller cones, their occupied-site counts, and the rational schedule. [Lean](../Neo/ConeChain.lean) checks the rotation summation, multiplicities, width inequality and strict exponent gap. The finite-field construction, probabilistic choice and complete graph argument are paper proofs. This is an upper bound for the pruned optimum. The [collision-tail bounds](TAIL_WINDOW.md) narrow the threshold interval using a different deterministic construction. The optimal cost for this particular cone remains open. No priority claim is made.
