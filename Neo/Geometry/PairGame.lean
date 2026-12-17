module

public import Neo.Geometry.PathCost

/-!
# Distinguishing no changes from a hidden pair

The allowed pairs are symmetric, and every third vertex is joined to
at least one endpoint of any allowed pair. A tree must distinguish
each pair from the baseline and pairs with a common endpoint from one
another. It may report the same answer for two disjoint pairs.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Four.Plan
open Finset
open Interactions (flip_away flip_here)

variable {X : Type}

def depth : Plan X → ℕ
  | stop => 0
  | ask _ next => max (depth (next false)) (depth (next true)) + 1

theorem child (x : X) (next : Bool → Plan X) (b : Bool) :
    (next b).depth + 1 ≤ (ask x next).depth := by
  rw [depth]
  cases b
  · exact Nat.add_le_add_right (le_max_left _ _) _
  · exact Nat.add_le_add_right (le_max_right _ _) _

def truncate (t : Plan X) : ℕ → Plan X
  | 0 => stop
  | k+1 =>
    match t with
    | stop => stop
    | ask x u => ask x (fun b => truncate (u b) k)

theorem truncate_depth (t : Plan X) (k : ℕ) : (t.truncate k).depth ≤ k := by
  induction k generalizing t with
  | zero => simp [truncate,depth]
  | succ k ih =>
    cases t with
    | stop => simp [truncate,depth]
    | ask x u => simpa [truncate,depth] using And.intro (ih (u false)) (ih (u true))

theorem truncate_record (t : Plan X) (f : X → Bool) (k : ℕ)
    (ok : (t.record f).length ≤ k) : (t.truncate k).record f = t.record f := by
  induction k generalizing t with
  | zero =>
    cases t with
    | stop => rfl
    | ask x u => simp [record] at ok
  | succ k ih =>
    cases t with
    | stop => rfl
    | ask x u =>
      simp only [truncate,record]
      rw [ih _ (by simpa [record] using ok)]

theorem child_eq (x : X) (u : Bool → Plan X) {f g : X → Bool} {b : Bool}
    (hf : f x = b) (hg : g x = b) (eq : (u b).record f = (u b).record g) :
    (ask x u).record f = (ask x u).record g := by
  simp only [record,hf,hg,eq]

variable [DecidableEq X]

theorem one_hidden (t : Plan X) (f : X → Bool) (s : Finset X)
    (good : ∀ a ∈ s, ∀ b ∈ s, a ≠ b →
      t.record (Interactions.flip a f) ≠ t.record (Interactions.flip b f)) :
    s.card ≤ t.depth + 1 := by
  induction t generalizing s with
  | stop =>
    rw [depth,zero_add]
    exact card_le_one.mpr fun a ha b hb => by
      by_contra ne
      exact good a ha b hb ne rfl
  | ask x u ih =>
    have bound := ih (f x) (s.erase x) (by
      intro a ha b hb ne eq
      exact good a (mem_erase.mp ha).2 b (mem_erase.mp hb).2 ne
        (child_eq x u (flip_away (mem_erase.mp ha).1.symm _)
          (flip_away (mem_erase.mp hb).1.symm _) eq))
    have step := child x u (f x)
    have size := card_le_card (show s ⊆ insert x (s.erase x) from by
      intro y hy; by_cases h : y = x <;> simp [h,hy])
    rw [card_insert_of_notMem (notMem_erase _ _)] at size
    omega

def pairedInput (f : X → Bool) (a b : X) := Interactions.flip b (Interactions.flip a f)

theorem pair_away (f : X → Bool) (a b x : X) (ha : x ≠ a) (hb : x ≠ b) :
    pairedInput f a b x = f x := by rw [pairedInput,flip_away hb,flip_away ha]

theorem pair_here (f : X → Bool) (a b : X) (ne : a ≠ b) :
    pairedInput f a b a = !f a := by rw [pairedInput,flip_away ne,flip_here]

structure Links (s : Finset X) (r : X → X → Prop) : Prop where
  edge : ∃ a ∈ s, ∃ b ∈ s, r a b
  ne : ∀ a b, r a b → a ≠ b
  swap : ∀ a b, r a b → r b a
  cover : ∀ a ∈ s, ∀ b ∈ s, ∀ c ∈ s, r a b → c ≠ a → c ≠ b → r a c ∨ r b c

structure PairTest (t : Plan X) (s : Finset X) (r : X → X → Prop) (f : X → Bool) : Prop where
  clean : ∀ a ∈ s, ∀ b ∈ s, r a b → t.record f ≠ t.record (pairedInput f a b)
  shared : ∀ a ∈ s, ∀ b ∈ s, ∀ c ∈ s, r a b → r a c → b ≠ c →
    t.record (pairedInput f a b) ≠ t.record (pairedInput f a c)

omit [DecidableEq X] in
theorem star {s : Finset X} {r : X → X → Prop} (h : Links s r)
    (x : X) (all : ∀ a ∈ s, ∀ b ∈ s, r a b → a = x ∨ b = x) :
    x ∈ s ∧ ∀ a ∈ s, a ≠ x → r x a := by
  obtain ⟨b,hb,c,hc,edge⟩ := h.edge
  have focus : x ∈ s ∧ ∃ y ∈ s, r x y := by
    rcases all b hb c hc edge with eq | eq
    · subst b
      exact ⟨hb,c,hc,edge⟩
    · subst c
      exact ⟨hc,b,hb,h.swap _ _ edge⟩
  obtain ⟨hx,y,hy,xy⟩ := focus
  refine ⟨hx,fun a ha ne => ?_⟩
  by_cases eq : a = y
  · exact eq.symm ▸ xy
  rcases h.cover x hx y hy a ha xy ne eq with ok | bad
  · exact ok
  exact ((all y hy a ha bad).elim (h.ne _ _ xy).symm ne).elim

theorem hidden_pair (t : Plan X) (s : Finset X) (r : X → X → Prop) (f : X → Bool)
    (h : Links s r) (good : PairTest t s r f) : s.card ≤ t.depth + 1 := by
  induction t generalizing s with
  | stop =>
    obtain ⟨a,ha,b,hb,ab⟩ := h.edge
    exact (good.clean a ha b hb ab rfl).elim
  | ask x u ih =>
    by_cases rest : ∃ a ∈ s.erase x, ∃ b ∈ s.erase x, r a b
    · have links : Links (s.erase x) r :=
        ⟨rest,h.ne,h.swap,fun a ha b hb c hc =>
          h.cover a (mem_erase.mp ha).2 b (mem_erase.mp hb).2 c (mem_erase.mp hc).2⟩
      have miss (a b : X) (ha : a ∈ s.erase x) (hb : b ∈ s.erase x) :=
        pair_away f a b x (mem_erase.mp ha).1.symm (mem_erase.mp hb).1.symm
      have bound := ih (f x) _ links (by
        constructor
        · intro a ha b hb ab eq
          exact good.clean a (mem_erase.mp ha).2 b (mem_erase.mp hb).2 ab
            (child_eq x u rfl (miss _ _ ha hb) eq)
        · intro a ha b hb c hc ab ac ne eq
          exact good.shared a (mem_erase.mp ha).2 b (mem_erase.mp hb).2 c (mem_erase.mp hc).2
            ab ac ne (child_eq x u (miss _ _ ha hb) (miss _ _ ha hc) eq))
      have le := child x u (f x)
      by_cases hx : x ∈ s
      · have := card_erase_add_one hx
        omega
      · rw [erase_eq_of_notMem hx] at bound
        omega
    · obtain ⟨hx,joint⟩ := star h x (by
        intro a ha b hb ab
        by_contra! away
        exact rest ⟨a,mem_erase.mpr ⟨away.1,ha⟩,b,mem_erase.mpr ⟨away.2,hb⟩,ab⟩)
      have one := one_hidden (u (!f x)) (Interactions.flip x f) (s.erase x) (by
        intro a ha b hb ne eq
        obtain ⟨ax,a'⟩ := mem_erase.mp ha
        obtain ⟨bx,b'⟩ := mem_erase.mp hb
        exact good.shared x hx a a' b b' (joint _ a' ax) (joint _ b' bx) ne
          (child_eq x u (pair_here _ _ _ ax.symm) (pair_here _ _ _ bx.symm) eq))
      have := card_erase_add_one hx
      have le := child x u (!f x)
      omega

end Neo.Geometry.Parity.Four.Plan
