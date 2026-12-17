module

public import Neo.Geometry.Correction
public import Neo.Geometry.FixedSets

/-!
# A direct decoder for fifteen observations

Each coordinate of the error location is read off from the parity on
the half of the cube opposite the omitted vertex. The result equals
the omitted vertex if there is no visible error. After repairing the
visible entries, even parity determines the missing value.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Four
open Finset
open Interactions (parity parity_flip flip_away flip_here)

local instance : Std.Commutative Bool.xor := ⟨Bool.xor_comm⟩

theorem parity_signs (e : Table) : sign (parity e) = signs e := by
  have onSet (s : Finset Point) : sign (s.fold Bool.xor false e) = ∏ x ∈ s, sign (e x) := by
    induction s using Finset.induction_on with
    | empty => simp [sign]
    | @insert x s hx ih => rw [fold_insert hx,sign_xor,prod_insert hx,ih]
  exact onSet univ

theorem full_even (e : Table) (good : Checks e) : parity e = false :=
  (sign_one _).mp ((parity_signs e).trans good.1)

def opposite (e : Table) (s : Point) (i : Fin 4) : Table :=
  fun x => e x && (x i ^^ s i)

theorem opposite_even (e : Table) (good : Checks e) (s : Point) (i : Fin 4) :
    parity (opposite e s i) = false := by
  rw [← sign_one,parity_signs]
  cases bit : s i with
  | true =>
    have eq : opposite e s i = face e i := by funext x; simp [opposite,bit,face]
    exact eq.symm ▸ good.2 i
  | false =>
    have h := (checks_support _).mp good
    have eq : signs (opposite e s i) = sign (pointSum (support e) i) := by
      rw [sign_sum,support,prod_filter,signs]
      apply prod_congr rfl
      intro x _
      simp only [opposite,bit]
      cases e x <;> cases x i <;> decide
    rw [eq,h.2]
    rfl

def locate (s : Point) (y : Table) : Point := fun i => s i ^^ parity (opposite y s i)

theorem locate_clean (s : Point) (e : Table) (good : Checks e) : locate s e = s := by
  funext i
  rw [locate,opposite_even _ good,Bool.xor_false]

theorem locate_error (s z : Point) (e : Table) (good : Checks e) :
    locate s (Interactions.flip z e) = z := by
  funext i
  have eq : opposite (Interactions.flip z e) s i =
      if z i ^^ s i then Interactions.flip z (opposite e s i) else opposite e s i := by
    funext x
    by_cases hx : x = z
    · subst x
      cases h : (z i ^^ s i) <;> simp [opposite,h]
    · split <;> simp [opposite,flip_away hx]
  rw [locate,eq]
  cases bit : (z i ^^ s i) <;> simp [parity_flip,opposite_even _ good] <;>
    cases hz : z i <;> cases hs : s i <;> simp [hz,hs] at bit ⊢

theorem locate_outside (s : Point) (y z : Table) (same : ∀ x, x ≠ s → y x = z x) :
    locate s y = locate s z := by
  have eq (i : Fin 4) : opposite y s i = opposite z s i := by
    funext x
    by_cases h : x = s
    · simp [opposite,h]
    · simp [opposite,same x h]
  funext i
  rw [locate,locate,eq]

def fill (s : Point) (f : Table) : Table := fun x =>
  if x = s then parity (fun j => if j = s then false else f j) else f x

theorem fill_correct (s : Point) (e f : Table) (good : Checks e)
    (same : ∀ x, x ≠ s → f x = e x) : fill s f = e := by
  funext x
  by_cases hx : x = s
  · subst x
    rw [fill,ite_eq_left rfl]
    cases bit : e s with
    | false =>
      have eq : (fun j => if j = s then false else f j) = e := by
        funext j
        by_cases h : j = s <;> simp [h,bit,same]
      rw [eq,full_even _ good]
    | true =>
      have eq : (fun j => if j = s then false else f j) = Interactions.flip s e := by
        funext j
        by_cases h : j = s <;> simp [Interactions.flip,h,bit,same]
      rw [eq,parity_flip,full_even _ good]
      rfl
  · simp [fill,hx,same x hx]

def repair (s : Point) (y : Table) := fill s (Interactions.flip (locate s y) y)

theorem repair_correct (s : Point) (e y : Table) (good : Checks e)
    (allowed : y = e ∨ OneError e y) : repair s y = e := by
  apply fill_correct _ _ _ good
  intro x hx
  rcases allowed with rfl|⟨z,rfl⟩
  · rw [locate_clean _ _ good,flip_away hx]
  · rw [locate_error _ _ _ good,Interactions.flip_twice z e]

theorem repair_outside (s : Point) (y z : Table) (same : ∀ x, x ≠ s → y x = z x) :
    repair s y = repair s z := by
  rw [repair,repair,locate_outside _ _ _ same]
  have agree (x : Point) (hx : x ≠ s) :
      Interactions.flip (locate s z) y x = Interactions.flip (locate s z) z x := by
    simp only [Interactions.flip,same _ hx]
  unfold fill
  have eq : (fun j => if j = s then false else Interactions.flip (locate s z) y j) =
      fun j => if j = s then false else Interactions.flip (locate s z) z j := by
    funext j
    split
    · rfl
    · exact agree j (by assumption)
  rw [eq]
  funext x
  split
  · rfl
  · exact agree _ (by assumption)

def padded (s : Point) (r : List Bool) : Table :=
  fun x => r[(points.erase s).idxOf x]?.getD false

def restoreRecord (s : Point) (r : List Bool) : Table := repair s (padded s r)

theorem unchanged_outside (s : Point) (e : Table) (x : Point) (hx : x ≠ s) :
    padded s ((fifteen s).record e) x = e x := by
  have hini := (List.mem_erase_of_ne hx).mpr (all_points x)
  rw [padded,fifteen,inspect_record,List.getElem?_map,List.getElem?_idxOf hini]
  rfl

theorem within_one (e y : Table) (le : distance e y ≤ 1) : y = e ∨ OneError e y := by
  by_cases h : y = e
  · exact Or.inl h
  right
  obtain ⟨z,ne⟩ := Function.ne_iff.mp h
  refine ⟨z,?_⟩
  funext x
  by_cases hx : x = z
  · subst x
    rw [flip_here]
    cases he : e z <;> cases hy : y z <;> simp [he,hy] at ne ⊢
  rw [flip_away hx]
  by_contra bad
  exact hx (card_le_one_iff.mp le (mem_filter.mpr ⟨mem_univ _,bad⟩)
    (mem_filter.mpr ⟨mem_univ _,ne.symm⟩))

theorem decode_checks (s : Point) (e y : Table) (good : Checks e) (allowed : distance e y ≤ 1) :
    restoreRecord s ((fifteen s).record y) = e := by
  rw [restoreRecord,repair_outside _ _ _ (unchanged_outside s y)]
  exact repair_correct _ _ _ good (within_one _ _ allowed)

theorem decode_fifteen (s : Point) (e y : Table) (good : Flat e) (allowed : distance e y ≤ 1) :
    restoreRecord s ((fifteen s).record y) = e :=
  decode_checks s e y (flat_checks _ good) allowed

theorem decode_quadratic (s : Point) (p : Params) (y : Table) (allowed : distance (encode p) y ≤ 1) :
    restoreRecord s ((fifteen s).record y) = encode p :=
  decode_checks s _ y (encode_checks p) allowed

end Neo.Geometry.Parity.Four
