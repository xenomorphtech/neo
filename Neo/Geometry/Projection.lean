module

public import Neo.Geometry.ParityBasis
import Mathlib.Tactic.Ring

/-!
# A dimension bound for correlated observations

The observed functions need not be orthogonal. Integer multiples of
orthogonal projections suffice, including when generators are dependent.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset

variable {X A S : Type} [Fintype X]

def scale (c : ℤ) (u : X → ℤ) : X → ℤ := fun x => c * u x

theorem inner_scale (c : ℤ) (u v : X → ℤ) :
    inner (scale c u) v = c * inner u v := by simp [inner,scale,mul_sum,mul_assoc]

theorem inner_add (u v w : X → ℤ) :
    inner (u + v) w = inner u w + inner v w := by simp [inner,add_mul,sum_add_distrib]

theorem inner_sub (u v w : X → ℤ) :
    inner (u - v) w = inner u w - inner v w := by simp [inner,sub_mul,sum_sub_distrib]

theorem inner_nonneg (u : X → ℤ) : 0 ≤ inner u u :=
  sum_nonneg fun _ _ => mul_self_nonneg _

theorem inner_zero {u : X → ℤ} (h : inner u u = 0) (v : X → ℤ) : inner u v = 0 := by
  have eq := (sum_eq_zero_iff_of_nonneg (fun _ _ => mul_self_nonneg _)).mp h
  apply sum_eq_zero
  intro x _
  have hx : u x = 0 := by simpa using eq x (mem_univ _)
  rw [hx,zero_mul]

theorem cauchy (u v : X → ℤ) : inner u v ^ 2 ≤ inner u u * inner v v := by
  simpa only [inner,sq] using sum_mul_sq_le_sq_mul_sq univ u v

/-- A scaled projection onto the span of a finite list of vectors. The
second condition expresses membership in that span via orthogonality. -/
structure Projects (g : A → X → ℤ) (a : Finset A) (d : ℤ) (P : (X → ℤ) → X → ℤ) : Prop where
  positive : 0 < d
  residual : ∀ u, ∀ j ∈ a, inner (scale d u - P u) (g j) = 0
  image : ∀ u w, (∀ j ∈ a, inner w (g j) = 0) → inner w (P u) = 0

variable {g : A → X → ℤ} {a : Finset A} {d : ℤ} {P : (X → ℤ) → X → ℤ}

theorem Projects.symmetric (p : Projects g a d P) (u v : X → ℤ) :
    inner (scale d u - P u) v = inner (scale d v - P v) u := by
  have eq (x y : X → ℤ) :
      inner (scale d x - P x) (scale d y - P y) = d * inner (scale d x - P x) y := by
    rw [inner_comm,inner_sub,inner_scale,inner_comm (P y), p.image y _ (p.residual x),
      sub_zero,inner_comm y]
  apply mul_left_cancel₀ p.positive.ne'
  rw [← eq,← eq,inner_comm]

/-- Add a new direction orthogonal to the old span. -/
def augment (P : (X → ℤ) → X → ℤ) (d : ℤ) (r u : X → ℤ) :=
  scale (inner r r) (P u) + scale (d * inner u r) r

theorem Projects.extend [DecidableEq A] (p : Projects g a d P) (j : A) (r : X → ℤ)
    (hr : r = scale d (g j) - P (g j)) (pos : 0 < inner r r) :
    Projects g (insert j a) (inner r r * d) (augment P d r) := by
  have orth (i : A) (hi : i ∈ a) : inner r (g i) = 0 := hr ▸ p.residual _ i hi
  have len : inner r r = d * inner r (g j) := by
    calc
      _ = inner (scale d (g j) - P (g j)) r := by rw [← hr]
      _ = _ := by
        rw [inner_sub,inner_scale,inner_comm (P _),p.image _ _ orth,sub_zero,inner_comm]
  refine ⟨mul_pos pos p.positive,?_,?_⟩
  · intro u i hi
    have step : inner (scale (inner r r * d) u - augment P d r u) (g i) =
        inner r r * inner (scale d u - P u) (g i) - d * inner u r * inner r (g i) := by
      simp only [augment,inner_sub,inner_add,inner_scale]
      ring
    rw [step]
    rcases mem_insert.mp hi with rfl | hi
    · rw [p.symmetric,← hr,inner_comm r u,len]
      ring
    · rw [p.residual _ _ hi, orth i hi]
      ring
  · intro u w hw
    have old : ∀ i ∈ a, inner w (g i) = 0 := fun i hi => hw i (mem_insert_of_mem hi)
    have zero : inner r w = 0 := by
      rw [hr,inner_sub,inner_scale,inner_comm (g j),hw j (mem_insert_self _ _),
        inner_comm (P _),p.image _ _ old]
      ring
    rw [inner_comm,augment,inner_add,inner_scale,inner_scale,inner_comm (P _),
      p.image _ _ old,zero]
    ring

theorem augment_norm (d : ℤ) (P : (X → ℤ) → X → ℤ) (u r : X → ℤ)
    (orth : inner r (P u) = 0) :
    inner (augment P d r u) (augment P d r u) =
      inner r r ^ 2 * inner (P u) (P u) + d ^ 2 * inner r r * inner u r ^ 2 := by
  have expand (x y z : X → ℤ) : inner x (y + z) = inner x y + inner x z := by
    rw [inner_comm,inner_add,inner_comm y,inner_comm z]
  have smul (c : ℤ) (x y : X → ℤ) : inner x (scale c y) = c * inner x y := by
    rw [inner_comm,inner_scale,inner_comm]
  simp only [augment,inner_add,inner_scale,expand,smul,inner_comm (P u) r,orth]
  ring

variable [Fintype S] (u : S → X → ℤ) (C : ℤ)
    (frame : ∀ r, (∑ s, inner (u s) r ^ 2) = C * inner r r)
    (nonneg : 0 ≤ C)

include frame nonneg in
/-- For a family satisfying Parseval, each independent direction adds C
units of projected squared length after removing the common scale factor. -/
theorem projection_exists (g : A → X → ℤ) (a : Finset A) :
    ∃ d P, Projects g a d P ∧
      (∑ s, inner (P (u s)) (P (u s))) ≤ d ^ 2 * a.card * C := by
  classical
  induction a using Finset.induction_on with
  | empty =>
    refine ⟨1,fun _ _ => 0,⟨by decide,by simp,by simp [inner]⟩,by simp [inner]⟩
  | @insert j a hj ih =>
    obtain ⟨d,P,p,le⟩ := ih
    let r := scale d (g j) - P (g j)
    have orth (s : S) : inner r (P (u s)) = 0 := p.image _ _ (p.residual (g j))
    rw [card_insert_of_notMem hj,Nat.cast_add,Nat.cast_one]
    rcases (inner_nonneg r).eq_or_lt with h | h
    · refine ⟨d,P,⟨p.positive,?_,?_⟩,?_⟩
      · intro v i hi
        rcases mem_insert.mp hi with rfl | hi
        · rw [p.symmetric]
          exact inner_zero h.symm _
        · exact p.residual _ _ hi
      · exact fun v w hw => p.image v w (fun i hi => hw i (mem_insert_of_mem hi))
      · exact le.trans (mul_le_mul_of_nonneg_right
          (mul_le_mul_of_nonneg_left (le_add_of_nonneg_right (by decide : (0 : ℤ) ≤ 1))
            (sq_nonneg d)) nonneg)
    · refine ⟨inner r r * d, augment P d r,p.extend j r rfl h,?_⟩
      simp only [fun s => augment_norm d P _ r (orth s),sum_add_distrib,← mul_sum,frame]
      calc
        _ ≤ inner r r ^ 2 * (d ^ 2 * a.card * C) +
            d ^ 2 * inner r r * (C * inner r r) :=
          add_le_add_left (mul_le_mul_of_nonneg_left le (sq_nonneg _)) _
        _ = _ := by ring

include frame nonneg in
/-- Different targets may use different predictors. They only have to lie
in one common span and have bounded squared norm. -/
theorem span_bound (g : A → X → ℤ) (a : Finset A) (v : S → X → ℤ) (B : ℤ)
    (bpos : 0 ≤ B) (bounded : ∀ s, inner (v s) (v s) ≤ B)
    (generated : ∀ s w, (∀ j ∈ a, inner w (g j) = 0) → inner w (v s) = 0) :
    (∑ s, inner (u s) (v s) ^ 2) ≤ a.card * C * B := by
  obtain ⟨d,P,p,total⟩ := projection_exists u C frame nonneg g a
  have row (s : S) :
      d ^ 2 * inner (u s) (v s) ^ 2 ≤ inner (P (u s)) (P (u s)) * B := by
    have eq := generated s _ (p.residual (u s))
    rw [inner_sub,inner_scale,sub_eq_zero] at eq
    rw [← mul_pow,eq]
    exact (cauchy _ _).trans (mul_le_mul_of_nonneg_left (bounded s) (inner_nonneg _))
  apply (mul_le_mul_iff_right₀ (pow_pos p.positive 2)).mp
  rw [mul_sum,← mul_assoc,← mul_assoc]
  exact (sum_le_sum fun s _ => row s).trans
    (by rw [← sum_mul]; exact mul_le_mul_of_nonneg_right total bpos)

end Neo.Geometry.Parity
