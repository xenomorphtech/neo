/-
Counting probability on finite spaces (Mathlib-backed).

For a finite sample space `Ω` the probability of an event is the count of its support
divided by `Fintype.card Ω`, as a rational.  Decidability is fixed to `Classical.decPred`
inside `P` and `fibers`, so these terms carry no instance arguments and statements from
different files match syntactically.
-/
import Mathlib.Data.Fintype.Card
import Mathlib.Data.Fintype.Perm
import Mathlib.Tactic

open scoped Classical

namespace Neo

variable {Ω : Type*} [Fintype Ω] [Nonempty Ω]

omit [Nonempty Ω] in
/-- Counting probability of an event on a finite space. -/
noncomputable def P (E : Ω → Prop) : ℚ :=
  (@Finset.filter Ω E (Classical.decPred E) Finset.univ).card / Fintype.card Ω

omit [Nonempty Ω] in
/-- The fiber `X ⁻¹(a)` as a `Finset`. -/
noncomputable def fibers {α : Type*} (X : Ω → α) (a : α) : Finset Ω :=
  @Finset.filter Ω (fun ω => X ω = a) (Classical.decPred (fun ω => X ω = a)) Finset.univ

omit [Nonempty Ω] in
lemma P_fibers {α : Type*} (X : Ω → α) (a : α) : P (fun ω => X ω = a) = (fibers X a).card / Fintype.card Ω := rfl

omit [Nonempty Ω] in
lemma mem_fibers {α : Type*} [DecidableEq α] (X : Ω → α) (a : α) (ω : Ω) :
    ω ∈ fibers X a ↔ X ω = a := by
  unfold fibers
  simp

omit [Nonempty Ω] in
lemma P_congr {E F : Ω → Prop} (h : ∀ ω, E ω ↔ F ω) : P E = P F := by
  unfold P
  have hf : @Finset.filter Ω E (Classical.decPred E) Finset.univ
      = @Finset.filter Ω F (Classical.decPred F) Finset.univ := by
    rw [Finset.filter_congr_decidable]
    ext ω
    simp only [Finset.mem_filter, Finset.mem_univ, true_and, h ω]
  rw [hf]

omit [Nonempty Ω] in
/-- Probability of an event that never holds is zero. -/
lemma P_eq_zero {E : Ω → Prop} (h : ∀ ω, ¬ E ω) : P E = 0 := by
  unfold P
  simp [Finset.filter_eq_empty_iff.mpr, h]

lemma P_const (c : Ω) (x : Ω) : P (fun _ : Ω => c = x) = if c = x then 1 else 0 := by
  unfold P
  by_cases h : c = x <;> simp [h]

lemma P_univ : P (fun _ : Ω => True) = 1 := by
  unfold P
  simp

omit [Nonempty Ω] in
/-- Relabelling the sample space by a bijection does not change probabilities. -/
lemma P_comp_equiv (e : Ω ≃ Ω) (E : Ω → Prop) : P (fun ω => E (e ω)) = P E := by
  unfold P
  have key : (@Finset.filter Ω (fun ω => E (e ω)) (Classical.decPred _) Finset.univ).card
      = (@Finset.filter Ω E (Classical.decPred E) Finset.univ).card := by
    refine Finset.card_bij (fun ω _ => e ω) (fun ω h => ?_) (fun ω _ ω' _ h => e.injective h)
      (fun b hb => ⟨e.symm b, ?_, e.apply_symm_apply b⟩)
    · simpa only [Finset.mem_filter, Finset.mem_univ, true_and] using h
    · simpa only [Finset.mem_filter, Finset.mem_univ, true_and, e.apply_symm_apply] using
        (Finset.mem_filter.mp hb).2
  rw [key]

omit [Nonempty Ω] in
/-- A random variable is uniform if every value has probability 1 / |range|. -/
def Uniform {α : Type*} [Fintype α] (X : Ω → α) : Prop :=
  ∀ a : α, P (fun ω => X ω = a) = 1 / Fintype.card α

omit [Nonempty Ω] in
/-- Two random variables are independent if the joint law factorises. -/
def Indep {α β : Type*} [Fintype α] [Fintype β] (X : Ω → α) (Y : Ω → β) : Prop :=
  ∀ a : α, ∀ b : β,
    P (fun ω => X ω = a ∧ Y ω = b) = P (fun ω => X ω = a) * P (fun ω => Y ω = b)

omit [Nonempty Ω] in
lemma Uniform.congr {α : Type*} [Fintype α] {X Y : Ω → α} (h : ∀ ω, X ω = Y ω) (hu : Uniform X) :
    Uniform Y := fun a => by
  show P (fun ω => Y ω = a) = 1 / Fintype.card α
  rw [← hu a]
  exact P_congr (fun ω => by rw [h ω])

omit [Nonempty Ω] in
/-- Uniformity is preserved by relabelling the sample space. -/
lemma Uniform.comp_equiv {α : Type*} [Fintype α] (e : Ω ≃ Ω) {X : Ω → α} (hu : Uniform X) :
    Uniform (fun ω => X (e ω)) := fun a => by
  show P (fun ω => X (e ω) = a) = 1 / Fintype.card α
  rw [← hu a]
  exact P_comp_equiv e (fun ω => X ω = a)

/-- Uniformity of `X` expressed as a fiber-cardinality identity. -/
lemma uniform_iff_fibers {α : Type*} [Fintype α] [Nonempty α] (X : Ω → α) :
    Uniform X ↔ ∀ a : α, (fibers X a).card * Fintype.card α = Fintype.card Ω := by
  have hΩ : (0 : ℚ) < Fintype.card Ω := by exact_mod_cast Fintype.card_pos (α := Ω)
  have hα : (0 : ℚ) < Fintype.card α := by exact_mod_cast Fintype.card_pos (α := α)
  constructor
  · intro h a
    have := h a
    rw [P_fibers, div_eq_div_iff (ne_of_gt hΩ) (ne_of_gt hα), one_mul] at this
    exact_mod_cast this
  · intro h a
    show P (fun ω => X ω = a) = 1 / Fintype.card α
    rw [P_fibers, div_eq_div_iff (ne_of_gt hΩ) (ne_of_gt hα), one_mul]
    have := h a
    exact_mod_cast this

omit [Nonempty Ω] in
/-- The space is the disjoint union of the fibers of any map into a finite type. -/
lemma card_eq_sum_fibers {α : Type*} [Fintype α] (X : Ω → α) :
    (Finset.univ : Finset Ω).card = ∑ a : α, (fibers X a).card := by
  have hf : (Finset.univ : Finset Ω).card
      = (Finset.univ.sigma fun a : α => fibers X a).card := by
    refine Finset.card_bij (fun ω _ => Sigma.mk (X ω) ω) (fun ω _ => ?_)
      (fun ω _ ω' _ h => congrArg Sigma.snd h) (fun b hb => ?_)
    · exact Finset.mem_sigma.mpr ⟨Finset.mem_univ _, (mem_fibers _ _ _).mpr rfl⟩
    · show ∃ ω : Ω, ∃ (_ : ω ∈ Finset.univ), Sigma.mk (X ω) ω = b
      obtain ⟨a, ω⟩ := b
      obtain ⟨_, h2⟩ := Finset.mem_sigma.mp hb
      exact ⟨ω, Finset.mem_univ _, by rw [(mem_fibers _ _ _).mp h2]⟩
  rw [hf, Finset.card_sigma]

/-- A map whose fibers all have the same size pushes uniform to uniform. -/
lemma uniform_of_fibers_eq {α : Type*} [Fintype α] [Nonempty α] (X : Ω → α)
    (h : ∀ a b : α, (fibers X a).card = (fibers X b).card) : Uniform X := by
  have hf : Fintype.card Ω
      = Fintype.card α * (fibers X (Classical.arbitrary α)).card := by
    have hf0 := card_eq_sum_fibers X
    rw [Finset.card_univ, Finset.sum_congr rfl (fun a _ => h a (Classical.arbitrary α)),
      Finset.sum_const, nsmul_eq_mul, Finset.card_univ] at hf0
    simpa using hf0
  rw [uniform_iff_fibers]
  intro a
  rw [h a (Classical.arbitrary α), Nat.mul_comm]
  exact hf.symm

lemma uniform_of_equiv {α : Type*} [Fintype α] [Nonempty α] (e : Ω ≃ α) : Uniform e := by
  have : ∀ a : α, fibers e a = {e.symm a} := by
    intro a
    ext ω
    simp [mem_fibers, Equiv.eq_symm_apply]
  refine uniform_of_fibers_eq e (fun a b => ?_)
  simp [this]

/-- Adding a first component does not affect uniformity of the second. -/
lemma Uniform.fst_prod {α : Type*} [Fintype α] [Nonempty α] {X : Ω → α}
    (hu : Uniform X) {γ : Type} [Fintype γ] [Nonempty γ] : Uniform (fun p : γ × Ω => X p.2) := by
  rw [uniform_iff_fibers]
  intro a
  have hf : (fibers (fun p : γ × Ω => X p.2) a).card = Fintype.card γ * (fibers X a).card := by
    have hf0 : (fibers (fun p : γ × Ω => X p.2) a).card = ((Finset.univ : Finset γ) ×ˢ fibers X a).card := by
      refine Finset.card_bij (fun p _ => p) (fun p hp => ?_) (fun p _ q _ h => h) (fun b hb => ?_)
      · exact Finset.mem_product.mpr ⟨Finset.mem_univ _,
          (mem_fibers X a p.2).mpr ((mem_fibers (fun p : γ × Ω => X p.2) a p).mp hp)⟩
      · exact ⟨b, (mem_fibers (fun p : γ × Ω => X p.2) a b).mpr ((mem_fibers X a b.2).mp (Finset.mem_product.mp hb).2), rfl⟩
    rw [hf0, Finset.card_product, Finset.card_univ]
  rw [hf]
  have hn := (uniform_iff_fibers X).mp hu a
  simp only [← hn, mul_assoc, Fintype.card_prod]

omit [Nonempty Ω] in
/-- Joint probability of `X = y` with a fixed first component. -/
lemma P_prod_fst {α β : Type*} [Fintype β] [Nonempty β] (X : β → α) (y : α)
    {γ : Type*} [Fintype γ] [Nonempty γ] (c : γ) :
    P (fun p : γ × β => X p.2 = y ∧ p.1 = c) = (1 / Fintype.card γ) * P (fun ω => X ω = y) := by
  unfold P
  have hf : (@Finset.filter (γ × β) (fun p => X p.2 = y ∧ p.1 = c) (Classical.decPred _) Finset.univ).card
      = (@Finset.filter β (fun ω => X ω = y) (Classical.decPred _) Finset.univ).card := by
    refine Finset.card_bij (fun p _ => p.2) (fun p hp => ?_)
      (fun p hp q hq h => Prod.ext (by
        simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hp hq
        exact hp.2.trans hq.2.symm) h)
      (fun b hb => ⟨(c, b), by
        simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hb ⊢
        exact ⟨hb, trivial⟩, rfl⟩)
    · simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hp ⊢
      exact hp.1
  rw [hf, Fintype.card_prod]
  have hγ : (0 : ℚ) < Fintype.card γ := by exact_mod_cast Fintype.card_pos (α := γ)
  have hβ : (0 : ℚ) < Fintype.card β := by exact_mod_cast Fintype.card_pos (α := β)
  field_simp
  push_cast
  ring

/-- Independence of a uniform variable from a constant variable. -/
lemma indeep_const {α β : Type*} [Fintype α] [Fintype β] (X : Ω → α) (c : β) (hu : Uniform X) :
    Indep X (fun _ : Ω => c) := by
  unfold Indep
  intro a b
  by_cases h : c = b
  · subst h
    show P (fun ω => X ω = a ∧ c = c) = P (fun ω => X ω = a) * P (fun _ : Ω => c = c)
    have e1 : P (fun ω : Ω => X ω = a ∧ c = c) = P (fun ω => X ω = a) :=
      P_congr (fun ω => by simp)
    have e2 : P (fun _ : Ω => c = c) = 1 := by unfold P; simp
    rw [e1, e2, mul_one]
  · have h1 : P (fun ω : Ω => X ω = a ∧ c = b) = 0 := P_eq_zero (fun ω => by simp [h])
    have h2 : P (fun _ : Ω => c = b) = 0 := P_eq_zero (fun ω => by simp [h])
    show P (fun ω => X ω = a ∧ c = b) = P (fun ω => X ω = a) * P (fun _ : Ω => c = b)
    rw [h1, h2, mul_zero]

omit [Nonempty Ω] in
/-- Independence is symmetric. -/
lemma Indep.symm {α β : Type*} [Fintype α] [Fintype β] {X : Ω → α} {Y : Ω → β} (h : Indep X Y) :
    Indep Y X := by
  unfold Indep
  intro b a
  show P (fun ω => Y ω = b ∧ X ω = a) = P (fun ω => Y ω = b) * P (fun ω => X ω = a)
  rw [P_congr (fun ω : Ω => (⟨fun hh => ⟨hh.2, hh.1⟩, fun hh => ⟨hh.2, hh.1⟩⟩ :
    Y ω = b ∧ X ω = a ↔ X ω = a ∧ Y ω = b)), h a b, mul_comm]

end Neo
