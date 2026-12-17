module

public import Neo.Geometry.PairSamples
import Mathlib.Tactic.Ring

/-!
# The cost of discarding the two separate change indicators

A fixed direction and a single edited table give independent pair bits
whose bias has unknown sign. A two-sided test works for either sign.
-/

@[expose] public section

namespace Neo.Geometry.OutputSamples
open Finset Parity Trials

variable {X I : Type} [Fintype X] [Fintype I] [DecidableEq I]

theorem observed_count (f g : X → Bool) {n : ℕ} (test : Record n → Bool) :
    observedReliable f g test ↔
      2 * (mistakes f false test + mistakes g true test) ≤ Fintype.card X ^ n := by
  have cast (u : X → Bool) (b : Bool) : (mistakes u b test : ℤ) = observedErrors u b test := by
    simp [mistakes,observedErrors]
  rw [observedReliable,← cast,← cast,Fintype.card_pi_const,← Int.ofNat_le]
  simp only [Nat.cast_mul,Nat.cast_add,Nat.cast_ofNat]

theorem some_location [Nonempty X] (f : X → Bool) (g : X → X → Bool) {n : ℕ}
    (h : Possible f g n) : ∃ z, ∃ test : Record n → Bool, observedReliable f (g z) test := by
  obtain ⟨test,ok⟩ := h
  have le : (∑ z, 2 * (mistakes f false test + mistakes (g z) true test)) ≤
      ∑ _z : X, Fintype.card X ^ n := by
    rw [← mul_sum,sum_const,card_univ,nsmul_eq_mul]
    exact ok
  obtain ⟨z,_,eq⟩ := exists_le_of_sum_le univ_nonempty le
  exact ⟨z,test,(observed_count _ _ _).mpr eq⟩

theorem all_locations (f : X → Bool) (g : X → X → Bool) {n : ℕ} (test : Record n → Bool)
    (h : ∀ z, observedReliable f (g z) test) : Possible f g n := by
  refine ⟨test,?_⟩
  have le := sum_le_sum (s := univ) fun z _ => (observed_count _ _ _).mp (h z)
  rw [← mul_sum,sum_const,card_univ,nsmul_eq_mul] at le
  exact le

def outside (W : ℤ) {n : ℕ} (t : Record n) : Bool :=
  decide (4 * n ≤ 2 * |centered W 0 t|)

/-- The verdict never uses the unknown sign of the bias. -/
theorem either_sign (W D : ℤ) (pos : 0 < W) (shift : D = 4 ∨ D = -4)
    (valid : -W ≤ D ∧ D ≤ W) (n : ℕ) (enough : W ^ 2 ≤ n) :
    Reliable W D (outside W (n := n)) := by
  have m : |D| = 4 := by rcases shift with h | h <;> rw [h] <;> decide
  have sqr : D ^ 2 = 16 := by rw [← sq_abs,m]; decide
  have pos' : 0 < (n : ℤ) := (pow_pos pos 2).trans_le enough
  have u : 0 < n * |D| := by rw [m]; omega
  apply combine_errors W D pos (by omega) (by rw [sqr]; omega)
  · apply deviation_bound W 0 _ pos (by omega) (by omega) u
    intro t miss
    have yes : 4 * n ≤ 2 * |centered W 0 t| := by simpa [outside] using miss
    rw [m]
    omega
  · apply deviation_bound W D _ pos valid.1 valid.2 u
    intro t miss
    have no : ¬(4 * n ≤ 2 * |centered W 0 t|) := by simpa [outside] using miss
    have eq : centered W D t = centered W 0 t - n * D := by simp [centered,sum_sub_distrib]
    have := le_abs_self (centered W 0 t)
    have hneg := neg_le_abs (centered W 0 t)
    have hup := le_abs_self (centered W D t)
    have hlo := neg_le_abs (centered W D t)
    rw [m]
    rcases shift with h | h <;> subst D <;> omega

theorem signed_law (e : Word I → Bool) (h : Flat e) (a : Word I) (ne : a ≠ zero I)
    (z : Word I) :
    ∃ D : ℤ, (D = 4 ∨ D = -4) ∧ (-size I ≤ D ∧ D ≤ size I) ∧
      ∀ {n : ℕ} (test : Record n → Bool),
        observedReliable (direction e a) (direction (Interactions.flip z e) a) test ↔
          Reliable (size I) D test := by
  let g := direction (Interactions.flip z e) a
  let D := 2 * (Joint.count g true : ℤ) - size I
  have total := Joint.count_sum g
  rw [Fintype.sum_bool] at total
  have fair : 2 * (Joint.count (direction e a) true : ℤ) = size I := by
    unfold size
    exact_mod_cast (half_direction e h a ne).2
  have corr : autocorrelation (Interactions.flip z e) a =
      (Joint.count g false : ℤ) - Joint.count g true := by
    have eq : autocorrelation (Interactions.flip z e) a = ∑ x, sign (g x) := by
      simp only [autocorrelation,inner,g,direction,Function.comp_apply,sign_xor]
    rw [eq,← Fintype.sum_fiberwise g,Fintype.sum_bool]
    have val (b : Bool) (x : {x // g x = b}) : g x.val = b := x.property
    simp only [val,sum_const,card_univ,nsmul_eq_mul,Joint.count]
    simp [sign,sub_eq_neg_add]
  have change : D = 4 ∨ D = -4 := by
    rw [changed_shift e z _ ne,(half_iff e).mp ((flat_iff e).mp h) a ne] at corr
    unfold D size
    cases he : e z <;> cases ha : e (Parity.plus a z) <;> simp [he,ha,sign] at corr <;> omega
  refine ⟨D,change,by unfold D size; omega,?_⟩
  intro n test
  exact observed_iff _ g D fair (by unfold D size; omega) test

theorem pair_rate (e : Word I → Bool) (h : Flat e) (a : Word I) (ne : a ≠ zero I) (n : ℕ) :
    (OnlyChanges e a n → size I ^ 2 + 16 ≤ 32 * n) ∧
    (size I ^ 2 ≤ n → OnlyChanges e a n) := by
  constructor
  · intro good
    obtain ⟨z,test,works⟩ := some_location _ _ good
    obtain ⟨D,shift,_,law⟩ := signed_law e h a ne z
    have le := lower _ _ size_pos test ((law test).mp works)
    rcases shift with hd | hd <;> rw [hd] at le <;> omega
  · intro enough
    apply all_locations _ _ (outside (size I))
    intro z
    obtain ⟨D,shift,valid,law⟩ := signed_law e h a ne z
    exact (law _).mpr (either_sign _ _ size_pos shift valid _ enough)

end Neo.Geometry.OutputSamples
