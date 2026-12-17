module

public import Neo.Geometry.Learning

/-!
# Collisions under ten fixed inspections

Every nonzero quadratic difference witnessing a collision produces
collisions for at least 384 of the 896 optimal tables. A binary record
cannot split the two endpoints of such a pair.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Four
open Finset

/-- Count templates satisfying a condition on the six cross terms.
The constant and the four linear parameters are free. -/
def templates (P : Shape → Bool) := univ.filter fun p : Params => P p.2.2

theorem template_count (P : Shape → Bool) :
    (templates P).card = 32 * (univ.filter fun h : Shape => P h).card := by
  simp only [templates,card_filter,Params,Fintype.sum_prod_type]
  simp [Point,Word,← mul_assoc]

def pool := templates valid

theorem in_pool (p : Params) : p ∈ pool ↔ Flat (encode p) := by
  simp [pool,templates,flat_encode]

theorem population : pool.card = 896 := by
  have count := good_count
  rw [Fintype.card_subtype] at count
  rw [pool,template_count,count]

def partnered (h : Shape) := templates (fun k => valid k && valid (combine k h))

theorem in_partnered (p : Params) (h : Shape) :
    p ∈ partnered h ↔ p ∈ pool ∧ valid (combine p.2.2 h) = true := by
  simp [partnered,templates,pool]

set_option maxRecDepth 4000 in
theorem overlap_count : ∀ h : Shape,
    12 ≤ (univ.filter fun k => valid k && valid (combine k h)).card := by
  simp only [card_filter,Shape,Triple,Fintype.sum_prod_type,Fintype.sum_bool]
  decide +kernel

theorem partnered_lower (h : Shape) : 384 ≤ (partnered h).card := by
  rw [partnered,template_count]
  exact Nat.mul_le_mul_left 32 (overlap_count h)

def shift (p d : Params) : Params :=
  (p.1 ^^ d.1,plus p.2.1 d.2.1,combine p.2.2 d.2.2)

local instance : Std.Commutative Bool.xor := ⟨Bool.xor_comm⟩

theorem encode_shift (p d : Params) : encode (shift p d) = diff (encode p) (encode d) := by
  funext x
  simp only [encode,shift,twist,diff,label_plus,quad_combine]
  ac_rfl

theorem losing_pair {X : Type} [Fintype X] (small : Fintype.card X ≤ 10) (loc : X → Point) :
    ∃ d : Params, (∃ x, encode d x = true) ∧ ∀ i, encode d (loc i) = false := by
  have bad : ¬ Identifies (fun e => e ∘ loc) :=
    fun good => (Nat.not_succ_le_self 10) ((eleven_necessary loc good).trans small)
  unfold Identifies at bad
  push Not at bad
  obtain ⟨e,f,he,hf,same,ne⟩ := bad
  obtain ⟨d,eq⟩ := (checks_iff _).mp (checks_diff _ _ (flat_checks _ he) (flat_checks _ hf))
  refine ⟨d,?_,?_⟩
  · obtain ⟨x,different⟩ := Function.ne_iff.mp ne
    exact ⟨x,by simp [eq,diff,different]⟩
  · intro i
    have atx : e (loc i) = f (loc i) := congrFun same i
    simp [eq,diff,atx]

theorem collision_bound {A B : Type} [DecidableEq B] (s t : Finset A) (f : A → B)
    (sub : t ⊆ s) (collision : ∀ x ∈ t, ∃ y ∈ s, x ≠ y ∧ f x = f y) :
    2 * (s.image f).card + t.card ≤ 2 * s.card := by
  have map : Set.MapsTo f ↑t ↑(s.image f) := fun x hx => mem_image_of_mem _ (sub hx)
  have each (b : B) (hb : b ∈ s.image f) :
      2 + (t.filter fun x => f x = b).card ≤ 2 * (s.filter fun x => f x = b).card := by
    have lt := card_le_card (filter_subset_filter (fun x => f x = b) sub)
    by_cases h : (t.filter fun x => f x = b).Nonempty
    · obtain ⟨x,hx⟩ := h
      obtain ⟨a,e⟩ := mem_filter.mp hx
      obtain ⟨y,hy,ne,eq⟩ := collision x a
      have pair : 1 < (s.filter fun x => f x = b).card :=
        one_lt_card.mpr ⟨x,mem_filter.mpr ⟨sub a,e⟩,y,mem_filter.mpr ⟨hy,eq.symm.trans e⟩,ne⟩
      omega
    · obtain ⟨x,hx,rfl⟩ := mem_image.mp hb
      have pos : 0 < (s.filter fun y => f y = f x).card :=
        card_pos.mpr ⟨x,mem_filter.mpr ⟨hx,rfl⟩⟩
      rw [not_nonempty_iff_eq_empty.mp h,card_empty]
      omega
  have total := sum_le_sum (s := s.image f) each
  rw [sum_add_distrib,← mul_sum,← card_eq_sum_card_image,← card_eq_sum_card_fiberwise map,
    sum_const,nsmul_eq_mul,Nat.cast_id,mul_comm _ 2] at total
  exact total

def records {X : Type} [Fintype X] (loc : X → Point) :=
  pool.image fun p => encode p ∘ loc

theorem ten_fixed_upper {X : Type} [Fintype X] (small : Fintype.card X ≤ 10) (loc : X → Point) :
    (records loc).card ≤ 704 := by
  obtain ⟨d,⟨x,nonzero⟩,miss⟩ := losing_pair small loc
  have sub : partnered d.2.2 ⊆ pool := fun p hp => ((in_partnered _ _).mp hp).1
  have bounded := collision_bound pool (partnered d.2.2) (fun p => encode p ∘ loc) sub (by
    intro p hp
    refine ⟨shift p d,(in_pool _).mpr ((flat_encode _).mpr ((in_partnered _ _).mp hp).2),?_,?_⟩
    · intro eq
      have same := congrArg (fun q => encode q x) eq
      change encode p x = encode (shift p d) x at same
      simp [encode_shift,diff,nonzero] at same
    · funext i
      simp [encode_shift,diff,miss])
  change 2 * (records loc).card + _ ≤ _ at bounded
  rw [population] at bounded
  have overlap := partnered_lower d.2.2
  omega

end Neo.Geometry.Parity.Four
