module

public import Neo.Geometry.Learning

/-!
# Which sets of fixed label requests identify the table?

A set works precisely when the omitted points are affinely independent.
In binary coordinates, an affine dependence is a nonempty even subset
whose pointwise XOR is zero.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Four
open Finset

local instance : Std.Commutative Bool.xor := ⟨Bool.xor_comm⟩

def pointSum (s : Finset Point) : Point := fun i => s.fold Bool.xor false (fun x => x i)

theorem sum_empty : pointSum ∅ = zero _ := by funext i; simp [pointSum,zero]

theorem sum_insert (x : Point) (s : Finset Point) (h : x ∉ s) :
    pointSum (insert x s) = plus x (pointSum s) := by
  funext i
  simp only [pointSum,fold_insert h,plus]

theorem sign_sum (s : Finset Point) (i : Fin 4) :
    sign (pointSum s i) = ∏ x ∈ s, sign (x i) := by
  induction s using Finset.induction_on with
  | empty => simp [sum_empty,zero,sign]
  | @insert x s h ih => rw [sum_insert _ _ h,plus,sign_xor,prod_insert h,ih]

theorem face_product (e : Table) (i : Fin 4) :
    signs (face e i) = signs e * sign (pointSum (support e) i) := by
  rw [sign_sum,signs,signs,support,prod_filter,← prod_mul_distrib]
  refine prod_congr rfl fun x _ => ?_
  have eq : ∀ a b : Bool, sign (a && !b) = sign a * (if a then sign b else 1) := by decide
  exact eq _ _

def Relation (s : Finset Point) := Even s.card ∧ pointSum s = zero _

theorem checks_support (e : Table) : Checks e ↔ Relation (support e) := by
  constructor
  · rintro ⟨full,faces⟩
    refine ⟨(signs_even e).mp full,?_⟩
    funext i
    have eq := faces i
    rw [face_product,full,one_mul,sign_one] at eq
    exact eq
  · rintro ⟨even,zeroes⟩
    have full := (signs_even e).mpr even
    refine ⟨full,fun i => ?_⟩
    rw [face_product,full,zeroes]
    rfl

def Independent (s : Finset Point) := ∀ t ⊆ s, Relation t → t = ∅

def Determines (s : Finset Point) :=
  Identifies (fun e : Table => fun x : s => e x)

theorem fixed_iff (s : Finset Point) : Determines s ↔ Independent sᶜ := by
  constructor
  · intro ok t sub h
    let r : Table := fun x => decide (x ∈ t)
    have supp : support r = t := by ext x; simp [r,support]
    have check : Checks r := (checks_support r).mpr (supp.symm ▸ h)
    obtain ⟨p,hp⟩ := (checks_iff _).mp check
    obtain ⟨e,f,he,hf,hp'⟩ := as_difference p
    have eq := hp'.trans hp
    have same : e = f := by
      apply ok e f he hf
      funext x
      have no : x.val ∉ t := fun hx => (mem_compl.mp (sub hx)) x.property
      simpa [diff,r,no] using congrFun eq x.val
    rw [← supp,← eq,same]
    simp [diff,support]
  · intro ok e f he hf same
    have check := checks_diff _ _ (flat_checks _ he) (flat_checks _ hf)
    have sub : support (diff e f) ⊆ sᶜ := by
      intro x hx
      apply mem_compl.mpr
      intro seen
      have eq : e x = f x := congrFun same ⟨x,seen⟩
      simp [support,diff,eq] at hx
    have empty := ok _ sub ((checks_support _).mp check)
    funext x
    have no : x ∉ support (diff e f) := by simp [empty]
    simpa [support,diff] using no

def Plane (s : Finset Point) := s.card = 4 ∧ pointSum s = zero _

theorem no_pair (s : Finset Point) (h : s.card = 2) : pointSum s ≠ zero _ := by
  obtain ⟨x,y,ne,rfl⟩ := card_eq_two.mp h
  intro eq
  apply ne
  funext i
  have atx := congrFun eq i
  simpa [pointSum,ne,zero] using atx

theorem five_iff (s : Finset Point) (small : s.card ≤ 5) :
    Independent s ↔ ¬ ∃ t ⊆ s, Plane t := by
  constructor
  · rintro ok ⟨t,sub,n,sum⟩
    have empty := ok t sub ⟨by rw [n]; decide,sum⟩
    simp [empty] at n
  · rintro ok t sub ⟨even,sum⟩
    have size := (card_le_card sub).trans small
    rw [Nat.even_iff] at even
    have ne : t.card ≠ 2 := fun h => no_pair t h sum
    have notFour : t.card ≠ 4 := fun h => ok ⟨t,sub,h,sum⟩
    exact card_eq_zero.mp (by omega)

theorem eleven_iff (s : Finset Point) (n : s.card = 11) :
    Determines s ↔ ¬ ∃ t ⊆ sᶜ, Plane t := by
  rw [fixed_iff,five_iff sᶜ (by simp [card_compl,n,Point,Word])]

end Neo.Geometry.Parity.Four
