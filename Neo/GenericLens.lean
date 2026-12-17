/-
CR1 — the handle-collapse theorem (`direction5.md` §1, session `pr-lens`).

The group layer of `N` transcripts `(R_i, s_i, e_i)` with `R_i = k_i·G`, `s_i = k_i + e_i·x` is, for a
generic (straight-line) program, *one element*.  Identifying the cyclic group of prime order `p` with its
scalar field (take `F = ZMod p`, a field), every handle a program can build is a known affine combination
`c₀ + c_x·x + Σ cᵢ·kᵢ`; since `kᵢ = sᵢ − eᵢ·x`, that is `A + B·x` with `A, B` public.  An equality test
between two handles is the affine condition `A + B·x = 0`: if `B ≠ 0` exactly one `x` passes it and the
program learns `x = −A/B` (the test *is* a candidate); if `B = 0` the test is the public identity `A = 0`,
which involves no unknown.
-/
import Mathlib.Tactic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring
import Mathlib.Data.Fintype.Card

namespace Neo
namespace GenericLens

variable {F : Type*} [Field F] {N : ℕ}

/-- **Handle collapse.**  A known affine combination of `(1, x, k₁..k_N)` equals `A + B·x` with `A, B` public. -/
theorem handle_collapse (x : F) (s e k : Fin N → F) (hk : ∀ i, k i = s i - e i * x)
    (c₀ c_x : F) (c : Fin N → F) :
    c₀ + c_x * x + ∑ i, c i * k i
      = (c₀ + ∑ i, c i * s i) + (c_x - ∑ i, c i * e i) * x := by
  have h1 : ∑ i, c i * k i = ∑ i, c i * s i - ∑ i, c i * e i * x := by
    rw [← Finset.sum_sub_distrib]
    apply Finset.sum_congr rfl
    intro i _
    rw [hk i, mul_sub, mul_assoc]
  have h2 : ∑ i, c i * e i * x = (∑ i, c i * e i) * x := by rw [Finset.sum_mul]
  rw [h1, h2]
  ring

/-- **A test with `B ≠ 0` is a candidate check:** exactly one scalar `x` makes `A + B·x` vanish. -/
theorem test_unique (A B : F) (hB : B ≠ 0) :
    ∃! x : F, A + B * x = 0 := by
  refine ⟨-(A / B), by field_simp; ring, fun y hy => ?_⟩
  apply (eq_div_iff hB).mpr
  linear_combination hy

/-- The unique passing scalar is the candidate `−A/B`. -/
theorem test_pins (x A B : F) (htest : A + B * x = 0) (hB : B ≠ 0) : x = -A / B :=
  ExistsUnique.unique (test_unique A B hB) htest (test_unique A B hB).1

/-- **A test with `B = 0` is a public identity:** it does not involve `x` at all. -/
theorem test_trivial (x A B : F) (hB : B = 0) : (A + B * x = 0 ↔ A = 0) := by
  simp [hB]

/-- **The handle set collapses.**  The affine combinations of `(1, x, k₁..k_N)` are exactly the affine
combinations of `(1, x)`: the `N` transcript points add nothing a generic program can see. -/
theorem handle_set_collapse (x : F) (s e k : Fin N → F) (hk : ∀ i, k i = s i - e i * x) :
    Set.range (fun v : F × F × (Fin N → F) => v.1 + v.2.1 * x + ∑ i, v.2.2 i * k i)
      = Set.range (fun w : F × F => w.1 + w.2 * x) := by
  apply Set.Subset.antisymm
  · rintro y ⟨v, rfl⟩
    exact ⟨(v.1 + ∑ i, v.2.2 i * s i, v.2.1 - ∑ i, v.2.2 i * e i),
      (handle_collapse x s e k hk v.1 v.2.1 v.2.2).symm⟩
  · rintro y ⟨w, rfl⟩
    exact ⟨(w.1, w.2, 0), by simp⟩

/-- **Counting form of the random-model bound.**  Over uniform `x`, a test with `B ≠ 0` is passed by exactly
one of the scalars, so over `ZMod p` it is passed with probability `1/p`; a program making `q` such tests
and `q_K` explicit guesses and then outputting a value passes some test or guess, or outputs `x` by chance,
with probability at most `(q + q_K + 1)/p` (the `+1` is the output itself: `pr-lens`, THEORY.md A3′). -/
theorem test_fiber_card [Fintype F] [DecidableEq F] (A B : F) (hB : B ≠ 0) :
    (Finset.univ.filter fun x : F => A + B * x = 0).card = 1 := by
  obtain ⟨x, hx⟩ := test_unique A B hB
  have : Finset.univ.filter (fun y : F => A + B * y = 0) = {x} := by
    ext y
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_singleton]
    constructor
    · intro hy
      exact hx.2 y hy
    · intro hy
      subst hy
      exact hx.1
  rw [this]
  simp

end GenericLens
end Neo
