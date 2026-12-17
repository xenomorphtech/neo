module

public import Neo.Geometry.Capacity

/-!
# Exact reads averaged over questions at a fixed input

Every stored edge separates exactly half the original parity questions.
The resulting bound is pointwise in the stored word. The encoder and
the decoders can be different for each experiment.
-/

@[expose] public section

namespace Neo.Geometry.Parity
open Finset Interactions

variable {I : Type} [Fintype I] [DecidableEq I]

def zero (I : Type) : Word I := fun _ => false

def plus (s t : Word I) : Word I := fun i => xor (s i) (t i)

local instance : Std.Commutative Bool.xor := ⟨Bool.xor_comm⟩

theorem label_zero (x : Word I) : label (zero I) x = false := by
  simp only [label,parity,zero,Bool.false_and]
  rw [fold_const _ (by decide)]
  simp

theorem label_plus (s t x : Word I) : label (plus s t) x = xor (label s x) (label t x) := by
  let F (a : Finset I) (r : Word I) := a.fold Bool.xor false (fun i => r i && x i)
  have step (a : Finset I) : F a (plus s t) = xor (F a s) (F a t) := by
    induction a using Finset.induction_on with
    | empty => simp [F]
    | @insert i a hi ih =>
      have ins (r : Word I) : F (insert i a) r = xor (r i && x i) (F a r) := fold_insert hi
      rw [ins,ins,ins,ih]
      simp only [plus]
      cases s i <;> cases t i <;> cases x i <;> cases F a s <;> cases F a t <;> decide
  exact step univ

theorem signed_unique (s t : Word I) (b : Bool) (h : ∀ x, label s x = xor b (label t x)) :
    s = t := by
  funext i
  have eq := h (Interactions.flip i (zero I))
  rw [label_flip,label_flip,h] at eq
  cases hs : s i <;> cases ht : t i <;> cases b <;>
    simp [hs,ht] at eq ⊢

theorem constant_mask (s : Word I) (b : Bool) (h : ∀ x, label s x = b) : s = zero I :=
  signed_unique s _ b (fun x => by simp [h,label_zero])

/-- Each stored coordinate is an input parity possibly complemented. -/
def Affine (e : Word I → Word I) : Prop :=
  ∀ i, ∃ s b, ∀ x, e x i = xor b (label s x)

/-- Under an affine bijection all parity questions are permuted up to signs. -/
theorem affine_masks (e : Equiv.Perm (Word I)) (h : Affine e) :
    ∃ (p : Equiv.Perm (Word I)) (b : Word I → Bool),
      ∀ r x, label r (e x) = xor (b r) (label (p r) x) := by
  choose q c eq using h
  have each (r : Word I) : ∃ s b, ∀ x, label r (e x) = xor b (label s x) := by
    let F (a : Finset I) (x : Word I) := a.fold Bool.xor false (fun i => r i && e x i)
    have build (a : Finset I) : ∃ s b, ∀ x, F a x = xor b (label s x) := by
      induction a using Finset.induction_on with
      | empty => exact ⟨zero I,false,fun x => by simp [F,label_zero]⟩
      | @insert i a hi ih =>
        obtain ⟨s,b,hs⟩ := ih
        have ins (x : Word I) : F (insert i a) x = xor (r i && e x i) (F a x) := fold_insert hi
        cases hr : r i
        · exact ⟨s,b,fun x => by simp [ins,hr,hs]⟩
        · refine ⟨plus (q i) s, xor (c i) b, fun x => ?_⟩
          rw [ins,hr,hs,eq,label_plus]
          cases c i <;> cases b <;> simp
    exact build univ
  choose p b hp using each
  have inj : Function.Injective p := by
    intro r t hrt
    apply signed_unique r t (xor (b r) (b t))
    intro y
    obtain ⟨x,rfl⟩ := e.surjective y
    simp [hp,hrt]
  exact ⟨Equiv.ofBijective p ((Fintype.bijective_iff_injective_and_card _).mpr ⟨inj,rfl⟩), b,hp⟩

def question (e : Equiv.Perm (Word I)) (s y : Word I) := label s (e.symm y)

/-- Which stored edges at y change the answer? -/
def changes (e : Equiv.Perm (Word I)) (y s : Word I) : Word I :=
  fun i => xor (question e s y) (question e s (Interactions.flip i y))

def Solves (e : Equiv.Perm (Word I)) (t : Word I → Tree I) : Prop :=
  ∀ s y, (t s).run y = question e s y

theorem edge_half (x z : Word I) (ne : x ≠ z) :
    2 * (univ.filter fun s => xor (label s x) (label s z) = true).card =
      Fintype.card (Word I) := by
  have eq := orthogonal x z
  rw [ite_eq_right ne,chi,chi,inner_correct] at eq
  have swap (s : Word I) :
      (xor (label s x) (label s z) = true) ↔ ¬label x s = label z s := by
    rw [label_swap s x,label_swap s z]
    cases label x s <;> cases label z s <;> decide
  have pair := card_filter_add_card_filter_not (s := univ) (fun s => label x s = label z s)
  have matchCount : correct (label x) (label z) =
      (univ.filter fun s => label x s = label z s).card := by rw [card_filter]; rfl
  rw [matchCount] at eq
  rw [card_univ] at pair
  simp_rw [swap]
  omega

theorem total_changes (e : Equiv.Perm (Word I)) (y : Word I) :
    2 * ∑ s, (support (changes e y s)).card = Fintype.card I * Fintype.card (Word I) := by
  have half (i : I) : 2 * ∑ s, (if changes e y s i then 1 else 0 : ℕ) =
      Fintype.card (Word I) := by
    have ne : y ≠ Interactions.flip i y := by
      intro he
      have bad := congrFun he i
      simp at bad
    simpa only [card_filter,changes,question] using! edge_half _ _ (e.symm.injective.ne ne)
  simp only [support,card_filter]
  rw [sum_comm,mul_sum,sum_const_nat (fun i _ => half i),card_univ]

variable {e : Equiv.Perm (Word I)} {t : Word I → Tree I}

theorem necessary_reads (h : Solves e t) (y s : Word I) :
    support (changes e y s) ⊆ ((t s).reads y).toFinset := by
  intro i hi
  rw [List.mem_toFinset]
  by_contra no
  have same := ((t s).unchanged y (Interactions.flip i y)
    (fun j hj => flip_away (by rintro rfl; contradiction) y)).2
  rw [h,h] at same
  have yes : changes e y s i = true := (mem_filter.mp hi).2
  simp [changes,same] at yes

theorem changes_le_cost (h : Solves e t) (y s : Word I) :
    (support (changes e y s)).card ≤ (t s).cost y := by
  rw [← Tree.reads_length]
  exact (card_le_card (necessary_reads h _ _)).trans (List.toFinset_card_le _)

/-- The mean is over all questions, with the input held fixed. -/
theorem mean_lower (h : Solves e t) (y : Word I) :
    Fintype.card I * Fintype.card (Word I) ≤ 2 * ∑ s, (t s).cost y := by
  rw [← total_changes e y]
  exact Nat.mul_le_mul_left _ (sum_le_sum fun s _ => changes_le_cost h _ s)

theorem equality_iff (h : Solves e t) (y : Word I) :
    2 * ∑ s, (t s).cost y = Fintype.card I * Fintype.card (Word I) ↔
      ∀ s, (t s).cost y = (support (changes e y s)).card := by
  rw [← total_changes e y,eq_comm,Nat.mul_right_inj (by decide : 2 ≠ 0),
      sum_eq_sum_iff_of_le (fun s _ => changes_le_cost h y s)]
  simp [eq_comm]


theorem changes_injective (h : Solves e t) (y : Word I)
    (tight : ∀ s, (t s).cost y = (support (changes e y s)).card) :
    Function.Injective (changes e y) := by
  intro s r same
  have flat : changes e y (plus s r) = zero I := by
    funext i
    have eq := congrFun same i
    simp only [changes,question,label_plus,zero] at eq ⊢
    revert eq
    generalize label s (e.symm y) = a
    generalize label s (e.symm (Interactions.flip i y)) = b
    generalize label r (e.symm y) = c
    generalize label r (e.symm (Interactions.flip i y)) = d
    cases a <;> cases b <;> cases c <;> cases d <;> decide
  have empty : (t (plus s r)).reads y = [] := by
    rw [← List.length_eq_zero_iff,Tree.reads_length,tight,flat]
    simp [support,zero]
  have const (x : Word I) : label (plus s r) x = question e (plus s r) y := by
    have eq := ((t _).unchanged y (e x) (by simp [empty] :
      ∀ i ∈ (t (plus s r)).reads y, e x i = y i)).2
    rw [h,h] at eq
    simpa [question] using eq
  have eq := constant_mask _ _ const
  funext i
  have hi := congrFun eq i
  simp only [plus,zero] at hi
  cases a : s i <;> cases b : r i <;> simp [a,b] at hi ⊢

theorem balanced_question (e : Equiv.Perm (Word I)) (s : Word I) (ne : s ≠ zero I) (b : Bool) :
    2 * (univ.filter fun y => question e s y = b).card = Fintype.card (Word I) := by
  obtain ⟨i,hi⟩ := Function.ne_iff.mp ne
  have hs : s i = true := by simpa [zero] using hi
  have half := pair_half (flip_twice i).toPerm (label s) (fun _ => b)
    (fun x => by simpa [hs] using label_flip s i x) (fun _ => rfl)
  rw [card_filter]
  change 2 * ∑ y, hit (label s (e.symm y)) b = _
  rw [Equiv.sum_comp e.symm (fun x => hit (label s x) b)]
  exact half

theorem balanced_bit (i : I) (b : Bool) :
    2 * (univ.filter fun y : Word I => y i = b).card = Fintype.card (Word I) := by
  rw [card_filter]
  exact pair_half (flip_twice i).toPerm (fun y => y i) (fun _ => b)
    (fun x => flip_here i x) (fun _ => rfl)

/-- A one-read certificate for a balanced question determines the other
half of the cube as well. -/
theorem single_certificate (h : Solves e t) (s y : Word I) (i : I)
    (one : support (changes e y s) = {i}) (cost : (t s).cost y = 1) :
    ∃ b, ∀ x, e x i = xor b (label s x) := by
  have ne : s ≠ zero I := by
    rintro rfl
    have yes : changes e y (zero I) i = true := (mem_filter.mp
      (show i ∈ support (changes e y (zero I)) by simp [one])).2
    simp [changes,question,label_zero] at yes
  have reads : ((t s).reads y).toFinset = {i} := by
    have sub := necessary_reads h y s
    rw [one] at sub
    exact (eq_of_subset_of_card_le sub (by
      rw [card_singleton,← cost,← Tree.reads_length]
      exact List.toFinset_card_le _)).symm
  have sub : (univ.filter fun z : Word I => z i = y i) ⊆
      (univ.filter fun z => question e s z = question e s y) := by
    intro z hz
    have eq := ((t s).unchanged y z fun j hj => by
      have he : j = i := mem_singleton.mp (reads ▸ List.mem_toFinset.mpr hj :
        j ∈ ({i} : Finset I))
      exact he.symm ▸ (mem_filter.mp hz).2).2
    rw [h,h] at eq
    exact mem_filter.mpr ⟨mem_univ _,eq⟩
  have equal := eq_of_subset_of_card_le sub (by
    have a := balanced_question e s ne (question e s y)
    have b := balanced_bit i (y i)
    omega)
  refine ⟨xor (y i) (question e s y),fun x => ?_⟩
  have hx := Finset.ext_iff.mp equal (e x)
  rw [mem_filter,mem_filter] at hx
  simp only [mem_univ,true_and] at hx
  unfold question at hx
  rw [e.symm_apply_apply] at hx
  have logic : ∀ a b c d : Bool, (a = b ↔ c = d) → a = xor (xor b d) c := by decide
  exact logic _ _ _ _ hx

/-- Achieving the mean bound at even one input forces the entire code to be affine. -/
theorem affine_of_equality (h : Solves e t) (y : Word I)
    (eq : 2 * ∑ s, (t s).cost y = Fintype.card I * Fintype.card (Word I)) :
    Affine e := by
  have tight := (equality_iff h y).mp eq
  have surj := ((Fintype.bijective_iff_injective_and_card (changes e y)).mpr
    ⟨changes_injective h y tight,rfl⟩).2
  intro i
  obtain ⟨s,hs⟩ := surj (fun j => decide (j = i))
  have one : support (changes e y s) = {i} := by ext; simp [support,hs]
  exact ⟨s,single_certificate h s y i one (by rw [tight,one,card_singleton])⟩

/-- Conversely, some exact family of trees for an affine bijection meets
the lower bound at every input simultaneously. -/
theorem affine_attains (ha : Affine e) :
    ∃ t, Solves e t ∧ ∀ y, 2 * ∑ s, (t s).cost y = Fintype.card I * Fintype.card (Word I) := by
  obtain ⟨p,b,hp⟩ := affine_masks e ha
  have eq (s y : Word I) :
      question e s y = xor (b (p.symm s)) (label (p.symm s) y) := by
    have he := hp (p.symm s) (e.symm y)
    rw [e.apply_symm_apply,p.apply_symm_apply] at he
    simp [question,he]
  have each (s : Word I) : Supported (support (p.symm s)) (question e s) := by
    intro y z same
    rw [eq,eq,label_supported _ y z same]
  choose t ht using fun s => Tree.supported_tree _ _ (each s)
  have solves : Solves e t := fun s y => (ht s y).1
  refine ⟨t,solves,fun y => (equality_iff solves y).mpr (fun s => ?_)⟩
  have shape : changes e y s = p.symm s := by
    funext i
    simp only [changes,eq,label_flip]
    cases p.symm s i <;> cases b (p.symm s) <;> simp
  rw [shape]
  exact (ht s y).2

theorem nonlinear_gap (h : Solves e t) (nonlinear : ¬ Affine e) (y : Word I) :
    Fintype.card I * Fintype.card (Word I) < 2 * ∑ s, (t s).cost y :=
  lt_of_le_of_ne (mean_lower h y) fun eq => nonlinear (affine_of_equality h y eq.symm)

end Neo.Geometry.Parity
