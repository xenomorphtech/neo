module

public import Mathlib.Data.Fintype.Card

@[expose] public section

namespace Neo.Geometry

/-- Inspect independent edge labels, where true denotes a stretched edge. -/
inductive Tree (E : Type) where
  | done (answer : Bool)
  | ask (edge : E) (no yes : Tree E)

namespace Tree
variable {E : Type}

def run (b : E → Bool) : Tree E → Bool
  | done a => a
  | ask i l r => if b i then run b r else run b l

def cost (b : E → Bool) : Tree E → Nat
  | done _ => 0
  | ask i l r => (if b i then cost b r else cost b l) + 1

def path : Tree E → List E
  | done _ => []
  | ask i l _ => i :: path l

theorem path_length (t : Tree E) : t.path.length = t.cost (fun _ => false) := by
  induction t <;> simp_all [path,cost]

theorem same_answer (b : E → Bool) (t : Tree E) (h : ∀ i ∈ t.path, b i = false) :
    t.run b = t.run (fun _ => false) := by
  induction t with
  | done => rfl
  | ask i l r ih _ =>
    simp only [path, List.forall_mem_cons] at h
    simp [run,h.1,ih h.2]

def Exact (t : Tree E) : Prop := ∀ b, t.run b = true ↔ ∃ i, b i = true

theorem lower [Fintype E] (t : Tree E) (ht : t.Exact) :
    Fintype.card E ≤ t.cost (fun _ => false) := by
  classical
  have cover : t.path.toFinset = Finset.univ := by
    apply Finset.eq_univ_of_forall
    intro i
    rw [List.mem_toFinset]
    by_contra hi
    let b := fun j => decide (j = i)
    have eq := same_answer b t (by
      intro j hj
      have ne : j ≠ i := fun e => hi (e ▸ hj)
      simp [b,ne])
    have pos := (ht b).mpr ⟨i, by simp [b]⟩
    rw [eq, ht] at pos
    simp at pos
  simpa [cover,path_length] using t.path.toFinset_card_le

def scan : List E → Tree E
  | [] => done false
  | i :: rest => ask i (scan rest) (done true)

theorem scan_spec (b : E → Bool) (l : List E) :
    (scan l).run b = true ↔ ∃ i ∈ l, b i = true := by
  induction l with
  | nil => simp [scan,run]
  | cons i l ih => cases h : b i <;> simp [scan,run,h,ih]

theorem scan_cost (b : E → Bool) (l : List E) :
    (scan l).cost b ≤ l.length := by
  induction l with
  | nil => simp [scan,cost]
  | cons i l ih => cases h : b i <;> simp [scan,cost,h,ih]

theorem upper (E : Type) [Fintype E] :
    ∃ t : Tree E, t.Exact ∧ ∀ b, t.cost b ≤ Fintype.card E := by
  refine ⟨scan (Finset.univ : Finset E).toList, ?_, ?_⟩
  · intro b
    simp [scan_spec]
  · intro b
    simpa using scan_cost b (Finset.univ : Finset E).toList

end Tree
/-- One square per index. The hidden bit controls a reversible shear. -/
def squares {E : Type} (b : E → Bool) (p : E × Bool × Bool) : E × Bool × Bool :=
  (p.1,p.2.1,xor p.2.2 (b p.1 && p.2.1))

theorem squares_inverse {E : Type} (b : E → Bool) : Function.Involutive (squares b) := by
  rintro ⟨i,a,c⟩
  cases a <;> cases c <;> cases h : b i <;> simp [squares,h]

def within {E : Type} (x y : E × Bool × Bool) : Nat :=
  (xor x.2.1 y.2.1).toNat + (xor x.2.2 y.2.2).toNat

theorem square_distance {E : Type} (b : E → Bool) (i : E) :
    within (squares b (i,false,false)) (squares b (i,true,false)) = 1 + (b i).toNat := by
  cases h : b i <;> simp [within,squares,h]

end Neo.Geometry
