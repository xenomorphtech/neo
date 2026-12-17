module

public import Neo.Geometry.Queries
public import Neo.Geometry.Stability

/-!
# One representation for several questions

The encoder sees the state before the question is chosen. The decoder for
each question can read at most one coordinate. We allow unused codewords.
-/

@[expose] public section

namespace Neo.Geometry.Joint
open Finset

variable {X B Z I J R : Type}

/-- A decoder with a hard cap on the number of reads of the stored word. -/
def Readable (e : X → I → Bool) (f : X → Bool) (k : ℕ) : Prop :=
  ∃ t : Tree I, (∀ w, t.cost w ≤ k) ∧ ∀ x, t.run (e x) = f x

theorem one_iff (e : X → I → Bool) (f : X → Bool) :
    Readable e f 1 ↔ (∃ a, ∀ x, f x = a) ∨ ∃ i b, ∀ x, f x = xor b (e x i) := by
  constructor
  · rintro ⟨t, budget, right⟩
    cases t with
    | done a => exact Or.inl ⟨a, fun x => (right x).symm⟩
    | ask i l r =>
      have hl := budget (fun _ => false)
      have hr := budget (fun _ => true)
      cases l with
      | ask => simp [Tree.cost] at hl
      | done a =>
        cases r with
        | ask => simp [Tree.cost] at hr
        | done b =>
          by_cases h : a = b
          · exact Or.inl ⟨b, fun x => by simp [← right,Tree.run,h]⟩
          · refine Or.inr ⟨i, a, fun x => ?_⟩
            rw [← right]
            cases a <;> cases b <;> cases hw : e x i <;> simp_all [Tree.run]
  · rintro (⟨a,h⟩ | ⟨i,b,h⟩)
    · exact ⟨.done a, fun _ => by simp [Tree.cost], fun x => (h x).symm⟩
    · refine ⟨.ask i (.done b) (.done (!b)), ?_, ?_⟩
      · intro w
        simp [Tree.cost]
      · intro x
        rw [h]
        cases b <;> cases hw : e x i <;> simp [Tree.run,hw]

/-- Remove constants, duplicates and complements before counting questions. -/
structure Irredundant (f : X → J → Bool) : Prop where
  varies : ∀ j a, ¬∀ x, f x j = a
  distinct : ∀ j k b, (∀ x, f x j = xor b (f x k)) → j = k

def lookup (p : J ↪ I) (b : J → Bool) (w : I → Bool) (j : J) : Bool := xor (b j) (w (p j))

def Simultaneous (e : X → I → Bool) (f : X → J → Bool) : Prop :=
  ∀ j, Readable e (fun x => f x j) 1

theorem simultaneous_iff (e : X → I → Bool) (f : X → J → Bool) (hf : Irredundant f) :
    Simultaneous e f ↔ ∃ (p : J ↪ I) (b : J → Bool), ∀ x, f x = lookup p b (e x) := by
  constructor
  · intro h
    have single (j : J) : ∃ i b, ∀ x, f x j = xor b (e x i) :=
      ((one_iff _ _).mp (h j)).resolve_left fun ⟨a,ha⟩ => hf.varies j a ha
    choose p b eq using single
    have inj : Function.Injective p := by
      intro j k he
      apply hf.distinct j k (xor (b j) (b k))
      intro x
      simp [eq,he]
    exact ⟨⟨p,inj⟩,b,fun x => funext fun j => eq j x⟩
  · rintro ⟨p,b,h⟩ j
    exact (one_iff _ _).mpr (Or.inr ⟨p j,b j,fun x => congrFun (h x) j⟩)

section Fibers
variable [Fintype X] [Fintype B] [DecidableEq B] [Fintype Z]

/-- Number of occurrences of a label, including zero for absent labels. -/
def count (f : X → B) (b : B) : ℕ := Fintype.card {x // f x = b}

theorem count_sum (f : X → B) : ∑ b, count f b = Fintype.card X := by
  rw [← Fintype.card_congr (Equiv.sigmaFiberEquiv f), Fintype.card_sigma]
  rfl

omit [Fintype B] in
theorem count_le (f : X → B) (g : Z → B) (e : X ↪ Z) (h : ∀ x, f x = g (e x)) (b : B) :
    count f b ≤ count g b := by
  apply Fintype.card_le_of_injective (fun x => ⟨e x, by rw [← h]; exact x.property⟩)
  exact fun _ _ he => Subtype.ext (e.injective (congrArg Subtype.val he))

omit [Fintype B] in
theorem count_eq (f : X → B) (g : Z → B) (e : X ≃ Z) (h : ∀ x, f x = g (e x)) (b : B) :
    count f b = count g b :=
  Fintype.card_congr (Equiv.subtypeEquiv e fun x => by rw [h])

omit [Fintype B] in
theorem embed_block (f : X → B) (cap : ∀ b, count f b ≤ Fintype.card Z) :
    ∃ e : X ↪ B × Z, ∀ x, (e x).1 = f x := by
  let pieces (b : B) : {x // f x = b} ↪ Z :=
    Classical.choice (Function.Embedding.nonempty_of_card_le (cap b))
  let pack : (Σ b, {x // f x = b}) ↪ (Σ _ : B, Z) :=
    Function.Embedding.sigmaMap (Function.Embedding.refl B) pieces
  exact ⟨((Equiv.sigmaFiberEquiv f).symm.toEmbedding.trans pack).trans
    (Equiv.sigmaEquivProd B Z).toEmbedding, fun _ => rfl⟩

omit [Fintype B] in
theorem full_block (f : X → B) (cap : ∀ b, count f b = Fintype.card Z) :
    ∃ e : X ≃ B × Z, ∀ x, (e x).1 = f x := by
  let pieces (b : B) : {x // f x = b} ≃ Z := Fintype.equivOfCardEq (cap b)
  exact ⟨((Equiv.sigmaFiberEquiv f).symm.trans (Equiv.sigmaCongrRight pieces)).trans
    (Equiv.sigmaEquivProd B Z), fun _ => rfl⟩

end Fibers

variable [Fintype J] [DecidableEq J] [Fintype R] [DecidableEq R]

theorem lookup_count (p : J ↪ (J ⊕ R)) (b y : J → Bool) :
    count (lookup p b) y = Fintype.card (R → Bool) := by
  have same (z : J → Bool) : count (lookup p b) z = count (lookup p b) y := by
    let mask := Function.extend p (fun j => xor (z j) (y j)) (fun _ => false)
    apply Fintype.card_congr (Equiv.subtypeEquiv (Stability.shift_twice mask).toPerm ?_)
    intro w
    change lookup p b w = z ↔ lookup p b (Stability.shift mask w) = y
    rw [funext_iff, funext_iff]
    apply forall_congr'
    intro j
    simp only [lookup,Stability.shift,mask,p.injective.extend_apply]
    cases z j <;> cases y j <;> cases b j <;> cases w (p j) <;> decide
  apply Nat.eq_of_mul_eq_mul_left (Fintype.card_pos (α := J → Bool))
  calc
    _ = ∑ z, count (lookup p b) z := by simp [same]
    _ = _ := by
      rw [count_sum,Fintype.card_congr (Equiv.sumArrowEquivProdArrow J R Bool),
        Fintype.card_prod]

variable [Fintype X] (R) (f : X → J → Bool)

/-- Additional coordinates buy room for the most frequent answer pattern. -/
theorem embedding_iff (hf : Irredundant f) :
    (∃ e : X ↪ (J ⊕ R → Bool), Simultaneous e f) ↔
      ∀ y, count f y ≤ Fintype.card (R → Bool) := by
  constructor
  · rintro ⟨e,h⟩ y
    obtain ⟨p,b,he⟩ := (simultaneous_iff _ _ hf).mp h
    exact (count_le _ _ e he y).trans_eq (lookup_count p b y)
  · intro h
    obtain ⟨e,he⟩ := embed_block f h
    refine ⟨e.trans (Equiv.sumArrowEquivProdArrow J R Bool).symm.toEmbedding, fun j =>
      (one_iff _ _).mpr (Or.inr ⟨Sum.inl j,false,fun x => ?_⟩)⟩
    rw [Bool.false_xor]
    exact (congrFun (he x) j).symm

/-- A full reversible code has no unused words. All patterns must be equally frequent. -/
theorem bijection_iff (hf : Irredundant f) :
    (∃ e : X ≃ (J ⊕ R → Bool), Simultaneous e f) ↔
      ∀ y, count f y = Fintype.card (R → Bool) := by
  constructor
  · rintro ⟨e,h⟩ y
    obtain ⟨p,b,he⟩ := (simultaneous_iff _ _ hf).mp h
    exact (count_eq _ _ e he y).trans (lookup_count p b y)
  · intro h
    obtain ⟨e,he⟩ := full_block f h
    refine ⟨e.trans (Equiv.sumArrowEquivProdArrow J R Bool).symm, fun j =>
      (one_iff _ _).mpr (Or.inr ⟨Sum.inl j,false,fun x => ?_⟩)⟩
    rw [Bool.false_xor]
    exact (congrFun (he x) j).symm

end Neo.Geometry.Joint
