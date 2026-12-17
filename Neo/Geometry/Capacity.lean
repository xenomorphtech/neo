module

public import Neo.Geometry.Projection
public import Neo.Geometry.Joint
public import Mathlib.Data.Finset.Powerset
import Mathlib.Tactic.Ring

/-!
# One code chosen before the parity question

The encoder can be arbitrary, including many-to-one, with possibly different
input and output dimensions. Each mask gets its own adaptive decoder.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset Interactions

variable {I J X Z : Type}

def push [Fintype X] [DecidableEq Z] (e : X → Z) (w : X → ℤ) (z : Z) : ℤ :=
  ∑ x, if z = e x then w x else 0

theorem push_inner [Fintype X] [Fintype Z] [DecidableEq Z] (e : X → Z)
    (w : X → ℤ) (v : Z → ℤ) : inner (push e w) v = inner w (v ∘ e) := by
  simp only [inner,push,sum_mul]
  rw [sum_comm]
  simp [ite_mul]

variable [Fintype J] [DecidableEq J] [Fintype I] [DecidableEq I]

theorem layer_card (i : ℕ) :
    (univ.filter fun s : Word J => (support s).card = i).card = (Fintype.card J).choose i := by
  rw [← card_univ,← card_powersetCard]
  apply card_bij (fun s _ => support s)
  · exact fun _ h => mem_powersetCard_univ.mpr (mem_filter.mp h).2
  · intro s _ t _ h
    funext j
    have eq := congrArg (fun a : Finset J => j ∈ a) h
    simpa [support] using eq
  · intro a ha
    let s : Word J := fun j => decide (j ∈ a)
    have eq : support s = a := by ext; simp [support,s]
    exact ⟨s,mem_filter.mpr ⟨mem_univ _,by rw [eq]; exact mem_powersetCard_univ.mp ha⟩,eq⟩

theorem low_card (k : ℕ) :
    (low J k).card = ∑ i ∈ range (k + 1), (Fintype.card J).choose i := by
  simp_rw [← layer_card]
  rw [sum_card_fiberwise_eq_card_filter]
  simp [low,Nat.lt_succ_iff]

/-- Pulling a shallow tree back along *any* code keeps it in the span
of the low-weight stored parities pulled back along that same code. -/
theorem tree_in_span [Fintype X] (e : X → Word J) (k : ℕ) (t : Tree J)
    (budget : ∀ y, t.cost y ≤ k) (w : X → ℤ)
    (h : ∀ r ∈ low J k, inner w (chi r ∘ e) = 0) :
    inner w (sign ∘ (fun x => t.run (e x))) = 0 := by
  let v := sign ∘ (fun y => t.run y)
  have eq := parseval (push e w) v
  have zero : (∑ r, inner (push e w) (chi r) * inner v (chi r)) = 0 := by
    apply sum_eq_zero
    intro r _
    by_cases hr : r ∈ low J k
    · rw [push_inner,h _ hr,zero_mul]
    · rw [show inner v (chi r) = 0 from high_zero k t budget r hr,mul_zero]
  rw [zero,push_inner] at eq
  exact (mul_eq_zero.mp eq.symm).resolve_left size_pos.ne'

theorem frame (w : Word I → ℤ) :
    (∑ s, inner (chi s) w ^ 2) = size I * inner w w := by
  simp only [sq,fun s => inner_comm (chi s) w]
  exact parseval w w

def hits (e : Word I → Word J) (s : Word I) (t : Tree J) : ℕ :=
  correct (label s) (fun x => t.run (e x))

/-- Twice the number correct minus the number of inputs. Divide by N for bias. -/
def margin (e : Word I → Word J) (s : Word I) (t : Tree J) : ℤ :=
  2 * (hits e s t : ℤ) - size I

omit [Fintype J] [DecidableEq J] in
theorem margin_inner (e : Word I → Word J) (s : Word I) (t : Tree J) :
    margin e s t = inner (chi s) (sign ∘ (fun x => t.run (e x))) :=
  (inner_correct _ _).symm

/-- With N equally likely inputs, the sum of squared biases across the N
questions is bounded by the number of stored masks of weight at most k. -/
theorem squared_bound (e : Word I → Word J) (k : ℕ) (t : Word I → Tree J)
    (budget : ∀ s y, (t s).cost y ≤ k) :
    (∑ s, margin e s (t s) ^ 2) ≤ (low J k).card * size I ^ 2 := by
  simp only [margin_inner,sq (size I),← mul_assoc]
  apply span_bound chi (size I) frame size_pos.le (fun r => chi r ∘ e) (low J k)
    (fun s => sign ∘ (fun x => (t s).run (e x))) (size I) size_pos.le
  · intro s
    exact (inner_self _).le
  · exact fun s => tree_in_span e k _ (budget s)

/-- Every extra answer at a specified margin has a quadratic price. -/
theorem many_at_margin (e : Word I → Word J) (k : ℕ) (t : Word I → Tree J)
    (budget : ∀ s y, (t s).cost y ≤ k) (a : Finset (Word I)) (m : ℤ)
    (good : ∀ s ∈ a, m ^ 2 ≤ margin e s (t s) ^ 2) :
    (a.card : ℤ) * m ^ 2 ≤ (low J k).card * size I ^ 2 := by
  calc
    _ = ∑ _ ∈ a, m ^ 2 := by rw [sum_const,nsmul_eq_mul]
    _ ≤ ∑ s ∈ a, margin e s (t s) ^ 2 := sum_le_sum good
    _ ≤ ∑ s, margin e s (t s) ^ 2 :=
      sum_le_sum_of_subset_of_nonneg (subset_univ _) (fun _ _ _ => sq_nonneg _)
    _ ≤ _ := squared_bound e k t budget

omit [Fintype J] [DecidableEq J] in
theorem perfect_margin (e : Word I → Word J) (s : Word I) (t : Tree J)
    (h : ∀ x, t.run (e x) = label s x) : margin e s t = size I := by
  rw [margin_inner]
  simp only [h]
  exact inner_self _

theorem exact_bound (e : Word I → Word J) (k : ℕ) (a : Finset (Word I))
    (good : ∀ s ∈ a, Joint.Readable e (label s) k) : a.card ≤ (low J k).card := by
  have each (s : Word I) : ∃ t : Tree J, (∀ y, t.cost y ≤ k) ∧
      (s ∈ a → ∀ x, t.run (e x) = label s x) := by
    by_cases h : s ∈ a
    · obtain ⟨t,b,r⟩ := good s h
      exact ⟨t,b,fun _ => r⟩
    · exact ⟨.done false,fun _ => Nat.zero_le _,fun hs => (h hs).elim⟩
  choose t budget right using each
  have le := many_at_margin e k t budget a (size I) fun s hs =>
    (congrArg (· ^ 2) (perfect_margin e s (t s) (right s hs))).symm.le
  exact Nat.cast_le.mp ((mul_le_mul_iff_left₀ (pow_pos size_pos 2)).mp le)

theorem identity_readable (s : Word I) (k : ℕ) :
    Joint.Readable id (label s) k ↔ s ∈ low I k := by
  constructor
  · rintro ⟨t,b,h⟩
    by_contra hs
    have eq := high_zero k t b s hs
    rw [inner_comm] at eq
    exact size_pos.ne' ((perfect_margin id s t h).symm.trans
      ((margin_inner id s t).trans eq))
  · intro hs
    obtain ⟨t,ht⟩ := Tree.supported_tree (support s) _ (label_supported s)
    exact ⟨t,fun w => (ht w).2.trans_le (mem_filter.mp hs).2,fun x => (ht x).1⟩

/-- Keeping any subset of input coordinates attains the bound even when
some input bits are discarded. -/
noncomputable def liftMask (p : J ↪ I) (r : Word J) : Word I := Function.extend p r (fun _ => false)

omit [Fintype J] [DecidableEq J] [Fintype I] [DecidableEq I] in
theorem liftMask_injective (p : J ↪ I) : Function.Injective (liftMask p) := by
  intro a b h
  funext j
  simpa [liftMask,p.injective.extend_apply] using congrFun h (p j)

omit [DecidableEq J] in
theorem liftMask_supported (p : J ↪ I) (r : Word J) :
    Supported (support r) (fun y => label (liftMask p r) (Function.extend p y (fun _ => false))) := by
  intro y z h
  apply label_supported
  intro i hi
  by_cases hi' : ∃ j, p j = i
  · obtain ⟨j,rfl⟩ := hi'
    simp only [p.injective.extend_apply]
    have hj : liftMask p r (p j) = true := (mem_filter.mp hi).2
    exact h j (mem_filter.mpr ⟨mem_univ _,by simpa [liftMask,p.injective.extend_apply] using hj⟩)
  · simp [Function.extend,hi']

theorem restriction_attains (p : J ↪ I) (k : ℕ) :
    ∃ a : Finset (Word I), a.card = (low J k).card ∧
      ∀ s ∈ a, Joint.Readable (fun x j => x (p j)) (label s) k := by
  refine ⟨(low J k).image (liftMask p),card_image_of_injective _ (liftMask_injective p),?_⟩
  intro s hs
  obtain ⟨r,hr,rfl⟩ := mem_image.mp hs
  obtain ⟨t,ht⟩ := Tree.supported_tree _ _ (liftMask_supported p r)
  refine ⟨t,fun w => (ht w).2.trans_le (mem_filter.mp hr).2,fun x => (ht _).1.trans ?_⟩
  apply label_supported
  intro i hi
  by_cases hi' : ∃ j, p j = i
  · obtain ⟨j,rfl⟩ := hi'
    simp [p.injective.extend_apply]
  · simp [support,liftMask,Function.extend,hi'] at hi

end Neo.Geometry.Parity
