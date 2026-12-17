module

public import Neo.Geometry.Retention
public import Mathlib.Data.Fintype.BigOperators
public import Mathlib.Data.Finset.Lattice.Fold
public import Mathlib.Algebra.Order.BigOperators.Group.Finset
public import Mathlib.Data.Fintype.Prod

@[expose] public section

namespace Neo.Geometry.Accuracy
open Finset

universe u
variable {X Z W : Type*} {Y : Type u} [Fintype X] [Fintype Y] [Fintype Z]
    [DecidableEq Y] [DecidableEq Z]

/-- Total weight of inputs correctly labeled by d. -/
def score (w : X → ℕ) (f : X → Y) (g : X → Z) (d : Y → Z) : ℕ :=
  ∑ x, if d (f x) = g x then w x else 0

/-- Weight of label z in the fiber over y. -/
def mass (w : X → ℕ) (f : X → Y) (g : X → Z) (y : Y) (z : Z) : ℕ :=
  ∑ x, if f x = y then (if z = g x then w x else 0) else 0

def best (w : X → ℕ) (f : X → Y) (g : X → Z) : ℕ :=
  ∑ y, univ.sup (mass w f g y)

variable (w : X → ℕ) (f : X → Y) (g : X → Z)

omit [Fintype Z] in
theorem split_score (d : Y → Z) :
    score w f g d = ∑ y, mass w f g y (d y) := by
  unfold score mass
  rw [sum_comm (s := (univ : Finset Y))]
  simp

theorem score_le (d : Y → Z) : score w f g d ≤ best w f g := by
  rw [split_score]
  exact sum_le_sum fun y _ => le_sup (f := mass w f g y) (mem_univ (d y))

theorem optimal_iff (d : Y → Z) :
    score w f g d = best w f g ↔ ∀ y, ∀ z, mass w f g y z ≤ mass w f g y (d y) := by
  rw [split_score, best, sum_eq_sum_iff_of_le
    (fun y _ => le_sup (f := mass w f g y) (mem_univ (d y)))]
  constructor
  · intro h y z
    rw [h y (mem_univ y)]
    exact le_sup (f := mass w f g y) (mem_univ z)
  · intro h y _
    exact le_antisymm (le_sup (f := mass w f g y) (mem_univ _))
      (Finset.sup_le fun z _ => h y z)

variable [Nonempty Z]

theorem attainable : ∃ d, score w f g d = best w f g := by
  have pick (y : Y) : ∃ z, univ.sup (mass w f g y) = mass w f g y z := by
    obtain ⟨z, _, hz⟩ := exists_mem_eq_sup univ univ_nonempty (mass w f g y)
    exact ⟨z,hz⟩
  choose d hd using pick
  exact ⟨d, (split_score w f g d).trans (sum_congr rfl fun y _ => (hd y).symm)⟩

theorem full_iff :
    best w f g = ∑ x, w x ↔ ∃ d : Y → Z, ∀ x, w x ≠ 0 → d (f x) = g x := by
  obtain ⟨a,ha⟩ := attainable w f g
  have bound (d : Y → Z) (x : X) (_ : x ∈ univ) :
      (if d (f x) = g x then w x else 0) ≤ w x := by split <;> simp
  constructor
  · intro h
    refine ⟨a, fun x hx => ?_⟩
    have e := (sum_eq_sum_iff_of_le (bound a)).mp (ha.trans h) x (mem_univ x)
    by_contra ne
    exact hx (by simpa [ne] using e.symm)
  · rintro ⟨d,hd⟩
    apply le_antisymm
    · rw [← ha]
      exact sum_le_sum (bound a)
    · refine le_trans ?_ (score_le w f g d)
      apply sum_le_sum
      intro x _
      by_cases h : w x = 0
      · simp [h]
      · simp [hd x h]

theorem uniform_full_iff :
    best (fun _ => 1) f g = Fintype.card X ↔ Recovers f g := by
  simpa [Recovers] using full_iff (fun _ => 1) f g

variable [Fintype W] [DecidableEq W] (t : Y → W)

theorem coarsening_le : best w (t ∘ f) g ≤ best w f g := by
  obtain ⟨d,hd⟩ := attainable w (t ∘ f) g
  rw [← hd]
  exact score_le w f g (d ∘ t)

/-- Each group of merged observations must admit a common optimal label. -/
theorem coarsening_eq_iff :
    best w (t ∘ f) g = best w f g ↔
    ∃ d : W → Z, ∀ y z, mass w f g y z ≤ mass w f g y (d (t y)) := by
  constructor
  · intro e
    obtain ⟨d,hd⟩ := attainable w (t ∘ f) g
    exact ⟨d, (optimal_iff w f g (d ∘ t)).mp (hd.trans e)⟩
  · rintro ⟨d,hd⟩
    apply le_antisymm (coarsening_le w f g t)
    rw [← (optimal_iff w f g (d ∘ t)).mpr hd]
    exact score_le w (t ∘ f) g d

/-- Preserving accuracy for all finite tasks is equivalent to retaining the observation.
It suffices to test the task of predicting the observation itself. -/
theorem all_tasks_iff [Nonempty Y] :
    (∀ (L : Type u) [Fintype L] [DecidableEq L] [Nonempty L] (label : X → L),
      best (fun _ => 1) (t ∘ f) label = best (fun _ => 1) f label) ↔
    Recovers (t ∘ f) f := by
  constructor
  · intro h
    apply (uniform_full_iff _ _).mp
    rw [h Y f]
    exact (uniform_full_iff _ _).mpr ⟨id, fun _ => rfl⟩
  · rintro ⟨r,hr⟩ L _ _ _ label
    apply le_antisymm (coarsening_le _ _ _ _)
    have he : r ∘ (t ∘ f) = f := funext hr
    simpa only [he] using coarsening_le (fun _ => 1) (t ∘ f) label r

/-- Even just yes/no questions about the observation suffice. -/
theorem binary_tasks_iff [Nonempty Y] :
    (∀ label : X → Bool, best (fun _ => 1) (t ∘ f) label =
      best (fun _ => 1) f label) ↔ Recovers (t ∘ f) f := by
  constructor
  · intro h
    apply (recovery_iff _ _).mpr
    intro x y e
    let label := fun a => decide (f x = f a)
    have r : Recovers (t ∘ f) label := by
      apply (uniform_full_iff _ _).mp
      rw [h label]
      exact (uniform_full_iff _ _).mpr ⟨fun z => decide (f x = z), fun _ => rfl⟩
    have eq := (recovery_iff _ _).mp r x y e
    simpa [label] using eq
  · rintro ⟨r,hr⟩ label
    apply le_antisymm (coarsening_le _ _ _ _)
    have he : r ∘ (t ∘ f) = f := funext hr
    simpa only [he] using coarsening_le (fun _ => 1) (t ∘ f) label r

def majority (x : (Bool × Bool) × Bool) : Bool :=
  (x.1.1 && x.1.2) || (x.2 && (x.1.1 || x.1.2))

set_option maxRecDepth 4096 in
theorem majority_counts :
    best (fun _ => 1) id majority = 8 ∧
    best (fun _ => 1) Prod.fst majority = 6 ∧
    best (fun _ => 1) (fun x => x.1.1) majority = 6 ∧
    best (fun _ => 1) (fun _ => false) majority = 4 := by
  decide +kernel

theorem second_counts :
    best (fun _ : (Bool × Bool) × Bool => 1) Prod.fst (fun x => x.1.2) = 8 ∧
    best (fun _ : (Bool × Bool) × Bool => 1) (fun x => x.1.1) (fun x => x.1.2) = 4 := by
  decide +kernel

end Neo.Geometry.Accuracy
