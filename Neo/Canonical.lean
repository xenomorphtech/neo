import Neo.Probability

/-! Finite canonicalization. A map labels the classes of its fibers.
The two input measures use the same map and the same finite reference set. -/
namespace Neo.Canonical
open Finset
variable {A B C : Type*} [DecidableEq B] [DecidableEq C]

def push (s : Finset A) (f : A → B) (p : A → ℚ) (b : B) : ℚ :=
  ∑ x ∈ s with f x = b, p x

def dist (s : Finset A) (p q : A → ℚ) : ℚ :=
  (∑ x ∈ s, |p x - q x|) / 2

theorem mass {s : Finset A} {t : Finset B} {f : A → B}
    (h : ∀ x ∈ s, f x ∈ t) (p : A → ℚ) :
    ∑ y ∈ t, push s f p y = ∑ x ∈ s, p x :=
  sum_fiberwise_of_maps_to h p

theorem uniform (s : Finset A) (f : A → B) (b : B) :
    push s f (fun _ => 1 / s.card) b =
      ((s.filter fun x => f x = b).card : ℚ) / s.card := by
  simp [push, div_eq_mul_inv]

theorem contraction {s : Finset A} {t : Finset B} {f : A → B}
    (h : ∀ x ∈ s, f x ∈ t) (p q : A → ℚ) :
    dist t (push s f p) (push s f q) ≤ dist s p q := by
  unfold dist
  apply div_le_div_of_nonneg_right _ (by norm_num)
  rw [← sum_fiberwise_of_maps_to h (fun x => |p x - q x|)]
  apply sum_le_sum
  intro b _
  unfold push
  rw [← sum_sub_distrib]
  exact abs_sum_le_sum_abs _ _

/-- Injectively relabeling the classes leaves their total variation unchanged. -/
theorem relabel {s : Finset A} {t : Finset B} {f : A → B}
    (h : ∀ x ∈ s, f x ∈ t) (r : B → C) (hr : Set.InjOn r (↑t : Set B))
    (p q : A → ℚ) :
    dist (t.image r) (push s (r ∘ f) p) (push s (r ∘ f) q) =
      dist t (push s f p) (push s f q) := by
  unfold dist
  rw [sum_image hr]
  congr 1
  apply sum_congr rfl
  intro b hb
  have he : (s.filter fun x => (r ∘ f) x = r b) = s.filter fun x => f x = b := by
    apply filter_congr
    intro x hx
    exact ⟨fun e => hr (h x hx) hb e, congrArg r⟩
  unfold push
  rw [he]

/-- Positive part of the discrepancy, summed over one class. -/
def excess (u : Finset A) (p q : A → ℚ) : ℚ :=
  ∑ x ∈ u, max (p x - q x) 0

def loss (u : Finset A) (p q : A → ℚ) : ℚ :=
  min (excess u p q) (excess u q p)

lemma loss_nonneg (u : Finset A) (p q : A → ℚ) : 0 ≤ loss u p q :=
  le_min (sum_nonneg fun _ _ => le_max_right _ _) (sum_nonneg fun _ _ => le_max_right _ _)

lemma excess_pos (u : Finset A) (p q : A → ℚ) :
    0 < excess u p q ↔ ∃ x ∈ u, q x < p x := by
  unfold excess
  rw [sum_pos_iff_of_nonneg (fun _ _ => le_max_right _ _)]
  simp [lt_max_iff]

lemma loss_pos (u : Finset A) (p q : A → ℚ) :
    0 < loss u p q ↔ (∃ x ∈ u, q x < p x) ∧ (∃ y ∈ u, p y < q y) := by
  rw [loss, lt_min_iff, excess_pos, excess_pos]

/-- The smaller of the two opposite discrepancies cancels in the class sum. -/
theorem local_loss (u : Finset A) (p q : A → ℚ) :
    dist u p q - |(∑ x ∈ u, p x) - ∑ x ∈ u, q x| / 2 = loss u p q := by
  have ha : ∑ x ∈ u, |p x - q x| = excess u p q + excess u q p := by
    unfold excess
    rw [← sum_add_distrib]
    apply sum_congr rfl
    intro x _
    simp only [abs_eq_max_neg, max_def]
    split_ifs <;> linarith
  have hd : (∑ x ∈ u, p x) - ∑ x ∈ u, q x = excess u p q - excess u q p := by
    unfold excess
    rw [← sum_sub_distrib, ← sum_sub_distrib]
    apply sum_congr rfl
    intro x _
    simp only [max_def]
    split_ifs <;> linarith
  rw [dist, ha, hd, loss]
  simp only [abs_eq_max_neg, max_def, min_def]
  split_ifs <;> linarith

section
variable {s : Finset A} {t : Finset B} {f : A → B}
    (h : ∀ x ∈ s, f x ∈ t) (p q : A → ℚ)
include h

theorem exact_loss :
    dist s p q - dist t (push s f p) (push s f q) =
      ∑ b ∈ t, loss (s.filter fun x => f x = b) p q := by
  unfold dist push
  rw [← sum_fiberwise_of_maps_to h (fun x => |p x - q x|),
      sum_div, sum_div, ← sum_sub_distrib]
  exact sum_congr rfl fun _ _ => local_loss _ p q

theorem strict_iff :
    dist t (push s f p) (push s f q) < dist s p q ↔
      ∃ x ∈ s, ∃ y ∈ s, f x = f y ∧ q x < p x ∧ p y < q y := by
  rw [← sub_pos, exact_loss h, sum_pos_iff_of_nonneg (fun _ _ => loss_nonneg _ _ _)]
  simp only [loss_pos, mem_filter]
  constructor
  · rintro ⟨b, _, ⟨x, ⟨hx, ex⟩, px⟩, y, ⟨hy, ey⟩, py⟩
    exact ⟨x, hx, y, hy, ex.trans ey.symm, px, py⟩
  · rintro ⟨x, hx, y, hy, e, px, py⟩
    exact ⟨f x, h x hx, ⟨x, ⟨hx, rfl⟩, px⟩, y, ⟨hy, e.symm⟩, py⟩

theorem equality_iff :
    dist t (push s f p) (push s f q) = dist s p q ↔
      ∀ b ∈ t, (∀ x ∈ s, f x = b → p x ≤ q x) ∨ (∀ x ∈ s, f x = b → q x ≤ p x) := by
  rw [le_antisymm_iff, and_iff_right (contraction h p q), ← not_lt, strict_iff h]
  constructor
  · intro hn b _
    by_cases hc : ∀ x ∈ s, f x = b → p x ≤ q x
    · exact Or.inl hc
    push Not at hc
    obtain ⟨x, hx, ex, px⟩ := hc
    exact Or.inr fun y hy ey => le_of_not_gt fun py =>
      hn ⟨x, hx, y, hy, ex.trans ey.symm, px, py⟩
  · rintro hf ⟨x, hx, y, hy, e, px, py⟩
    rcases hf (f x) (h x hx) with a | a
    · exact (not_lt_of_ge (a x hx rfl)) px
    · exact (not_lt_of_ge (a y hy e.symm)) py

/-- A comparison-dependent extra bit suffices to preserve all of the distance. -/
theorem sign_refinement :
    let g := fun x => (f x, decide (p x > q x))
    dist (t ×ˢ (univ : Finset Bool)) (push s g p) (push s g q) = dist s p q := by
  intro g
  have hg : ∀ x ∈ s, g x ∈ t ×ˢ (univ : Finset Bool) :=
    fun x hx => mem_product.mpr ⟨h x hx, mem_univ _⟩
  apply (equality_iff hg p q).mpr
  rintro ⟨b, bit⟩ _
  cases bit
  · left
    intro x _ he
    simpa [g] using congrArg Prod.snd he
  · right
    intro x _ he
    exact le_of_lt (by simpa [g] using congrArg Prod.snd he)

end

/-- A fixed map preserves TV for every pair of distributions exactly when
it separates all input points. Point masses suffice for necessity. -/
theorem preserves_all_iff {s : Finset A} {t : Finset B} {f : A → B}
    (h : ∀ x ∈ s, f x ∈ t) :
    (∀ p q : A → ℚ, (∀ x ∈ s, 0 ≤ p x) → (∑ x ∈ s, p x) = 1 →
      (∀ x ∈ s, 0 ≤ q x) → (∑ x ∈ s, q x) = 1 →
      dist t (push s f p) (push s f q) = dist s p q) ↔ Set.InjOn f (↑s : Set A) := by
  classical
  constructor
  · intro allEq x hx y hy hxy
    change x ∈ s at hx
    change y ∈ s at hy
    by_contra ne
    let delta (a z : A) : ℚ := if z = a then 1 else 0
    have nn (a z : A) (_ : z ∈ s) : 0 ≤ delta a z := by
      unfold delta
      split <;> norm_num
    have unit (a : A) (ha : a ∈ s) : ∑ z ∈ s, delta a z = 1 := by simp [delta, ha]
    have eq := allEq (delta x) (delta y) (nn x) (unit x hx) (nn y) (unit y hy)
    have lt := (strict_iff h (delta x) (delta y)).mpr
      ⟨x, hx, y, hy, hxy, by simp [delta, ne], by simp [delta, Ne.symm ne]⟩
    exact (ne_of_lt lt) eq
  · intro inj p q _ _ _ _
    apply le_antisymm (contraction h p q)
    rw [← not_lt, strict_iff h]
    rintro ⟨x, hx, y, hy, e, px, py⟩
    have : x = y := inj hx hy e
    subst y
    exact (not_lt_of_gt px) py

end Neo.Canonical
