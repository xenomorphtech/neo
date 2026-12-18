import Neo.Probability
import Neo.Canonical
import Mathlib

open Finset
open scoped Classical

namespace Neo3.T9

theorem split_uniform {Ω B X : Type} [Fintype Ω] [Nonempty Ω]
    [Fintype B] [Nonempty B] [Fintype X] [Nonempty X] (e : Ω ≃ B × X) :
    Neo.Uniform (fun ω => (e ω).1) ∧
    Neo.Uniform (fun ω => (e ω).2) ∧
    Neo.Indep (fun ω => (e ω).1) (fun ω => (e ω).2) := by
  classical
  have first {C D : Type} [Fintype C] [Nonempty C] [Fintype D]
      (a : Ω ≃ C × D) : Neo.Uniform (fun ω => (a ω).1) := by
    apply (Neo.uniform_iff_fibers _).mpr
    intro c
    have hc : (Neo.fibers (fun ω => (a ω).1) c).card =
        (univ : Finset D).card := by
      refine Finset.card_bij (fun ω _ => (a ω).2)
        (fun _ _ => mem_univ _) ?_ ?_
      · intro ω hω η hη he
        apply a.injective
        exact Prod.ext (((Neo.mem_fibers _ _ _).mp hω).trans
          ((Neo.mem_fibers _ _ _).mp hη).symm) he
      · intro d _
        refine ⟨a.symm (c, d), ?_, ?_⟩
        · simp [Neo.mem_fibers]
        · simp
    rw [hc, card_univ, Fintype.card_congr a, Fintype.card_prod,
        Nat.mul_comm]
  have hb := first e
  have hx : Neo.Uniform (fun ω => (e ω).2) :=
    first (e.trans (Equiv.prodComm B X))
  refine ⟨hb, hx, ?_⟩
  intro b x
  have pair (ω : Ω) :
      ((e ω).1 = b ∧ (e ω).2 = x) ↔ e ω = (b, x) :=
    ⟨fun h => Prod.ext h.1 h.2,
     fun h => ⟨congrArg Prod.fst h, congrArg Prod.snd h⟩⟩
  rw [hb b, hx x, Neo.P_congr pair]
  rw [Neo.uniform_of_equiv e (b, x), Fintype.card_prod, Nat.cast_mul]
  simp [div_eq_mul_inv, mul_comm]

theorem window_count {Ω B X Y : Type} [Fintype Ω] [Fintype X] (e : Ω ≃ B × X) (Ynext : Ω → Y)
    (b : B) (y : Y) :
    let g : B → X → Y := fun c x => Ynext (e.symm (c, x))
    (∀ ω, Ynext ω = g (e ω).1 (e ω).2) ∧
    (Neo.fibers (fun ω => ((e ω).1, Ynext ω)) (b, y)).card =
      (Neo.fibers (g b) y).card := by
  classical
  intro g
  constructor
  · intro ω
    simp [g]
  · refine Finset.card_bij (fun ω _ => (e ω).2) ?_ ?_ ?_
    · intro ω hω
      have h := (Neo.mem_fibers _ _ _).mp hω
      have hb : (e ω).1 = b := congrArg Prod.fst h
      have hy : Ynext ω = y := congrArg Prod.snd h
      apply (Neo.mem_fibers _ _ _).mpr
      rw [← hb]
      simpa [g] using hy
    · intro ω hω η hη he
      have h₁ : (e ω).1 = b :=
        congrArg Prod.fst ((Neo.mem_fibers _ _ _).mp hω)
      have h₂ : (e η).1 = b :=
        congrArg Prod.fst ((Neo.mem_fibers _ _ _).mp hη)
      exact e.injective (Prod.ext (h₁.trans h₂.symm) he)
    · intro x hx
      have hy := (Neo.mem_fibers _ _ _).mp hx
      refine ⟨e.symm (b, x), ?_, ?_⟩
      · simp [Neo.mem_fibers, show Ynext (e.symm (b, x)) = y from hy]
      · simp

theorem common_factor_iff {I U V : Type} [Nonempty V]
    (u : I → U) (v : I → V) :
    (∃ f : U → V, ∀ i, v i = f (u i)) ↔
    (∀ i j, u i = u j → v i = v j) := by
  classical
  constructor
  · rintro ⟨f, hf⟩ i j hij
    rw [hf i, hf j, hij]
  · intro h
    let f : U → V := fun x =>
      if hx : ∃ i, u i = x then v (Classical.choose hx)
      else Classical.arbitrary V
    refine ⟨f, ?_⟩
    intro i
    have hi : ∃ j, u j = u i := ⟨i, rfl⟩
    dsimp only [f]
    rw [dite_eq_left_of_eq_true (eq_true hi)]
    exact h i _ (Classical.choose_spec hi).symm

theorem common_step {X Y : Type} [DecidableEq Y]
    (s : Finset X) (t : Finset Y) (f : X → Y)
    (h : ∀ x ∈ s, f x ∈ t) (p q : X → ℚ) :
    let d := Neo.Canonical.dist t
      (Neo.Canonical.push s f p) (Neo.Canonical.push s f q)
    d ≤ Neo.Canonical.dist s p q ∧
    (d = Neo.Canonical.dist s p q ↔
      ∀ y ∈ t, (∀ x ∈ s, f x = y → p x ≤ q x) ∨
               (∀ x ∈ s, f x = y → q x ≤ p x)) := by
  exact ⟨Neo.Canonical.contraction h p q,
         Neo.Canonical.equality_iff h p q⟩

end Neo3.T9
