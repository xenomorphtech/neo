import Mathlib

open Finset
open scoped BigOperators Classical

namespace Neo.T20

/-- Exact tensorization of the Bhattacharyya coefficient on `Fin n → X`. -/
theorem sibson_half_tensor_exact {X : Type*} [Fintype X]
    (p q : X → ℝ) (hp : ∀ x, 0 ≤ p x) (hq : ∀ x, 0 ≤ q x)
    (n : ℕ) :
    (∑ y : Fin n → X, Real.sqrt
      ((∏ i : Fin n, p (y i)) * (∏ i : Fin n, q (y i)))) =
    (∑ x : X, Real.sqrt (p x * q x)) ^ n := by
  have hterm :
      ∀ y : Fin n → X,
        Real.sqrt ((∏ i : Fin n, p (y i)) * (∏ i : Fin n, q (y i))) =
          ∏ i : Fin n, Real.sqrt (p (y i) * q (y i)) := by
    intro y
    rw [← Finset.prod_mul_distrib]
    have hnonneg : ∀ i ∈ (Finset.univ : Finset (Fin n)), 0 ≤ p (y i) * q (y i) :=
      fun i _ => mul_nonneg (hp (y i)) (hq (y i))
    exact Real.sqrt_prod Finset.univ hnonneg
  simp_rw [hterm]
  rw [← Fintype.prod_sum (fun (_ : Fin n) (x : X) => Real.sqrt (p x * q x))]
  simp

/-- Exact multiplicative tensorization of cross-collision probability on `Fin n → X`. -/
theorem tensor_collision_exact {X : Type*} [Fintype X]
    (p q : X → ℝ) (n : ℕ) :
    (∑ y : Fin n → X, (∏ i : Fin n, p (y i)) * (∏ i : Fin n, q (y i))) =
    (∑ x : X, p x * q x) ^ n := by
  have hterm :
      ∀ y : Fin n → X,
        (∏ i : Fin n, p (y i)) * (∏ i : Fin n, q (y i)) =
          ∏ i : Fin n, (p (y i) * q (y i)) := fun y =>
    (Finset.prod_mul_distrib).symm
  simp_rw [hterm]
  rw [← Fintype.prod_sum (fun (_ : Fin n) (x : X) => p x * q x)]
  simp

/-- Exact $L^2$ squared distance expansion for $n$-fold product distributions. -/
theorem tensor_l2_sq_exact {X : Type*} [Fintype X]
    (p q : X → ℝ) (n : ℕ) :
    (∑ y : Fin n → X, ((∏ i : Fin n, p (y i)) - (∏ i : Fin n, q (y i))) ^ 2) =
    (∑ x : X, p x * p x) ^ n + (∑ x : X, q x * q x) ^ n -
      2 * (∑ x : X, p x * q x) ^ n := by
  have hexp :
      ∀ y : Fin n → X,
        ((∏ i : Fin n, p (y i)) - (∏ i : Fin n, q (y i))) ^ 2 =
          (∏ i : Fin n, p (y i)) * (∏ i : Fin n, p (y i)) +
          (∏ i : Fin n, q (y i)) * (∏ i : Fin n, q (y i)) -
          2 * ((∏ i : Fin n, p (y i)) * (∏ i : Fin n, q (y i))) := fun y => by ring
  simp_rw [hexp]
  rw [Finset.sum_sub_distrib, Finset.sum_add_distrib, ← Finset.mul_sum]
  rw [tensor_collision_exact p p n, tensor_collision_exact q q n, tensor_collision_exact p q n]

/-- Exact relation between the sum of pointwise maxima and binary Bayes error $P_e$. -/
theorem sibson_infty_from_pe {X : Type*} (s : Finset X)
    (p q : X → ℝ) (hp : (∑ x ∈ s, p x) = 1)
    (hq : (∑ x ∈ s, q x) = 1) :
    (∑ x ∈ s, max (p x) (q x)) =
    2 * (1 - (∑ x ∈ s, min (p x) (q x)) / 2) := by
  have hsum :
      (∑ x ∈ s, max (p x) (q x)) + (∑ x ∈ s, min (p x) (q x)) =
        (∑ x ∈ s, p x) + (∑ x ∈ s, q x) := by
    rw [← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl (fun x _ => ?_)
    exact max_add_min (p x) (q x)
  linarith

/-- Pointwise multi-tag MAP error union bound over ordered tag pairs `t < u`. -/
theorem multitag_min_union_bound {T : Type*} [LinearOrder T]
    (s : Finset T) (p : T → ℝ) (h : ∀ t ∈ s, 0 ≤ p t)
    (m : T) (hm : m ∈ s) (hmax : ∀ t ∈ s, p t ≤ p m) :
    (∑ t ∈ s, p t) - p m ≤
      ∑ t ∈ s, ∑ u ∈ s with t < u, min (p t) (p u) := by
  have h1 : (∑ t ∈ s, p t) - p m = ∑ t ∈ s.erase m, p t := by
    rw [← Finset.add_sum_erase s p hm]
    ring
  rw [h1]
  have hsplit :
      (∑ t ∈ s.erase m, p t) =
        (∑ t ∈ s with t < m, p t) + (∑ u ∈ s with m < u, p u) := by
    have hdisj : Disjoint (s.filter (fun t => t < m)) (s.filter (fun u => m < u)) := by
      rw [Finset.disjoint_filter]
      intro x _ hlt hgt
      exact lt_asymm hlt hgt
    have hunion :
        s.erase m = (s.filter (fun t => t < m)) ∪ (s.filter (fun u => m < u)) := by
      ext x
      simp only [Finset.mem_erase, Finset.mem_union, Finset.mem_filter]
      constructor
      · rintro ⟨hne, hx⟩
        rcases lt_or_gt_of_ne hne with hlt | hgt
        · exact Or.inl ⟨hx, hlt⟩
        · exact Or.inr ⟨hx, hgt⟩
      · rintro (⟨hx, hlt⟩ | ⟨hx, hgt⟩)
        · exact ⟨ne_of_lt hlt, hx⟩
        · exact ⟨ne_of_gt hgt, hx⟩
    rw [hunion, Finset.sum_union hdisj]
  rw [hsplit]
  have hpart1 :
      (∑ t ∈ s with t < m, p t) ≤
        ∑ t ∈ s.erase m, ∑ u ∈ s with t < u, min (p t) (p u) := by
    calc
      (∑ t ∈ s with t < m, p t)
          = ∑ t ∈ s with t < m, min (p t) (p m) := by
              refine Finset.sum_congr rfl (fun t ht => ?_)
              exact (min_eq_left (hmax t (Finset.mem_filter.mp ht).1)).symm
      _ ≤ ∑ t ∈ s with t < m, ∑ u ∈ s with t < u, min (p t) (p u) := by
              refine Finset.sum_le_sum (fun t ht => ?_)
              have hmem : m ∈ s.filter (fun u => t < u) :=
                Finset.mem_filter.mpr ⟨hm, (Finset.mem_filter.mp ht).2⟩
              exact Finset.single_le_sum
                (fun u hu => le_min (h t (Finset.mem_filter.mp ht).1)
                  (h u (Finset.mem_filter.mp hu).1)) hmem
      _ ≤ ∑ t ∈ s.erase m, ∑ u ∈ s with t < u, min (p t) (p u) := by
              refine Finset.sum_le_sum_of_subset_of_nonneg ?_ ?_
              · intro t ht
                have ht' := Finset.mem_filter.mp ht
                exact Finset.mem_erase.mpr ⟨ne_of_lt ht'.2, ht'.1⟩
              · intro t ht _
                exact Finset.sum_nonneg (fun u hu =>
                  le_min (h t (Finset.mem_of_mem_erase ht))
                    (h u (Finset.mem_filter.mp hu).1))
  have hpart2 :
      (∑ u ∈ s with m < u, p u) =
        ∑ u ∈ s with m < u, min (p m) (p u) := by
    refine Finset.sum_congr rfl (fun u hu => ?_)
    exact (min_eq_right (hmax u (Finset.mem_filter.mp hu).1)).symm
  have hrhs :
      (∑ t ∈ s, ∑ u ∈ s with t < u, min (p t) (p u)) =
        (∑ u ∈ s with m < u, min (p m) (p u)) +
          ∑ t ∈ s.erase m, ∑ u ∈ s with t < u, min (p t) (p u) := by
    exact (Finset.add_sum_erase s
      (fun t => ∑ u ∈ s with t < u, min (p t) (p u)) hm).symm
  linarith

/-- Full $n$-sample multi-tag Bayes error bound via pairwise Bhattacharyya coefficients
(Theorem 20.4). -/
theorem multitag_bhattacharyya_tensor_bound
    {T X : Type*} [LinearOrder T] [Fintype X]
    (s : Finset T) (hs : s.Nonempty)
    (p : T → X → ℝ) (hp : ∀ t ∈ s, ∀ x, 0 ≤ p t x) (n : ℕ) :
    (∑ y : Fin n → X,
      ((∑ t ∈ s, ∏ i : Fin n, p t (y i)) -
        s.sup' hs (fun t => ∏ i : Fin n, p t (y i)))) ≤
    ∑ t ∈ s, ∑ u ∈ s with t < u, (∑ x : X, Real.sqrt (p t x * p u x)) ^ n := by
  have hpt :
      ∀ y : Fin n → X,
        ((∑ t ∈ s, ∏ i : Fin n, p t (y i)) -
          s.sup' hs (fun t => ∏ i : Fin n, p t (y i))) ≤
        ∑ t ∈ s, ∑ u ∈ s with t < u,
          Real.sqrt ((∏ i : Fin n, p t (y i)) * (∏ i : Fin n, p u (y i))) := by
    intro y
    let f : T → ℝ := fun t => ∏ i : Fin n, p t (y i)
    have hf : ∀ t ∈ s, 0 ≤ f t := fun t ht =>
      Finset.prod_nonneg (fun i _ => hp t ht (y i))
    obtain ⟨m, hm, hmeq⟩ := Finset.exists_mem_eq_sup' hs f
    have hmax : ∀ t ∈ s, f t ≤ f m := by
      intro t ht
      rw [← hmeq]
      exact Finset.le_sup' f ht
    calc
      (∑ t ∈ s, f t) - s.sup' hs f
          = (∑ t ∈ s, f t) - f m := by rw [hmeq]
      _ ≤ ∑ t ∈ s, ∑ u ∈ s with t < u, min (f t) (f u) :=
            multitag_min_union_bound s f hf m hm hmax
      _ ≤ ∑ t ∈ s, ∑ u ∈ s with t < u, Real.sqrt (f t * f u) := by
            refine Finset.sum_le_sum (fun t ht => Finset.sum_le_sum (fun u hu => ?_))
            have hu' := (Finset.mem_filter.mp hu).1
            have hft := hf t ht
            have hfu := hf u hu'
            have hmin_sq : (min (f t) (f u)) ^ 2 ≤ f t * f u := by
              rcases le_total (f t) (f u) with hle | hle
              · rw [min_eq_left hle, sq]
                exact mul_le_mul_of_nonneg_left hle hft
              · rw [min_eq_right hle, sq]
                exact mul_le_mul_of_nonneg_right hle hfu
            calc
              min (f t) (f u)
                  = Real.sqrt ((min (f t) (f u)) ^ 2) :=
                      (Real.sqrt_sq (le_min hft hfu)).symm
              _ ≤ Real.sqrt (f t * f u) := Real.sqrt_le_sqrt hmin_sq
  calc
    (∑ y : Fin n → X,
      ((∑ t ∈ s, ∏ i : Fin n, p t (y i)) -
        s.sup' hs (fun t => ∏ i : Fin n, p t (y i))))
        ≤ ∑ y : Fin n → X, ∑ t ∈ s, ∑ u ∈ s with t < u,
            Real.sqrt ((∏ i : Fin n, p t (y i)) * (∏ i : Fin n, p u (y i))) :=
          Finset.sum_le_sum (fun y _ => hpt y)
    _ = ∑ t ∈ s, ∑ y : Fin n → X, ∑ u ∈ s with t < u,
            Real.sqrt ((∏ i : Fin n, p t (y i)) * (∏ i : Fin n, p u (y i))) :=
          Finset.sum_comm
    _ = ∑ t ∈ s, ∑ u ∈ s with t < u, ∑ y : Fin n → X,
            Real.sqrt ((∏ i : Fin n, p t (y i)) * (∏ i : Fin n, p u (y i))) := by
          refine Finset.sum_congr rfl (fun t _ => Finset.sum_comm)
    _ = ∑ t ∈ s, ∑ u ∈ s with t < u, (∑ x : X, Real.sqrt (p t x * p u x)) ^ n := by
          refine Finset.sum_congr rfl (fun t ht => Finset.sum_congr rfl (fun u hu => ?_))
          exact sibson_half_tensor_exact (p t) (p u)
            (hp t ht) (hp u (Finset.mem_filter.mp hu).1) n

end Neo.T20
