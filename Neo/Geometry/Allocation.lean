module

public import Neo.Geometry.Joint

/-!
# Sharp agreement for a fixed decoder

We choose an injective encoder to maximize whole-label accuracy. The two
finite populations may have different sizes. A single swap improves any
assignment which leaves a compatible pair of unmatched labels.
-/

@[expose] public section

namespace Neo.Geometry.Joint
open Finset

variable {X B Z : Type} [Fintype X] [Fintype Z] [DecidableEq B]
variable (f : X → B) (g : Z → B)

def agreements (e : X ↪ Z) : Finset X := univ.filter fun x => f x = g (e x)

omit [Fintype Z] in
@[simp] theorem mem_agreements (e : X ↪ Z) (x : X) :
    x ∈ agreements f g e ↔ f x = g (e x) := by simp [agreements]

/-- Every label has used all its sources or all its destinations. -/
def Saturated (e : X ↪ Z) : Prop :=
  ∀ b, (∀ x, f x = b → x ∈ agreements f g e) ∨
    (∀ z, g z = b → ∃ y ∈ agreements f g e, e y = z)

omit [Fintype Z] in
theorem saturated_of_optimal (e : X ↪ Z)
    (best : ∀ d, (agreements f g d).card ≤ (agreements f g e).card) :
    Saturated f g e := by
  classical
  intro b
  by_cases h : ∀ x, f x = b → x ∈ agreements f g e
  · exact Or.inl h
  right
  push Not at h
  obtain ⟨x,hx,miss⟩ := h
  intro z hz
  by_contra used
  let d := e.trans (Equiv.swap (e x) z).toEmbedding
  have keep : agreements f g e ⊆ agreements f g d := by
    intro y hy
    have first : e y ≠ e x := fun eq => miss (e.injective eq ▸ hy)
    have second : e y ≠ z := fun eq => used ⟨y,hy,eq⟩
    rw [mem_agreements]
    change f y = g (Equiv.swap (e x) z (e y))
    rw [Equiv.swap_apply_of_ne_of_ne first second]
    exact (mem_agreements _ _ _ _).mp hy
  have gain : x ∈ agreements f g d := by
    rw [mem_agreements]
    change f x = g (Equiv.swap (e x) z (e x))
    rw [Equiv.swap_apply_left, hx, hz]
  exact (best d).not_gt (card_lt_card ((ssubset_iff_of_subset keep).mpr ⟨x,gain,miss⟩))

variable [Fintype B]

def overlap : ℕ := ∑ b, min (count f b) (count g b)

omit [Fintype B] in
theorem slice_le (e : X ↪ Z) (b : B) :
    ((agreements f g e).filter fun x => f x = b).card ≤ min (count f b) (count g b) := by
  simp only [count,Fintype.card_subtype]
  refine le_min (card_le_card ?_) (card_le_card_of_injOn e ?_ e.injective.injOn)
  · exact fun x hx => mem_filter.mpr ⟨mem_univ _,(mem_filter.mp hx).2⟩
  · intro x hx
    obtain ⟨hm,hb⟩ := mem_filter.mp hx
    exact mem_filter.mpr ⟨mem_univ _, ((mem_agreements _ _ _ _).mp hm).symm.trans hb⟩

omit [Fintype B] in
theorem slice_eq (e : X ↪ Z) (h : Saturated f g e) (b : B) :
    ((agreements f g e).filter fun x => f x = b).card = min (count f b) (count g b) := by
  classical
  apply le_antisymm (slice_le f g e b)
  rcases h b with left | right
  · refine (min_le_left _ _).trans ?_
    rw [count,Fintype.card_subtype]
    apply card_le_card
    intro x hx
    have hb := (mem_filter.mp hx).2
    exact mem_filter.mpr ⟨left x hb,hb⟩
  · refine (min_le_right _ _).trans ?_
    rw [count,Fintype.card_subtype,← card_image_of_injective _ e.injective]
    apply card_le_card
    intro z hz
    have hb := (mem_filter.mp hz).2
    obtain ⟨x,hx,rfl⟩ := right z hb
    exact mem_image.mpr ⟨x,mem_filter.mpr ⟨hx,((mem_agreements _ _ _ _).mp hx).trans hb⟩,rfl⟩

omit [Fintype Z] in
theorem total_slices (e : X ↪ Z) :
    (∑ b, ((agreements f g e).filter fun x => f x = b).card) = (agreements f g e).card := by
  rw [sum_card_fiberwise_eq_card_filter]
  simp

theorem overlap_bound (e : X ↪ Z) : (agreements f g e).card ≤ overlap f g := by
  rw [← total_slices]
  exact sum_le_sum fun b _ => slice_le _ _ _ b

theorem overlap_attained (h : Fintype.card X ≤ Fintype.card Z) :
    ∃ e : X ↪ Z, (agreements f g e).card = overlap f g := by
  classical
  obtain ⟨init⟩ := Function.Embedding.nonempty_of_card_le h
  obtain ⟨e,_,best⟩ := exists_max_image univ (fun d => (agreements f g d).card)
    ⟨init,mem_univ _⟩
  have sat := saturated_of_optimal f g e (fun d => best d (mem_univ d))
  exact ⟨e, (total_slices f g e).symm.trans (sum_congr rfl fun b _ => slice_eq _ _ _ sat b)⟩

theorem overlap_bijection (h : Fintype.card X = Fintype.card Z) :
    ∃ e : X ≃ Z, (agreements f g e.toEmbedding).card = overlap f g := by
  obtain ⟨e,he⟩ := overlap_attained f g h.le
  exact ⟨Equiv.ofBijective e ((Fintype.bijective_iff_injective_and_card _).mpr
    ⟨e.injective,h⟩), he⟩

/-- Exact number of errors at the optimum, using truncated subtraction. -/
theorem overlap_add_excess :
    overlap f g + ∑ b, (count f b - count g b) = Fintype.card X := by
  rw [overlap, ← sum_add_distrib, ← count_sum f]
  exact sum_congr rfl fun _ _ => by omega

/-- For equal population sizes the deficit is half the L¹ discrepancy. -/
theorem overlap_twice :
    2 * overlap f g + ∑ b, ((count f b - count g b) + (count g b - count f b)) =
      Fintype.card X + Fintype.card Z := by
  rw [overlap,mul_sum,← sum_add_distrib,← count_sum f,← count_sum g,← sum_add_distrib]
  exact sum_congr rfl fun _ _ => by omega

variable {J R : Type} [Fintype J] [DecidableEq J] [Fintype R] [DecidableEq R]

/-- Distinct answer bits may be moved or complemented without changing the bound. -/
theorem lookup_overlap (u : X → J → Bool) (p : J ↪ (J ⊕ R)) (b : J → Bool) :
    overlap u (lookup p b) = ∑ y, min (count u y) (Fintype.card (R → Bool)) := by
  simp only [overlap,lookup_count]

end Neo.Geometry.Joint
