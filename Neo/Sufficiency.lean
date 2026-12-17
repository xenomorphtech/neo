import Mathlib.Analysis.Convex.Jensen
import Mathlib.Analysis.Convex.SpecificFunctions.Pow
import Mathlib.Analysis.SpecialFunctions.Log.NegMulLog
import Mathlib.Tactic

/-! Finite laws on the support of q. The reference q is positive there,
and p may vanish. For probability laws this covers p absolutely continuous
with respect to q. No extended-real conventions for singular laws are used. -/
noncomputable section
namespace Neo.Sufficiency
open Finset
variable {A B : Type*} [DecidableEq B]

def score (s : Finset A) (p q : A → ℝ) (φ : ℝ → ℝ) : ℝ :=
  ∑ x ∈ s, q x * φ (p x / q x)

def group (s : Finset A) (f : A → B) (p : A → ℝ) (b : B) : ℝ :=
  ∑ x ∈ s with f x = b, p x

def Sufficient (s : Finset A) (f : A → B) (p q : A → ℝ) : Prop :=
  ∀ x ∈ s, p x / q x = group s f p (f x) / group s f q (f x)

variable {s : Finset A} {p q : A → ℝ} {φ : ℝ → ℝ}

private theorem local_jensen (hs : s.Nonempty) (hp : ∀ x ∈ s, 0 ≤ p x)
    (hq : ∀ x ∈ s, 0 < q x) (hc : StrictConvexOn ℝ (Set.Ici 0) φ) :
    let P := ∑ x ∈ s, p x
    let Q := ∑ x ∈ s, q x
    Q * φ (P / Q) ≤ score s p q φ ∧
      (Q * φ (P / Q) = score s p q φ ↔ ∀ x ∈ s, p x / q x = P / Q) := by
  intro P Q
  have hQ : 0 < Q := sum_pos hq hs
  have hw (x) (hx : x ∈ s) : 0 < q x / Q := div_pos (hq x hx) hQ
  have hw1 : ∑ x ∈ s, q x / Q = 1 := by rw [← sum_div, div_self hQ.ne']
  have hm (x) (hx : x ∈ s) : p x / q x ∈ Set.Ici (0:ℝ) :=
    div_nonneg (hp x hx) (hq x hx).le
  have mean : ∑ x ∈ s, (q x / Q) • (p x / q x) = P / Q := by
    unfold P
    rw [sum_div]
    apply sum_congr rfl
    intro x hx
    rw [smul_eq_mul]
    field_simp [(hq x hx).ne']
  have weighted : ∑ x ∈ s, (q x / Q) • φ (p x / q x) = score s p q φ / Q := by
    unfold score
    rw [sum_div]
    apply sum_congr rfl
    intro x _
    rw [smul_eq_mul]
    ring
  have le := hc.convexOn.map_sum_le (fun x hx => (hw x hx).le) hw1 hm
  have eq := hc.map_sum_eq_iff hw hw1 hm
  rw [mean, weighted, le_div_iff₀ hQ, mul_comm] at le
  rw [mean, weighted, eq_div_iff hQ.ne', mul_comm] at eq
  exact ⟨le, eq⟩

variable (f : A → B)

theorem criterion (hp : ∀ x ∈ s, 0 ≤ p x) (hq : ∀ x ∈ s, 0 < q x)
    (hc : StrictConvexOn ℝ (Set.Ici 0) φ) :
    score (s.image f) (group s f p) (group s f q) φ ≤ score s p q φ ∧
    (score (s.image f) (group s f p) (group s f q) φ = score s p q φ ↔
      Sufficient s f p q) := by
  let u := fun b => s.filter fun x => f x = b
  have local' (b) (hb : b ∈ s.image f) :
      group s f q b * φ (group s f p b / group s f q b) ≤ score (u b) p q φ ∧
      (group s f q b * φ (group s f p b / group s f q b) = score (u b) p q φ ↔
        ∀ x ∈ u b, p x / q x = group s f p b / group s f q b) := by
    obtain ⟨z, hz, rfl⟩ := mem_image.mp hb
    exact local_jensen (s := u (f z)) ⟨z, mem_filter.mpr ⟨hz, rfl⟩⟩
      (fun x hx => hp x (mem_filter.mp hx).1) (fun x hx => hq x (mem_filter.mp hx).1) hc
  have regroup : score s p q φ = ∑ b ∈ s.image f, score (u b) p q φ :=
    (sum_fiberwise_of_maps_to (fun x hx => mem_image_of_mem f hx)
      (fun x => q x * φ (p x / q x))).symm
  rw [regroup]
  refine ⟨sum_le_sum (fun b hb => (local' b hb).1), ?_⟩
  refine (sum_eq_sum_iff_of_le (fun b hb => (local' b hb).1)).trans ?_
  constructor
  · intro h x hx
    have hb := mem_image_of_mem f hx
    exact (local' (f x) hb).2.mp (h _ hb) x (mem_filter.mpr ⟨hx,rfl⟩)
  · intro h b hb
    apply (local' b hb).2.mpr
    intro x hx
    obtain ⟨hx0,rfl⟩ := mem_filter.mp hx
    exact h x hx0

theorem all_scores (h : Sufficient s f p q) (ψ : ℝ → ℝ) :
    score (s.image f) (group s f p) (group s f q) ψ = score s p q ψ := by
  unfold score
  rw [← sum_fiberwise_of_maps_to (s := s) (fun x hx => mem_image_of_mem f hx)
    (fun x => q x * ψ (p x / q x))]
  apply sum_congr rfl
  intro b _
  unfold group
  rw [sum_mul]
  apply sum_congr rfl
  intro x hx
  obtain ⟨hx0,rfl⟩ := mem_filter.mp hx
  rw [h x hx0]
  rfl

theorem concave_criterion (hp : ∀ x ∈ s, 0 ≤ p x) (hq : ∀ x ∈ s, 0 < q x)
    (hc : StrictConcaveOn ℝ (Set.Ici 0) φ) :
    score s p q φ ≤ score (s.image f) (group s f p) (group s f q) φ ∧
    (score (s.image f) (group s f p) (group s f q) φ = score s p q φ ↔
      Sufficient s f p q) := by
  simpa only [score, Pi.neg_apply, mul_neg, sum_neg_distrib, neg_le_neg_iff,
    neg_inj] using criterion f hp hq hc.neg

def kl (s : Finset A) (p q : A → ℝ) :=
  score s p q (fun x => x * Real.log x)

def hellingerSq (s : Finset A) (p q : A → ℝ) :=
  1 - score s p q Real.sqrt

def renyi (s : Finset A) (p q : A → ℝ) (a : ℝ) :=
  Real.log (score s p q (fun x => x ^ a)) / (a - 1)

def tv (s : Finset A) (p q : A → ℝ) :=
  (∑ x ∈ s, |p x - q x|) / 2

theorem kl_iff (hp : ∀ x ∈ s, 0 ≤ p x) (hq : ∀ x ∈ s, 0 < q x) :
    kl (s.image f) (group s f p) (group s f q) = kl s p q ↔ Sufficient s f p q :=
  (criterion f hp hq Real.strictConvexOn_mul_log).2

theorem hellinger_iff (hp : ∀ x ∈ s, 0 ≤ p x) (hq : ∀ x ∈ s, 0 < q x) :
    hellingerSq (s.image f) (group s f p) (group s f q) = hellingerSq s p q ↔
      Sufficient s f p q := by
  rw [hellingerSq, hellingerSq, sub_right_inj]
  exact (concave_criterion f hp hq Real.strictConcaveOn_sqrt).2

lemma grouped_pos (hq : ∀ x ∈ s, 0 < q x) (b) (hb : b ∈ s.image f) :
    0 < group s f q b := by
  obtain ⟨x,hx,rfl⟩ := mem_image.mp hb
  exact sum_pos (fun y hy => hq y (mem_filter.mp hy).1) ⟨x,mem_filter.mpr ⟨hx,rfl⟩⟩

private lemma tv_score (hq : ∀ x ∈ s, 0 < q x) :
    tv s p q = score s p q (fun x => |x-1|) / 2 := by
  unfold tv score
  congr 1
  apply sum_congr rfl
  intro x hx
  have h := hq x hx
  rw [← abs_of_pos h, ← abs_mul, abs_of_pos h, mul_sub, mul_div_cancel₀ _ h.ne', mul_one]

theorem tv_preserved (hq : ∀ x ∈ s, 0 < q x) (h : Sufficient s f p q) :
    tv (s.image f) (group s f p) (group s f q) = tv s p q := by
  rw [tv_score (grouped_pos f hq), tv_score hq, all_scores f h]

private lemma power_pos (hp : ∀ x ∈ s, 0 ≤ p x) (hq : ∀ x ∈ s, 0 < q x)
    (hn : ∃ x ∈ s, 0 < p x) (a : ℝ) :
    0 < score s p q (fun x => x ^ a) := by
  obtain ⟨x,hx,hpx⟩ := hn
  exact sum_pos' (fun i hi => mul_nonneg (hq i hi).le
    (Real.rpow_nonneg (div_nonneg (hp i hi) (hq i hi).le) a))
    ⟨x,hx,mul_pos (hq x hx) (Real.rpow_pos_of_pos (div_pos hpx (hq x hx)) a)⟩

theorem renyi_iff (hp : ∀ x ∈ s, 0 ≤ p x) (hq : ∀ x ∈ s, 0 < q x)
    (hn : ∃ x ∈ s, 0 < p x) {a : ℝ} (ha : 0 < a) (hne : a ≠ 1) :
    renyi (s.image f) (group s f p) (group s f q) a = renyi s p q a ↔
      Sufficient s f p q := by
  have hp' (b) (_ : b ∈ s.image f) : 0 ≤ group s f p b :=
    sum_nonneg fun i hi => hp i (mem_filter.mp hi).1
  have hn' : ∃ b ∈ s.image f, 0 < group s f p b := by
    obtain ⟨x,hx,hpx⟩ := hn
    exact ⟨f x, mem_image_of_mem f hx, sum_pos' (fun i hi => hp i (mem_filter.mp hi).1)
      ⟨x,mem_filter.mpr ⟨hx,rfl⟩,hpx⟩⟩
  unfold renyi
  rw [div_left_inj₀ (sub_ne_zero.mpr hne)]
  refine (Real.log_injOn_pos.eq_iff
    (power_pos hp' (grouped_pos f hq) hn' a) (power_pos hp hq hn a)).trans ?_
  rcases lt_or_gt_of_ne hne with h | h
  · exact (concave_criterion f hp hq (Real.strictConcaveOn_rpow ha h)).2
  · exact (criterion f hp hq (strictConvexOn_rpow h)).2

/-- Equality is equivalent to the two laws sharing conditional distributions
within every class. This form includes classes with zero p-mass. -/
theorem recover_iff (hq : ∀ x ∈ s, 0 < q x) :
    Sufficient s f p q ↔ ∀ x ∈ s,
      p x = group s f p (f x) * (q x / group s f q (f x)) := by
  unfold Sufficient
  apply forall_congr'
  intro x
  apply forall_congr'
  intro hx
  rw [div_eq_div_iff (hq x hx).ne' (grouped_pos f hq _ (mem_image_of_mem f hx)).ne',
    ← mul_div_assoc, eq_div_iff (grouped_pos f hq _ (mem_image_of_mem f hx)).ne']

theorem conditional_mass (hq : ∀ x ∈ s, 0 < q x) (b) (hb : b ∈ s.image f) :
    ∑ x ∈ s with f x = b, q x / group s f q b = 1 := by
  rw [← sum_div]
  exact div_self (grouped_pos f hq b hb).ne'

theorem ratio_iff (hq : ∀ x ∈ s, 0 < q x) :
    Sufficient s f p q ↔
      ∀ x ∈ s, ∀ y ∈ s, f x = f y → p x / q x = p y / q y := by
  constructor
  · intro h x hx y hy e
    rw [h x hx, h y hy, e]
  · intro h x hx
    rw [eq_div_iff (grouped_pos f hq _ (mem_image_of_mem f hx)).ne']
    unfold group
    rw [mul_sum]
    apply sum_congr rfl
    intro y hy
    obtain ⟨hy',e⟩ := mem_filter.mp hy
    rw [h x hx y hy' e.symm, div_mul_cancel₀ _ (hq y hy').ne']

theorem simultaneous_iff (hp : ∀ x ∈ s, 0 ≤ p x) (hq : ∀ x ∈ s, 0 < q x) :
    (tv (s.image f) (group s f p) (group s f q) = tv s p q ∧
     kl (s.image f) (group s f p) (group s f q) = kl s p q ∧
     hellingerSq (s.image f) (group s f p) (group s f q) = hellingerSq s p q ∧
     ∀ a : ℝ, 0 < a → a ≠ 1 →
       renyi (s.image f) (group s f p) (group s f q) a = renyi s p q a) ↔
    Sufficient s f p q := by
  constructor
  · exact fun h => (kl_iff f hp hq).mp h.2.1
  · intro h
    refine ⟨tv_preserved f hq h, (kl_iff f hp hq).mpr h, (hellinger_iff f hp hq).mpr h, ?_⟩
    intro a _ _
    unfold renyi
    rw [all_scores f h]

theorem renyi_strict (hp : ∀ x ∈ s, 0 ≤ p x) (hq : ∀ x ∈ s, 0 < q x)
    (hn : ∃ x ∈ s, 0 < p x) {a : ℝ} (ha : 0 < a) (hne : a ≠ 1)
    (h : ¬ Sufficient s f p q) :
    renyi (s.image f) (group s f p) (group s f q) a < renyi s p q a := by
  unfold renyi
  rcases lt_or_gt_of_ne hne with hlt | hgt
  · obtain ⟨le, eq⟩ := concave_criterion f hp hq (Real.strictConcaveOn_rpow ha hlt)
    apply div_lt_div_of_neg_of_lt (sub_neg.mpr hlt)
    exact Real.log_lt_log (power_pos hp hq hn a) (lt_of_le_of_ne le (Ne.symm (mt eq.mp h)))
  · obtain ⟨le, eq⟩ := criterion f hp hq (strictConvexOn_rpow hgt)
    apply div_lt_div_of_pos_right _ (sub_pos.mpr hgt)
    apply Real.log_lt_log _ (lt_of_le_of_ne le (mt eq.mp h))
    apply power_pos (fun _ _ => sum_nonneg fun i hi => hp i (mem_filter.mp hi).1)
      (grouped_pos f hq)
    obtain ⟨x,hx,hpx⟩ := hn
    exact ⟨f x, mem_image_of_mem f hx, sum_pos' (fun i hi => hp i (mem_filter.mp hi).1)
      ⟨x,mem_filter.mpr ⟨hx,rfl⟩,hpx⟩⟩

theorem strict_all (hp : ∀ x ∈ s, 0 ≤ p x) (hq : ∀ x ∈ s, 0 < q x)
    (hn : ∃ x ∈ s, 0 < p x) (bad : ¬ Sufficient s f p q) :
    kl (s.image f) (group s f p) (group s f q) < kl s p q ∧
    hellingerSq (s.image f) (group s f p) (group s f q) < hellingerSq s p q ∧
    ∀ a : ℝ, 0 < a → a ≠ 1 →
      renyi (s.image f) (group s f p) (group s f q) a < renyi s p q a := by
  obtain ⟨hk, ek⟩ := criterion f hp hq Real.strictConvexOn_mul_log
  obtain ⟨hs, es⟩ := concave_criterion f hp hq Real.strictConcaveOn_sqrt
  refine ⟨lt_of_le_of_ne hk (mt ek.mp bad), ?_, ?_⟩
  · exact sub_lt_sub_left (lt_of_le_of_ne hs (Ne.symm (mt es.mp bad))) 1
  · exact fun _ ha hne => renyi_strict f hp hq hn ha hne bad

end Neo.Sufficiency
