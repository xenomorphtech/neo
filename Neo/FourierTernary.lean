module

public import Neo.FourierSupport

/-! Cyclic supports with a degree-four system of independent relations
and arbitrarily high separating degree. -/
@[expose] public section
noncomputable section
open ZMod AddChar Finset
open scoped ComplexConjugate
namespace FiniteSpectrum.Ternary
open Support
variable {N p d : ℕ} [NeZero N]

def frequencies (N p : ℕ) : Set (ZMod N) := {k | ∃ i < p, k = 3^i}
def word (N p : ℕ) : List (ZMod N) := (List.range p).map (fun i => 3^i)

private lemma geom (p : ℕ) : 2 * (∑ i ∈ range p, 3^i) + 1 = (3:ℕ)^p := by
  induction p with
  | zero => simp
  | succ p ih => rw [sum_range_succ,pow_succ]; omega

omit [NeZero N] in
private lemma period (h : 2*N+1 = 3^p) : (3:ZMod N)^p = 1 := by
  have e := congrArg (fun n : ℕ => (n : ZMod N)) h.symm
  simpa [natCast_self] using e

omit [NeZero N] in
private lemma cycle (h : 2*N+1 = 3^p) : (3:ZMod (2*N))^p = 1 := by
  have e := congrArg (fun n : ℕ => (n : ZMod (2*N))) h.symm
  change (↑(3^p : ℕ) : ZMod (2*N)) = ↑(2*N+1 : ℕ) at e
  rw [Nat.cast_pow,Nat.cast_add,natCast_self,zero_add] at e
  simpa using e

omit [NeZero N] in
private lemma small (hn : 1 < N) (h : 2*N+1 = 3^p) {i : ℕ} (hi : i < p) :
    ((3:ZMod N)^i).val = 3^i := by
  have b := Nat.pow_le_pow_right (show 0 < 3 by decide) hi
  rw [pow_succ] at b
  have pos : 0 < 3^i := by positivity
  have z : 3^i < N := by
    omega
  simpa using (val_natCast_of_lt z)

private lemma periodic {M : Type} [Monoid M] {a : M} (ha : a^p = 1) (i : ℕ) :
    a^i = a^(i%p) := by
  calc
    _ = a^(i%p+p*(i/p)) := by rw [Nat.mod_add_div]
    _ = _ := by rw [pow_add,pow_mul,ha,one_pow,mul_one]

def weight (j : ℕ) (u : List (ZMod N)) : ℕ := (u.map (fun k => ((3:ZMod N)^j*k).val)).sum

private lemma cast_weight (j : ℕ) (u : List (ZMod N)) :
    (weight j u : ZMod N) = 3^j * u.sum := by
  induction u with
  | nil => simp [weight]
  | cons k u ih =>
    change (↑(((3:ZMod N)^j*k).val + weight j u) : ZMod N) = _
    rw [Nat.cast_add,natCast_zmod_val,ih,List.sum_cons,mul_add]

omit [NeZero N] in
private lemma rotation (hn : 1 < N) (h : 2*N+1 = 3^p) (i : ℕ) :
    (∑ j ∈ range p, ((3:ZMod N)^j*3^i).val) = N := by
  induction i with
  | zero =>
    simp only [pow_zero,mul_one]
    have e : ∑ j ∈ range p, ((3:ZMod N)^j).val = ∑ j ∈ range p, 3^j :=
      sum_congr rfl (fun j hj => small hn h (mem_range.mp hj))
    rw [e]; have := geom p; omega
  | succ i ih =>
    let f := fun j => ((3:ZMod N)^j * 3^i).val
    have eq (j : ℕ) : ((3:ZMod N)^j * 3^(i+1)).val = f (j+1) := by
      unfold f
      rw [pow_succ' _ i,pow_succ _ j,mul_assoc]
    simp only [eq]
    have z : f p = f 0 := by simp [f,period h]
    have b := sum_range_succ' f p
    rw [sum_range_succ,z] at b
    exact (Nat.add_right_cancel b).symm.trans ih

def liftWeight (N : ℕ) : V N →+ ZMod (2*N) :=
  FreeAddCommGroup.lift (fun k : ZMod N => (k.val : ZMod (2*N)))

omit [NeZero N] in
private lemma weights (hn : 1 < N) (h : 2*N+1 = 3^p) {u : List (ZMod N)}
    (hu : inside (frequencies N p) u) :
    (∑ j ∈ range p, weight j u) = u.length*N := by
  induction u with
  | nil => simp [weight]
  | cons k u ih =>
    obtain ⟨i,_,rfl⟩ := hu k (by simp)
    have a := ih (fun x hx => hu x (List.mem_cons_of_mem _ hx))
    simp only [weight,List.map_cons,List.sum_cons,sum_add_distrib,rotation hn h] at a ⊢
    rw [a,List.length_cons,Nat.succ_mul,add_comm]

omit [NeZero N] in
private lemma lifted (hn : 1 < N) (h : 2*N+1 = 3^p) (j : ℕ)
    {u : List (ZMod N)} (hu : inside (frequencies N p) u) :
    (weight j u : ZMod (2*N)) = 3^j * liftWeight N (counts u) := by
  induction u with
  | nil => simp [counts,weight]
  | cons k u ih =>
    obtain ⟨i,hi,rfl⟩ := hu k (by simp)
    have a := ih (fun x hx => hu x (List.mem_cons_of_mem _ hx))
    change (↑(((3:ZMod N)^j*3^i).val + weight j u) : ZMod (2*N)) =
      3^j * liftWeight N (FreeAddCommGroup.of _ + counts u)
    rw [Nat.cast_add,a,map_add,mul_add]
    congr 1
    unfold liftWeight
    rw [FreeAddCommGroup.lift_apply_of,small hn h hi,← pow_add,periodic (period h),
      small hn h (Nat.mod_lt _ (by omega : 0 < p)),Nat.cast_pow,Nat.cast_pow]
    norm_num
    rw [← pow_add,← periodic (cycle h)]

theorem obstruction (hn : 1 < N) (h : 2*N+1 = 3^p) (hd : d < p) :
    lattice (frequencies N p) d ≤ (liftWeight N).ker := by
  rw [lattice,AddSubgroup.closure_le]
  rintro _ ⟨u,v,hu,hv,l,e,rfl⟩
  have total : ∑ j ∈ range p, (weight j u + weight j v) < ∑ _j ∈ range p, N := by
    rw [sum_add_distrib,weights hn h hu,weights hn h hv,← add_mul,sum_const,card_range,
      smul_eq_mul]
    exact Nat.mul_lt_mul_of_pos_right (by omega) (by omega)
  obtain ⟨j,hj,b⟩ := exists_lt_of_sum_lt total
  have eq : (weight j u : ZMod N) = (weight j v : ZMod N) := by rw [cast_weight,cast_weight,e]
  have same := congrArg ZMod.val eq
  rw [val_natCast_of_lt (by omega),val_natCast_of_lt (by omega)] at same
  have a := congrArg (fun n : ℕ => (n : ZMod (2*N))) same
  change (weight j u : ZMod (2*N)) = (weight j v : ZMod (2*N)) at a
  rw [lifted hn h j hu,lifted hn h j hv] at a
  have c := congrArg (fun x : ZMod (2*N) => 3^(p-j)*x) a
  simp only [← mul_assoc,← pow_add,Nat.sub_add_cancel (mem_range.mp hj).le,cycle h,one_mul] at c
  exact AddMonoidHom.mem_ker.mpr (by rw [map_sub,c,sub_self])

omit [NeZero N] in
lemma word_inside (N p : ℕ) : inside (frequencies N p) (word N p) := by
  intro k hk
  obtain ⟨i,hi,rfl⟩ := List.mem_map.mp hk
  exact ⟨i,List.mem_range.mp hi,rfl⟩

omit [NeZero N] in
private lemma word_weight (hn : 1 < N) (h : 2*N+1 = 3^p) :
    weight 0 (word N p) = N := by
  simp only [weight,word,List.map_map,Function.comp_def,pow_zero,one_mul]
  rw [← List.sum_toFinset _ List.nodup_range,List.toFinset_range]
  simpa using rotation hn h 0

theorem lower (hn : 1 < N) (h : 2*N+1 = 3^p) (sep : separates (frequencies N p) d) :
    p ≤ d := by
  by_contra! hd
  have z := cast_weight 0 (word N p)
  rw [word_weight hn h,natCast_self,pow_zero,one_mul] at z
  have a : counts (word N p) ∈ lattice (frequencies N p) p := by
    apply AddSubgroup.subset_closure
    exact ⟨word N p,[],word_inside N p,by simp [inside],by simp [word],z.symm,by simp [counts]⟩
  have b := AddMonoidHom.mem_ker.mp (obstruction hn h hd (all_relations sep p a))
  have c := lifted hn h 0 (word_inside N p)
  rw [word_weight hn h,b,mul_zero,natCast_eq_zero_iff] at c
  exact Nat.not_dvd_of_pos_of_lt (by omega) (by omega) c

omit [NeZero N] in
private lemma ratios (hd : 4 ≤ d)
    {F G : Signal N} (hf : exactSupport (frequencies N p) F) (h : mixed d F G) :
    ∃ a : ℂ, ∀ i < p, G (3^i) = a^(3^i) * F (3^i) := by
  have b : power F = power G := by
    funext k
    simpa [power] using h [k] [k] (by simp; omega) rfl
  obtain ⟨r,unit,e⟩ := (power_fiber F G).mp b
  have nz (i : ℕ) (hi : i < p) : F (3^i) ≠ 0 := (hf _).mpr ⟨i,hi,rfl⟩
  have step (k : ZMod N) (hk : F k ≠ 0) (hl : F (3*k) ≠ 0) :
      r (3*k) = r k ^ 3 := by
    have m := h [k,k,k] [3*k] (by simp;omega) (by simp;ring)
    simp only [List.map_cons,List.prod_cons,List.map_nil,List.prod_nil,mul_one] at m
    rw [e k,e (3*k),map_mul] at m
    apply mul_right_cancel₀ (show conj (r (3*k)) ≠ 0 from
      right_ne_zero_of_mul (by rw [unit];exact one_ne_zero))
    rw [unit]
    apply mul_right_cancel₀ (mul_ne_zero (mul_ne_zero hk (mul_ne_zero hk hk))
      ((map_ne_zero (starRingEnd ℂ)).mpr hl))
    rw [one_mul]
    exact m.trans (by ring)
  refine ⟨r 1, fun i hi => ?_⟩
  rw [e]
  congr 1
  induction i with
  | zero => simp
  | succ i ih =>
    have b := nz _ hi
    rw [pow_succ'] at b
    rw [pow_succ',step _ (nz i (by omega)) b,ih (by omega),pow_succ (3:ℕ),pow_mul]

omit [NeZero N] in
private lemma product (a : ℂ) {F G : Signal N} (e : ∀ i < p, G (3^i) = a^(3^i) * F (3^i)) :
    ((word N p).map G).prod = a^(∑ i ∈ range p, 3^i) * ((word N p).map F).prod := by
  induction p with
  | zero => simp [word]
  | succ p ih =>
    have b := ih (fun i hi => e i (by omega))
    rw [show word N (p+1) = word N p ++ [3^p] by simp [word,List.range_succ]]
    rw [List.map_append,List.map_append,List.prod_append,List.prod_append,b,sum_range_succ,pow_add]
    simp only [List.map_cons,List.prod_cons,List.map_nil,List.prod_nil,mul_one,e p (by omega)]
    ring

def signature (p : ℕ) (F : Signal N) := ((word N p).map F).prod

theorem resolve (h : 2*N+1 = 3^p) (hd : 4 ≤ d)
    {F G : Signal N} (hf : exactSupport (frequencies N p) F) (m : mixed d F G)
    (equal : signature p F = signature p G) : ∃ t, G = phase t F := by
  obtain ⟨a,e⟩ := ratios hd hf m
  unfold signature at equal
  have s : (∑ i ∈ range p, 3^i) = N := by have := geom p; omega
  rw [product a e,s] at equal
  have root : a^N = 1 := mul_right_cancel₀ ((supported hf _).mpr (word_inside N p))
    (by simpa using equal.symm)
  obtain ⟨t,ht⟩ := (spike_iff (1 : ZMod N) 1 a).mpr (by rw [addOrderOf_one,one_pow,root])
  have q := congrArg (fun f : Signal N => dft f 1) ht
  simp [shift_dft,phase,spike] at q
  refine ⟨t,?_⟩
  funext k
  by_cases hk : k ∈ frequencies N p
  · obtain ⟨i,hi,rfl⟩ := hk
    rw [e i hi,q,← map_nsmul_eq_pow,nsmul_eq_mul,Nat.cast_pow,Nat.cast_ofNat,mul_comm _ t]
    rfl
  · have fz := not_ne_iff.mp (mt (hf k).mp hk)
    have b := m [k] [k] (by simp;omega) rfl
    simp [fz] at b
    simp [phase,fz,b]

theorem upper (hn : 1 < N) (h : 2*N+1 = 3^p) (hp : 4 ≤ p) (hd : p ≤ d) :
    separates (frequencies N p) d := by
  intro F G hf _ m
  have z := cast_weight 0 (word N p)
  rw [word_weight hn h,natCast_self,pow_zero,one_mul] at z
  have eq := m (word N p) [] (by simpa [word]) z.symm
  exact resolve h (hp.trans hd) hf m (by simpa [signature] using eq)

theorem cutoff (hn : 1 < N) (h : 2*N+1 = 3^p) (hp : 4 ≤ p) :
    separates (frequencies N p) d ↔ p ≤ d :=
  ⟨lower hn h, upper hn h hp⟩

/-- The image of one coordinate after imposing the degree-d relations. -/
def coord (N p d : ℕ) (k : ZMod N) :=
  QuotientAddGroup.mk' (lattice (frequencies N p) d) (FreeAddCommGroup.of k)

omit [NeZero N] in
lemma coordinate (h : 2*N+1 = 3^p) (hp : 4 ≤ p) (hd : 4 ≤ d) (i : ℕ) (hi : i ≤ p) :
    coord N p d (3^i) = (3^i : ℕ) • coord N p d 1 := by
  induction i with
  | zero => simp
  | succ i ih =>
    have hk : (3:ZMod N)^i ∈ frequencies N p := ⟨i,hi,rfl⟩
    have hl : (3:ZMod N)^(i+1) ∈ frequencies N p := by
      rcases hi.eq_or_lt with e | lt
      · exact ⟨0,by omega,by rw [e,period h,pow_zero]⟩
      · exact ⟨i+1,lt,rfl⟩
    have a : counts [(3:ZMod N)^(i+1)] - counts [(3:ZMod N)^i,3^i,3^i] ∈
        lattice (frequencies N p) d := by
      apply AddSubgroup.subset_closure
      exact ⟨_,_,by simpa [inside] using hl,by simpa [inside] using hk,
        by simp;omega,by simp;ring,rfl⟩
    have b : coord N p d (3^(i+1)) = 3 • coord N p d (3^i) := by
      let q := QuotientAddGroup.mk' (lattice (frequencies N p) d)
      have e : q (counts [(3:ZMod N)^(i+1)] - counts [(3:ZMod N)^i,3^i,3^i]) = 0 :=
        (QuotientAddGroup.eq_zero_iff _).mpr a
      rw [map_sub,sub_eq_zero] at e
      simp only [counts,List.map_cons,List.map_nil,List.sum_cons,List.sum_nil,add_zero,map_add] at e
      rw [show (3:ℕ) = 1+1+1 from rfl,add_smul,add_smul,one_smul,add_assoc]
      exact e
    rw [b,ih (by omega),← mul_smul,pow_succ']

theorem coordinate_order (hn : 1 < N) (h : 2*N+1 = 3^p) (hd : 4 ≤ d) (lt : d < p) :
    addOrderOf (coord N p d 1) = 2*N := by
  have a := coordinate h (by omega) hd p le_rfl
  rw [period h,← h,add_smul,one_smul] at a
  have b : (2*N) • coord N p d 1 = 0 := by
    exact add_right_cancel (a.symm.trans (zero_add _).symm)
  apply Nat.dvd_antisymm (addOrderOf_dvd_of_nsmul_eq_zero b)
  let m := addOrderOf (coord N p d 1)
  have z : m • FreeAddCommGroup.of (1:ZMod N) ∈ lattice (frequencies N p) d := by
    rw [← QuotientAddGroup.eq_zero_iff,← QuotientAddGroup.mk'_apply,map_nsmul]
    exact addOrderOf_nsmul_eq_zero (coord N p d 1)
  have c := AddMonoidHom.mem_ker.mp (obstruction hn h lt z)
  let : Fact (1 < N) := ⟨hn⟩
  rw [map_nsmul,liftWeight,FreeAddCommGroup.lift_apply_of,val_one,Nat.cast_one,nsmul_eq_mul,
    mul_one,natCast_eq_zero_iff] at c
  exact c

theorem sign_choice (hn : 1 < N) (h : 2*N+1 = 3^p) (hd : 4 ≤ d) (lt : d < p)
    {F G : Signal N} (hf : exactSupport (frequencies N p) F) (m : mixed d F G) :
    signature p G = signature p F ∨ signature p G = -signature p F := by
  let S := frequencies N p
  let q := QuotientAddGroup.mk' (lattice S d)
  have a : q (counts (word N p)) = N • coord N p d 1 := by
    have aux (i : ℕ) (hi : i ≤ p) :
        q (counts (word N i)) = (∑ j ∈ range i, 3^j : ℕ) • coord N p d 1 := by
      induction i with
      | zero => simp [counts,word]
      | succ i ih =>
        rw [show word N (i+1) = word N i ++ [3^i] by simp [word,List.range_succ]]
        rw [show counts (word N i ++ [3^i]) =
            counts (word N i) + FreeAddCommGroup.of (3^i) by simp [counts],
          map_add,ih (by omega),sum_range_succ,add_smul]
        exact congrArg (_ + ·) (coordinate h (by omega) hd i (by omega))
    have b : (∑ j ∈ range p, 3^j : ℕ) = N := by have := geom p; omega
    simpa [b] using aux p le_rfl
  have z : counts (word N p) + counts (word N p) ∈ lattice S d := by
    apply (QuotientAddGroup.eq_zero_iff _).mp
    change q _ = 0
    rw [map_add,a,← add_smul,← two_mul,← coordinate_order hn h hd lt,addOrderOf_nsmul_eq_zero]
  have b : power F = power G := by
    funext k
    simpa [power] using m [k] [k] (by simp;omega) rfl
  obtain ⟨χ,rfl⟩ := act_of_power b
  have c := AddMonoidHom.mem_ker.mp ((mixed_act hf χ).mp m z)
  have e : val χ (counts (word N p)) ^ 2 = 1 := by
    rw [sq,← Support.val_mul,Support.val,c]
    rfl
  unfold signature
  rw [act_prod]
  rcases sq_eq_one_iff.mp e with b | b
  · left; rw [b,one_mul]
  · right; rw [b,neg_one_mul]

theorem opposite (hn : 1 < N) (h : 2*N+1 = 3^p) (hd : 4 ≤ d) (lt : d < p)
    {F : Signal N} (hf : exactSupport (frequencies N p) F) :
    ∃ G, exactSupport (frequencies N p) G ∧ mixed d F G ∧
      signature p G = -signature p F ∧ ¬ ∃ t, G = phase t F := by
  have miss : ¬ lattice (frequencies N p) N ≤ lattice (frequencies N p) d :=
    fun le => (Nat.not_le_of_lt lt) (lower hn h ((criterion (by omega : 2 ≤ d)).mpr le))
  obtain ⟨G,hg,m,ne⟩ := ambiguity hf miss
  refine ⟨G,hg,m,?_,ne⟩
  exact (sign_choice hn h hd lt hf m).resolve_left fun e => ne (resolve h hd hf m e.symm)

/-- Each length p ≥ 5 supplies a concrete instance of the gap. -/
theorem family (hp : 5 ≤ p) :
    ∃ n : ℕ, ∃ _ : NeZero n, 2*n+1 = 3^p ∧
      addOrderOf (coord n p 4 1) = 2*n ∧
      ∀ b : ℕ, separates (frequencies n p) b ↔ p ≤ b := by
  let n := ∑ i ∈ range p, (3:ℕ)^i
  have h : 2*n+1 = 3^p := geom p
  have b := Nat.pow_le_pow_right (show 0 < 3 by decide) hp
  have hn : 1 < n := by omega
  let inst : NeZero n := ⟨by omega⟩
  exact ⟨n,inst,h,coordinate_order hn h le_rfl (by omega),fun _ => cutoff hn h (by omega)⟩

end FiniteSpectrum.Ternary
