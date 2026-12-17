module

public import Neo.Geometry.Discoverability
public import Neo.Geometry.Interactions
public import Mathlib.Algebra.BigOperators.Ring.Finset

/-!
# Adaptive coordinate reads, exact prediction and expected cost

Repeated reads count. A randomized algorithm is a finite distribution over
deterministic trees, independent of the uniformly sampled input.
-/

@[expose] public section

namespace Neo.Geometry.Tree
open Finset Interactions
variable {I J : Type}

def reads (x : I → Bool) : Tree I → List I
  | .done _ => []
  | .ask i l r => i :: (if x i then reads x r else reads x l)

theorem reads_length (x : I → Bool) (t : Tree I) : (t.reads x).length = t.cost x := by
  induction t with
  | done => rfl
  | ask i l r hl hr => cases h : x i <;> simp [reads,cost,h,hl,hr]

theorem unchanged (t : Tree I) (x y : I → Bool)
    (h : ∀ i ∈ t.reads x, y i = x i) :
    t.reads y = t.reads x ∧ t.run y = t.run x := by
  induction t with
  | done => exact ⟨rfl,rfl⟩
  | ask i l r hl hr =>
    simp only [reads,List.forall_mem_cons] at h
    simp only [reads,run,h.1]
    cases hx : x i
    · simp [hx] at h
      simp [(hl h.2).1,(hl h.2).2]
    · simp [hx] at h
      simp [(hr h.2).1,(hr h.2).2]

variable [DecidableEq I]

theorem supported_tree (s : Finset I) (f : (I → Bool) → Bool) (h : Supported s f) :
    ∃ t : Tree I, ∀ x, t.run x = f x ∧ t.cost x = s.card := by
  induction s using Finset.induction_on generalizing f with
  | empty =>
    refine ⟨.done (f (fun _ => false)), fun x => ⟨?_,rfl⟩⟩
    exact h _ _ (by simp)
  | @insert i s hi ih =>
    let set (b : Bool) (x : I → Bool) (j : I) := if j = i then b else x j
    have rest (b : Bool) : Supported s (f ∘ set b) := by
      intro x y he
      apply h
      intro j hj
      by_cases hji : j = i
      · simp [set,hji]
      · simp [set,hji,he _ ((mem_insert.mp hj).resolve_left hji)]
    obtain ⟨l,hl⟩ := ih _ (rest false)
    obtain ⟨r,hr⟩ := ih _ (rest true)
    refine ⟨.ask i l r, fun x => ?_⟩
    have eq : set (x i) x = x := by
      funext j
      by_cases he : j = i <;> simp [set,he]
    cases hx : x i <;> rw [hx] at eq <;>
      simp [run,cost,hx,hi,(hl x).1,(hl x).2,(hr x).1,(hr x).2,eq]

variable [Fintype I]

theorem read_all (f : (I → Bool) → Bool) :
    ∃ t : Tree I, ∀ x, t.run x = f x ∧ t.cost x = Fintype.card I := by
  simpa only [card_univ] using supported_tree univ f
    (fun x y h => congrArg f (funext fun i => h i (mem_univ i)))

theorem necessary (f : (I → Bool) → Bool) (t : Tree I) (h : ∀ x, t.run x = f x)
    (x : I → Bool) (all : ∀ i, f (Interactions.flip i x) ≠ f x) :
    Fintype.card I ≤ t.cost x := by
  have cover : (t.reads x).toFinset = univ := by
    apply eq_univ_of_forall
    intro i
    rw [List.mem_toFinset]
    by_contra hi
    have hs := (t.unchanged x (Interactions.flip i x)
      (fun j hj => flip_away (by rintro rfl; contradiction) x)).2
    rw [h,h] at hs
    exact all i hs
  simpa [cover,reads_length] using (t.reads x).toFinset_card_le

variable [Fintype J] (idx : J ↪ I)

omit [Fintype I] in
theorem missing (l : List I) (h : l.length < Fintype.card J) : ∃ j, idx j ∉ l := by
  by_contra! all
  have le := card_le_card_of_injOn (s := (univ : Finset J)) (t := l.toFinset) idx
    (fun j _ => List.mem_toFinset.mpr (all j)) idx.injective.injOn
  rw [card_univ] at le
  exact h.not_ge (le.trans l.toFinset_card_le)

/-- The choice depends only on the recorded path. Two inputs in a pair therefore
choose the very same unqueried coordinate. -/
noncomputable def move (l : List I) (x : I → Bool) : I → Bool :=
  if h : l.length < Fintype.card J then
    Interactions.flip (idx (missing idx _ h).choose) x else x

noncomputable def partner (t : Tree I) (x : I → Bool) := move idx (t.reads x) x

omit [Fintype I] in
theorem partner_same (t : Tree I) (x : I → Bool) :
    t.reads (partner idx t x) = t.reads x ∧ t.run (partner idx t x) = t.run x := by
  apply t.unchanged
  intro i hi
  unfold partner move
  split
  next h =>
    apply flip_away
    intro he
    exact (missing idx _ h).choose_spec (he ▸ hi)
  next => rfl

omit [Fintype I] in
theorem partner_involutive (t : Tree I) : Function.Involutive (partner idx t) := by
  intro x
  rw [partner, (partner_same idx t x).1]
  unfold partner move
  split
  · exact flip_twice _ x
  · rfl

variable (f : (I → Bool) → Bool)
    (opp : ∀ j x, f (Interactions.flip (idx j) x) = !f x)

include opp in
theorem hard_budget (t : Tree I) (budget : ∀ x, t.cost x < Fintype.card J) :
    2 * correct f (fun x => t.run x) = Fintype.card (I → Bool) := by
  apply pair_half (partner_involutive idx t).toPerm f _ _ (fun x => (partner_same idx t x).2)
  intro x
  change f (partner idx t x) = _
  rw [partner,move,dite_eq_left (by rw [reads_length]; exact budget x)]
  exact opp _ _

/-- Counts over the entire input cube. -/
def hits (t : Tree I) (label : (I → Bool) → Bool) := correct label (fun x => t.run x)
def work (t : Tree I) := ∑ x, t.cost x

include opp in
/-- With n sensitive coordinates, mean cost is at least n times twice the
advantage over chance. The statement has been multiplied through by the cube size. -/
theorem cost_accuracy (t : Tree I) :
    Fintype.card J * (2 * t.hits f) ≤
      Fintype.card J * Fintype.card (I → Bool) + t.work := by
  let e := (partner_involutive idx t).toPerm
  let H := fun x => hit (f x) (t.run x)
  let n := Fintype.card J
  have row (x : I → Bool) : n * (H x + H (e x)) ≤ n + t.cost x := by
    by_cases h : (t.reads x).length < Fintype.card J
    · have p : f (e x) = !f x := by
        change f (partner idx t x) = _
        rw [partner,move,dite_eq_left h]
        exact opp _ _
      have s : t.run (e x) = t.run x := (partner_same idx t x).2
      have eq : H x + H (e x) = 1 := by
        simp only [H,p,s]
        cases f x <;> cases t.run x <;> decide
      rw [eq,Nat.mul_one]
      exact Nat.le_add_right _ _
    · have le : n ≤ t.cost x := by rw [← reads_length]; exact Nat.le_of_not_lt h
      have two : H x + H (e x) ≤ 2 := by unfold H hit; split <;> split <;> decide
      exact (Nat.mul_le_mul_left n two).trans (by omega)
  have total := sum_le_sum (s := univ) (fun x _ => row x)
  rw [← mul_sum, sum_add_distrib, Equiv.sum_comp e H, ← Nat.two_mul,
    sum_add_distrib, sum_const,card_univ] at total
  simpa [n,H,hits,work,correct,Nat.mul_comm] using total

include opp in
/-- The same inequality holds after averaging trees using any independent
finite random seed, represented here by natural weights. -/
theorem randomized {R : Type*} [Fintype R] (w : R → ℕ) (trees : R → Tree I) :
    Fintype.card J * (2 * ∑ r, w r * (trees r).hits f) ≤
      Fintype.card J * Fintype.card (I → Bool) * (∑ r, w r) +
        ∑ r, w r * (trees r).work := by
  rw [mul_sum,mul_sum,mul_sum,← sum_add_distrib]
  apply sum_le_sum
  intro r _
  have h := Nat.mul_le_mul_left (w r) (cost_accuracy idx f opp (trees r))
  rw [Nat.mul_add] at h
  simpa only [Nat.mul_assoc,Nat.mul_left_comm,Nat.mul_comm] using h

theorem parity_exact (t : Tree I) (h : ∀ x, t.run x = parity x) (x : I → Bool) :
    Fintype.card I ≤ t.cost x :=
  necessary parity t h x fun i => by simp [parity_flip]

theorem parity_half (t : Tree I) (budget : ∀ x, t.cost x < Fintype.card I) :
    2 * t.hits parity = Fintype.card (I → Bool) :=
  hard_budget (Function.Embedding.refl I) parity parity_flip t budget

theorem mixed_budget (t : Tree (I ⊕ Bool)) (budget : ∀ x, t.cost x < Fintype.card I) :
    2 * t.hits mixed = Fintype.card (I ⊕ Bool → Bool) :=
  hard_budget (⟨Sum.inl,Sum.inl_injective⟩ : I ↪ I ⊕ Bool) mixed mixed_flip t budget

/-- For positive dimension, mix an exact scan with a zero-read constant answer.
Any nonnegative integer pair of mixture weights gives equality in the bound. -/
theorem parity_sharp [Nonempty I] (a b : ℕ) :
    ∃ t : Tree I, (∀ x, t.run x = parity x ∧ t.cost x = Fintype.card I) ∧
      Fintype.card I * (2 * (a * t.hits parity + b * (done false : Tree I).hits parity)) =
        Fintype.card I * Fintype.card (I → Bool) * (a + b) + a * t.work ∧
      t.work = Fintype.card (I → Bool) * Fintype.card I ∧
      (done false : Tree I).work = 0 := by
  obtain ⟨t,ht⟩ := read_all (parity (I := I))
  have score : t.hits parity = Fintype.card (I → Bool) := by
    simp [hits,correct,hit,fun x => (ht x).1]
  have cost : t.work = Fintype.card (I → Bool) * Fintype.card I := by
    simp [work,fun x => (ht x).2]
  have half := parity_half (done false : Tree I) (fun _ => Fintype.card_pos)
  refine ⟨t,ht,?_,cost,by simp [work,Tree.cost]⟩
  rw [Nat.mul_add 2, Nat.mul_left_comm 2 b, half, score, cost, Nat.two_mul]
  simp only [Nat.mul_add]
  ac_rfl

end Neo.Geometry.Tree
