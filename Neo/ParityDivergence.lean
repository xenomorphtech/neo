import Neo.Sufficiency
import Neo.ParityLaw

/-! The parity quotient merges residues 1 and n−1 with unequal likelihood ratios.
Any choice of sign representative has the same obstruction. -/
noncomputable section
namespace Neo.Parity
open Neo.Sufficiency Finset

def nonzero := Ico 1 order
def realBefore (x : ℕ) : ℝ := before x
def realRef (x : ℕ) : ℝ := reference x
def select (r : ℕ → ℕ) (x : ℕ) := r (min x (order - x))

lemma realBefore_pos (x : ℕ) (hx : x ∈ nonzero) : 0 < realBefore x := by
  rw [nonzero, mem_Ico] at hx
  have h : 0 < before x := by
    rw [before_law hx.1 hx.2]
    split <;> decide +kernel
  unfold realBefore
  exact_mod_cast h

lemma realRef_pos (x : ℕ) (_ : x ∈ nonzero) : 0 < realRef x := by
  have h : 0 < reference x := by unfold reference; decide +kernel
  unfold realRef
  exact_mod_cast h

lemma first_mem : 1 ∈ nonzero := by rw [nonzero, mem_Ico]; decide
lemma last_mem : order-1 ∈ nonzero := by rw [nonzero, mem_Ico]; decide

theorem insufficient (r : ℕ → ℕ) :
    ¬ Sufficient nonzero (select r) realBefore realRef := by
  intro h
  have he : select r 1 = select r (order-1) := by
    unfold select
    congr 1
  have ratio := (ratio_iff _ realRef_pos).mp h 1 first_mem (order-1) last_mem he
  have eq : before 1 = before (order-1) := by
    have hh : realBefore 1 = realBefore (order-1) :=
      (div_left_inj₀ (realRef_pos 1 first_mem).ne').mp ratio
    unfold realBefore at hh
    exact_mod_cast hh
  rw [before_law (i := 1) (by decide) (by decide),
      before_law (i := order-1) (by decide) (by decide)] at eq
  exact (by decide +kernel : ¬ ((if 1 ≤ B then 2 else 1) / (D : ℚ) =
    (if order-1 ≤ B then 2 else 1) / (D : ℚ))) eq

theorem strict_divergences (r : ℕ → ℕ) :
    let f := select r
    let t := nonzero.image f
    let p := group nonzero f realBefore
    let q := group nonzero f realRef
    kl t p q < kl nonzero realBefore realRef ∧
    hellingerSq t p q < hellingerSq nonzero realBefore realRef ∧
    ∀ a : ℝ, 0 < a → a ≠ 1 → renyi t p q a < renyi nonzero realBefore realRef a := by
  intro f t p q
  have hp := fun x hx => (realBefore_pos x hx).le
  exact strict_all f hp realRef_pos ⟨1, first_mem, realBefore_pos 1 first_mem⟩ (insufficient r)

end Neo.Parity
