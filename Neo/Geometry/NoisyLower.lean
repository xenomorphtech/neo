module

public import Neo.Geometry.Triangles

/-!
# Fourteen queries cannot always correct a single wrong table entry

The lower bound even allows the learner to know that exactly one error
occurred. Repeated inspections see the same wrong value.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Four
open Finset Plan
open Interactions (flip_away flip_here)

/-- The complete observed table has exactly one persistent error. -/
def OneError (e y : Table) : Prop := ∃ z, Interactions.flip z e = y

def Outside (e y : Table) (s : Finset Point) : Prop := ∀ i ∉ s, y i = e i

/-- Only pairs of scenarios with identical previous observations are compared.
The previous answers agree with the baseline e outside the remaining set s. -/
def CorrectFrom (t : Study) (e : Table) (s : Finset Point) : Prop :=
  ∀ f g y z : Table, Flat f → Flat g → OneError f y → OneError g z →
    Outside e y s → Outside e z s → t.record y = t.record z → f = g

def CorrectOne (t : Study) : Prop :=
  ∀ f g y z : Table, Flat f → Flat g → OneError f y → OneError g z →
    t.record y = t.record z → f = g

theorem one_outside (e : Table) {s : Finset Point} {x : Point} (hx : x ∈ s) :
    Outside e (Interactions.flip x e) s := by
  intro i hi
  exact flip_away (by rintro rfl; contradiction) _

theorem three_outside (e : Table) {s : Finset Point} {x a b : Point}
    (hx : x ∈ s) (ha : a ∈ s) (hb : b ∈ s) : Outside e (tripleInput e x a b) s := by
  intro i hi
  have ia : i ≠ a := by rintro rfl; contradiction
  have ib : i ≠ b := by rintro rfl; contradiction
  rw [tripleInput,pair_away _ _ _ _ ia ib]
  exact one_outside _ hx _ hi

theorem separates_three (t : Study) (e : Table) (he : Flat e) (s : Finset Point)
    (ok : CorrectFrom t e s) {x a b : Point} (hx : x ∈ s) (ha : a ∈ s) (hb : b ∈ s)
    (h : Triangle e x a b) :
    t.record (Interactions.flip x e) ≠ t.record (tripleInput e x a b) := by
  intro eq
  exact neighbor_ne _ _ _ _ h (ok _ _ _ _ he (flat_neighbor e he h)
    ⟨x,rfl⟩ ⟨_,neighbor_seen _ _ _ _⟩ (one_outside _ hx) (three_outside _ hx ha hb) eq)

theorem opposite_branch (x : Point) (u : Bool → Study) (e : Table) (he : Flat e)
    (s : Finset Point) (ok : CorrectFrom (ask x u) e s)
    (hx : x ∈ s) (no : ¬HasTriangle e (s.erase x)) :
    PairTest (u (!e x)) (s.erase x) (Triangle e x) (Interactions.flip x e) := by
  have here (a b : Point) (ha : a ∈ s.erase x) (hb : b ∈ s.erase x) :
      tripleInput e x a b x = !e x := by
    rw [tripleInput,pair_away _ _ _ _ (mem_erase.mp ha).1.symm (mem_erase.mp hb).1.symm,flip_here]
  constructor
  · intro a ha b hb h eq
    exact separates_three _ _ he s ok hx (mem_erase.mp ha).2 (mem_erase.mp hb).2 h
      (child_eq x u (flip_here _ _) (here _ _ ha hb) eq)
  · intro a ha b hb c hc ab ac bc eq
    have outside := three_outside e hx (mem_erase.mp ha).2 (mem_erase.mp hb).2
    have outside' := three_outside e hx (mem_erase.mp ha).2 (mem_erase.mp hc).2
    exact different_neighbors _ ab ac bc (fun h => no ⟨a,ha,b,hb,c,hc,h⟩)
      (ok _ _ _ _ (flat_neighbor _ he ab) (flat_neighbor _ he ac)
        ⟨_,neighbor_seen _ _ _ _⟩ ⟨_,neighbor_seen _ _ _ _⟩ outside outside'
        (child_eq x u (here _ _ ha hb) (here _ _ ha hc) eq))

theorem same_branch (x : Point) (u : Bool → Study) (e : Table) (s : Finset Point)
    (ok : CorrectFrom (ask x u) e s) : CorrectFrom (u (e x)) e (s.erase x) := by
  intro f g y z hf hg fy gz hy hz eq
  have prev (r : Table) (h : Outside e r (s.erase x)) : Outside e r s :=
    fun i hi => h i (fun inside => hi (mem_erase.mp inside).2)
  exact ok _ _ _ _ hf hg fy gz (prev _ hy) (prev _ hz)
    (child_eq x u (hy _ (notMem_erase _ _)) (hz _ (notMem_erase _ _)) eq)

/-- Keep giving the baseline answer as long as a triangle remains.
At the last such query the opposite answer leaves a hidden-pair problem. -/
theorem triangle_lower (t : Study) (e : Table) (he : Flat e) (s : Finset Point)
    (yes : HasTriangle e s) (ok : CorrectFrom t e s) : s.card ≤ t.depth + 1 := by
  induction t generalizing s with
  | stop =>
    obtain ⟨x,hx,a,ha,b,hb,h⟩ := yes
    exact (separates_three _ _ he _ ok hx ha hb h rfl).elim
  | ask x u ih =>
    by_cases rest : HasTriangle e (s.erase x)
    · have bound := ih (e x) _ rest (same_branch _ _ _ _ ok)
      have le := child x u (e x)
      by_cases hx : x ∈ s
      · have := card_erase_add_one hx
        omega
      · rw [erase_eq_of_notMem hx] at bound
        omega
    · have hx := (touches _ _ _ yes rest).1
      have pair := opposite_branch _ _ _ he _ ok hx rest
      have bound := hidden_pair _ _ _ _ (linked _ he _ _ yes rest) pair
      have := card_erase_add_one hx
      have le := child x u (!e x)
      omega

/-- The budget is required only on realizable corrupted observations. -/
theorem noisy_lower (t : Study) (ok : CorrectOne t) (k : ℕ)
    (budget : ∀ e y, Flat e → OneError e y → (t.record y).length ≤ k) : 15 ≤ k := by
  have correct : CorrectFrom (t.truncate k) exampleTable univ := by
    intro f g y z hf hg fy gz _ _ eq
    rw [truncate_record _ _ _ (budget _ _ hf fy),truncate_record _ _ _ (budget _ _ hg gz)] at eq
    exact ok _ _ _ _ hf hg fy gz eq
  have bound := triangle_lower _ _ example_flat _ example_triangle correct
  rw [card_univ,show Fintype.card Point = 16 by simp [Point,Word]] at bound
  have costs := t.truncate_depth k
  omega

end Neo.Geometry.Parity.Four
