module

public import Neo.Geometry.FourSpace

/-!
# Recovering the five omitted vertices

For a flat table in dimension four, the full cube and the four
coordinate faces through zero each contain an even number of ones.
Five parity checks reconstruct the values of weights three and four.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Four
open Finset

def signs (e : Table) := ∏ x, sign (e x)
def face (e : Table) (i : Fin 4) : Table := fun x => e x && !x i
def Checks (e : Table) := signs e = 1 ∧ ∀ i, signs (face e i) = 1

theorem signs_even (e : Table) :
    signs e = 1 ↔ Even (univ.filter fun x => e x = true).card := by
  simp only [signs,sign,prod_ite,prod_const,one_pow,mul_one]
  exact neg_one_pow_eq_one_iff_even (by decide)

theorem signs_of_multiple (e : Table) (div : 4 ∣ coefficient e (zero _)) :
    signs e = 1 := by
  have total := card_filter_add_card_filter_not (s := univ) (fun x => e x = false)
  rw [constant_coefficient,size,show Fintype.card (Word (Fin 4)) = 16 by simp [Word]] at div
  simp only [Bool.not_eq_false,card_univ,show Fintype.card Point = 16 by simp [Point,Word]] at total
  rw [signs_even,Nat.even_iff]
  unfold Point Word at *
  omega

theorem face_coefficient (e : Table) (i : Fin 4) :
    2 * coefficient (face e i) (zero _) = 16 + coefficient e (zero _) + coefficient e (axis i) := by
  have ne : axis i ≠ zero _ := by
    intro h
    have bad := congrFun h i
    simp [axis,zero] at bad
  have point (x : Point) :
      2 * (sign (face e i x) * chi (zero _) x) =
        1 - chi (axis i) x * chi (zero _) x + sign (e x) * chi (zero _) x +
          sign (e x) * chi (axis i) x := by
    simp only [chi,Function.comp_apply,axis_label,label_zero,face]
    cases e x <;> cases x i <;> decide
  have eq : 2 * coefficient (face e i) (zero _) =
      size (Fin 4) - inner (chi (axis i)) (chi (zero _)) + coefficient e (zero _) +
        coefficient e (axis i) := by
    simp only [coefficient,inner,mul_sum,Function.comp_apply,point,sum_add_distrib,
      sum_sub_distrib,sum_const,card_univ,nsmul_eq_mul,mul_one,size]
  rw [eq,orthogonal,ite_eq_right ne,sub_zero,show size (Fin 4) = 16 by simp [size,Word]]

theorem flat_checks (e : Table) (he : Flat e) : Checks e := by
  have value (s : Point) : coefficient e s = 4 ∨ coefficient e s = -4 := by
    apply sq_eq_sq_iff_eq_or_eq_neg.mp
    rw [he]
    simp [size,Word]
  have full := value (zero _)
  refine ⟨signs_of_multiple _ (by omega),fun i => signs_of_multiple _ ?_⟩
  have eq := face_coefficient e i
  have here := value (axis i)
  omega

def diff (e f : Table) : Table := fun x => e x ^^ f x

theorem checks_diff (e f : Table) (he : Checks e) (hf : Checks f) : Checks (diff e f) := by
  constructor
  · simp only [signs,diff,sign_xor,prod_mul_distrib]
    exact (congrArg₂ (· * ·) he.1 hf.1).trans (one_mul _)
  · intro i
    simp only [signs,face,diff,Bool.and_xor_distrib_right,sign_xor,prod_mul_distrib]
    exact (congrArg₂ (· * ·) (he.2 i) (hf.2 i)).trans (one_mul _)

abbrev Params := Bool × Point × Shape
def encode (p : Params) : Table := twist p.1 p.2.1 (quad p.2.2)

theorem flat_encode (p : Params) : Flat (encode p) ↔ valid p.2.2 = true := by
  rw [encode,flat_twist_iff,flat_quad]

/-- Every quadratic polynomial is the pointwise XOR of two optimal tables. -/
theorem as_difference (p : Params) :
    ∃ e f : Table, Flat e ∧ Flat f ∧ diff e f = encode p := by
  obtain ⟨k,first,second⟩ := covers p.2.2
  refine ⟨twist p.1 p.2.1 (quad (combine p.2.2 k)),quad k,
    flat_twist _ _ _ ((flat_quad _).mpr second),(flat_quad _).mpr first,?_⟩
  funext x
  simp only [diff,encode,twist,quad_combine]
  cases quad p.2.2 x <;> cases quad k x <;> cases p.1 <;> cases label p.2.1 x <;> decide

theorem encode_checks (p : Params) : Checks (encode p) := by
  obtain ⟨e,f,he,hf,eq⟩ := as_difference p
  rw [← eq]
  exact checks_diff _ _ (flat_checks _ he) (flat_checks _ hf)

/-- Read the origin, the four axes, then the three pairs in each half. -/
def near (e : Table) : Triple :=
  (e (pt true true false false), e (pt true false true false), e (pt true false false true))

def far (e : Table) : Triple :=
  (e (pt false false true true), e (pt false true false true), e (pt false true true false))

def low (e : Table) : Params := (e (zero _),e ∘ axis,near e,far e)

theorem sign_one (b : Bool) : sign b = 1 ↔ b = false := by cases b <;> decide

theorem vanish (e : Table) (checks : Checks e) (h : low e = low (fun _ => false)) :
    e = fun _ => false := by
  simp only [low,near,far,Prod.mk.injEq,funext_iff,Function.comp_apply] at h
  obtain ⟨o,t,⟨h01,h02,h03⟩,h23,h13,h12⟩ := h
  have h0 : e (pt false false false false) = false := (congrArg e (expand (zero _))).trans o
  have h1 : e (pt true false false false) = false := (congrArg e (expand (axis 0))).trans (t 0)
  have h2 : e (pt false true false false) = false := (congrArg e (expand (axis 1))).trans (t 1)
  have h3 : e (pt false false true false) = false := (congrArg e (expand (axis 2))).trans (t 2)
  have h4 : e (pt false false false true) = false := (congrArg e (expand (axis 3))).trans (t 3)
  let tail (m : Point → Bool) (x : Point) := sign (e x && m x)
  have residual (m : Point → Bool) :
      signs (fun x => e x && m x) =
        tail m (pt true true true true) * tail m (pt true true true false) *
        tail m (pt true true false true) * tail m (pt true false true true) *
        tail m (pt false true true true) := by
    have act (a b c d : Bool) : coords (a,b,c,d) = pt a b c d := rfl
    rw [signs,← Equiv.prod_comp coords]
    simp only [Fintype.prod_prod_type,Fintype.prod_bool,act,h0,h1,h2,h3,
      h4,h01,h02,h03,h12,h13,h23,Bool.false_and,show sign false = 1 from rfl,
      one_mul,mul_one,tail,mul_assoc]
  have t0 := (residual (fun x => !x 0)).symm.trans (checks.2 0)
  have t1 := (residual (fun x => !x 1)).symm.trans (checks.2 1)
  have t2 := (residual (fun x => !x 2)).symm.trans (checks.2 2)
  have t3 := (residual (fun x => !x 3)).symm.trans (checks.2 3)
  simp [tail,pt,show sign false = 1 from rfl,sign_one] at t0 t1 t2 t3
  have full := residual (fun _ => true)
  simp only [Bool.and_true,checks.1,tail] at full
  simp [t0,t1,t2,t3,show sign false = 1 from rfl,eq_comm (a := (1:ℤ)),sign_one] at full
  funext x
  rw [← expand x]
  generalize x 0 = a
  generalize x 1 = b
  generalize x 2 = c
  generalize x 3 = d
  cases a <;> cases b <;> cases c <;> cases d <;> assumption

theorem low_injective (e f : Table) (he : Checks e) (hf : Checks f) (same : low e = low f) :
    e = f := by
  have eq : low (diff e f) = low (fun _ => false) := by
    simp only [low,near,far,Prod.mk.injEq,funext_iff,Function.comp_apply] at same
    obtain ⟨o,t,⟨h01,h02,h03⟩,h23,h13,h12⟩ := same
    simp [low,diff,near,far,o,t,h01,h02,h03,h23,h13,h12,Function.comp_def]
  have zeroes := vanish _ (checks_diff _ _ he hf) eq
  funext x
  have ptEq := congrFun zeroes x
  simpa [diff] using ptEq

end Neo.Geometry.Parity.Four
