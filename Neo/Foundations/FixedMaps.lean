import Neo.Probability
import Neo.Canonical
import Neo.Sufficiency

/-!
# T15 · Unconditional Fixed-Map Rigidity, Collision-Gap Bound, and Bijection Barrier
-/

namespace Neo3.T15FixedRigidity

open Finset

variable {G : Type*} [Fintype G]

noncomputable def law (f : G → G) (y : G) : ℚ :=
  Neo.P (fun x : G => f x = y)

def gap (p q : G → ℚ) : ℚ :=
  (∑ y : G, (p y ^ 2 + q y ^ 2)) / 2 -
    (∑ y : G, ((p y + q y) / 2) ^ 2)

/-- Five-way zero-information rigidity: total variation vanishes iff the two maps
are related by a domain permutation. -/
theorem tv_zero_iff_perm_equiv [Nonempty G] (f g : G → G) :
    Neo.Canonical.dist univ (law f) (law g) = 0 ↔
      ∃ e : G ≃ G, ∀ x : G, g x = f (e x) := by
  classical
  constructor
  · intro hdist
    unfold Neo.Canonical.dist at hdist
    have hsum0 : ∑ y ∈ (univ : Finset G), |law f y - law g y| = 0 := by linarith
    have hlaw : ∀ y : G, law f y = law g y := by
      intro y
      have h0 : |law f y - law g y| = 0 :=
        (Finset.sum_eq_zero_iff_of_nonneg (fun _ _ => abs_nonneg _)).mp hsum0 y (mem_univ y)
      exact sub_eq_zero.mp (abs_eq_zero.mp h0)
    have hcard : ∀ y : G, (Neo.fibers f y).card = (Neo.fibers g y).card := by
      intro y
      have h := hlaw y
      unfold law at h
      rw [Neo.P_fibers, Neo.P_fibers] at h
      have hpos : (0 : ℚ) < (Fintype.card G : ℚ) := by exact_mod_cast Fintype.card_pos
      have hq : ((Neo.fibers f y).card : ℚ) = ((Neo.fibers g y).card : ℚ) :=
        (div_left_inj₀ hpos.ne').mp h
      exact_mod_cast hq
    have heq_sub : ∀ y : G, Nonempty ({ x : G // g x = y } ≃ { x : G // f x = y }) := by
      intro y
      apply Fintype.card_eq.mp
      have hg : Fintype.card { x : G // g x = y } = (Neo.fibers g y).card := by
        rw [Fintype.card_subtype]; congr 1
      have hf : Fintype.card { x : G // f x = y } = (Neo.fibers f y).card := by
        rw [Fintype.card_subtype]; congr 1
      rw [hg, hf, hcard y]
    let φ : ∀ y : G, { x : G // g x = y } ≃ { x : G // f x = y } :=
      fun y => Classical.choice (heq_sub y)
    let e : G ≃ G :=
      (Equiv.sigmaFiberEquiv g).symm.trans ((Equiv.sigmaCongrRight φ).trans (Equiv.sigmaFiberEquiv f))
    refine ⟨e, fun x => ?_⟩
    exact ((φ (g x) ⟨x, rfl⟩).2).symm
  · rintro ⟨e, he⟩
    unfold Neo.Canonical.dist
    have hlaw : ∀ y : G, law f y = law g y := by
      intro y
      unfold law
      have hcongr : (fun x : G => g x = y) = (fun x : G => f (e x) = y) := by
        funext x; rw [he x]
      rw [hcongr, Neo.P_comp_equiv e (fun x => f x = y)]
    simp [hlaw]

/-- Bijection / Collision Existence Barrier: positive TV implies at least one tag
has both a concrete collision and a missing output. -/
theorem tv_pos_implies_collision [Nonempty G] (H : Bool → G → G)
    (hv : 0 < Neo.Canonical.dist univ (law (H false)) (law (H true))) :
    ∃ t : Bool, (∃ x y : G, x ≠ y ∧ H t x = H t y) ∧
      (∃ z : G, ∀ x : G, H t x ≠ z) := by
  by_contra h
  push Not at h
  have hinj : ∀ t : Bool, Function.Injective (H t) := by
    intro t
    by_contra hni
    have hns : ¬ Function.Surjective (H t) := fun hs =>
      hni (Finite.injective_iff_surjective.mpr hs)
    unfold Function.Injective at hni
    unfold Function.Surjective at hns
    push Not at hni hns
    obtain ⟨x, y, hxy, hne⟩ := hni
    obtain ⟨z, hz⟩ := hns
    exact (h t ⟨x, y, hne, hxy⟩ z).elim (fun x hx => hz x hx)
  have hbij : ∀ t : Bool, Function.Bijective (H t) := fun t =>
    ⟨hinj t, Finite.injective_iff_surjective.mp (hinj t)⟩
  let e0 : G ≃ G := Equiv.ofBijective (H false) (hbij false)
  let e1 : G ≃ G := Equiv.ofBijective (H true) (hbij true)
  have h0 : Neo.Canonical.dist univ (law (H false)) (law (H true)) = 0 :=
    (tv_zero_iff_perm_equiv (H false) (H true)).mpr
      ⟨e1.trans e0.symm, fun x => (e0.apply_symm_apply (H true x)).symm⟩
  linarith

/-- Collision-gap nonnegativity and zero characterization. -/
theorem collision_gap_nonneg_and_zero_iff (p q : G → ℚ) :
    0 ≤ gap p q ∧ (gap p q = 0 ↔ ∀ y : G, p y = q y) := by
  have hgap : gap p q = ∑ y : G, (p y - q y) ^ 2 / 4 := by
    unfold gap
    rw [Finset.sum_div, ← Finset.sum_sub_distrib]
    refine Finset.sum_congr rfl fun y _ => ?_
    ring
  rw [hgap]
  refine ⟨Finset.sum_nonneg (fun y _ => by positivity), ?_⟩
  rw [Finset.sum_eq_zero_iff_of_nonneg (fun y _ => by positivity)]
  constructor
  · intro h y
    have hy := h y (mem_univ y)
    have hsq : (p y - q y) ^ 2 = 0 := by linarith
    exact sub_eq_zero.mp (sq_eq_zero_iff.mp hsq)
  · intro h y _
    rw [h y]; norm_num

/-- Two-block fiber-balance criterion. -/
theorem two_block_zero_iff_balanced_fibers [DecidableEq G] (F : G → G) (p q : G → ℚ) :
    Neo.Canonical.push univ F p = Neo.Canonical.push univ F q ↔
      ∀ z : G, (∑ x ∈ (univ : Finset G) with F x = z, (p x - q x)) = 0 := by
  simp only [funext_iff, Neo.Canonical.push, Finset.sum_sub_distrib, sub_eq_zero]

end Neo3.T15FixedRigidity
