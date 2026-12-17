module

public import Neo.Geometry.Queries
public import Neo.Geometry.Formulas

/-!
# The same nonlinear task in two coordinate systems

For the target parity(x) XOR (u AND v), there are precisely three optimal
accuracies as the hard query limit varies. A reversible change of coordinates
places the target in one visible bit. Producing that bit still has a cost.
-/

@[expose] public section

namespace Neo.Geometry.Reencoding
open Finset Interactions

variable {I : Type}

/-- The triangle inequality for classification errors, written as a bound on hits. -/
theorem overlap {X : Type*} [Fintype X] (f g h : X → Bool) :
    correct f g + correct f h ≤ Fintype.card X + correct g h := by
  have one (x : X) : hit (f x) (g x) + hit (f x) (h x) ≤ 1 + hit (g x) (h x) := by
    cases f x <;> cases g x <;> cases h x <;> decide
  have sum := sum_le_sum (s := univ) fun x _ => one x
  simpa [correct,sum_add_distrib] using sum

variable [Fintype I] [DecidableEq I]

/-- This label changes on every edge. It agrees with mixed except at u = v = false. -/
def comparison (x : I ⊕ Bool → Bool) : Bool :=
  xor (leftParity x) (!(xor (x (.inr false)) (x (.inr true))))

theorem comparison_flip (j : I ⊕ Bool) (x : I ⊕ Bool → Bool) :
    comparison (Interactions.flip j x) = !comparison x := by
  cases j with
  | inl i =>
    have eq : (fun k : I => Interactions.flip (.inl i) x (.inl k)) =
        Interactions.flip i (fun k => x (.inl k)) := by
      funext k
      simp [Interactions.flip]
    unfold comparison leftParity
    rw [eq,parity_flip]
    simp [Interactions.flip]
  | inr b =>
    have eq : leftParity (Interactions.flip (.inr b) x) = leftParity x := by
      unfold leftParity
      simp [Interactions.flip]
    unfold comparison
    rw [eq]
    cases b <;> simp [Interactions.flip]

theorem comparison_hits :
    correct (mixed (I := I)) comparison = 3 * Fintype.card (I → Bool) := by
  let e := (Equiv.sumArrowEquivProdArrow I Bool Bool).symm
  let H (x : I ⊕ Bool → Bool) := hit (mixed x) (comparison x)
  have row (a : I → Bool) : (∑ b : Bool → Bool, H (e (a,b))) = 3 := by
    change (∑ b : Bool → Bool, hit (xor (parity a) (b false && b true))
      (xor (parity a) (!(xor (b false) (b true))))) = 3
    cases parity a <;> decide +kernel
  change (∑ x, H x) = _
  rw [← Equiv.sum_comp e H, Fintype.sum_prod_type]
  simp [row,Nat.mul_comm]

theorem input_count (I : Type) [Fintype I] [DecidableEq I] :
    Fintype.card (I ⊕ Bool → Bool) = 4 * Fintype.card (I → Bool) := by
  rw [Fintype.card_fun,Fintype.card_sum,Fintype.card_fun,Fintype.card_bool,Nat.pow_add]
  exact Nat.mul_comm _ _

/-- Any adaptive tree that never reads all n + 2 bits has accuracy at most 3/4. -/
theorem three_fourths_upper (t : Tree (I ⊕ Bool))
    (h : ∀ x, t.cost x < Fintype.card I + 2) : t.hits mixed ≤ 3 * Fintype.card (I → Bool) := by
  have half := Tree.hard_budget (Function.Embedding.refl (I ⊕ Bool)) comparison
    comparison_flip t (by simpa only [Fintype.card_sum,Fintype.card_bool] using h)
  have bound := overlap mixed (fun x => t.run x) comparison
  have eq : correct (fun x => t.run x) comparison = correct comparison (fun x => t.run x) := by
    simp only [correct,hit,eq_comm]
  rw [eq, comparison_hits, input_count] at bound
  rw [input_count] at half
  unfold Tree.hits
  omega

theorem three_fourths_attained :
    ∃ t : Tree (I ⊕ Bool), (∀ x, t.cost x = Fintype.card I) ∧
      t.hits mixed = 3 * Fintype.card (I → Bool) := by
  obtain ⟨t,ht⟩ := Tree.supported_tree _ _ (left_supported (I := I))
  refine ⟨t, fun x => ?_, ?_⟩
  · rw [(ht x).2, card_image_iff.mpr Sum.inl_injective.injOn, card_univ]
  · have he : (fun x => t.run x) = leftParity := funext fun x => (ht x).1
    rw [Tree.hits,he,mixed_three_fourths]

/-- Record the optimal number of correct inputs for every nonnegative read budget. -/
def optimum (I : Type) [Fintype I] [DecidableEq I] (k : ℕ) : ℕ :=
  (if k < Fintype.card I then 2 else if k < Fintype.card I + 2 then 3 else 4)
    * Fintype.card (I → Bool)

theorem frontier (k : ℕ) :
    (∀ t : Tree (I ⊕ Bool), (∀ x, t.cost x ≤ k) → t.hits mixed ≤ optimum I k) ∧
    (∃ t : Tree (I ⊕ Bool), (∀ x, t.cost x ≤ k) ∧ t.hits mixed = optimum I k) := by
  by_cases hk : k < Fintype.card I
  · have chance (t : Tree (I ⊕ Bool)) (h : ∀ x, t.cost x ≤ k) :
        t.hits mixed = optimum I k := by
      have hh := Tree.mixed_budget t fun x => (h x).trans_lt hk
      rw [input_count] at hh
      rw [optimum,ite_eq_left hk]
      omega
    exact ⟨fun t h => (chance t h).le,
      ⟨.done false, fun _ => Nat.zero_le _, chance _ (fun _ => Nat.zero_le _)⟩⟩
  · by_cases hk' : k < Fintype.card I + 2
    · unfold optimum
      rw [ite_eq_right hk,ite_eq_left hk']
      obtain ⟨t,ht,score⟩ := three_fourths_attained (I := I)
      exact ⟨fun s hs => three_fourths_upper s (fun x => (hs x).trans_lt hk'),
        ⟨t,fun x => (ht x).le.trans (Nat.le_of_not_lt hk),score⟩⟩
    · unfold optimum
      rw [ite_eq_right hk,ite_eq_right hk',← input_count]
      obtain ⟨t,ht⟩ := Tree.read_all (mixed (I := I))
      refine ⟨fun s _ => ?_, ⟨t,fun x => ?_,?_⟩⟩
      · have le := sum_le_sum (s := univ) (fun x _ =>
          show hit (mixed x) (s.run x) ≤ 1 by unfold hit; split <;> decide)
        simpa [Tree.hits,correct] using le
      · rw [(ht x).2,Fintype.card_sum,Fintype.card_bool]
        exact Nat.le_of_not_lt hk'
      · simp [Tree.hits,correct,hit,fun x => (ht x).1]

/-- Store the mixed feature at one ordinary coordinate. -/
def encode (i : I) (x : I ⊕ Bool → Bool) : I ⊕ Bool → Bool :=
  if mixed x = x (.inl i) then x else Interactions.flip (.inl i) x

theorem encode_here (i : I) (x : I ⊕ Bool → Bool) : encode i x (.inl i) = mixed x := by
  unfold encode
  split
  · exact Eq.symm (by assumption)
  · rw [flip_here]
    exact Eq.symm (Bool.eq_not_iff.mpr (by assumption))

theorem encode_away (i : I) (x : I ⊕ Bool → Bool) {j : I ⊕ Bool} (hj : j ≠ .inl i) :
    encode i x j = x j := by
  unfold encode
  split
  · rfl
  · exact flip_away hj x

theorem reversible (i : I) : Function.Involutive (encode i) := by
  intro x
  by_cases h : mixed x = x (.inl i)
  · simp [encode,h]
  · rw [show encode i x = Interactions.flip (.inl i) x from ite_eq_right h]
    unfold encode
    rw [mixed_flip,flip_here,ite_eq_right (by simpa using h)]
    exact flip_twice _ _

/-- The XOR of the three input vectors at controls 00, 01 and 10 is the vector
at 11. Their images violate this relation at coordinate i. -/
theorem nonaffine (i : I) :
    ¬ ∀ x y z, encode i (fun j => xor (xor (x j) (y j)) (z j)) =
      fun j => xor (xor (encode i x j) (encode i y j)) (encode i z j) := by
  intro h
  let a := fun _ : I => false
  let x : I ⊕ Bool → Bool := Sum.elim a (fun _ => false)
  let y : I ⊕ Bool → Bool := Sum.elim a id
  let z : I ⊕ Bool → Bool := Sum.elim a Bool.not
  have eq := congrFun (h x y z) (.inl i)
  have hx : (fun j => xor (xor (x j) (y j)) (z j)) = Sum.elim a (fun _ => true) := by
    funext j
    cases j with
    | inl => rfl
    | inr b => cases b <;> rfl
  obtain ⟨e1,e2,ne⟩ := mixed_curvature a
  simp only [hx,encode_here,x,y,z,← e1,← e2] at eq
  exact ne (by simpa using eq.symm)

def lookup (i : I) : Tree (I ⊕ Bool) := .ask (.inl i) (.done false) (.done true)

theorem single_read (i : I) (x : I ⊕ Bool → Bool) :
    (lookup i).run (encode i x) = mixed x ∧ (lookup i).cost (encode i x) = 1 := by
  simp [lookup,Tree.run,Tree.cost,encode_here]

theorem raw_exact_cost (i : I) (t : Tree (I ⊕ Bool))
    (h : ∀ x, t.run x = encode i x (.inl i)) :
    ∃ x, Fintype.card I + 2 ≤ t.cost x := by
  by_contra! low
  have cap := three_fourths_upper t low
  have score : t.hits mixed = Fintype.card (I ⊕ Bool → Bool) := by
    simp [Tree.hits,correct,h,encode_here,hit]
  rw [score,input_count] at cap
  have pos : 0 < Fintype.card (I → Bool) := Fintype.card_pos
  omega

/-- Both controls and every ordinary input affect the stored coordinate.
The two controls are essential on the all-true face. -/
theorem essential : Formula.Essential (mixed (I := I)) := by
  intro j
  cases j with
  | inl i => exact ⟨fun _ => false, by simp [mixed_flip]⟩
  | inr b =>
    let x := fun _ : I ⊕ Bool => true
    refine ⟨x,?_⟩
    have eq : leftParity (Interactions.flip (.inr b) x) = leftParity x := by
      unfold leftParity
      simp [Interactions.flip]
    unfold mixed
    rw [eq]
    cases b <;> simp [Interactions.flip,x]

theorem preparation_depth (i : I) (a : Formula (I ⊕ Bool))
    (h : ∀ x, a.eval x = encode i x (.inl i)) : Fintype.card I + 2 ≤ 2 ^ a.depth := by
  have he : a.eval = mixed := funext fun x => (h x).trans (encode_here i x)
  have lower := Formula.lower (a := a) (by rw [he]; exact essential)
  simpa [Fintype.card_sum] using lower

end Neo.Geometry.Reencoding
