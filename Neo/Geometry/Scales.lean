module

public import Neo.Geometry.Distortion
public import Neo.Geometry.Approximation

/-!
# Single-linkage connectivity at a variable resolution

Distances take natural values. The results concern deterministic
thresholds on one underlying set with points already matched.
-/

@[expose] public section

namespace Neo.Geometry.Scales

open Finset Accuracy
variable {X : Type*}

/-- A finite chain whose every link costs at most r. -/
inductive Chain (d : X → X → ℕ) (r : ℕ) : X → X → Prop where
  | stay (x) : Chain d r x x
  | step {x y} : d x y ≤ r → Chain d r x y
  | join {x y z} : Chain d r x y → Chain d r y z → Chain d r x z

variable {d d' : X → X → ℕ} {x y z : X} {r s : ℕ}

theorem Chain.reverse (p : Chain d r x y) (sym : ∀ a b, d a b = d b a) : Chain d r y x := by
  induction p with
  | stay => exact .stay _
  | step h => exact .step (by rwa [sym])
  | join _ _ left right => exact .join right left

theorem Chain.transport (p : Chain d r x y) (h : ∀ a b, d a b ≤ r → d' a b ≤ s) :
    Chain d' s x y := by
  induction p with
  | stay => exact .stay _
  | step le => exact .step (h _ _ le)
  | join _ _ left right => exact .join left right

theorem Chain.raise (p : Chain d r x y) (h : r ≤ s) : Chain d s x y :=
  p.transport fun _ _ le => le.trans h

theorem reachable (d : X → X → ℕ) (x y : X) : ∃ r, Chain d r x y :=
  ⟨d x y, .step le_rfl⟩

open scoped Classical in
/-- First threshold at which the two points belong to the same component. -/
noncomputable def height (d : X → X → ℕ) (x y : X) : ℕ := Nat.find (reachable d x y)

theorem joined (d : X → X → ℕ) (x y : X) : Chain d (height d x y) x y := by
  classical
  exact Nat.find_spec (reachable d x y)

theorem height_le_iff : height d x y ≤ r ↔ Chain d r x y := by
  classical
  exact ⟨(joined d x y).raise, Nat.find_min' (reachable d x y)⟩

theorem height_le (d : X → X → ℕ) (x y : X) : height d x y ≤ d x y :=
  height_le_iff.mpr (.step le_rfl)

theorem height_zero_iff (sep : ∀ a b, d a b = 0 → a = b) :
    height d x y = 0 ↔ x = y := by
  constructor
  · intro h
    have p := height_le_iff.mp h.le
    clear h
    induction p with
    | stay => rfl
    | step le => exact sep _ _ (Nat.eq_zero_of_le_zero le)
    | join _ _ l k => exact l.trans k
  · rintro rfl
    exact Nat.eq_zero_of_le_zero (height_le_iff.mpr (.stay _))

theorem height_symm (sym : ∀ a b, d a b = d b a) (x y : X) :
    height d x y = height d y x :=
  Nat.le_antisymm (height_le_iff.mpr ((joined _ _ _).reverse sym))
    (height_le_iff.mpr ((joined _ _ _).reverse sym))

theorem strong_triangle (d : X → X → ℕ) (x y z : X) :
    height d x z ≤ max (height d x y) (height d y z) :=
  height_le_iff.mpr (.join ((joined d x y).raise (le_max_left _ _))
    ((joined d y z).raise (le_max_right _ _)))

/-- Any ultrametric dominated by d is dominated by this height. -/
theorem greatest (u : X → X → ℕ) (diag : ∀ a, u a a = 0)
    (tri : ∀ a b c, u a c ≤ max (u a b) (u b c)) (dom : ∀ a b, u a b ≤ d a b)
    (x y : X) : u x y ≤ height d x y := by
  suffices aux : ∀ r x y, Chain d r x y → u x y ≤ r from aux _ _ _ (joined _ _ _)
  intro r a b p
  induction p with
  | stay => rw [diag]; exact Nat.zero_le _
  | step h => exact (dom _ _).trans h
  | join _ _ l k => exact (tri _ _ _).trans (max_le l k)

theorem height_idem (d : X → X → ℕ) : height (height d) = height d := by
  funext x y
  exact Nat.le_antisymm (height_le _ _ _) (greatest _ (fun a =>
    Nat.eq_zero_of_le_zero (height_le_iff.mpr (.stay a))) (strong_triangle d)
    (fun _ _ => le_rfl) x y)

/-- A uniform increase by at most ε in link costs raises merge heights by at most ε. -/
theorem stable (ε : ℕ) (h : ∀ a b, d' a b ≤ d a b + ε) (x y : X) :
    height d' x y ≤ height d x y + ε :=
  height_le_iff.mpr ((joined d x y).transport fun a b le =>
    (h a b).trans (Nat.add_le_add_right le ε))

/-- In a full word space, all points are connected already at scale one. -/
theorem hamming_collapse {I A : Type*} [Fintype I] [DecidableEq A]
    (x y : I → A) (hne : x ≠ y) : height hammingDist x y = 1 := by
  have up : height hammingDist x y ≤ 1 := by
    apply height_le_iff.mpr
    clear hne
    induction n : hammingDist x y generalizing x with
    | zero =>
      rw [eq_of_hammingDist_eq_zero n]
      exact .stay _
    | succ k ih =>
      obtain ⟨v,hx,hy⟩ := Distortion.step (hammingDist_ne_zero.mp
        (show hammingDist x y ≠ 0 by omega))
      exact .join (.step hx.le) (ih v (by omega))
  have nz : height hammingDist x y ≠ 0 :=
    fun e => hne ((height_zero_iff (fun _ _ => eq_of_hammingDist_eq_zero)).mp e)
  omega

/-- What a single-linkage observer sees at threshold r. -/
def component (d : X → X → ℕ) (r : ℕ) (x : X) : Set X := {y | Chain d r x y}

theorem component_eq (sym : ∀ a b, d a b = d b a) :
    component d r x = component d r y ↔ Chain d r x y := by
  constructor
  · intro he
    have hy : y ∈ component d r y := .stay _
    rw [← he] at hy
    exact hy
  · intro h
    ext a
    exact ⟨fun p => .join (h.reverse sym) p, fun p => .join h p⟩

theorem nested (sym : ∀ a b, d a b = d b a) (hrs : r ≤ s) :
    Recovers (component d r) (component d s) := by
  rw [recovery_iff]
  intro a b e
  exact (component_eq sym).mpr (((component_eq sym).mp e).raise hrs)

variable [Fintype X] [DecidableEq X]

/-- Under uniform sampling exactly one input per occupied label can be
reconstructed. This applies to any observation, including component labels. -/
theorem count_classes {Y : Type*} [Fintype Y] [DecidableEq Y] (obs : X → Y) :
    best (fun _ => 1) obs id = (univ.image obs).card := by
  have cell (y : Y) (x : X) :
      mass (fun _ => 1) obs id y x = if obs x = y then 1 else 0 := by
    unfold mass
    rw [sum_eq_single_of_mem x (mem_univ _)]
    · simp
    · intro b _ hb
      simp [Ne.symm hb]
  have row (y : Y) :
      univ.sup (mass (fun _ => 1) obs id y) = if y ∈ univ.image obs then 1 else 0 := by
    by_cases hy : y ∈ univ.image obs
    · rw [ite_eq_left hy]
      obtain ⟨x, hx, rfl⟩ := mem_image.mp hy
      refine le_antisymm (Finset.sup_le fun a _ => by rw [cell]; split <;> decide) ?_
      exact le_trans (by simp [cell]) (le_sup (f := mass (fun _ => 1) obs id (obs x)) hx)
    · rw [ite_eq_right hy]
      apply Nat.eq_zero_of_le_zero
      apply Finset.sup_le
      intro a ha
      have hne : obs a ≠ y := fun he => hy (mem_image.mpr ⟨a,ha,he⟩)
      simp [cell,hne]
  unfold best
  simp_rw [row]
  rw [sum_boole]
  simp

open scoped Classical in
omit [DecidableEq X] in
theorem score_compares {Y : Type*} [Fintype Y] [DecidableEq Y] [Nonempty Y]
    (w : X → ℕ) (g : X → Y) (sym : ∀ a b, d a b = d b a)
    (sym' : ∀ a b, d' a b = d' b a) (h : ∀ a b, d a b ≤ r → d' a b ≤ s) :
    best w (component d' s) g ≤ best w (component d r) g := by
  have recov : Recovers (component d r) (component d' s) := by
    rw [recovery_iff]
    exact fun _ _ e => (component_eq sym').mpr (((component_eq sym).mp e).transport h)
  obtain ⟨t,ht⟩ := recov
  have he : t ∘ component d r = component d' s := funext ht
  rw [← he]
  exact coarsening_le w _ g t

open scoped Classical in
omit [DecidableEq X] in
theorem score_decreases {Y : Type*} [Fintype Y] [DecidableEq Y] [Nonempty Y]
    (w : X → ℕ) (g : X → Y) (sym : ∀ a b, d a b = d b a) (hrs : r ≤ s) :
    best w (component d s) g ≤ best w (component d r) g :=
  score_compares w g sym sym fun _ _ le => le.trans hrs

open scoped Classical in
/-- Full-cube single linkage loses all point labels simultaneously at scale one. -/
theorem cube_profile (I : Type*) [Fintype I] [DecidableEq I] (r : ℕ) :
    best (fun _ : I → Bool => 1) (component hammingDist r) id =
      if r = 0 then 2 ^ Fintype.card I else 1 := by
  rw [count_classes]
  split
  next h =>
    subst r
    have inj : Function.Injective (component (X := I → Bool) hammingDist 0) := by
      intro x y he
      have le := height_le_iff.mpr ((component_eq hammingDist_comm).mp he)
      exact (height_zero_iff (fun _ _ => eq_of_hammingDist_eq_zero)).mp
        (Nat.eq_zero_of_le_zero le)
    rw [card_image_iff.mpr inj.injOn,card_univ,Fintype.card_fun,Fintype.card_bool]
  next h =>
    let a := fun _ : I => false
    have eq (x : I → Bool) : component hammingDist r x = component hammingDist r a := by
      by_cases hx : x = a
      · rw [hx]
      · apply (component_eq hammingDist_comm).mpr
        rw [← height_le_iff, hamming_collapse x a hx]
        omega
    apply card_eq_one.mpr
    refine ⟨component hammingDist r a, ?_⟩
    ext u
    rw [mem_image,mem_singleton]
    constructor
    · rintro ⟨x,_,rfl⟩
      exact eq x
    · rintro rfl
      exact ⟨a,mem_univ _,rfl⟩

end Neo.Geometry.Scales
