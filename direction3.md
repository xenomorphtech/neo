# Research directions: BIP-340 / BIP-327 nonce, phase 5 (the spectral objects phase 4 did not measure)

Date: 2026-12-16. Follows `direction2.md` (phase 4, §22–32 of `REPORT.md`). Working hypothesis
unchanged from `desc.md`. Operating rules: `DIRECTIONS.md` §0 and `direction2.md` §0b, plus

15. **Derive the support before sampling the entries.** A cross-spectrum has 2^(16u) entries; what is
    exact at every width is its *support* (which (a, b) can be nonzero and why). Write that down first,
    then sample inside and outside it.
16. **A new basis earns its place only if it is not mutually unbiased with the old one.** Two bases
    whose overlap matrix has constant modulus carry no information about each other; the measurement
    that matters is the *non*-flat bridge (the one that is not a Gauss sum).
17. **Report the mismatch, not the metaphor.** "Rotations are diagonal in Z/(2^u − 1)" is a theorem; its
    cryptanalytic content is a number: the size of the end-around-carry correction in each basis.

## 0. What phase 4 measured, in the language of characters

F3.2 (§24) computed, for each output word of the offset Δ = C_r(X,B) − C_r(X,B') mod 2^32, the means
E[χ_m(Δ_w)], χ_m(x) = e^(2πimx/2^32), for m ≤ 62 plus powers ± 1, with second and third moments, at
widths 3–32: the overtones of the offset distribution one word at a time. Every harmonic sits at the
null level from 8 active rounds; the r = 8 "tone" (word 7, bits {11,12}) is the round-4 e-word carried
down the shift register — a 5-round statistic (coordinator note). D2 (§13) did the Fourier transform
over Z/n on the signature residues (Bleichenbacher's instrument): null. Phase 1 / D5 (§5d, §11) did
the GF(2) spectrum, the Walsh side. F8's literature map finds no published cyclic-character spectrum
of a SHA-2 step before F3.2.

## 0.1 Three objects are missing

1. **Chords.** F3.2 took one word at a time. The characters of (Z/2^32)^8 are indexed by eight-word
   masks a; E[χ_a(Δ)] = E[e^(2πi(Σ_w a_w Δ_w)/2^32)] with several nonzero a_w is a different
   measurement. Structure can live in a correlation between words that each word's own spectrum does
   not show. The statistic that isolates it is the *connected* chord
   conn(a) = E[χ_a(Δ)] − Π_w E[χ_{a_w}(D_w)] (zero for independent words).
2. **The transfer function.** Nobody has computed the input-to-output cross-spectrum
   C(a, b) = E[χ_b(F(x)) overline{χ_a(x)}], the modular analogue of the linear-approximation table
   (the GF(2) version is §5d M4). Peaks at (a, b) are modular linear approximations; peaks at
   (ka, b), k > 1, are the harmonics a nonlinearity generates from a pure input tone.
3. **The tuning for rotations.** Modular addition is diagonal in the additive characters of Z/2^32,
   where rotations are not. Rotation by r is multiplication by 2^(−r) mod 2^32 − 1, so rotations are
   diagonal in the multiplicative characters of Z/(2^32 − 1), where addition is not. SHA-256 lives in
   the mismatch between the two moduli, which differ by exactly the carry out of the top bit.
   2^32 − 1 = 3·5·17·257·65537 (the five Fermat primes), so the multiplicative characters are
   Dirichlet characters of a very structured modulus, and the bridge between the two bases is a
   Gauss sum. Nothing in the programme or the literature map looked at the compression in that
   mixed basis.

## 0.2 What is derivable before any sampling (done first; numbers in `REPORT.md` §33–35)

**One-round cross-spectrum from a uniform state (exact, all widths).** With (a..h) uniform and the
round reading message word w, C(a,b) = 0 unless a₇ = b₀ + b₄ and a₃ = b₄ (h enters t₁ which feeds both
the new a and the new e; d enters the new e), and on that support

    C(a,b) = e^(2πi(b₀+b₄)(K_t+w)/2^u) · MajCore_{b₀}(b₁−a₀, b₂−a₁, b₃−a₂) · ChCore_{b₀+b₄}(b₅−a₄, b₆−a₅, b₇−a₆)

with MajCore_k(α,β,γ) = E exp(2πi(k(S₀(a)+Maj(a,b,c)) + αa+βb+γc)/2^u) and the S₁/Ch twin: two 4-D
objects, exact by 3-D DFT at any width ≤ 8. The one-round table is a sparse "skeleton" plus two cores;
the cores' compression profile is the first exact content of the modular LAT.

**One-time-pad theorem (exact, all widths, all rounds).** With the state uniform, every round is a
bijection of the state for each fixed message word, so the state after any number of rounds is
uniform for every counter value: the cross-spectrum between any message-word character and any
non-trivial output character is identically zero, schedule included. A counter that enters the
*message* has no first-order transfer through a uniform state; "counter = pure tone → harmonics" is
therefore a statement about second-order statistics (E5's territory) or about a *fixed public*
state (the BIP-340 layout), not about the uniform-state step.

**The nonce-map cross-spectrum and its affine skeleton (exact).** In the BIP-340 layout the state S₁
is public and the secret is in the message words t₀..t₇, so the non-trivial object is the cross-spectrum
of F_R: t ↦ rounds_R(S₁, t‖P) with input characters on t. Every fresh word is A_j = c + t_j +
Ψ_j(t_{<j}) (E_j likewise) and A_j / E_j are pure register copies at output words 1..3 / 5..7 for
r = j+2..j+4. Hence for j = 0 the entries (m on t₀ → m on word i) have |C| = 1 exactly at r = 2, 3, 4
(words {1,5}, {2,6}, {3,7}); for j ≥ 1 the same positions carry [m = b]·Ψ-sum_j(b)·phase, and
single-word entries elsewhere are exactly zero until the schedule re-exposes t_j at round 16+. The
first genuinely non-affine entry is the chord (t₀: m, t₁: b) → word 1 at r = 3:
C = S(b,m)·χ_b(c₁) with S(b,m) = E_t exp(2πi b Ψ(t)/2^u) overline{χ_m(t)}, Ψ = S₁(E₀)+Ch(E₀,e,f)+
S₀(A₀)+Maj(A₀,a,b), E₀ = c₀'+t, A₀ = c₀+t. S interpolates the GF(2) corner (b = m = 2^(u−1): the
best one-round linear correlation of §5d) and the genuinely modular entries (b, m odd).

**Mellin structure (exact).** fold(x) = x mod 2^u−1 identifies the double fibre {0, 2^u−1};
fold(rotr(x,r)) = 2^(−r)·fold(x). For u = 4, 8, 16, 32 the modulus is a product of Fermat primes,
Z/M* ≅ Z/2 × Z/4 × Z/16 × Z/256 × Z/65536 (order 2^(u−1), exponent 2^(u/2)): every multiplicative
character has 2-power order and ψ(2) is a u-th root of unity. The Fourier↔Mellin bridge on Z/M is
the Gauss sum, |G| = √M on units for primitive ψ (the two bases are *mutually unbiased*), and it
factors over the primes with |G_p| = √p. The bridge that is *not* classical is the mixed-moduli one,
Σ_{x<2^u} e^(2πikx/2^u) overline{ψ(fold(x))}: the size of the end-around carry. The Fourier↔Walsh
overlap has the closed form |⟨χ_k, W_α⟩| = Π_{α_i=0}|cos(πk2^(i−u))| · Π_{α_i=1}|sin(πk2^(i−u))|
(the cosine law of §24 seen as a basis overlap), so Walsh and Fourier are *partially* aligned through
the 2-adic filtration while Fourier and Mellin are not aligned at all.

## G1. Chords (`experiments/g1_chords.py`)

Exact at u = 3 (all 2^24 additive characters and all 2^24 Walsh masks, exhaustive over all states),
u = 4 (every 2-word and 3-word joint law over all 2^32 states, C backend `gexact`), sampled at
u = 5, 6, 8 (2^20) and u = 32 (2^22) for all single-word pairs of the probed multipliers, as sum chords
(m, m') and difference chords (m, −m'). Null: per-word permutation (destroys inter-word dependence,
keeps every marginal), 3 seeds. Report: max |conn|·√N by pair type (a–e same round, temporal
consecutive register, register, cross) and by support size, next to the marginal maximum at the same
r, with the effective-active-round rule r − δ(w).

Counts as a finding: a connected chord above the permutation null at a round count where every
marginal is at its null level; or a pair type whose ratio to the marginal maximum grows with r.

## G2. Transfer function (`experiments/g2_transfer.py`)

`cores` (exact, u = 4, 6, 8): the two cores and their compression profiles by class of k;
`theorem` (exact check against enumeration at u = 3); `otp` (the one-time-pad theorem, sampled at
u = 4); `psi` (the Ψ-sum exact for all (b, m) at u = 8, 12, 16, structured b at 16; sampled 2^24 at
u = 32); `exact4` (every single-word block and the uniform chord m·(1,…,1) over all 2^32 secrets,
r = 1..16); `sampled32` (N = 2^20: single-word blocks, uniform chord, adjacent chords, anchor chords,
r ∈ {1..8, 10, 12, 16, 24, 32, 48, 64}, random-output null). The anchors are the affine skeleton
(|C| = 1 at the predicted positions) and the r = 3 Ψ entry (sampled value must equal |S(b,m)|).

Counts as a finding: any off-skeleton entry above the null at r where the skeleton has died, or a
Ψ-sum at u = 32 that is not decaying like the small-width exact values.

## G3. The mixed basis (`experiments/g3_mellin.py`)

`structure` (fold/rotation identity at u = 4..32; group law; Gauss sums, all ψ and k at u = 4, 8, CRT
check at 16); `bridges` (the three pairwise bridges at u = 8: flatness profiles); `kernels` (the word
operators rotr_r, add c, Σ₀, Σ₁, σ₀, σ₁ in the Fourier / Walsh / Mellin bases at u = 8, structured at
16: per-input-vector compression n99 and max coefficient); `spectrum` (the Mellin spectrum of the F3.2
offset law: exact two-round classes at u = 4, 8, 32; exhaustive marginals at u = 3; sampled u = 8, 32
for low-order characters against the synthetic null).

Counts as a finding: a Mellin mean of the offset law above its null at an r where the additive and
Walsh means are at theirs; or an operator whose Mellin compression at u = 16 does not degrade the way
the Fourier/Walsh one does.

## Exit criterion

Same as phase 4: a direction ends when its ladder is exhausted *and* its measurements exist on the
exact layout and on a control (the permutation / random-output nulls and the exact skeletons are the
controls here). The honest deliverable is the floor of each new lens in effective active rounds, next
to the F3.2 floor (r = 6) and the GF(2) floor (6–8).

## Outcome (`REPORT.md` §33–36, 2026-12-17)

Coordinator-run; code `experiments/gcommon.py`, `g1_chords.py`, `g2_transfer.py`, `g3_mellin.py`,
`g_report.py`; Lean `Neo/FoldRotate.lean` (zero `sorry`, standard axioms).

* **G1 chords.** The a–e difference chord is exactly 1 at r = 2 (m = 2^24 at u = 32; the e-marginal
  is exactly 0), 0.76 at r = 3, at the noise floor from r = 4 on fresh pairs; the r = 3–5 values of 1
  in the full table are register copies of the r = 2 relation. Exact at u = 4 (all 2^32 states, every
  2- and 3-word joint law): a–e exactly 1 to r = 4, a 3-body chord of 0.107 at r = 6–8 that is the
  dominant structure at r = 8, floor at r = 9 — the u = 3 picture one width up, not a new regime.
  Every pair type is at the permutation null from r = 8 at u = 32 (3.7 vs 3.9 sd). Chords see exactly
  the inter-word relation behind the two- and three-round laws of §22 and add no rounds at full width.
* **G2 transfer function.** One-round cross-spectrum theorem (support a₇ = b₀ + b₄, a₃ = b₄; two
  cores; compression n99 ∝ 4^(u − v₂(k))); one-time-pad theorem (a message-word character has zero
  cross-spectrum with every non-trivial output character over a uniform state, at every round count);
  the nonce map's affine skeleton (|C| = 1 to r = 4 for t₀, r = 12 for t₇) and the Ψ-entry, the first
  non-affine entry, of size ≈ 2^(−u/2) (2^−10.7 at u = 32); every off-skeleton entry at the
  random-output null from r = 5 through 64.
* **G3 mixed basis.** Fold/rotation identity machine-checked and verified at u = 4..32; Z/(2^u−1)* a
  2-group; Gauss bridge |G| = √M (Fourier and Mellin mutually unbiased), CRT factorisation to
  1.9·10⁻¹⁵; Σ/σ are multiplication by a constant mod 2^u − 1 up to the XOR carries, the identity
  holding on 2·10⁻⁵ of words at u = 32 (the measured size of the two-moduli mismatch); Mellin means of
  the offset law never exceed the additive means and are at the null from r = 8.

No weakness found; no lens rises above the phase-4 floors.
