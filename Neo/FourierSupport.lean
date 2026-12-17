module

public import Neo.FiniteSpectrum
public import Mathlib.Algebra.Module.CharacterModule
public import Mathlib.GroupTheory.FreeAbelianGroup

/-! The separating degree on a fixed support is a subgroup generation threshold. -/
@[expose] public section
noncomputable section
open ZMod AddChar
open scoped ComplexConjugate
namespace FiniteSpectrum.Support

private def realCircle : AddCircle (1 : ℚ) →+ AddCircle (1 : ℝ) :=
  QuotientAddGroup.map _ _ (Rat.castHom ℝ).toAddMonoidHom (by
    intro x hx
    obtain ⟨n,rfl⟩ := AddSubgroup.mem_zmultiples_iff.mp hx
    exact AddSubgroup.mem_zmultiples_iff.mpr ⟨n, by simp⟩)

private theorem faithful (x : AddCircle (1 : ℚ)) (h : realCircle x = 0) : x = 0 := by
  induction x using QuotientAddGroup.induction_on with
  | _ q =>
    change ((q : ℝ) : AddCircle (1 : ℝ)) = 0 at h
    obtain ⟨n,hn⟩ := (AddCircle.coe_eq_zero_iff _).mp h
    exact (AddCircle.coe_eq_zero_iff _).mpr ⟨n,Rat.cast_injective (α := ℝ) (by simpa using hn)⟩

private theorem detect {A : Type} [AddCommGroup A] (H : AddSubgroup A) (x : A)
    (hx : x ∉ H) : ∃ χ : A →+ Additive Circle, H ≤ χ.ker ∧ χ x ≠ 0 := by
  let q := QuotientAddGroup.mk' H
  have nz : q x ≠ 0 := mt (QuotientAddGroup.eq_zero_iff x).mp hx
  obtain ⟨c,hc⟩ := CharacterModule.exists_character_apply_ne_zero_of_ne_zero nz
  let f : A →+ AddCircle (1 : ℚ) := AddMonoidHom.comp (c : (A ⧸ H) →+ _) q
  let e := (AddCircle.toCircle_addChar (T := 1)).toAddMonoidHom
  refine ⟨e.comp (realCircle.comp f), ?_, ?_⟩
  · intro y hy
    have z : q y = 0 := (QuotientAddGroup.eq_zero_iff y).mpr hy
    change e (realCircle (c (q y))) = 0
    rw [z,map_zero,map_zero,map_zero]
  · intro h
    apply hc
    apply faithful
    apply AddCircle.injective_toCircle one_ne_zero
    rw [AddCircle.toCircle_zero]
    exact congrArg Additive.toMul h

variable {N d : ℕ}
abbrev V (N : ℕ) := FreeAddCommGroup (ZMod N)
def counts (u : List (ZMod N)) : V N := (u.map FreeAddCommGroup.of).sum
def inside (S : Set (ZMod N)) (u : List (ZMod N)) := ∀ k ∈ u, k ∈ S

def generators (S : Set (ZMod N)) (d : ℕ) : Set (V N) :=
  {z | ∃ u v, inside S u ∧ inside S v ∧ u.length + v.length ≤ d ∧ u.sum = v.sum ∧
    z = counts u - counts v}

def lattice (S : Set (ZMod N)) (d : ℕ) := AddSubgroup.closure (generators S d)

def exactSupport (S : Set (ZMod N)) (F : Signal N) := ∀ k, F k ≠ 0 ↔ k ∈ S

def separates [NeZero N] (S : Set (ZMod N)) (d : ℕ) :=
  ∀ F G : Signal N, exactSupport S F → exactSupport S G → mixed d F G → ∃ t, G = phase t F

abbrev Char (N : ℕ) := V N →+ Additive Circle
def val (χ : Char N) (z : V N) : ℂ := (Additive.toMul (χ z) : Circle)
def act (χ : Char N) (F : Signal N) : Signal N :=
  fun k => val χ (FreeAddCommGroup.of k) * F k

lemma val_mul (χ : Char N) (x y : V N) : val χ (x+y) = val χ x * val χ y := by
  unfold val
  rw [map_add]
  exact Circle.coe_mul _ _

lemma val_unit (χ : Char N) (x : V N) : val χ x * conj (val χ x) = 1 := by
  unfold val
  rw [← Circle.coe_inv_eq_conj,← Circle.coe_mul,mul_inv_cancel]
  rfl

lemma val_eq (χ : Char N) (x y : V N) :
    val χ x * conj (val χ y) = 1 ↔ x-y ∈ χ.ker := by
  rw [AddMonoidHom.mem_ker,map_sub,sub_eq_zero]
  constructor
  · intro h
    have eq := mul_right_cancel₀ (show conj (val χ y) ≠ 0 from
      right_ne_zero_of_mul ((val_unit χ y).symm ▸ one_ne_zero : val χ y * conj (val χ y) ≠ 0))
      (h.trans (val_unit χ y).symm)
    exact Additive.toMul.injective (Circle.ext eq)
  · intro h
    have e : val χ x = val χ y := by unfold val; rw [h]
    rw [e,val_unit]

lemma act_prod (χ : Char N) (F : Signal N) (u : List (ZMod N)) :
    (u.map (act χ F)).prod = val χ (counts u) * (u.map F).prod := by
  induction u with
  | nil => simp [counts,val]
  | cons k u ih =>
    rw [List.map_cons,List.prod_cons,ih,List.map_cons,List.prod_cons]
    change _ = val χ (FreeAddCommGroup.of k + counts u) * _
    rw [val_mul,mul_mul_mul_comm]; rfl

variable {S : Set (ZMod N)} {F G : Signal N}

lemma supported (hf : exactSupport S F) (u : List (ZMod N)) :
    (u.map F).prod ≠ 0 ↔ inside S u := by
  simp only [ne_eq,List.prod_eq_zero_iff,List.mem_map,not_exists,not_and,inside]
  exact forall_congr' fun k => forall_congr' fun _ => hf k

theorem mixed_act (hf : exactSupport S F) (χ : Char N) :
    mixed d F (act χ F) ↔ lattice S d ≤ χ.ker := by
  rw [lattice,AddSubgroup.closure_le]
  constructor
  · rintro h _ ⟨u,v,hu,hv,l,e,rfl⟩
    apply (val_eq χ _ _).mp
    have b := h u v l e
    rw [act_prod,act_prod,map_mul (starRingEnd ℂ),mul_mul_mul_comm (val χ _)] at b
    apply mul_right_cancel₀ (mul_ne_zero ((supported hf u).mpr hu)
      ((map_ne_zero (starRingEnd ℂ)).mpr ((supported hf v).mpr hv)))
    rw [one_mul]; exact b.symm
  · intro h u v l e
    rw [act_prod,act_prod,map_mul (starRingEnd ℂ),mul_mul_mul_comm (val χ _)]
    by_cases hu : (u.map F).prod = 0
    · simp [hu]
    by_cases hv : (v.map F).prod = 0
    · simp [hv]
    have a := h (show counts u - counts v ∈ generators S d from
      ⟨u,v,(supported hf u).mp hu,(supported hf v).mp hv,l,e,rfl⟩)
    rw [(val_eq χ _ _).mpr a,one_mul]

lemma act_of_power (hp : power F = power G) : ∃ χ : Char N, G = act χ F := by
  obtain ⟨r,unit,e⟩ := (power_fiber F G).mp hp
  have norm (k) : ‖r k‖ = 1 := by
    have a := congrArg norm (unit k)
    rw [norm_mul,RCLike.norm_conj,norm_one] at a
    nlinarith [norm_nonneg (r k)]
  let c : ZMod N → Additive Circle := fun k =>
    Additive.ofMul ⟨r k,mem_sphere_zero_iff_norm.mpr (norm k)⟩
  refine ⟨FreeAddCommGroup.lift c, ?_⟩
  funext k
  unfold act val
  rw [FreeAddCommGroup.lift_apply_of]
  exact e k

variable [NeZero N]

lemma phase_mixed (F : Signal N) (t : ZMod N) (d : ℕ) : mixed d F (phase t F) := by
  intro u v _ e
  rw [phase_prod,phase_prod,map_mul (starRingEnd ℂ) (stdAddChar _),← map_neg_eq_conj,
    mul_mul_mul_comm (stdAddChar _),e,← map_add_eq_mul,add_neg_cancel,map_zero_eq_one,one_mul]

lemma phase_of_mixed (h : mixed N F G) : ∃ t, G = phase t F := by
  have b := mixed_iff (dft.symm F) (dft.symm G)
  rw [LinearEquiv.apply_symm_apply,LinearEquiv.apply_symm_apply] at b
  obtain ⟨t,ht⟩ := b.mp h
  have e := congrArg dft ht
  rw [shift_dft,LinearEquiv.apply_symm_apply,LinearEquiv.apply_symm_apply] at e
  exact ⟨t,e⟩

/-- Any missed relation gives an ambiguity at every spectrum on the support. -/
theorem ambiguity (hf : exactSupport S F) {b : ℕ}
    (miss : ¬ lattice S b ≤ lattice S d) :
    ∃ G, exactSupport S G ∧ mixed d F G ∧ ¬ ∃ t, G = phase t F := by
  obtain ⟨z,hz,h⟩ := Set.not_subset.mp miss
  obtain ⟨χ,ker,nz⟩ := detect (lattice S d) z h
  refine ⟨act χ F,?_,(mixed_act hf χ).mpr ker,?_⟩
  · intro k
    have a : val χ (FreeAddCommGroup.of k) ≠ 0 := Circle.coe_ne_zero _
    simp [act,a,hf k]
  · rintro ⟨t,ht⟩
    have all : mixed b F (act χ F) := ht.symm ▸ phase_mixed F t b
    exact nz ((mixed_act hf χ).mp all hz)

theorem all_relations (sep : separates S d) (b : ℕ) : lattice S b ≤ lattice S d := by
  by_contra h
  classical
  let M : Signal N := fun k => if k ∈ S then 1 else 0
  have hm : exactSupport S M := by intro k; simp [M]
  obtain ⟨G,hg,m,ne⟩ := ambiguity hm h
  exact ne (sep _ _ hm hg m)

theorem criterion (hd : 2 ≤ d) : separates S d ↔ lattice S N ≤ lattice S d := by
  constructor
  · exact fun h => all_relations h N
  · intro le F G hf _ h
    have p : power F = power G := by
      funext k
      simpa [power] using h [k] [k] (by simpa) rfl
    obtain ⟨χ,rfl⟩ := act_of_power p
    have a := (mixed_act hf χ).mpr (le.trans ((mixed_act hf χ).mp h))
    exact phase_of_mixed a

theorem stabilizes (S : Set (ZMod N)) (d : ℕ) : lattice S d ≤ lattice S N :=
  all_relations (fun _ _ _ _ h => phase_of_mixed h) d

theorem cutoff (hd : 2 ≤ d) : separates S d ↔ lattice S d = lattice S N := by
  rw [criterion hd]
  exact ⟨fun h => le_antisymm (stabilizes S d) h, fun h => h.ge⟩

end FiniteSpectrum.Support
