module

public import Mathlib.Analysis.Fourier.ZMod
public import Mathlib.Algebra.MvPolynomial.Eval

/-! Translation invariants for complex vectors indexed by a finite cycle. -/
@[expose] public section
noncomputable section
open ZMod AddChar Finset
open scoped ComplexConjugate
namespace FiniteSpectrum
variable {N : ℕ} [NeZero N]
abbrev Signal (N : ℕ) := ZMod N → ℂ

def shift (t : ZMod N) (f : Signal N) : Signal N := fun x => f (x + t)
def phase (t : ZMod N) (F : Signal N) : Signal N := fun k => stdAddChar (t*k) * F k

theorem shift_dft (t : ZMod N) (f : Signal N) : dft (shift t f) = phase t (dft f) := by
  funext k
  simp only [phase, shift, dft_apply, smul_eq_mul, mul_sum]
  apply Fintype.sum_equiv (Equiv.addRight t)
  intro x
  simp only [show (Equiv.addRight t) x = x + t from rfl, ← mul_assoc, ← map_add_eq_mul]
  rw [show t*k + -((x+t)*k) = -(x*k) by ring]

def power (F : Signal N) (k : ZMod N) := F k * conj (F k)
def bis (F : Signal N) (k l : ZMod N) := F k * F l * conj (F (k+l))

theorem phase_power (t : ZMod N) (F : Signal N) : power (phase t F) = power F := by
  funext k
  simp only [power, phase, map_mul, ← map_neg_eq_conj]
  rw [mul_mul_mul_comm, ← map_add_eq_mul, add_neg_cancel, map_zero_eq_one, one_mul]

theorem phase_bis (t : ZMod N) (F : Signal N) : bis (phase t F) = bis F := by
  funext k l
  simp only [bis, phase, map_mul, ← map_neg_eq_conj]
  rw [mul_mul_mul_comm (stdAddChar (t*k)) (F k), ← map_add_eq_mul, ← mul_add, mul_mul_mul_comm,
    ← map_add_eq_mul, add_neg_cancel, map_zero_eq_one, one_mul]

private theorem character (r : Signal N) (h : ∀ x y, r (x+y) = r x * r y)
    (h0 : r 0 ≠ 0) : ∃ t, ∀ k, r k = stdAddChar (t*k) := by
  have e : r 0 = 1 := mul_left_cancel₀ h0 (by simpa using (h 0 0).symm)
  have p (n : ℕ) : r n = r 1 ^ n := by
    induction n with
    | zero => simpa using e
    | succ n ih => rw [Nat.cast_succ, h, ih, pow_succ]
  have hn : r 1 ^ N = 1 := by rw [← p, ZMod.natCast_self, e]
  let u := Units.mkOfMulEqOne (r 1) (r 1 ^ (N-1)) (by
    rw [← pow_succ', Nat.sub_add_cancel (NeZero.pos N), hn])
  obtain ⟨t, ht⟩ := surjective_rootsOfUnityCircleEquiv_comp_rootsOfUnityAddChar N
    ⟨u, by rw [mem_rootsOfUnity]; exact Units.ext (by simpa [u] using hn)⟩
  have ht' : stdAddChar t = r 1 := congrArg (fun z : rootsOfUnity N ℂ => (z.val : ℂ)) ht
  refine ⟨t, fun k => ?_⟩
  simpa [nsmul_eq_mul, mul_comm, ht', ← p] using
    (stdAddChar.map_nsmul_eq_pow k.val t).symm

omit [NeZero N] in
theorem power_fiber (F G : Signal N) :
    power F = power G ↔
    ∃ r : Signal N, (∀ k, r k * conj (r k) = 1) ∧ ∀ k, G k = r k * F k := by
  have calcP (r : Signal N) (e : ∀ k, G k = r k * F k) (k) :
      power G k = (r k * conj (r k)) * power F k := by
    unfold power
    rw [e, map_mul, mul_mul_mul_comm]
  constructor
  · intro hp
    let r := fun k => if F k = 0 then (1:ℂ) else G k / F k
    have e (k) : G k = r k * F k := by
      by_cases z : F k = 0
      · have a := congrFun hp.symm k
        simpa [power,z] using a
      · simp [r,z]
    have unit (k) : r k * conj (r k) = 1 := by
      by_cases z : F k = 0
      · simp [r,z]
      apply mul_right_cancel₀ (show power F k ≠ 0 by simp [power,z])
      rw [← calcP r e, hp, one_mul]
    exact ⟨r,unit,e⟩
  · rintro ⟨r,u,e⟩
    funext k
    rw [calcP r e, u, one_mul]

omit [NeZero N] in
/-- On a support with holes, only sums staying in the support impose constraints. -/
theorem fiber (F G : Signal N) :
    (power F = power G ∧ bis F = bis G) ↔
    ∃ r : Signal N, (∀ k, r k * conj (r k) = 1) ∧
      (∀ k, G k = r k * F k) ∧
      ∀ x y, F x ≠ 0 → F y ≠ 0 → F (x+y) ≠ 0 → r (x+y) = r x * r y := by
  have calcB (r : Signal N) (e : ∀ k, G k = r k * F k) (x y) :
      bis G x y = (r x * r y * conj (r (x+y))) * bis F x y := by
    unfold bis
    rw [e, e y, e (x+y), map_mul]
    ring
  constructor
  · rintro ⟨hp,hb⟩
    obtain ⟨r,unit,e⟩ := (power_fiber F G).mp hp
    refine ⟨r,unit,e,fun x y hx hy hz => ?_⟩
    apply mul_right_cancel₀ (show conj (r (x+y)) ≠ 0 from
      right_ne_zero_of_mul (by rw [unit]; exact one_ne_zero))
    rw [unit]
    apply mul_right_cancel₀ (show bis F x y ≠ 0 by simp [bis,hx,hy,hz])
    rw [← calcB r e, hb, one_mul]
  · rintro ⟨r,u,e,a⟩
    constructor
    · exact (power_fiber F G).mpr ⟨r,u,e⟩
    · funext x y
      rw [calcB r e]
      by_cases hx : F x = 0
      · simp [bis,hx]
      by_cases hy : F y = 0
      · simp [bis,hy]
      by_cases hz : F (x+y) = 0
      · simp [bis,hz]
      rw [← a x y hx hy hz,u,one_mul]

theorem dense_iff (f g : Signal N) (hf : ∀ k, dft f k ≠ 0) :
    (power (dft f) = power (dft g) ∧ bis (dft f) = bis (dft g)) ↔
    ∃ t, g = shift t f := by
  constructor
  · intro h
    obtain ⟨r,unit,e,a⟩ := (fiber _ _).mp h
    have nz : r 0 ≠ 0 := left_ne_zero_of_mul (by rw [unit]; exact one_ne_zero)
    obtain ⟨t,ht⟩ := character r (fun x y => a x y (hf _) (hf _) (hf _)) nz
    refine ⟨t, dft.injective ?_⟩
    rw [shift_dft]
    funext k
    rw [e,ht]
    rfl
  · rintro ⟨t,rfl⟩
    rw [shift_dft, phase_power, phase_bis]
    exact ⟨rfl,rfl⟩

def corr (f : Signal N) (h : ZMod N) := ∑ x, f (x+h) * conj (f x)

theorem corr_dft (f : Signal N) : dft (corr f) = power (dft f) := by
  funext k
  simp only [power, corr, dft_apply, smul_eq_mul, map_sum, map_mul,
    ← map_neg_eq_conj, neg_neg, mul_sum]
  rw [sum_comm]
  apply sum_congr rfl
  intro x _
  rw [sum_mul]
  apply Fintype.sum_equiv (Equiv.addLeft x)
  intro h
  change _ = stdAddChar (-((x+h)*k)) * f (x+h) * _
  rw [mul_mul_mul_comm (stdAddChar _), ← map_add_eq_mul,
    show -((x+h)*k) + x*k = -(h*k) by ring]

/-- Unconjugated spectral moments indexed by zero-sum lists, repetitions allowed. -/
def agrees (d : ℕ) (F G : Signal N) :=
  ∀ w : List (ZMod N), w.length ≤ d → w.sum = 0 → (w.map F).prod = (w.map G).prod

lemma phase_prod (F : Signal N) (t : ZMod N) (w : List (ZMod N)) :
    (w.map (phase t F)).prod = stdAddChar (w.sum*t) * (w.map F).prod := by
  induction w with
  | nil => simp [map_zero_eq_one]
  | cons k w ih =>
    simp only [List.map_cons, List.prod_cons, List.sum_cons, ih, add_mul, map_add_eq_mul]
    unfold phase
    rw [mul_comm t k, mul_mul_mul_comm]

theorem phase_agrees (F : Signal N) (t : ZMod N) (d : ℕ) : agrees d (phase t F) F := by
  intro w _ hw
  rw [phase_prod, hw, zero_mul, map_zero_eq_one, one_mul]

variable {F G : Signal N}
lemma orbit_sum (h : agrees N F G) (w : List (ZMod N)) (hw : w.length ≤ N) :
    ∑ s, (w.map (phase s F)).prod = ∑ s, (w.map (phase s G)).prod := by
  simp only [phase_prod, ← sum_mul]
  by_cases z : w.sum = 0
  · rw [h w hw z]
  · have hz : ∑ s, stdAddChar (w.sum*s) = 0 :=
      sum_eq_zero_of_ne_one (isPrimitive_stdAddChar N z)
    rw [hz, zero_mul, zero_mul]

open MvPolynomial
abbrev Poly (N : ℕ) := MvPolynomial (ZMod N) ℂ

def form (F : Signal N) : Poly N := ∑ k, X k * C (F k)

lemma form_injective : Function.Injective (form (N := N)) := by
  intro f g e
  funext k
  have a := congrArg (eval (fun j => if k = j then (1:ℂ) else 0)) e
  simpa [form, ite_mul] using a

def factor (G F : Signal N) (s t : ZMod N) := form (phase (t+s) F) - form G

private lemma expand (G F : Signal N) (S : Finset (ZMod N)) (w : List (ZMod N)) (t : ZMod N) :
    (∑ s, C (w.map (phase s F)).prod * (∏ i ∈ S, factor G F s i) * factor G F s t) =
    (∑ k, (X k * C (stdAddChar (t*k))) *
      ∑ s, C ((k::w).map (phase s F)).prod * ∏ i ∈ S, factor G F s i) -
    (∑ s, C (w.map (phase s F)).prod * ∏ i ∈ S, factor G F s i) * form G := by
  simp only [List.map_cons, List.prod_cons, map_mul, mul_sum, sum_mul]
  rw [sum_comm, ← sum_sub_distrib]
  apply sum_congr rfl
  intro s _
  unfold factor
  rw [mul_sub]
  congr 1
  unfold form
  rw [mul_sum]
  apply sum_congr rfl
  intro k _
  simp only [phase, add_mul, map_add_eq_mul, map_mul]
  ring

/-- Expand one linear factor at a time. A selected frequency consumes one degree. -/
private lemma transfer (h : agrees N F G) (S : Finset (ZMod N)) (w : List (ZMod N))
    (hw : w.length + S.card ≤ N) :
    (∑ s, C (w.map (phase s F)).prod * ∏ i ∈ S, factor G F s i) =
    (∑ s, C (w.map (phase s G)).prod * ∏ i ∈ S, factor G G s i) := by
  induction S using Finset.induction_on generalizing w with
  | empty =>
    simp only [prod_empty, mul_one, ← map_sum]
    rw [orbit_sum h w (by simpa using hw)]
  | @insert t S ht ih =>
    rw [card_insert_of_notMem ht] at hw
    simp only [prod_insert ht, mul_comm (factor G _ _ t), ← mul_assoc]
    rw [expand, expand, ih w (by omega)]
    apply congrArg (fun x : Poly N => x - _)
    apply sum_congr rfl
    intro k _
    rw [ih (k::w) (by simp only [List.length_cons]; omega)]

private lemma full_sum (G F : Signal N) :
    (∑ s : ZMod N, ∏ i, factor G F s i) =
      (N : Poly N) * ∏ i, (form (phase i F) - form G) := by
  have h (s : ZMod N) : (∏ i, factor G F s i) = ∏ i, (form (phase i F) - form G) :=
    Fintype.prod_equiv (Equiv.addRight s) _ _ (fun _ => rfl)
  simp only [h, sum_const, card_univ, ZMod.card, nsmul_eq_mul]

/-- A product of N linear forms separates distinct shift orbits. -/
theorem complete_iff (f g : Signal N) :
    agrees N (dft f) (dft g) ↔ ∃ t, g = shift t f := by
  constructor
  · intro h
    have a := transfer h univ [] (by simp [ZMod.card])
    simp only [List.map_nil, List.prod_nil, map_one, one_mul, full_sum] at a
    have z : phase 0 (dft g) = dft g := by ext; simp [phase, map_zero_eq_one]
    have zeroProd : (∏ i, (form (phase i (dft g)) - form (dft g))) = 0 :=
      prod_eq_zero (mem_univ (0 : ZMod N)) (by rw [z, sub_self])
    rw [zeroProd, mul_zero] at a
    have b := (mul_eq_zero.mp a).resolve_left (Nat.cast_ne_zero.mpr (NeZero.ne N))
    obtain ⟨t,_,ht⟩ := Finset.prod_eq_zero_iff.mp b
    refine ⟨t, dft.injective ?_⟩
    rw [shift_dft]
    exact (form_injective (sub_eq_zero.mp ht)).symm
  · rintro ⟨t,rfl⟩
    rw [shift_dft]
    intro w hw hz
    exact (phase_agrees _ t N w hw hz).symm

/-- The two lists index ordinary and conjugated factors, respectively. -/
def mixed (d : ℕ) (F G : Signal N) :=
  ∀ u v : List (ZMod N), u.length + v.length ≤ d → u.sum = v.sum →
    (u.map F).prod * conj (v.map F).prod = (u.map G).prod * conj (v.map G).prod

theorem mixed_iff (f g : Signal N) :
    mixed N (dft f) (dft g) ↔ ∃ t, g = shift t f := by
  constructor
  · intro h
    apply (complete_iff f g).mp
    intro u hu z
    simpa using h u [] (by simpa) (by simpa)
  · rintro ⟨t,rfl⟩
    rw [shift_dft]
    intro u v _ e
    rw [phase_prod, phase_prod, map_mul (starRingEnd ℂ) (stdAddChar _), ← map_neg_eq_conj, mul_mul_mul_comm (stdAddChar _),
      e, ← map_add_eq_mul, add_neg_cancel, map_zero_eq_one, one_mul]

def spike (k : ZMod N) (a : ℂ) : Signal N := fun j => if j = k then a else 0

theorem spike_dft (k : ZMod N) (a : ℂ) (j : ZMod N) :
    dft (spike k a) j = stdAddChar (-(k*j)) * a := by
  simp [dft_apply, spike, smul_eq_mul]

omit [NeZero N] in
private lemma off {k : ZMod N} (w : List (ZMod N)) (h : ¬∀ j ∈ w, j = k) (a : ℂ) :
    (w.map (spike k a)).prod = 0 := by
  push Not at h
  obtain ⟨j,hj,ne⟩ := h
  exact List.prod_eq_zero_iff.mpr (List.mem_map.mpr ⟨j,hj,by simp [spike,ne]⟩)

lemma spike_mixed (k : ZMod N) (a : ℂ) (ha : a * conj a = 1) (d : ℕ) (hd : d < addOrderOf k) :
    mixed d (spike k 1) (spike k a) := by
  intro u v h e
  by_cases hu : ∀ j ∈ u, j = k
  · by_cases hv : ∀ j ∈ v, j = k
    · have eu := List.eq_replicate_iff.mpr ⟨rfl,hu⟩
      have ev := List.eq_replicate_iff.mpr ⟨rfl,hv⟩
      rw [eu, ev, List.sum_replicate, List.sum_replicate] at e
      have len := (nsmul_eq_nsmul_iff_modEq.mp e).eq_of_lt_of_lt (by omega) (by omega)
      rw [eu,ev,len]
      simp [spike, ← mul_pow, ha]
    · simp [off v hv]
  · simp [off u hu]

theorem spike_iff (k : ZMod N) (a b : ℂ) :
    (∃ t, dft.symm (spike k b) = shift t (dft.symm (spike k a))) ↔
    a ^ addOrderOf k = b ^ addOrderOf k := by
  rw [← complete_iff, LinearEquiv.apply_symm_apply, LinearEquiv.apply_symm_apply]
  constructor
  · intro h
    have le : addOrderOf k ≤ N := by
      simpa [Nat.card_eq_fintype_card, ZMod.card] using
        (show addOrderOf k ≤ Nat.card (ZMod N) from addOrderOf_le_card)
    have r := h (List.replicate (addOrderOf k) k) (by simpa)
      (by rw [List.sum_replicate,addOrderOf_nsmul_eq_zero])
    simpa [spike] using r
  · intro h w _ e
    by_cases hw : ∀ j ∈ w, j = k
    · have ew := List.eq_replicate_iff.mpr ⟨rfl,hw⟩
      rw [ew,List.sum_replicate] at e
      obtain ⟨m,hm⟩ := addOrderOf_dvd_of_nsmul_eq_zero e
      rw [ew,hm]
      simp [spike,pow_mul,h]
    · rw [off w hw,off w hw]

theorem sharp (d : ℕ) (hd : d < N) : ∃ f g : Signal N,
    mixed d (dft f) (dft g) ∧ ¬∃ t, g = shift t f := by
  let : NeZero (N+N) := ⟨by have := NeZero.pos N; omega⟩
  let a := stdAddChar (1 : ZMod (N+N))
  have unit : a * conj a = 1 := by
    unfold a
    rw [← map_neg_eq_conj, ← map_add_eq_mul, add_neg_cancel, map_zero_eq_one]
  have ne : a ^ N ≠ 1 := by
    unfold a
    rw [← map_nsmul_eq_pow, nsmul_eq_mul, mul_one, ← (stdAddChar (N := N+N)).map_zero_eq_one,
      ne_eq, injective_stdAddChar.eq_iff, natCast_eq_zero_iff]
    exact Nat.not_dvd_of_pos_of_lt (NeZero.pos N) (by have := NeZero.pos N; omega)
  refine ⟨dft.symm (spike 1 1), dft.symm (spike 1 a), ?_⟩
  rw [LinearEquiv.apply_symm_apply, LinearEquiv.apply_symm_apply, spike_iff,
    ZMod.addOrderOf_one, one_pow]
  exact ⟨spike_mixed 1 a unit d (by rwa [ZMod.addOrderOf_one]), Ne.symm ne⟩

def triple (f : Signal N) (h l : ZMod N) :=
  ∑ x, f (h+x) * f (l+x) * conj (f x)

def transform₂ (T : ZMod N → Signal N) (k l : ZMod N) :=
  dft (fun h => dft (T h) l) k

theorem transform₂_injective : Function.Injective (transform₂ (N := N)) := by
  intro T U e
  have a (l) : (fun h => dft (T h) l) = fun h => dft (U h) l :=
    dft.injective (funext fun k => congrFun (congrFun e k) l)
  exact funext fun h => dft.injective (funext fun l => congrFun (a l) h)

lemma sum_dft (f : ZMod N → Signal N) (k : ZMod N) :
    dft (fun x => ∑ i, f i x) k = ∑ i, dft (f i) k := by
  simp only [dft_apply, smul_eq_mul, mul_sum]
  rw [sum_comm]

theorem triple_dft (f : Signal N) : transform₂ (triple f) = bis (dft f) := by
  funext k l
  have inner (h : ZMod N) : dft (triple f h) l =
      ∑ x, shift x f h * phase x (dft f) l * conj (f x) := by
    rw [show triple f h = fun j => ∑ x, f (h+x) * shift x f j * conj (f x) from rfl,
      sum_dft (fun x j => f (h+x) * shift x f j * conj (f x))]
    apply sum_congr rfl
    intro x _
    rw [dft_mul_const, dft_const_mul, shift_dft]
    rfl
  unfold transform₂ bis
  simp only [inner]
  rw [sum_dft (fun x h => shift x f h * phase x (dft f) l * conj (f x)),
    dft_apply f (k+l), map_sum, mul_sum]
  apply sum_congr rfl
  intro x _
  rw [dft_mul_const, dft_mul_const, shift_dft, smul_eq_mul, map_mul (starRingEnd ℂ),
    ← map_neg_eq_conj, neg_neg, mul_add, map_add_eq_mul]
  unfold phase
  ring

namespace Twelve
abbrev Z := ZMod 12
def A : Finset Z := {0,1,4,6}
def B : Finset Z := {0,1,3,7}
def bit (S : Finset Z) (x : Z) : ℕ := if x ∈ S then 1 else 0
def ind (S : Finset Z) : Signal 12 := fun x => bit S x

set_option maxHeartbeats 800000 in
theorem pairs : ∀ h : Z, ∑ x, bit A (x+h) * bit A x = ∑ x, bit B (x+h) * bit B x := by
  decide +kernel

theorem no_dihedral : ∀ t : Z, (∃ x, bit A (x+t) ≠ bit B x) ∧
    (∃ x, bit A (t-x) ≠ bit B x) := by
  decide +kernel

theorem equal_power : power (dft (ind A)) = power (dft (ind B)) := by
  rw [← corr_dft, ← corr_dft]
  congr 1
  funext h
  simpa [corr, ind] using congrArg (fun n : ℕ => (n : ℂ)) (pairs h)

def count (S : Finset Z) := ∑ x, bit S (1+x) * bit S (4+x) * bit S x

theorem witness : count A = 1 ∧ count B = 0 := by decide +kernel

theorem different_bis : bis (dft (ind A)) ≠ bis (dft (ind B)) := by
  rw [← triple_dft, ← triple_dft]
  intro e
  have h := congrFun (congrFun (transform₂_injective e) 1) 4
  have cast (S : Finset Z) : triple (ind S) 1 4 = (count S : ℂ) := by
    simp [triple, ind, count]
  rw [cast, cast, witness.1, witness.2] at h
  norm_num at h
end Twelve

theorem dense_three (f g : Signal N) (hf : ∀ k, dft f k ≠ 0)
    (h : mixed 3 (dft f) (dft g)) : ∃ t, g = shift t f := by
  apply (dense_iff f g hf).mp
  constructor
  · funext k
    simpa [power] using h [k] [k] (by simp) rfl
  · funext x y
    simpa [bis] using h [x,y] [x+y] (by simp) (by simp)

def sign (k : ZMod N) : ℂ := if k = 0 then 1 else -1

omit [NeZero N] in
private lemma sign_pair (x y : ZMod N) (e : x+y = 0) : sign x * sign y = 1 := by
  rw [eq_neg_of_add_eq_zero_left e]
  by_cases z : y = 0 <;> simp [sign,z]

omit [NeZero N] in
lemma sign_two : mixed 2 (fun _ : ZMod N => 1) sign := by
  intro u v h e
  match u,v with
  | [], [] => rfl
  | [x], [] | [], [x] =>
    simp at e
    simp [sign,e]
  | [x], [y] =>
    simp at e
    by_cases z : y = 0 <;> simp [sign,e,z]
  | [x,y], [] =>
    simp at e
    simp [sign_pair x y e]
  | [], [x,y] =>
    simp at e
    simp only [List.map_cons,List.map_nil,List.prod_cons,List.prod_nil,mul_one,
      sign_pair x y e.symm,map_one]
  | _::_::_::_, _ | _, _::_::_::_ | _::_::_, _::_ | _::_, _::_::_ =>
    simp only [List.length_cons] at h
    omega

theorem dense_lower (hn : 3 ≤ N) : ∃ f g : Signal N,
    (∀ k, dft f k ≠ 0) ∧ (∀ k, dft g k ≠ 0) ∧
    mixed 2 (dft f) (dft g) ∧ ¬∃ t, g = shift t f := by
  refine ⟨dft.symm (fun _ => 1), dft.symm sign, ?_⟩
  simp only [LinearEquiv.apply_symm_apply]
  refine ⟨fun _ => one_ne_zero, fun k => by unfold sign; split <;> norm_num, sign_two, ?_⟩
  rintro ⟨t,e⟩
  have b := congrArg (fun f : Signal N => bis (dft f) 1 1) e
  simp only [shift_dft, phase_bis, LinearEquiv.apply_symm_apply] at b
  have nz (i : ℕ) (hi : 0 < i) (lt : i < N) : (i : ZMod N) ≠ 0 := by
    rw [ne_eq,natCast_eq_zero_iff]
    exact Nat.not_dvd_of_pos_of_lt hi lt
  have one : (1 : ZMod N) ≠ 0 := by simpa using nz 1 (by decide) (by omega)
  have two : (2 : ZMod N) ≠ 0 := by simpa [one_add_one_eq_two] using nz 2 (by decide) (by omega)
  norm_num [bis,sign,one,two,one_add_one_eq_two] at b

/-- Coordinates may change if the translation action changes with them. -/
def inBasis (U : Signal N ≃ₗ[ℂ] Signal N) (t : ZMod N) (v : Signal N) :=
  U (shift t (U.symm v))

omit [NeZero N] in
theorem basis_iff (U : Signal N ≃ₗ[ℂ] Signal N) (f g : Signal N) :
    (∃ t, U g = inBasis U t (U f)) ↔ ∃ t, g = shift t f := by
  simp [inBasis]

theorem impulse_flat (k j : ZMod N) : power (dft (spike k 1)) j = 1 := by
  unfold power
  rw [spike_dft,mul_one,← map_neg_eq_conj,← map_add_eq_mul,add_neg_cancel,map_zero_eq_one]

/-- The raw moment numerator for a uniformly random cyclic shift. -/
def moment (f : Signal N) (w : List (ZMod N)) :=
  ∑ t, (w.map (dft (shift t f))).prod

theorem moment_formula (f : Signal N) (w : List (ZMod N)) :
    moment f w = if w.sum = 0 then (N : ℂ) * (w.map (dft f)).prod else 0 := by
  simp only [moment, shift_dft, phase_prod, ← sum_mul]
  split
  next z => simp [z, map_zero_eq_one, ZMod.card]
  next z =>
    have hz : ∑ s, stdAddChar (w.sum*s) = 0 :=
      sum_eq_zero_of_ne_one (isPrimitive_stdAddChar N z)
    rw [hz,zero_mul]

theorem moment_iff (f g : Signal N) :
    (∀ w : List (ZMod N), w.length ≤ N → moment f w = moment g w) ↔
    ∃ t, g = shift t f := by
  rw [← complete_iff]
  constructor
  · intro h w hw e
    have a := h w hw
    rw [moment_formula, moment_formula, ite_eq_left e, ite_eq_left e] at a
    exact mul_left_cancel₀ (Nat.cast_ne_zero.mpr (NeZero.ne N)) a
  · intro h w hw
    simp only [moment, shift_dft]
    exact orbit_sum h w hw

end FiniteSpectrum
