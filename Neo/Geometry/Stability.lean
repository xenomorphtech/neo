module

public import Neo.Geometry.Interactions
public import Mathlib.Algebra.BigOperators.Ring.Finset

/-!
# A stability form of the parity characterization

For uniform binary words, let εᵢ denote the optimal excess correct count
over chance when coordinate i is hidden. Some parity labeling disagrees
with the target at most ∑ εᵢ times. The proof is by counting paths.
-/

@[expose] public section

namespace Neo.Geometry.Stability
open Finset
open Interactions (correct hit parity parity_flip flip_here flip_away flip_twice Supported)

variable {I : Type*} [DecidableEq I] [Fintype I]

def mismatch (a b : Bool) : ℕ := if a = b then 0 else 1

def misses (f g : (I → Bool) → Bool) : ℕ := ∑ x, mismatch (f x) (g x)

/-- Number of oriented edges in direction i along which the function changes. -/
def boundary (g : (I → Bool) → Bool) (i : I) : ℕ :=
  ∑ x, mismatch (g x) (g (Interactions.flip i x))

def shift (a x : I → Bool) := fun j => xor (a j) (x j)

omit [DecidableEq I] [Fintype I] in
theorem shift_twice (a : I → Bool) : Function.Involutive (shift a) := by
  intro x
  funext j
  simp [shift]

/-- Along each translated path, a different final label requires at least one
changed edge. Translation permutes the possible starting points at each step. -/
theorem path_bound (g : (I → Bool) → Bool) (a : I → Bool) :
    (∑ x, mismatch (g x) (g (shift a x))) ≤
      ∑ i, if a i then boundary g i else 0 := by
  let patch := fun (s : Finset I) (j : I) => if j ∈ s then a j else false
  let E := fun s => shift (patch s)
  have bound (s : Finset I) :
      (∑ x, mismatch (g x) (g (E s x))) ≤ ∑ i ∈ s, if a i then boundary g i else 0 := by
    induction s using Finset.induction_on with
    | empty =>
      have eq (x) : E ∅ x = x := by funext j; simp [E,patch,shift]
      simp [eq,mismatch]
    | @insert i s hi ih =>
      rw [sum_insert hi]
      cases ha : a i with
      | false =>
        have eq : patch (insert i s) = patch s := by
          funext j
          by_cases hj : j = i <;> simp [patch,hj,ha]
        unfold E at *
        simpa [eq] using ih
      | true =>
        have step (x) : E (insert i s) x = Interactions.flip i (E s x) := by
          funext j
          by_cases hj : j = i <;> simp [E,shift,patch,hj,hi,ha,Interactions.flip]
        let H (x) := mismatch (g x) (g (Interactions.flip i x))
        have tri : ∀ b c d : Bool, mismatch b d ≤ mismatch c d + mismatch b c := by decide
        calc
          _ ≤ ∑ x, (H (E s x) + mismatch (g x) (g (E s x))) := by
            apply sum_le_sum
            intro x _
            rw [step]
            exact tri _ _ _
          _ ≤ _ := by
            rw [sum_add_distrib]
            have sum : (∑ x, H (E s x)) = boundary g i :=
              Equiv.sum_comp (shift_twice (patch s)).toPerm H
            rw [sum]
            exact Nat.add_le_add_left ih _
  simpa [patch,E] using bound univ

/-- Average over all translations. Every direction occurs in half of them. -/
theorem mean_bound (g : (I → Bool) → Bool) :
    2 * (∑ x, ∑ y, mismatch (g x) (g y)) ≤
      Fintype.card (I → Bool) * ∑ i, boundary g i := by
  let N := Fintype.card (I → Bool)
  have dir (i : I) : 2 * (∑ a : I → Bool, if a i then boundary g i else 0) =
      N * boundary g i := by
    let h (a : I → Bool) := if a i then boundary g i else 0
    have eq (a) : h a + h (Interactions.flip i a) = boundary g i := by
      cases ha : a i <;> simp [h,ha]
    have sum : (∑ a, h (Interactions.flip i a)) = ∑ a, h a :=
      Equiv.sum_comp (flip_twice i).toPerm h
    have e := sum_congr (s₁ := univ) rfl (fun a _ => eq a)
    rw [sum_add_distrib, sum, ← Nat.two_mul] at e
    simpa [N,h] using e
  have upper := sum_le_sum (s := univ) fun a _ => path_bound g a
  have reindex (x : I → Bool) :
      (∑ a, mismatch (g x) (g (shift a x))) = ∑ y, mismatch (g x) (g y) := by
    have swap (a) : shift a x = shift x a := by funext j; exact Bool.xor_comm _ _
    simp_rw [swap]
    exact Equiv.sum_comp (shift_twice x).toPerm (fun y => mismatch (g x) (g y))
  rw [sum_comm (s := (univ : Finset (I → Bool))) (t := (univ : Finset (I → Bool)))] at upper
  simp_rw [reindex] at upper
  refine (Nat.mul_le_mul_left 2 upper).trans ?_
  rw [sum_comm, mul_sum,mul_sum]
  exact sum_le_sum fun i _ => (dir i).le

theorem near_constant (g : (I → Bool) → Bool) :
    ∃ b : Bool, 2 * misses g (fun _ => b) ≤ ∑ i, boundary g i := by
  have le : (∑ x, 2 * ∑ y, mismatch (g x) (g y)) ≤
      ∑ _x : I → Bool, ∑ i, boundary g i := by
    rw [← mul_sum]
    simpa using mean_bound g
  obtain ⟨x,_,h⟩ := exists_le_of_sum_le univ_nonempty le
  have swap (a b) : mismatch a b = mismatch b a := by cases a <;> cases b <;> decide
  refine ⟨g x, ?_⟩
  unfold misses
  simpa only [swap (g x)] using h

/-- An optimal predictor when coordinate i is absent. -/
def guess (f : (I → Bool) → Bool) (i : I) (x : I → Bool) : Bool :=
  f (fun j => if j = i then false else x j)

theorem guess_supported (f : (I → Bool) → Bool) (i : I) :
    Supported (univ.erase i) (guess f i) := by
  intro x y h
  apply congrArg f
  funext j
  by_cases he : j = i
  · simp [he]
  · simp [he,h j (mem_erase.mpr ⟨he,mem_univ j⟩)]

def residual (f : (I → Bool) → Bool) (x : I → Bool) := xor (parity x) (f x)

theorem edge_relation (f : (I → Bool) → Bool) (i : I) (x : I → Bool) :
    mismatch (residual f x) (residual f (Interactions.flip i x)) =
      hit (f x) (f (Interactions.flip i x)) := by
  unfold residual
  rw [parity_flip]
  cases parity x <;> cases f x <;> cases f (Interactions.flip i x) <;> decide

theorem pair_sum (f g : (I → Bool) → Bool) (i : I)
    (hg : Supported (univ.erase i) g) :
    2 * correct f g = ∑ x, (hit (f x) (g x) + hit (f (Interactions.flip i x)) (g x)) := by
  have same := Interactions.ignore hg (notMem_erase i univ)
  have eq := Equiv.sum_comp (flip_twice i).toPerm (fun x => hit (f x) (g x))
  change (∑ x, hit (f (Interactions.flip i x)) (g (Interactions.flip i x))) = _ at eq
  simp_rw [same] at eq
  rw [sum_add_distrib, eq, Nat.two_mul]
  rfl

theorem optimal_cap (f g : (I → Bool) → Bool) (i : I)
    (hg : Supported (univ.erase i) g) :
    2 * correct f g ≤ Fintype.card (I → Bool) + boundary (residual f) i := by
  have pair : ∀ a b c : Bool, hit a c + hit b c ≤ 1 + hit a b := by decide
  rw [pair_sum f g i hg]
  have le := sum_le_sum (s := univ) (fun x _ => pair (f x) (f (Interactions.flip i x)) (g x))
  simpa [boundary,edge_relation,sum_add_distrib] using le

theorem guess_score (f : (I → Bool) → Bool) (i : I) :
    2 * correct f (guess f i) = Fintype.card (I → Bool) + boundary (residual f) i := by
  have pair (x : I → Bool) : hit (f x) (guess f i x) +
      hit (f (Interactions.flip i x)) (guess f i x) =
      1 + hit (f x) (f (Interactions.flip i x)) := by
    have ok : guess f i x = f x ∨ guess f i x = f (Interactions.flip i x) := by
      cases hx : x i
      · left; apply congrArg f; funext j
        by_cases hj : j = i <;> simp [hj,hx]
      · right; apply congrArg f; funext j
        by_cases hj : j = i <;> simp [hj,hx,Interactions.flip]
    rcases ok with h|h <;> rw [h] <;>
      cases f x <;> cases f (Interactions.flip i x) <;> decide
  rw [pair_sum f _ i (guess_supported f i)]
  simp_rw [pair]
  simp [sum_add_distrib,boundary,edge_relation]

/-- Distance from a target to either choice of parity offset. -/
def errorAt (f : (I → Bool) → Bool) (b : Bool) :=
  misses f (fun x => xor (parity x) b)

theorem residual_misses (f : (I → Bool) → Bool) (b : Bool) :
    errorAt f b = misses (residual f) (fun _ => b) := by
  apply sum_congr rfl
  intro x _
  dsimp only [residual]
  cases f x <;> cases parity x <;> cases b <;> decide

theorem complementary (f : (I → Bool) → Bool) :
    errorAt f false + errorAt f true = Fintype.card (I → Bool) := by
  rw [residual_misses,residual_misses,misses,misses,← sum_add_distrib]
  have unit : ∀ a : Bool, mismatch a false + mismatch a true = 1 := by decide
  simp [unit]

/-- Count ordered pairs with opposite labels in both orientations. -/
theorem crossing_pairs (g : (I → Bool) → Bool) :
    (∑ x, ∑ y, mismatch (g x) (g y)) =
      2 * (misses g (fun _ => false) * misses g (fun _ => true)) := by
  have pair : ∀ a b : Bool, mismatch a b =
      mismatch a false * mismatch b true + mismatch a true * mismatch b false := by decide
  calc
    _ = ∑ x, ∑ y, (mismatch (g x) false * mismatch (g y) true +
        mismatch (g x) true * mismatch (g y) false) :=
      sum_congr rfl fun _ _ => sum_congr rfl fun _ _ => pair _ _
    _ = _ := by
      simp only [sum_add_distrib,← mul_sum,← sum_mul,Nat.two_mul,misses]
      ac_rfl

theorem boundary_cap (f : (I → Bool) → Bool) (ε : I → ℕ)
    (h : ∀ i g, Supported (univ.erase i) g →
      2 * correct f g ≤ Fintype.card (I → Bool) + 2 * ε i) (i : I) :
    boundary (residual f) i ≤ 2 * ε i := by
  have hi := h i (guess f i) (guess_supported f i)
  rw [guess_score] at hi
  omega

/-- Quadratic bound. In probability units, twice the product of the two
parity error rates is bounded by the sum of the one-bit-hidden advantages. -/
theorem product_bound (f : (I → Bool) → Bool) (ε : I → ℕ)
    (h : ∀ i g, Supported (univ.erase i) g →
      2 * correct f g ≤ Fintype.card (I → Bool) + 2 * ε i) :
    2 * (errorAt f false * errorAt f true) ≤ Fintype.card (I → Bool) * ∑ i, ε i := by
  have bound := boundary_cap f ε h
  have le := (mean_bound (residual f)).trans
    (Nat.mul_le_mul_left _ (sum_le_sum (s := univ) (fun i _ => bound i)))
  rw [crossing_pairs,← mul_sum,Nat.mul_left_comm (Fintype.card (I → Bool)) 2] at le
  rw [residual_misses,residual_misses]
  omega

/-- If every predictor missing one bit has at most εᵢ extra correct guesses
above chance, parity or its complement misses at most ∑ᵢ εᵢ inputs. -/
theorem near_parity (f : (I → Bool) → Bool) (ε : I → ℕ)
    (h : ∀ i g, Supported (univ.erase i) g →
      2 * correct f g ≤ Fintype.card (I → Bool) + 2 * ε i) :
    ∃ b : Bool, misses f (fun x => xor (parity x) b) ≤ ∑ i, ε i := by
  have bound := boundary_cap f ε h
  obtain ⟨b,hb⟩ := near_constant (residual f)
  have le := hb.trans (sum_le_sum (s := univ) (fun i _ => bound i))
  rw [← mul_sum] at le
  refine ⟨b,?_⟩
  change errorAt f b ≤ _
  rw [residual_misses]
  omega

/-- Conversely, every proper-subset predictor has excess score at most
the target's distance from either parity labeling. -/
theorem reverse_bound (f g : (I → Bool) → Bool) {s : Finset I}
    (hs : s ≠ univ) (hg : Supported s g) (b : Bool) :
    2 * correct f g ≤ Fintype.card (I → Bool) +
      2 * misses f (fun x => xor (parity x) b) := by
  let p (x : I → Bool) := xor (parity x) b
  have cap : 2 * correct p g ≤ Fintype.card (I → Bool) :=
    (Interactions.only_parity p).mpr ⟨b, fun _ => rfl⟩ s hs g hg
  have row : ∀ a b c : Bool, hit a c ≤ hit b c + mismatch a b := by decide
  have sum : correct f g ≤ correct p g + misses f p := by
    unfold correct misses
    rw [← sum_add_distrib]
    exact sum_le_sum fun x _ => row _ _ _
  change 2 * correct f g ≤ _ + 2 * misses f p
  omega

end Neo.Geometry.Stability
