module

public import Neo.Geometry.BinarySpaces
import Mathlib.Tactic.Ring

/-!
# Every affine set of the minimum size occurs

Match the input cosets of H with cosets of its annihilator. On each
input coset output the parity of a representative mask of the matching
coset. Each parity question then receives a contribution from just one
input coset.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset

variable {I : Type} [Fintype I] [DecidableEq I]

theorem equal_rows (H : Finset (Word I)) (sub : Subspace H)
    (square : size I = (H.card : ℤ) ^ 2) :
    Fintype.card ↥(rows H) = Fintype.card ↥(rows (annihilator H)) := by
  have pos : 0 < H.card := card_pos.mpr ⟨_,sub.1⟩
  have eq : H.card * H.card = Fintype.card (Word I) := by
    rw [size,sq] at square
    exact_mod_cast square.symm
  have dual := Nat.mul_right_cancel pos ((annihilator_count H sub).trans eq.symm)
  have count := row_count _ (annihilator_subspace H)
  rw [dual] at count
  rw [Fintype.card_coe,Fintype.card_coe]
  exact Nat.mul_right_cancel pos ((row_count H sub).trans count.symm)

def rowRule (H : Finset (Word I)) (mask : ↥(rows H) → Word I) (x : Word I) :=
  label (mask (rowOf H x)) x

theorem row_affine (H : Finset (Word I)) (sub : Subspace H) (mask : ↥(rows H) → Word I)
    (r : ↥(rows H)) : AffineOn (rowRule H mask) r.val := by
  refine ⟨mask r,false,fun x hx => ?_⟩
  rw [rowRule,(in_row _ sub _ _).mp hx,Bool.false_xor]

theorem row_sum (H : Finset (Word I)) (sub : Subspace H) (mask : ↥(rows H) → Word I)
    (r : ↥(rows H)) (s : Word I) :
    localSum (rowRule H mask) r.val s ^ 2 =
      if rowOf (annihilator H) (mask r) = rowOf (annihilator H) s then (H.card : ℤ)^2 else 0 := by
  have h (x : Word I) (hx : x ∈ r.val) :
      rowRule H mask x = (false ^^ label (mask r) x) := by
    rw [rowRule,(in_row _ sub _ _).mp hx,Bool.false_xor]
  rw [local_restricted _ _ _ _ h,show sign false = 1 from rfl,one_mul]
  simp only [same_row _ (annihilator_subspace H)]
  obtain ⟨z,eq⟩ := row_has_rep H r
  have lift (a : Word I) : restricted r.val a = chi a z * restricted H a := by
    have er : r.val = H.image (plus z) := congrArg Subtype.val eq.symm
    rw [restricted,er,sum_image (plus_twice z).injective.injOn,restricted,mul_sum]
    exact sum_congr rfl fun x _ => chi_add _ _ _
  rw [lift,mul_pow,show ∀ t, chi t z ^ 2 = 1 from fun t => sign_square _,one_mul,
    on_subspace H sub]
  split <;> simp

theorem matched_flat (H : Finset (Word I)) (sub : Subspace H)
    (square : size I = (H.card : ℤ)^2)
    (p : ↥(rows H) ≃ ↥(rows (annihilator H))) (mask : ↥(rows H) → Word I)
    (paired : ∀ r, rowOf (annihilator H) (mask r) = p r) : Flat (rowRule H mask) := by
  intro s
  let focus := p.symm (rowOf (annihilator H) s)
  have atRow (r : ↥(rows H)) :
      localSum (rowRule H mask) r.val s ^ 2 = if r = focus then (H.card : ℤ)^2 else 0 := by
    simp only [row_sum _ sub,paired,← p.eq_symm_apply,focus]
  have coeff : coefficient (rowRule H mask) s = localSum (rowRule H mask) focus.val s := by
    rw [coefficient,inner,row_partition H sub]
    change (∑ r : ↥(rows H), localSum (rowRule H mask) r.val s) = _
    apply sum_eq_single focus
    · intro r _ ne
      have eq := atRow r
      rw [ite_eq_right ne] at eq
      exact sq_eq_zero_iff.mp eq
    · simp
  rw [coeff,atRow,ite_eq_left rfl,square]

theorem flat_on_affine_set (A : Finset (Word I)) (closed : AffineSet A)
    (square : size I = (A.card : ℤ)^2) : ∃ e, Flat e ∧ AffineOn e A := by
  obtain ⟨a,ha⟩ := closed.1
  let H := translate A a
  have sub : Subspace H := shifted_origin A closed ha
  have card : H.card = A.card := translate_card _ _
  have powers : size I = (H.card : ℤ)^2 := by rwa [card]
  let p := Fintype.equivOfCardEq (equal_rows H sub powers)
  choose mask paired using fun r => row_has_rep _ (p r)
  refine ⟨rowRule H mask,matched_flat _ sub powers p mask paired,?_⟩
  have eq : (rowOf H a).val = A := translate_twice _ _
  exact eq ▸ row_affine _ sub mask (rowOf H a)

theorem realized_iff (A : Finset (Word I)) (square : size I = (A.card : ℤ)^2) :
    (∃ e g, Flat e ∧ Flat g ∧ disagreements e g = A) ↔ AffineSet A := by
  constructor
  · rintro ⟨e,g,he,hg,rfl⟩
    exact (nearest_geometry _ _ he hg square).1
  · intro closed
    obtain ⟨e,he,affine⟩ := flat_on_affine_set A closed square
    exact ⟨e,toggle e A,he,affine_toggle _ _ he square closed affine,toggled_set _ _⟩

end Neo.Geometry.Parity
