module

public import Neo.FiniteSpectrum

/-! Exact mixed moment cutoff on a filled one-sided Fourier band. -/
@[expose] public section
noncomputable section
open ZMod AddChar
open scoped ComplexConjugate
namespace FiniteSpectrum.Band

variable {N m d : ℕ} [NeZero N]

def filled (m : ℕ) (F : Signal N) := ∀ k, F k ≠ 0 ↔ k.val ≤ m

def separates (N m d : ℕ) [NeZero N] :=
  ∀ F G : Signal N, filled m F → filled m G → mixed d F G → ∃ t, G = phase t F

def weight (u : List (ZMod N)) := (u.map ZMod.val).sum

lemma cast_weight (u : List (ZMod N)) : (weight u : ZMod N) = u.sum := by
  induction u with
  | nil => simp [weight]
  | cons k u ih => simp [weight] at ih ⊢

omit [NeZero N] in
lemma bounded (F : Signal N) (hf : filled m F) (u : List (ZMod N))
    (h : (u.map F).prod ≠ 0) : weight u ≤ u.length * m := by
  induction u with
  | nil => simp [weight]
  | cons k u ih =>
    rw [List.map_cons,List.prod_cons] at h
    have le := (hf k).mp (left_ne_zero_of_mul h)
    have b := ih (right_ne_zero_of_mul h)
    change k.val + weight u ≤ (u.length+1)*m
    rw [Nat.succ_mul]; omega

omit [NeZero N] in
lemma cover (hm : m < N) (n : ℕ) (h : n ≤ d*m) :
    ∃ u : List (ZMod N), u.length ≤ d ∧ weight u = n ∧ ∀ k ∈ u, k.val ≤ m := by
  induction d generalizing n with
  | zero =>
    simp at h
    exact ⟨[], by simp [weight,h]⟩
  | succ d ih =>
    rw [Nat.succ_mul] at h
    obtain ⟨u,hu,e,b⟩ := ih (n-m) (by omega)
    have v : ((↑(min n m)) : ZMod N).val = min n m := val_natCast_of_lt (by omega)
    refine ⟨↑(min n m)::u,by simpa,?_,?_⟩
    · change (↑(min n m) : ZMod N).val + weight u = n
      rw [v,e]; omega
    · intro k hk
      rcases List.mem_cons.mp hk with rfl | hk
      · rw [v]; omega
      · exact b k hk

def twist (a : ℂ) (F : Signal N) : Signal N := fun k => a ^ k.val * F k

omit [NeZero N] in
lemma twist_prod (a : ℂ) (F : Signal N) (u : List (ZMod N)) :
    (u.map (twist a F)).prod = a ^ weight u * (u.map F).prod := by
  induction u with
  | nil => simp [weight]
  | cons k u ih =>
    rw [List.map_cons,List.prod_cons,ih,List.map_cons,List.prod_cons]
    change a ^ k.val * F k * _ = a ^ (k.val + weight u) * _
    rw [pow_add,mul_mul_mul_comm]

lemma twist_mixed (a : ℂ) (ha : a * conj a = 1) {F : Signal N} (hf : filled m F)
    (hd : d*m < N) : mixed d F (twist a F) := by
  intro u v huv e
  rw [twist_prod,twist_prod]
  by_cases hu : (u.map F).prod = 0
  · simp [hu]
  by_cases hv : (v.map F).prod = 0
  · simp [hv]
  have lt (w : List (ZMod N)) (z : (w.map F).prod ≠ 0) (l : w.length ≤ d) :
      weight w < N := lt_of_le_of_lt ((bounded F hf w z).trans (Nat.mul_le_mul_right m l)) hd
  rw [← cast_weight u,← cast_weight v] at e
  have aeq := congrArg ZMod.val e
  rw [val_natCast_of_lt (lt u hu (by omega)),val_natCast_of_lt (lt v hv (by omega))] at aeq
  rw [aeq,map_mul (starRingEnd ℂ),map_pow,mul_mul_mul_comm (a ^ _),← mul_pow,ha,one_pow,one_mul]

omit [NeZero N] in
lemma one_in (hn : 3 ≤ N) (hm : 1 ≤ m) : (1 : ZMod N).val ≤ m := by
  let : Fact (1 < N) := ⟨by omega⟩
  rwa [val_one]

lemma twist_of_three (hn : 3 ≤ N) (hm : 1 ≤ m) (hd : 3 ≤ d)
    {F G : Signal N} (hf : filled m F) (h : mixed d F G) :
    ∃ a : ℂ, G = twist a F := by
  have p : power F = power G := by
    funext k
    simpa [power] using h [k] [k] (by simp; omega) rfl
  have b : bis F = bis G := by
    funext x y
    simpa [bis] using h [x,y] [x+y] (by simpa) (by simp)
  obtain ⟨r,unit,e,add⟩ := (fiber F G).mp ⟨p,b⟩
  have nz (i : ℕ) (hi : i ≤ m) (lt : i < N) : F i ≠ 0 :=
    (hf _).mpr (by rwa [val_natCast_of_lt lt])
  have recu (i : ℕ) (hi : i ≤ m) (lt : i < N) : r i = r 1 ^ i := by
    induction i with
    | zero =>
      rw [pow_zero,Nat.cast_zero]
      have z : F 0 ≠ 0 := (hf _).mpr (by simp)
      have u : r 0 ≠ 0 := left_ne_zero_of_mul (by rw [unit];exact one_ne_zero)
      exact mul_left_cancel₀ u (by simpa using (add 0 0 z z (by simpa)).symm)
    | succ i ih =>
      have f := nz _ hi lt
      rw [Nat.cast_succ] at f ⊢
      rw [add _ _ (nz i (by omega) (by omega)) ((hf _).mpr (one_in hn hm)) f,
        ih (by omega) (by omega),pow_succ]
  refine ⟨r 1,?_⟩
  funext k
  rw [e]
  by_cases z : F k = 0
  · simp [twist,z]
  have a := recu k.val ((hf k).mp z) k.val_lt
  rw [natCast_zmod_val] at a
  rw [a]; rfl

theorem upper (hn : 3 ≤ N) (hm : 1 ≤ m) (lt : m < N) (hd : 3 ≤ d)
    (wrap : N ≤ d*m) : separates N m d := by
  intro F G hf _ h
  obtain ⟨a,rfl⟩ := twist_of_three hn hm hd hf h
  obtain ⟨u,hu,e,b⟩ := cover lt N wrap
  have z : u.sum = 0 := by rw [← cast_weight,e,natCast_self]
  have nz : (u.map F).prod ≠ 0 := by
    apply List.prod_ne_zero
    intro hx
    obtain ⟨k,hk,h0⟩ := List.mem_map.mp hx
    exact (hf k).mpr (b k hk) h0
  have p := h u [] (by simpa) (by simpa)
  rw [twist_prod a F u,e] at p
  have root : a ^ N = 1 := mul_right_cancel₀ nz (by simpa using p.symm)
  obtain ⟨t,ht⟩ := (spike_iff (1 : ZMod N) 1 a).mpr (by rw [addOrderOf_one,one_pow,root])
  have q := congrArg (fun f : Signal N => dft f 1) ht
  simp [shift_dft,phase,spike] at q
  refine ⟨t,?_⟩
  funext k
  unfold twist phase
  rw [q,← map_nsmul_eq_pow,nsmul_eq_mul,natCast_zmod_val,mul_comm k t]

def mask (m : ℕ) : Signal N := fun k => if k.val ≤ m then 1 else 0

omit [NeZero N] in
lemma mask_filled : filled m (mask m : Signal N) := by
  intro k
  simp [mask]

theorem needs_wrap (hn : 3 ≤ N) (hm : 1 ≤ m) (h : separates N m d) : N ≤ d*m := by
  by_contra! hd
  let : NeZero (N+N) := ⟨by omega⟩
  let a := stdAddChar (1 : ZMod (N+N))
  have unit : a * conj a = 1 := by
    unfold a
    rw [← map_neg_eq_conj, ← map_add_eq_mul, add_neg_cancel, map_zero_eq_one]
  have ne : a ^ N ≠ 1 := by
    unfold a
    rw [← map_nsmul_eq_pow,nsmul_eq_mul,mul_one,← (stdAddChar (N := N+N)).map_zero_eq_one,
      ne_eq,injective_stdAddChar.eq_iff,natCast_eq_zero_iff]
    exact Nat.not_dvd_of_pos_of_lt (by omega) (by omega)
  have nz : a ≠ 0 := left_ne_zero_of_mul (by rw [unit];exact one_ne_zero)
  have hg : filled m (twist a (mask m : Signal N)) := by
    intro k
    simp [twist,nz,mask]
  obtain ⟨t,ht⟩ := h _ _ mask_filled hg (twist_mixed a unit mask_filled hd)
  have eq := congrFun ht 1
  let : Fact (1 < N) := ⟨by omega⟩
  simp [twist,phase,mask,val_one,hm] at eq
  apply ne
  rw [eq,← map_nsmul_eq_pow,nsmul_eq_mul,natCast_self,zero_mul,map_zero_eq_one]

omit [NeZero N] in
lemma mask_two (F : Signal N) : mixed 2 F (fun k => sign k * F k) := by
  intro u v l e
  have a := sign_two u v l e
  simp at a
  rw [List.prod_map_mul,List.prod_map_mul,map_mul (starRingEnd ℂ),
    mul_mul_mul_comm (u.map sign).prod,← a,one_mul]

theorem needs_three (hn : 3 ≤ N) (hm : 1 ≤ m) (h : separates N m d) : 3 ≤ d := by
  by_contra! hd
  have wrap := needs_wrap hn hm h
  have m2 : 2 ≤ m := by
    by_contra! hl
    have : m = 1 := by omega
    rw [this,mul_one] at wrap
    omega
  let F : Signal N := mask m
  let G : Signal N := fun k => sign k * F k
  have hg : filled m G := by
    intro k
    have nz : sign k ≠ 0 := by unfold sign; split <;> norm_num
    simp [G,nz,F,mask]
  obtain ⟨t,ht⟩ := h F G mask_filled hg (fun u v l => mask_two F u v (by omega))
  have b : bis G 1 1 = bis F 1 1 := by rw [ht,phase_bis]
  let : Fact (1 < N) := ⟨by omega⟩
  have two : (2 : ZMod N).val = 2 := by
    simpa using (val_natCast_of_lt (n := N) (a := 2) (by omega))
  have z : (2 : ZMod N) ≠ 0 := by intro e; rw [e,val_zero] at two; omega
  have o : (1 : ZMod N) ≠ 0 := by intro e; have a := val_one N; rw [e,val_zero] at a; omega
  norm_num [bis,G,F,sign,mask,one_add_one_eq_two,z,o,two,m2,val_one,hm] at b

/-- For N ≥ 3 the cutoff is max(3, ceil(N/m)). -/
theorem cutoff (hn : 3 ≤ N) (hm : 1 ≤ m) (lt : m < N) :
    separates N m d ↔ 3 ≤ d ∧ N ≤ d*m :=
  ⟨fun h => ⟨needs_three hn hm h, needs_wrap hn hm h⟩,fun h => upper hn hm lt h.1 h.2⟩

end FiniteSpectrum.Band
