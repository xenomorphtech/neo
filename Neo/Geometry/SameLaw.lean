module

public import Neo.Geometry.Separation
public import Neo.Geometry.Testing

/-!
# Unlabeled observations and an invisible swap

A transposition of two opposite labels leaves the full sequence law
unchanged. In at least four even dimensions it destroys optimality.
-/

@[expose] public section

namespace Neo.Geometry.Testing
open Finset Parity

variable {X Y I : Type} [Fintype X] [DecidableEq X] [Fintype I] [DecidableEq I]

section Counts
open scoped Classical

/-- Number of input tuples making an arbitrary output-only test accept. -/
noncomputable def observations (f : X → Y) {n : ℕ} (test : (Fin n → Y) → Prop) :=
  Fintype.card {xs : Fin n → X // test (f ∘ xs)}

omit [DecidableEq X] in
theorem permuted (f : X → Y) (p : Equiv.Perm X) {n : ℕ} (test : (Fin n → Y) → Prop) :
    observations (f ∘ p) test = observations f test := by
  exact Fintype.card_congr (Equiv.subtypeEquiv
    ((Equiv.refl (Fin n)).arrowCongr p) (fun _ => Iff.rfl))

end Counts

def exchange (e : X → Bool) (x y : X) := e ∘ Equiv.swap x y

theorem exchange_distance (e : X → Bool) (x y : X) (opp : e x ≠ e y) :
    distance e (exchange e x y) = 2 := by
  have ne : x ≠ y := fun h => opp (congrArg e h)
  have eq : (univ.filter fun z => e z ≠ exchange e x y z) = {x,y} := by
    ext z
    rw [mem_filter]
    by_cases left : z = x
    · subst z
      simp [exchange,opp]
    by_cases right : z = y
    · subst z
      simp [exchange,Ne.symm opp]
    simp [exchange,left,right,Equiv.swap_apply_of_ne_of_ne left right]
  rw [distance,eq,card_pair ne]

theorem exchange_not_flat (e : Word I → Bool) (he : Flat e) (q : ℤ) (large : 2 < q)
    (square : size I = q ^ 2) (x y : Word I) (opp : e x ≠ e y) : ¬Flat (exchange e x y) := by
  intro bad
  have ne : e ≠ exchange e x y := by
    intro same
    have hx := congrFun same x
    simp [exchange,opp] at hx
  have le := minimum_distance _ _ he bad ne q square
  rw [exchange_distance _ _ _ opp] at le
  omega

theorem exchange_worst (e : Word I → Bool) (he : Flat e) (q : ℤ) (large : 2 < q)
    (square : size I = q ^ 2) (multiple : 4 ∣ q) (x y : Word I) (opp : e x ≠ e y) :
    Guarantees (exchange e x y) (q - 4) ∧
      ∃ s, s ≠ zero I ∧ ∀ read, oneMargin (exchange e x y) s read ≤ q - 4 := by
  have lower := nearby e (exchange e x y) q (by omega) square he
  rw [exchange_distance _ _ _ opp] at lower
  have dc : coefficient (exchange e x y) (zero I) = coefficient e (zero I) := by
    simp only [coefficient,inner,chi_zero,Function.comp_apply,mul_one,exchange]
    exact Equiv.sum_comp (Equiv.swap x y) (fun z => sign (e z))
  have div : 4 ∣ coefficient (exchange e x y) (zero I) := by
    rw [dc]
    have := sq_eq_sq_iff_eq_or_eq_neg.mp ((he (zero I)).trans square)
    omega
  exact ⟨lower,gap_of_congruence _ (exchange_not_flat _ he _ large square _ _ opp)
    div q (by omega) square multiple⟩

/-- Any flat table has a nonoptimal table with exactly the same counts
for all unlabeled sequence tests, including tests of arbitrary length. -/
theorem hidden_alternative (e : Word I → Bool) (he : Flat e) (q : ℤ) (large : 2 < q)
    (square : size I = q ^ 2) :
    ∃ g : Word I → Bool, distance e g = 2 ∧ ¬Flat g ∧
      ∀ (n : ℕ) (test : (Fin n → Bool) → Prop), observations g test = observations e test := by
  have opposite : ∃ x y, e x ≠ e y := by
    by_contra! same
    let b := e (zero I)
    have eq : coefficient e (zero I) = size I * sign b := by
      have const (x : Word I) : e x = b := same _ _
      simp [coefficient,inner,chi_zero,const,size]
    have sqr := he (zero I)
    rw [eq,mul_pow,sign_square,mul_one,sq] at sqr
    have one := mul_left_cancel₀ size_pos.ne' (sqr.trans (mul_one _).symm)
    have ge := pow_le_pow_left₀ (by decide : (0:ℤ) ≤ 2) large.le 2
    omega
  obtain ⟨x,y,h⟩ := opposite
  exact ⟨exchange e x y,exchange_distance _ _ _ h,exchange_not_flat e he q large square _ _ h,
    fun _ test => permuted e _ test⟩

/-- A test is promised the known reference or a single exchange of opposite labels. -/
def TestsSwaps (e : X → Bool) (t : Tree X) : Prop :=
  t.run e = true ∧ ∀ x y, e x ≠ e y → t.run (exchange e x y) = false

def minority (e : X → Bool) :=
  min (Joint.count e false) (Joint.count e true)

theorem swap_lower (e : X → Bool) (t : Tree X) (spec : TestsSwaps e t) :
    minority e ≤ t.cost e := by
  by_contra! small
  have missing (b : Bool) : ∃ x, e x = b ∧ x ∉ t.reads e := by
    by_contra! all
    have sub : (univ.filter fun x => e x = b) ⊆ (t.reads e).toFinset :=
      fun x hx => List.mem_toFinset.mpr (all x (mem_filter.mp hx).2)
    have le : minority e ≤ Joint.count e b := by
      cases b
      · exact min_le_left _ _
      · exact min_le_right _ _
    rw [Joint.count,Fintype.card_subtype] at le
    exact small.not_ge (le.trans ((card_le_card sub).trans
      ((List.toFinset_card_le _).trans_eq (Tree.reads_length _ _))))
  obtain ⟨x,hx,mx⟩ := missing false
  obtain ⟨y,hy,my⟩ := missing true
  have same := (t.unchanged e (exchange e x y) (fun z hz => by
    have a : z ≠ x := fun h => mx (h ▸ hz)
    have b : z ≠ y := fun h => my (h ▸ hz)
    simp [exchange,Equiv.swap_apply_of_ne_of_ne a b])).2
  rw [spec.2 _ _ (by simp [hx,hy]),spec.1] at same
  contradiction

theorem swap_attained (e : X → Bool) : ∃ t : Tree X, TestsSwaps e t ∧ ∀ g, t.cost g = minority e := by
  obtain ⟨b,hb⟩ : ∃ b, Joint.count e b = minority e := by
    unfold minority
    rcases le_total (Joint.count e false) (Joint.count e true) with h | h
    · exact ⟨false,(min_eq_left h).symm⟩
    · exact ⟨true,(min_eq_right h).symm⟩
  let a := univ.filter fun x => e x = b
  let accept (g : X → Bool) := decide (∀ x ∈ a, g x = b)
  have support : Interactions.Supported a accept := by
    intro f g h
    unfold accept
    apply decide_eq_decide.mpr
    exact forall_congr' fun x => imp_congr_right fun hx => by rw [h x hx]
  obtain ⟨t,ht⟩ := Tree.supported_tree a _ support
  rw [Joint.count,Fintype.card_subtype] at hb
  refine ⟨t,⟨?_,?_⟩,fun g => (ht g).2.trans hb⟩
  · rw [(ht e).1]
    exact decide_eq_true (fun _ hx => (mem_filter.mp hx).2)
  · intro x y opp
    rw [(ht _).1]
    apply decide_eq_false
    intro h
    have either : e x = b ∨ e y = b := by
      cases hx : e x <;> cases hy : e y <;> cases b <;> simp [hx,hy] at opp ⊢
    rcases either with hx | hy
    · have bad := h x (mem_filter.mpr ⟨mem_univ _,hx⟩)
      simp [exchange,← hx,Ne.symm opp] at bad
    · have bad := h y (mem_filter.mpr ⟨mem_univ _,hy⟩)
      simp [exchange,← hy,opp] at bad

end Neo.Geometry.Testing
