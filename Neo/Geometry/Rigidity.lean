module

public import Neo.Geometry.Distortion
public import Neo.Geometry.Reencoding

/-!
# Rigidity and a sharp one-step relaxation

An exact isometry of a Boolean cube permutes and complements coordinates.
Additive distance error one already permits unbounded savings in query cost
for an observer who receives the recoded words.
-/

@[expose] public section

namespace Neo.Geometry.Rigidity
open Finset
open Interactions (flip_here flip_away flip_twice)

variable {I : Type*} [Fintype I] [DecidableEq I]

/-- Flipping a coordinate on which two words disagree decreases the distance
by exactly one. -/
theorem decrease {x y : I → Bool} {i : I} (h : x i ≠ y i) :
    hammingDist (Interactions.flip i x) y + 1 = hammingDist x y := by
  have eq : (univ.filter fun j => Interactions.flip i x j ≠ y j) =
      (univ.filter fun j => x j ≠ y j).erase i := by
    ext j
    by_cases e : j = i
    · simp [e,h]
    · simp [e,flip_away e]
  rw [hammingDist,eq]
  exact card_erase_add_one (mem_filter.mpr ⟨mem_univ i,h⟩)

theorem closer (x y : I → Bool) (i : I) :
    hammingDist (Interactions.flip i x) y < hammingDist x y ↔ x i ≠ y i := by
  constructor
  · intro lt same
    have ne : Interactions.flip i x i ≠ y i := by simp [same]
    have back := decrease ne
    rw [flip_twice] at back
    omega
  · intro ne
    have := decrease ne
    omega

theorem flip_distance (x : I → Bool) (i : I) : hammingDist (Interactions.flip i x) x = 1 := by
  have h := decrease (show Interactions.flip i x i ≠ x i by simp)
  rw [flip_twice,hammingDist_self] at h
  exact h.symm

theorem neighbors {x y : I → Bool} (h : hammingDist y x = 1) :
    ∃ i, y = Interactions.flip i x := by
  obtain ⟨i,hi⟩ := card_eq_one.mp h
  refine ⟨i,?_⟩
  funext j
  have mem : y j ≠ x j ↔ j = i := by
    have e := Finset.ext_iff.mp hi j
    simpa using e
  by_cases he : j = i
  · rw [he, flip_here]
    exact Bool.eq_not_iff.mpr (he ▸ mem.mpr he)
  · rw [flip_away he]
    exact by_contra fun hn => he (mem.mp hn)

omit [Fintype I] in
theorem flip_index (x : I → Bool) : Function.Injective (fun i => Interactions.flip i x) := by
  intro i j he
  by_contra ne
  have h : Interactions.flip i x i = Interactions.flip j x i := congrFun he i
  simp [flip_away ne] at h

/-- Each output axis corresponds to one input axis, possibly complemented. -/
theorem signed_permutation (e : Equiv.Perm (I → Bool)) :
    (∀ x y, hammingDist (e x) (e y) = hammingDist x y) ↔
    ∃ (σ : Equiv.Perm I) (b : I → Bool), ∀ x i, e x (σ i) = xor (b i) (x i) := by
  constructor
  · intro iso
    let o := fun _ : I => false
    have h (i : I) : ∃ j, e (Interactions.flip i o) = Interactions.flip j (e o) :=
      neighbors (by rw [iso,flip_distance])
    choose p hp using h
    have inj : Function.Injective p := by
      intro i j hij
      apply flip_index o
      apply e.injective
      rw [hp,hp,hij]
    refine ⟨Equiv.ofBijective p (Finite.injective_iff_bijective.mp inj),
      fun i => e o (p i),fun x i => ?_⟩
    change e x (p i) = xor (e o (p i)) (x i)
    have bit := closer (e o) (e x) (p i)
    rw [← hp, iso, iso, closer] at bit
    change false ≠ x i ↔ e o (p i) ≠ e x (p i) at bit
    have truth : ∀ a b c : Bool, (false ≠ a ↔ b ≠ c) → c = xor b a := by decide
    exact truth _ _ _ bit
  · rintro ⟨p,b,h⟩ x y
    symm
    apply card_bij (fun i _ => p i)
    · intro i hi
      simpa [h] using hi
    · exact fun _ _ _ _ e => p.injective e
    · intro j hj
      obtain ⟨i,rfl⟩ := p.surjective j
      exact ⟨i,by simpa [h] using hj,rfl⟩

/-- Ternary XOR is the affine operation on binary words. -/
def ternary (x y z : I → Bool) : I → Bool := fun i => xor (xor (x i) (y i)) (z i)
def Affine (f : (I → Bool) → (I → Bool)) : Prop :=
  ∀ x y z, f (ternary x y z) = ternary (f x) (f y) (f z)

theorem isometry_affine (e : Equiv.Perm (I → Bool))
    (iso : ∀ x y, hammingDist (e x) (e y) = hammingDist x y) : Affine e := by
  obtain ⟨p,b,h⟩ := (signed_permutation e).mp iso
  intro x y z
  funext j
  obtain ⟨i,rfl⟩ := p.surjective j
  simp only [ternary,h]
  cases b i <;> cases x i <;> cases y i <;> cases z i <;> rfl

/-- With a metric-preserving change of coordinates, affinity cannot change. -/
theorem affine_iff (e : Equiv.Perm (I → Bool)) (f g : (I → Bool) → (I → Bool))
    (iso : ∀ x y, hammingDist (e x) (e y) = hammingDist x y)
    (h : Function.Semiconj e f g) : Affine f ↔ Affine g := by
  have he := isometry_affine e iso
  constructor
  · intro hf x y z
    obtain ⟨a,rfl⟩ := e.surjective x
    obtain ⟨b,rfl⟩ := e.surjective y
    obtain ⟨c,rfl⟩ := e.surjective z
    rw [← he,← h, hf, he, h, h, h]
  · intro hg x y z
    apply e.injective
    rw [h,he,hg,he,h,h,h]

omit [DecidableEq I] in
/-- A forward expansion bound strictly below two already forces exact
isometry on a Boolean cube. Write the bound as a ratio p/q. -/
theorem below_two (e : Equiv.Perm (I → Bool)) (p q : ℕ) (hlt : p < 2 * q)
    (bound : ∀ x y, hammingDist (e x) (e y) * q ≤ p * hammingDist x y) :
    ∀ x y, hammingDist (e x) (e y) = hammingDist x y := by
  apply (Distortion.edges_iff_isometry e).mp
  intro x y h
  have up := bound x y
  rw [h,Nat.mul_one] at up
  have small := Nat.lt_of_mul_lt_mul_right (up.trans_lt hlt)
  have diff : x ≠ y := hammingDist_ne_zero.mp (by rw [h]; decide)
  have pos : 0 < hammingDist (e x) (e y) := hammingDist_pos.mpr (e.injective.ne diff)
  omega

/-- If only one named coordinate can change, distances increase by at most one. -/
theorem one_coordinate (i : I) (f : (I → Bool) → (I → Bool))
    (h : ∀ x j, j ≠ i → f x j = x j) (x y : I → Bool) :
    hammingDist (f x) (f y) ≤ hammingDist x y + 1 := by
  refine le_trans (card_le_card ?_) (card_insert_le i (univ.filter fun j => x j ≠ y j))
  intro j hj
  by_cases he : j = i
  · exact mem_insert.mpr (Or.inl he)
  · exact mem_insert.mpr (Or.inr (by simpa [h _ _ he] using hj))

section Queries
open Reencoding
variable {A : Type} [Fintype A] [DecidableEq A]

/-- Simulate any adaptive observer of an isometric representation at exactly
the same cost, input by input. Each read becomes one renamed read. -/
theorem simulate (e : Equiv.Perm (A → Bool))
    (iso : ∀ x y, hammingDist (e x) (e y) = hammingDist x y)
    (t : Tree A) : ∃ s : Tree A,
      ∀ x, s.run x = t.run (e x) ∧ s.cost x = t.cost (e x) := by
  obtain ⟨p,b,h⟩ := (signed_permutation e).mp iso
  induction t with
  | done a => exact ⟨.done a,fun _ => ⟨rfl,rfl⟩⟩
  | ask j l r lh rh =>
    obtain ⟨i,rfl⟩ := p.surjective j
    obtain ⟨a,ha⟩ := lh
    obtain ⟨c,hc⟩ := rh
    refine ⟨if b i then .ask i c a else .ask i a c, fun x => ?_⟩
    cases hb : b i <;> cases hx : x i <;>
      simp [Tree.run,Tree.cost,h,hb,hx,(ha x).1,(ha x).2,(hc x).1,(hc x).2]

/-- The nonlinear encoding in Section 12 has additive error at most one
in both directions, independently of the number of ordinary coordinates. -/
theorem within_one (i : A) (x y : A ⊕ Bool → Bool) :
    hammingDist (encode i x) (encode i y) ≤ hammingDist x y + 1 ∧
    hammingDist x y ≤ hammingDist (encode i x) (encode i y) + 1 := by
  have up := one_coordinate (.inl i) (encode i) (fun z _ h => encode_away i z h)
  exact ⟨up x y, by simpa only [reversible i _] using up (encode i x) (encode i y)⟩

theorem expansion_two (i : A) (x y : A ⊕ Bool → Bool) :
    hammingDist (encode i x) (encode i y) ≤ 2 * hammingDist x y := by
  by_cases h : x = y
  · simp [h]
  · have pos := hammingDist_pos.mpr h
    have up := (within_one i x y).1
    omega

/-- The bound is attained on an edge. -/
theorem tight (i : A) : ∃ x y, hammingDist x y = 1 ∧
    hammingDist (encode i x) (encode i y) = 2 := by
  let e := (reversible i).toPerm
  have no : ¬ (∀ x y, hammingDist x y = 1 → hammingDist (e x) (e y) = 1) :=
    fun h => nonaffine i (isometry_affine e ((Distortion.edges_iff_isometry e).mp h))
  obtain ⟨x,hx⟩ := not_forall.mp no
  obtain ⟨y,hy⟩ := not_forall.mp hx
  obtain ⟨one,bad⟩ := not_imp.mp hy
  have diff : x ≠ y := hammingDist_ne_zero.mp (by rw [one]; decide)
  have pos : 0 < hammingDist (e x) (e y) := hammingDist_pos.mpr (e.injective.ne diff)
  have up : hammingDist (e x) (e y) ≤ hammingDist x y + 1 := (within_one i x y).1
  refine ⟨x,y,one,?_⟩
  change hammingDist (e x) (e y) = 2
  omega

end Queries
end Neo.Geometry.Rigidity
