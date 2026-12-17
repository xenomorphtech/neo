module

public import Neo.Geometry.PlaneEdit

/-!
# Even plane parities on the faces of a tetrahedron

A quadratic has vanishing third differences. The resulting four-face
identity supplies the combinatorial property in the hidden-pair bound.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Four
open Finset Plan

theorem phase_twist (c : Bool) (l : Point) (e : Table) (x y z : Point) :
    phase (twist c l e) x y z = phase e x y z := by
  have eq : label l (corner x y z) = (label l x ^^ (label l y ^^ label l z)) := by
    rw [label_swap,corner,label_plus,label_plus,label_swap x l,label_swap y l,label_swap z l]
  simp [phase,twist,eq,Bool.xor_comm,Bool.xor_left_comm]

theorem quad_plus (h : Shape) (x y : Point) :
    quad h (plus x y) = (quad h y ^^ (quad h x ^^ label (polar h x) y)) := by
  rw [← polar_identity]
  simp

theorem phase_quad (h : Shape) (x y z : Point) :
    phase (quad h) x y z =
      (label (polar h x) y ^^ label (polar h x) z ^^ label (polar h y) z) := by
  rw [phase,corner,quad_plus,quad_plus,label_swap _ (plus y z),label_plus,
    label_swap y (polar h x),label_swap z (polar h x)]
  simp [Bool.xor_comm,Bool.xor_left_comm]

theorem four_faces (e : Table) (he : Flat e) (x a b c : Point) :
    (phase e x a b ^^ phase e x a c ^^ phase e x b c) = phase e a b c := by
  obtain ⟨p,rfl⟩ := (checks_iff e).mp (flat_checks e he)
  simp [encode,phase_twist,phase_quad,Bool.xor_left_comm]

def HasTriangle (e : Table) (s : Finset Point) :=
  ∃ a ∈ s, ∃ b ∈ s, ∃ c ∈ s, Triangle e a b c

theorem touches (e : Table) (s : Finset Point) (x : Point)
    (yes : HasTriangle e s) (no : ¬HasTriangle e (s.erase x)) :
    x ∈ s ∧ ∃ a ∈ s.erase x, ∃ b ∈ s.erase x, Triangle e x a b := by
  obtain ⟨a,ha,b,hb,c,hc,h⟩ := yes
  by_cases ax : a = x
  · subst a
    exact ⟨ha,b,mem_erase.mpr ⟨h.1.symm,hb⟩,c,mem_erase.mpr ⟨h.2.1.symm,hc⟩,h⟩
  by_cases bx : b = x
  · subst b
    exact ⟨hb,c,mem_erase.mpr ⟨h.2.2.1.symm,hc⟩,a,mem_erase.mpr ⟨ax,ha⟩,triangle_cycle _ h⟩
  by_cases cx : c = x
  · subst c
    exact ⟨hc,a,mem_erase.mpr ⟨ax,ha⟩,b,mem_erase.mpr ⟨bx,hb⟩,triangle_cycle _ (triangle_cycle _ h)⟩
  exact (no ⟨a,mem_erase.mpr ⟨ax,ha⟩,b,mem_erase.mpr ⟨bx,hb⟩,c,mem_erase.mpr ⟨cx,hc⟩,h⟩).elim

theorem linked (e : Table) (he : Flat e) (s : Finset Point) (x : Point)
    (yes : HasTriangle e s) (no : ¬HasTriangle e (s.erase x)) :
    Links (s.erase x) (Triangle e x) := by
  refine ⟨(touches e s x yes no).2,fun _ _ h => h.2.2.1,fun _ _ h => triangle_swap _ h,?_⟩
  intro a ha b hb c hc h ca cb
  have xc := (mem_erase.mp hc).1.symm
  have odd : phase e a b c = true := by
    cases p : phase e a b c with
    | false => exact (no ⟨a,ha,b,hb,c,hc,h.2.2.1,ca.symm,cb.symm,p⟩).elim
    | true => rfl
  have parity := four_faces e he x a b c
  rw [h.2.2.2,odd] at parity
  cases ac : phase e x a c with
  | false => exact Or.inl ⟨h.1,xc,ca.symm,ac⟩
  | true =>
    exact Or.inr ⟨h.2.1,xc,cb.symm,by cases bc : phase e x b c <;> simp [ac,bc] at parity ⊢⟩

def exampleTable : Table := quad ((true,false,false),(true,false,false))

theorem example_flat : Flat exampleTable := (flat_quad _).mpr rfl

theorem example_triangle : HasTriangle exampleTable univ := by
  refine ⟨zero _,mem_univ _,axis 0,mem_univ _,axis 2,mem_univ _,?_,?_,?_,rfl⟩
  · exact fun eq => absurd (congrFun eq 0) (by decide)
  · exact fun eq => absurd (congrFun eq 2) (by decide)
  · exact fun eq => absurd (congrFun eq 0) (by decide)

end Neo.Geometry.Parity.Four
