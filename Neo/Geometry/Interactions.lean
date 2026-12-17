module

public import Neo.Geometry.Accuracy
public import Mathlib.Data.Finset.Fold
public import Mathlib.Data.Fintype.Pi
public import Mathlib.Data.Fintype.Sum
public import Mathlib.Logic.Equiv.Prod

/-!
# Higher-order dependence on a uniform Boolean cube

The distinction between arbitrary predictors on a fixed subset and adaptive
observations is made explicit. The latter are studied in the query module.
-/

@[expose] public section

namespace Neo.Geometry.Interactions
open Finset

variable {I X Y : Type*}

/-- Agreement on the specified coordinates determines the observation. -/
def Supported (s : Finset I) (g : (I → Bool) → Y) : Prop :=
  ∀ x y, (∀ i ∈ s, x i = y i) → g x = g y

def hit (a b : Bool) : ℕ := if a = b then 1 else 0

def correct [Fintype X] (f g : X → Bool) : ℕ := ∑ x, hit (f x) (g x)

/-- Pairing lemma. Exactly one prediction in each pair is correct. -/
theorem pair_half [Fintype X] (e : Equiv.Perm X) (f g : X → Bool)
    (opp : ∀ x, f (e x) = !f x) (same : ∀ x, g (e x) = g x) :
    2 * correct f g = Fintype.card X := by
  let H := fun x => hit (f x) (g x)
  have pair (x : X) : H x + H (e x) = 1 := by
    simp only [H,opp,same]
    cases f x <;> cases g x <;> decide
  calc
    _ = (∑ x, H x) + ∑ x, H (e x) := by rw [Equiv.sum_comp e H, Nat.two_mul]; rfl
    _ = _ := by rw [← sum_add_distrib]; simp [pair]

variable [DecidableEq I]

def flip (i : I) (x : I → Bool) : I → Bool := fun j => if j = i then !x j else x j

@[simp] theorem flip_here (i : I) (x : I → Bool) : flip i x i = !x i := by simp [flip]

theorem flip_away {i j : I} (h : j ≠ i) (x : I → Bool) : flip i x j = x j := by
  simp [flip,h]

theorem flip_twice (i : I) : Function.Involutive (flip i) := by
  intro x
  funext j
  by_cases h : j = i <;> simp [flip,h]

theorem ignore {s : Finset I} {g : (I → Bool) → Y} (h : Supported s g)
    {i : I} (hi : i ∉ s) (x : I → Bool) : g (flip i x) = g x :=
  h _ _ fun j hj => flip_away (by rintro rfl; contradiction) x

local instance : Std.Commutative Bool.xor := ⟨Bool.xor_comm⟩

variable [Fintype I]

def parity (x : I → Bool) : Bool := univ.fold Bool.xor false x

theorem parity_flip (i : I) (x : I → Bool) : parity (flip i x) = !parity x := by
  have expand (y : I → Bool) :
      parity y = xor (y i) ((univ.erase i).fold Bool.xor false y) := by
    rw [← fold_insert (op := Bool.xor) (f := y) (b := false) (notMem_erase i univ), insert_erase (mem_univ i)]
    rfl
  have rest : (univ.erase i).fold Bool.xor false (flip i x) =
      (univ.erase i).fold Bool.xor false x :=
    fold_congr fun _ hj => flip_away (mem_erase.mp hj).1 x
  rw [expand,expand,rest,flip_here]
  simp

/-- All predictors on any proper subset attain exactly chance accuracy. -/
theorem proper_half {s : Finset I} (hs : s ≠ univ) (g : (I → Bool) → Bool)
    (hg : Supported s g) : 2 * correct parity g = Fintype.card (I → Bool) := by
  obtain ⟨i, hi⟩ : ∃ i, i ∉ s := by
    by_contra! h
    exact hs (eq_univ_of_forall h)
  exact pair_half (flip_twice i).toPerm parity g (parity_flip i) (ignore hg hi)

/-- Condition on any event determined by the other bits. The two counts agree
even on empty events, for which a conditional probability is undefined. -/
theorem conditional_balance (i : I) (P : (I → Bool) → Prop) [DecidablePred P]
    (h : ∀ x, P (flip i x) ↔ P x) :
    Fintype.card {x // P x ∧ parity x = true} =
    Fintype.card {x // P x ∧ parity x = false} := by
  apply Fintype.card_congr
  apply (flip_twice i).toPerm.subtypeEquiv
  intro x
  change _ ↔ P (flip i x) ∧ parity (flip i x) = false
  simp [h,parity_flip]

/-- A function unchanged by all individual flips is constant. -/
theorem constant_of_flips (g : (I → Bool) → Y) (h : ∀ i x, g (flip i x) = g x)
    (x y : I → Bool) : g x = g y := by
  let patch (s : Finset I) := fun j => if j ∈ s then y j else x j
  have hp (s : Finset I) : g (patch s) = g x := by
    induction s using Finset.induction_on with
    | empty => simp [patch]
    | @insert i s hi ih =>
      by_cases he : y i = x i
      · have eq : patch (insert i s) = patch s := by
          funext j
          by_cases hj : j = i <;> simp [patch,hj,he]
        rw [eq,ih]
      · have eq : patch (insert i s) = flip i (patch s) := by
          funext j
          by_cases hj : j = i
          · simpa [patch,hj,hi] using Bool.eq_not_iff.mpr he
          · simp [flip,patch,hj]
        rw [eq,h,ih]
  simpa [patch] using (hp univ).symm

/-- Maximal dependence on the last bit observed forces parity up to complement. -/
theorem flip_characterization (f : (I → Bool) → Bool) :
    (∀ i x, f (flip i x) = !f x) ↔ ∃ b, ∀ x, f x = xor (parity x) b := by
  constructor
  · intro h
    let d := fun x => xor (parity x) (f x)
    have hd : ∀ i x, d (flip i x) = d x := by simp [d,parity_flip,h]
    refine ⟨d (fun _ => false), fun x => ?_⟩
    rw [← constant_of_flips d hd x (fun _ => false)]
    simp [d]
  · rintro ⟨b,h⟩ i x
    simp [h,parity_flip]

/-- Predict as if the unread bit were false. The two scores on each edge
sum to at least one, with equality precisely on edges where f changes. -/
theorem only_parity (f : (I → Bool) → Bool) :
    (∀ (s : Finset I), s ≠ univ → ∀ g : (I → Bool) → Bool, Supported s g →
      2 * correct f g ≤ Fintype.card (I → Bool)) ↔
    ∃ b, ∀ x, f x = xor (parity x) b := by
  rw [← flip_characterization]
  constructor
  · intro bound i
    let g := fun x : I → Bool => f (fun j => if j = i then false else x j)
    have hg : Supported (univ.erase i) g := by
      intro x y h
      apply congrArg f
      funext j
      by_cases hj : j = i
      · simp [hj]
      · simp [hj, h j (mem_erase.mpr ⟨hj,mem_univ j⟩)]
    have hs : univ.erase i ≠ univ := by
      intro he
      exact notMem_erase i univ (he.symm ▸ mem_univ i)
    have le := bound _ hs g hg
    let H := fun x => hit (f x) (g x)
    let e := (flip_twice i).toPerm
    have same (x) : g (e x) = g x := ignore hg (notMem_erase i univ) x
    have ok (x : I → Bool) (hx : x i = false) : H x = 1 := by
      have h : (fun j => if j = i then false else x j) = x := by
        funext j
        by_cases hj : j = i <;> simp [hj,hx]
      unfold H g
      rw [h]
      simp [hit]
    have pair (x) (_ : x ∈ univ) : 1 ≤ H x + H (e x) := by
      cases hx : x i with
      | false => rw [ok _ hx]; omega
      | true =>
        rw [ok (e x) (show flip i x i = false by simp [hx])]
        omega
    have eq : (∑ _x : I → Bool, 1 : ℕ) = ∑ x, (H x + H (e x)) := by
      apply Nat.le_antisymm (sum_le_sum pair)
      rw [sum_add_distrib, Equiv.sum_comp e H, ← Nat.two_mul]
      simpa [H,correct] using le
    intro x
    have one := (sum_eq_sum_iff_of_le pair).mp eq x (mem_univ x)
    apply Bool.eq_not_iff.mpr
    intro hx
    have he : H (e x) = H x := by
      change hit (f (flip i x)) (g (e x)) = H x
      rw [hx,same]
    rw [he] at one
    omega
  · intro h s hs g hg
    obtain ⟨i,hi⟩ : ∃ i, i ∉ s := by
      by_contra! hall
      exact hs (eq_univ_of_forall hall)
    exact (pair_half (flip_twice i).toPerm f g (h i) (ignore hg hi)).le

/-- The left block supplies parity. The right block supplies a nonlinear term. -/
def leftParity (x : I ⊕ Bool → Bool) : Bool := parity (fun i : I => x (.inl i))

def mixed (x : I ⊕ Bool → Bool) : Bool :=
  xor (leftParity x) (x (.inr false) && x (.inr true))

omit [DecidableEq I] in
theorem mixed_curvature (a : I → Bool) :
    mixed (Sum.elim a (fun _ => false)) = mixed (Sum.elim a id) ∧
    mixed (Sum.elim a (fun _ => false)) = mixed (Sum.elim a Bool.not) ∧
    mixed (Sum.elim a (fun _ => false)) ≠ mixed (Sum.elim a (fun _ => true)) := by
  change xor (parity a) false = xor (parity a) false ∧
    xor (parity a) false = xor (parity a) false ∧ xor (parity a) false ≠ xor (parity a) true
  cases parity a <;> decide

theorem mixed_flip (i : I) (x : I ⊕ Bool → Bool) :
    mixed (flip (.inl i) x) = !mixed x := by
  have eq : (fun j : I => flip (.inl i) x (.inl j)) =
      flip i (fun j => x (.inl j)) := by funext j; simp [flip]
  unfold mixed leftParity
  rw [eq,parity_flip]
  simp [flip]

/-- Every set of fewer than |I| coordinates misses a parity coordinate. -/
theorem mixed_half {s : Finset (I ⊕ Bool)} (hs : s.card < Fintype.card I)
    (g : (I ⊕ Bool → Bool) → Bool) (hg : Supported s g) :
    2 * correct mixed g = Fintype.card (I ⊕ Bool → Bool) := by
  obtain ⟨i,hi⟩ : ∃ i : I, Sum.inl i ∉ s := by
    by_contra! h
    have bound := card_le_card_of_injOn (s := (univ : Finset I)) (t := s)
      Sum.inl (fun i _ => h i) (fun _ _ _ _ he => Sum.inl.inj he)
    exact hs.not_ge (by simpa using bound)
  exact pair_half (flip_twice (Sum.inl i : I ⊕ Bool)).toPerm mixed g (mixed_flip i) (ignore hg hi)

theorem left_supported : Supported ((univ : Finset I).image (Sum.inl : I → I ⊕ Bool))
    leftParity := by
  intro x y h
  exact fold_congr fun i hi => h _ (mem_image_of_mem _ hi)

/-- Reading exactly the parity block gives three correct guesses per four inputs. -/
theorem mixed_three_fourths :
    correct (mixed (I := I)) leftParity = 3 * Fintype.card (I → Bool) := by
  let e := (Equiv.sumArrowEquivProdArrow I Bool Bool).symm
  let H (x : I ⊕ Bool → Bool) := hit (mixed x) (leftParity x)
  have row (a : I → Bool) : (∑ b : Bool → Bool, H (e (a,b))) = 3 := by
    change (∑ b : Bool → Bool, hit (xor (parity a) (b false && b true)) (parity a)) = 3
    cases parity a <;> decide +kernel
  change (∑ x, H x) = _
  rw [← Equiv.sum_comp e H, Fintype.sum_prod_type]
  simp [row,Nat.mul_comm]

end Neo.Geometry.Interactions
