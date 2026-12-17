module

public import Neo.FourierSupport

/-! Finite cyclic phase ambiguity already at degree three. -/
@[expose] public section
noncomputable section
open ZMod Finset
namespace FiniteSpectrum.Ambiguity

variable {X A B : Type} [AddCommGroup A] [AddCommGroup B]

/-- The assignment f preserves all additive relations of total length at most d.
Taking B to be the circle in additive notation describes unit phase ratios. -/
def Respects (w : X → A) (d : ℕ) (f : X → B) :=
  ∀ u v : List X, u.length + v.length ≤ d → (u.map w).sum = (v.map w).sum →
    (u.map f).sum = (v.map f).sum

variable {q p d N : ℕ}
abbrev Digit (q p : ℕ) := Fin q × Fin p

def raw (x : Digit q p) : ℕ := (x.1.val+1) * (q+1)^x.2.val
def freq (N : ℕ) (x : Digit q p) : ZMod N := ↑(raw x)
def size (q p : ℕ) := ∑ i ∈ range p, (q+1)^i

lemma geometric (q p : ℕ) : q * size q p + 1 = (q+1)^p := by
  induction p with
  | zero => simp [size]
  | succ p ih =>
    unfold size at *
    rw [sum_range_succ,pow_succ]
    linear_combination ih

private lemma period {M : ℕ} (hm : M ∣ q * size q p) :
    ((↑(q+1 : ℕ)) : ZMod M)^p = 1 := by
  rw [← Nat.cast_pow,← geometric,Nat.cast_add,(natCast_eq_zero_iff _ _).mpr hm,zero_add,
    Nat.cast_one]

private def rotated (q p j i : ℕ) := (q+1)^((j+i)%p)
private def cost (j : ℕ) (x : Digit q p) := (x.1.val+1)*rotated q p j x.2.val

private lemma rotate_cast {M : ℕ} (hm : M ∣ q*size q p) (j : ℕ)
    (u : List (Digit q p)) :
    (↑(u.map (cost j)).sum : ZMod M) = (↑(q+1 : ℕ))^j * (u.map (freq M)).sum := by
  have pow (i : ℕ) : (↑(q+1 : ℕ) : ZMod M)^i = (↑(q+1 : ℕ))^(i%p) := by
    calc
      _ = (↑(q+1 : ℕ) : ZMod M)^(i%p+p*(i/p)) := by rw [Nat.mod_add_div]
      _ = _ := by rw [pow_add,pow_mul,period hm,one_pow,mul_one]
  induction u with
  | nil => simp
  | cons x u ih =>
    rw [List.map_cons,List.sum_cons,Nat.cast_add,ih,List.map_cons,List.sum_cons,mul_add]
    congr 1
    unfold cost rotated freq raw
    rw [Nat.cast_mul,Nat.cast_pow,← pow,pow_add,Nat.cast_mul,Nat.cast_pow]
    ring

lemma size_pos (q : ℕ) (hp : 0 < p) : 0 < size q p :=
  Finset.sum_pos (fun i _ => by positivity) (nonempty_range_iff.mpr hp.ne')

private def hit (j : ℕ) (x : Digit q p) := if (j+x.2.val)%p+1 = p then 1 else 0
private def hits (j : ℕ) (u : List (Digit q p)) := (u.map (hit j)).sum
private def mass (j : ℕ) (u : List (Digit q p)) := (u.map (cost j)).sum

private lemma hit_sum (u : List (Digit q p)) :
    (∑ j ∈ range p, hits j u) = u.length := by
  have e (x : Digit q p) (j : ℕ) (hj : j ∈ range p) :
      hit j x = if j = p-1-x.2.val then 1 else 0 := by
    have := mem_range.mp hj
    have := x.2.isLt
    unfold hit
    by_cases h : j+x.2.val < p
    · rw [Nat.mod_eq_of_lt h]; split_ifs <;> omega
    · rw [Nat.mod_eq_sub_mod (by omega),Nat.mod_eq_of_lt (by omega)]
      split_ifs <;> omega
  induction u with
  | nil => simp [hits]
  | cons x u ih =>
    have a := sum_congr (s₁ := range p) rfl (e x)
    simp only [hits,List.map_cons,List.sum_cons,sum_add_distrib] at ih ⊢
    rw [a,ih,sum_ite_eq',ite_eq_left (mem_range.mpr (by omega)),List.length_cons,add_comm]

private lemma carry (j : ℕ) (u : List (Digit q p)) :
    (q+1)*mass j u ≤ mass (j+1) u + q*hits j u*(q*size q p) ∧
    mass (j+1) u ≤ (q+1)*mass j u := by
  have item (x : Digit q p) : (q+1)*cost j x =
      cost (j+1) x + (x.1.val+1)*hit j x*(q*size q p) := by
    unfold cost hit rotated
    rw [show j+1+x.2.val = j+x.2.val+1 by omega,← Nat.mod_add_mod (j+x.2.val) p 1] -- normalize rotation
    have a := Nat.mod_lt (j+x.2.val) (show 0 < p by have := x.2.isLt;omega)
    split
    next e =>
      rw [e,Nat.mod_self,pow_zero]
      have b := geometric q p
      rw [← e,pow_succ,e] at b
      nlinarith [congrArg (fun n : ℕ => (x.1.val+1)*n) b]
    next e =>
      rw [Nat.mod_eq_of_lt (show (j+x.2.val)%p+1 < p by omega),pow_succ];ring
  induction u with
  | nil => simp [mass,hits]
  | cons x u ih =>
    change (q+1)*(cost j x + mass j u) ≤ cost (j+1) x + mass (j+1) u +
      q*(hit j x + hits j u)*(q*size q p) ∧
      cost (j+1) x + mass (j+1) u ≤ (q+1)*(cost j x + mass j u)
    have b := Nat.mul_le_mul_right (q*size q p) (Nat.mul_le_mul_right (hit j x) (show x.1.val+1 ≤ q from x.1.isLt))
    rw [mul_add,item,mul_add q (hit j x),add_mul (q*hit j x)]
    omega

private def gap (a b : ℕ) := a-b+(b-a)

/-- If no rotation agrees over the integers, each step must consume a term
or increase the potential. The potential returns to its starting value. -/
private lemma progress {a b c e n m t : ℕ} (hm : 0 < m) (eq : m = q*n)
    (lo : n ≤ gap a b) (l : (q+1)*a ≤ c+q*t*m) (l' : c ≤ (q+1)*a)
    (r : (q+1)*b ≤ e+q*t*m) (r' : e ≤ (q+1)*b) :
    (gap a b-n)/m+1 ≤ (gap c e-n)/m + t := by
  have law : (q+1)*gap a b ≤ gap c e + q*t*m := by
    unfold gap
    rw [mul_add,Nat.mul_sub,Nat.mul_sub]
    omega
  let k := (gap a b-n)/m
  by_cases small : t ≤ k
  · have base : n+k*m ≤ gap a b := by
      have z : k*m ≤ gap a b-n := Nat.div_mul_le_self _ _
      omega
    have high := (Nat.mul_le_mul_left (q+1) base).trans law
    have bnd := Nat.mul_le_mul_right m (Nat.mul_le_mul_left q small)
    have id : (q+1)*(n+k*m) = n+(k+1)*m + q*k*m := by rw [eq];ring
    rw [id] at high
    have ge : k+1 ≤ (gap c e-n)/m := (Nat.le_div_iff_mul_le hm).mpr (by omega)
    exact ge.trans (Nat.le_add_right _ _)
  · exact (Nat.lt_iff_add_one_le.mp (Nat.lt_of_not_ge small)).trans (Nat.le_add_left _ _)

theorem lift_short (hq : 0 < q) (hd : d < p) :
    Respects (freq (size q p) : Digit q p → _) d (freq (q*size q p)) := by
  intro u v l e
  have div := dvd_mul_left (size q p) q
  have eq (j : ℕ) : mass j u ≡ mass j v [MOD size q p] := by
    apply (natCast_eq_natCast_iff _ _ _).mp
    exact (rotate_cast div j u).trans ((congrArg
      (fun t => (↑(q+1 : ℕ) : ZMod (size q p))^j * t) e).trans (rotate_cast div j v).symm)
  suffices ∃ j < p, mass j u = mass j v by
    obtain ⟨j,hj,same⟩ := this
    have a := congrArg (fun n : ℕ => (n : ZMod (q*size q p))) same
    change (↑(u.map (cost j)).sum : ZMod (q*size q p)) = ↑(v.map (cost j)).sum at a
    rw [rotate_cast (dvd_refl _) j u,rotate_cast (dvd_refl _) j v] at a
    have c := congrArg (fun x : ZMod (q*size q p) => (↑(q+1 : ℕ))^(p-j)*x) a
    simpa only [← mul_assoc,← pow_add,Nat.sub_add_cancel hj.le,period (dvd_refl (q*size q p)),
      one_mul] using c
  by_contra! bad
  let P := fun j => (gap (mass j u) (mass j v)-size q p)/(q*size q p)
  have each (j : ℕ) (hj : j ∈ range p) : P j+1 ≤ P (j+1)+(hits j u+hits j v) := by
    have nz := bad j (mem_range.mp hj)
    have low : size q p ≤ gap (mass j u) (mass j v) := by
      unfold gap
      rcases lt_or_gt_of_ne nz with a|a
      · have := Nat.le_of_dvd (Nat.sub_pos_of_lt a) ((Nat.modEq_iff_dvd' a.le).mp (eq j))
        omega
      · have := Nat.le_of_dvd (Nat.sub_pos_of_lt a) ((Nat.modEq_iff_dvd' a.le).mp (eq j).symm)
        omega
    apply progress (Nat.mul_pos hq (size_pos q (by omega))) rfl low _ (carry j u).2 _ (carry j v).2
    · exact (carry j u).1.trans (Nat.add_le_add_left
        (Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ (Nat.le_add_right _ _))) _)
    · exact (carry j v).1.trans (Nat.add_le_add_left
        (Nat.mul_le_mul_right _ (Nat.mul_le_mul_left _ (Nat.le_add_left _ _))) _)
  have total := sum_le_sum each
  have cp : (cost p : Digit q p → ℕ) = cost 0 := by funext x; simp [cost,rotated]
  have ep : P p = P 0 := by simp only [P,mass,cp]
  have a := sum_range_succ' P p
  rw [sum_range_succ,ep] at a
  simp only [sum_add_distrib,hit_sum,sum_const,card_range,smul_eq_mul,mul_one] at total
  omega

def digit (i t : ℕ) (ht : t < q) (hi : i < p) : Digit q p := (⟨t,ht⟩,⟨i,hi⟩)

lemma triple {w : X → A} {f : X → B} (hd : 3 ≤ d) (h : Respects w d f)
    (x y z : X) (e : w x + w y = w z) : f x + f y = f z := by
  simpa using h [x,y] [z] (by simpa) (by simpa)

private lemma chain (hq : 0 < q) (hd : 3 ≤ d) {f : Digit q p → B}
    (h : Respects (freq (size q p)) d f) (i : ℕ) (hi : i < p) (t : ℕ) (ht : t < q) :
    f (digit i t ht hi) = (t+1) • f (digit i 0 hq hi) := by
  induction t with
  | zero => simp
  | succ t ih =>
    have a := triple hd h (digit i t (by omega) hi) (digit i 0 hq hi)
      (digit i (t+1) ht hi) (by simp [digit,freq,raw];ring)
    rw [← a,ih (by omega),add_smul (t+1),one_smul]

private lemma step (hq : 0 < q) (hd : 3 ≤ d) {f : Digit q p → B}
    (h : Respects (freq (size q p)) d f) {i j : ℕ} (hi : i < p) (hj : j < p)
    (e : (↑(q+1 : ℕ) : ZMod (size q p))^(i+1) = (↑(q+1 : ℕ))^j) :
    f (digit j 0 hq hj) = (q+1) • f (digit i 0 hq hi) := by
  have a := triple hd h (digit i (q-1) (by omega) hi) (digit i 0 hq hi)
    (digit j 0 hq hj) (by
      simp only [digit,freq,raw,Nat.sub_add_cancel hq,Nat.zero_add,one_mul,Nat.cast_mul,
        Nat.cast_pow,← e,pow_succ']
      rw [Nat.cast_add,Nat.cast_one,add_mul,one_mul])
  rw [← a,chain hq hd h,Nat.sub_add_cancel hq,add_smul q,one_smul]

lemma necessary (hq : 0 < q) (hp : 0 < p) (hd : 3 ≤ d) {f : Digit q p → B}
    (h : Respects (freq (size q p)) d f) :
    ∃ a : B, (q*size q p) • a = 0 ∧ ∀ x, f x = raw x • a := by
  let a := f (digit 0 0 hq hp)
  have b (i : ℕ) (hi : i < p) : f (digit i 0 hq hi) = (q+1)^i • a := by
    induction i with
    | zero => simp [a]
    | succ i ih =>
      rw [step hq hd h (by omega : i < p) hi rfl,ih (by omega),← mul_smul,pow_succ']
  refine ⟨a,?_,?_⟩
  · have c := step hq hd h (by omega : p-1 < p) hp
      (by rw [Nat.sub_add_cancel hp,period (dvd_mul_left _ _),pow_zero])
    rw [b (p-1),← mul_smul,← pow_succ',Nat.sub_add_cancel hp,← geometric,add_smul,one_smul] at c
    exact add_right_cancel (c.symm.trans (zero_add a).symm)
  · rintro ⟨⟨t,ht⟩,⟨i,hi⟩⟩
    exact (chain hq hd h i hi t ht).trans (by rw [b,← mul_smul]; rfl)

private lemma sum_smul (a : B) (u : List (Digit q p)) :
    (u.map (fun x => raw x • a)).sum = (u.map raw).sum • a := by
  induction u with
  | nil => simp
  | cons x u ih => simp [ih,add_smul]

private lemma cast_sum (m : ℕ) (u : List (Digit q p)) :
    (u.map (freq m)).sum = (↑(u.map raw).sum : ZMod m) := by
  induction u with
  | nil => simp
  | cons x u ih => simp [ih,freq] at *

theorem plateau (hq : 0 < q) (hd : 3 ≤ d) (lt : d < p) (f : Digit q p → B) :
    Respects (freq (size q p)) d f ↔
    ∃ a : B, (q*size q p) • a = 0 ∧ ∀ x, f x = raw x • a := by
  refine ⟨necessary hq (by omega) hd,?_⟩
  rintro ⟨a,ha,e⟩ u v l eq
  have c := lift_short hq lt u v l eq
  rw [cast_sum,cast_sum,natCast_eq_natCast_iff] at c
  rw [funext e,sum_smul,sum_smul,nsmul_eq_nsmul_iff_modEq]
  exact c.of_dvd (addOrderOf_dvd_of_nsmul_eq_zero ha)

section Product
variable {Y C : Type} [AddCommGroup C]

def axes (w : X → A) (v : Y → C) : X ⊕ Y → A × C :=
  Sum.elim (fun x => (w x,0)) (fun y => (0,v y))

private lemma split_sum (f : X ⊕ Y → B) (u : List (X ⊕ Y)) :
    (u.map f).sum = ((u.filterMap Sum.getLeft?).map (f ∘ Sum.inl)).sum +
      ((u.filterMap Sum.getRight?).map (f ∘ Sum.inr)).sum := by
  induction u with
  | nil => simp
  | cons x u ih => cases x <;> simp [List.filterMap_cons,ih,Sum.getLeft?,Sum.getRight?] <;> abel

private lemma side_sum (w : X → A) (v : Y → C) (u : List (X ⊕ Y)) :
    (u.map (axes w v)).sum = (((u.filterMap Sum.getLeft?).map w).sum,
      ((u.filterMap Sum.getRight?).map v).sum) := by
  induction u with
  | nil => simp; rfl
  | cons x u ih =>
    rw [List.map_cons,List.sum_cons,ih]
    cases x <;> ext <;> simp [List.filterMap_cons,Sum.getLeft?,Sum.getRight?,axes]

theorem product_iff (w : X → A) (v : Y → C) (f : X ⊕ Y → B) :
    Respects (axes w v) d f ↔ Respects w d (f ∘ Sum.inl) ∧ Respects v d (f ∘ Sum.inr) := by
  constructor
  · intro h
    constructor
    · intro u t l e
      have a := h (u.map Sum.inl) (t.map Sum.inl) (by simpa) (by
        rw [side_sum,side_sum]; simp [List.filterMap_map,Function.comp_def,Sum.getLeft?,
          Sum.getRight?,e])
      simpa using a
    · intro u t l e
      have a := h (u.map Sum.inr) (t.map Sum.inr) (by simpa) (by
        rw [side_sum,side_sum]; simp [List.filterMap_map,Function.comp_def,Sum.getLeft?,
          Sum.getRight?,e])
      simpa using a
  · rintro ⟨l,r⟩ u t len eq
    rw [side_sum,side_sum,Prod.mk.injEq] at eq
    rw [split_sum f u,split_sum f t]
    exact congrArg₂ (· + ·) (l _ _ (le_trans (Nat.add_le_add (List.length_filterMap_le _ _)
      (List.length_filterMap_le _ _)) len) eq.1) (r _ _ (le_trans (Nat.add_le_add
      (List.length_filterMap_le _ _) (List.length_filterMap_le _ _)) len) eq.2)

end Product

lemma fresh (q M D : ℕ) (hm : 0 < M) :
    ∃ p, D < p ∧ (size q p).Coprime M := by
  obtain ⟨p,hp,prime⟩ := Nat.exists_infinite_primes (M+D+1)
  refine ⟨p,by omega, Nat.coprime_of_dvd ?_⟩
  intro r hr a b
  have rp := Nat.le_of_dvd hm b
  let : Fact r.Prime := ⟨hr⟩
  let x : ZMod r := ↑(q+1 : ℕ)
  have e : x^p = 1 := period ((dvd_mul_of_dvd_right a q))
  have nz : x ≠ 0 := by
    intro z
    rw [z,zero_pow prime.ne_zero] at e
    exact zero_ne_one e
  have ord := orderOf_dvd_of_pow_eq_one e
  have one : orderOf x = 1 := by
    rcases (Nat.dvd_prime prime).mp ord with o | o
    · exact o
    · have t := ZMod.orderOf_dvd_card_sub_one nz
      rw [o] at t
      have := Nat.le_of_dvd (by have := hr.two_le; omega : 0 < r-1) t
      omega
  have eq : x = 1 := orderOf_eq_one_iff.mp one
  have z := (natCast_eq_zero_iff _ _).mpr a
  unfold size at z
  rw [Nat.cast_sum] at z
  simp only [Nat.cast_pow,show (↑(q+1 : ℕ) : ZMod r) = 1 from eq,one_pow,sum_const,card_range,
    nsmul_eq_mul,mul_one,natCast_eq_zero_iff] at z
  rcases (Nat.dvd_prime prime).mp z with o | o <;> have := hr.two_le <;> omega

def join {Y : Type} {M : ℕ} (cop : N.Coprime M) (w : X → ZMod N) (v : Y → ZMod M) :
    X ⊕ Y → ZMod (N*M) := (ZMod.chineseRemainder cop).symm ∘ axes w v

theorem join_iff {Y : Type} {M : ℕ} (cop : N.Coprime M) (w : X → ZMod N)
    (v : Y → ZMod M) (f : X ⊕ Y → B) :
    Respects (join cop w v) d f ↔ Respects w d (f ∘ Sum.inl) ∧ Respects v d (f ∘ Sum.inr) := by
  rw [← product_iff]
  have e (u : List (X ⊕ Y)) : (u.map (join cop w v)).sum =
      (ZMod.chineseRemainder cop).symm (u.map (axes w v)).sum := by
    induction u with
    | nil => simp
    | cons x u ih => rw [List.map_cons,List.sum_cons,ih,List.map_cons,List.sum_cons,map_add]; rfl
  simp only [Respects,e,(ZMod.chineseRemainder cop).symm.injective.eq_iff]

abbrev T := Additive Circle

lemma divide (n : ℕ) (hn : 0 < n) (z : T) : ∃ a : T, n • a = z := by
  obtain ⟨x,hx⟩ := Circle.exp_surjective (Additive.toMul z)
  refine ⟨Circle.expHom (x/n),?_⟩
  rw [← map_nsmul, nsmul_eq_mul, mul_div_cancel₀ _ (by positivity : (n : ℝ) ≠ 0)]
  exact Additive.toMul.injective hx

def label (hq : 0 < q) (hp : 0 < p) (f : Digit q p → T) :=
  size q p • f (digit 0 0 hq hp)

lemma single (hq : 0 < q) (hd : 3 ≤ d) (lt : d < p) (hp : 0 < p) (z : T) :
    (∃ f, Respects (freq (size q p)) d f ∧ label hq hp f = z) ↔ q • z = 0 := by
  unfold label
  constructor
  · rintro ⟨f,r,rfl⟩
    obtain ⟨a,ha,e⟩ := necessary hq hp hd r
    rw [← mul_smul,e]
    simpa [raw,digit] using ha
  · intro ez
    obtain ⟨a,ha⟩ := divide _ (size_pos q hp) z
    refine ⟨fun x => raw x • a,(plateau hq hd lt _).mpr ⟨a,?_,fun _ => rfl⟩,?_⟩
    · rw [mul_smul,ha,ez]
    · simpa [raw,digit] using ha

lemma single_kernel (hq : 0 < q) (hd : 3 ≤ d) (hp : 0 < p) {f : Digit q p → T}
    (r : Respects (freq (size q p)) d f) :
    label hq hp f = 0 ↔ ∀ b, Respects (freq (size q p)) b f := by
  let x := digit 0 0 hq hp
  constructor
  · intro hz
    obtain ⟨a,ha,e⟩ := necessary hq hp hd r
    unfold label at hz
    rw [e] at hz
    simp [raw,digit] at hz
    intro b u v _ eq
    rw [cast_sum,cast_sum,natCast_eq_natCast_iff] at eq
    rw [funext e,sum_smul,sum_smul,nsmul_eq_nsmul_iff_modEq]
    exact eq.of_dvd (addOrderOf_dvd_of_nsmul_eq_zero hz)
  · intro h
    have m := h (size q p) (List.replicate (size q p) x) [] (by simp)
      (by simp [freq,x,digit,raw,List.sum_replicate,nsmul_eq_mul])
    simpa [List.sum_replicate,label,x] using m

/-- A list [q₁,...,qᵣ] denotes the product of the corresponding groups of roots
of unity. The unused tail of a label sequence is forced to zero. -/
def Allowed : List ℕ → (ℕ → T) → Prop
  | [], z => z = 0
  | q::qs, z => q • z 0 = 0 ∧ Allowed qs (fun i => z (i+1))

def Classifies (w : X → A) (qs : List ℕ) (D : ℕ) (L : (X → T) →+ (ℕ → T)) :=
  ∀ d, 3 ≤ d → d ≤ D →
    (∀ z, (∃ f, Respects w d f ∧ L f = z) ↔ Allowed qs z) ∧
    (∀ f, Respects w d f → (L f = 0 ↔ ∀ b, Respects w b f))

def consLabel {Y : Type} (hq : 0 < q) (hp : 0 < p) (K : (Y → T) →+ (ℕ → T)) :
    (Digit q p ⊕ Y → T) →+ (ℕ → T) :=
  AddMonoidHom.mk' (fun f i => Nat.casesOn i (label hq hp (f ∘ Sum.inl)) (K (f ∘ Sum.inr)))
    (by
      intro f g
      funext i
      cases i with
      | zero => simp [label,smul_add]
      | succ i =>
        change K ((f ∘ Sum.inr)+(g ∘ Sum.inr)) i = _
        rw [map_add]; rfl)

theorem realize (qs : List ℕ) (pos : ∀ q ∈ qs, 0 < q) (D : ℕ) :
    ∃ (n : ℕ) (_ : 0 < n) (I : Type) (_ : Finite I) (w : I → ZMod n)
      (L : (I → T) →+ (ℕ → T)), Classifies w qs D L := by
  induction qs with
  | nil =>
    refine ⟨1,by decide,Empty,inferInstance,fun x => x.elim,0,?_⟩
    intro d _ _
    have all (b : ℕ) (f : Empty → T) : Respects (fun x : Empty => (x.elim : ZMod 1)) b f := by
      intro u v _ _
      have e (l : List Empty) : l = [] := by cases l with
        | nil => rfl
        | cons x _ => exact x.elim
      rw [e u,e v]
    constructor
    · intro z
      simp [Allowed,all,eq_comm]
    · intro f _
      simp [all]
  | cons q qs ih =>
    have hq := pos q (by simp)
    obtain ⟨M,hm,Y,fin,v,K,H⟩ := ih (fun r hr => pos r (by simp [hr]))
    obtain ⟨p,lt,cop⟩ := fresh q M D hm
    have hp : 0 < p := by omega
    let w : Digit q p → ZMod (size q p) := freq _
    refine ⟨size q p * M,Nat.mul_pos (size_pos q hp) hm,Digit q p ⊕ Y,inferInstance,
      join cop w v,consLabel hq hp K,?_⟩
    intro d hd top
    have l := lt_of_le_of_lt top lt
    obtain ⟨im,ker⟩ := H d hd top
    constructor
    · intro z
      rw [Allowed,← single hq hd l hp,← im]
      constructor
      · rintro ⟨f,r,rfl⟩
        rw [join_iff] at r
        exact ⟨⟨_,r.1,rfl⟩,⟨_,r.2,rfl⟩⟩
      · rintro ⟨⟨a,ra,ea⟩,⟨b,rb,eb⟩⟩
        refine ⟨Sum.elim a b,(join_iff cop w v _).mpr ⟨ra,rb⟩,?_⟩
        funext i
        cases i with
        | zero => exact ea
        | succ i => exact congrFun eb i
    · intro f r
      rw [join_iff] at r
      simp only [join_iff,forall_and]
      rw [← single_kernel hq hd hp r.1,← ker _ r.2]
      constructor
      · intro e
        exact ⟨congrFun e 0,funext fun i => congrFun e (i+1)⟩
      · rintro ⟨a,b⟩
        funext i
        cases i with
        | zero => exact a
        | succ i => exact congrFun b i

open Support
variable [NeZero N]

def restrictPhase (w : X → ZMod N) : Support.Char N →+ (X → T) :=
  AddMonoidHom.mk' (fun χ i => χ (FreeAddCommGroup.of (w i))) fun _ _ => rfl

omit [NeZero N] in
private lemma push (w : X → ZMod N) (χ : Support.Char N) (u : List X) :
    χ (counts (u.map w)) = (u.map (restrictPhase w χ)).sum := by
  simp only [counts,List.map_map,map_list_sum]
  rfl

omit [NeZero N] in
private lemma supported_list (w : X → ZMod N) (u : List (ZMod N)) :
    inside (Set.range w) u ↔ ∃ t, List.map w t = u := by
  constructor
  · induction u with
    | nil => exact fun _ => ⟨[],rfl⟩
    | cons k u ih =>
      intro h
      obtain ⟨i,rfl⟩ := h k (by simp)
      obtain ⟨t,rfl⟩ := ih (fun j hj => h j (by simp [hj]))
      exact ⟨i::t,rfl⟩
  · rintro ⟨t,rfl⟩ k hk
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp hk
    exact ⟨i,rfl⟩

omit [NeZero N] in
theorem phase_test {w : X → ZMod N} {F : Signal N} (hf : exactSupport (Set.range w) F)
    (χ : Support.Char N) : mixed d F (act χ F) ↔ Respects w d (restrictPhase w χ) := by
  rw [mixed_act hf,lattice,AddSubgroup.closure_le]
  constructor
  · intro h u v l e
    have a : counts (u.map w) - counts (v.map w) ∈ χ.ker :=
      h ⟨_,_,(supported_list w _).mpr ⟨u,rfl⟩,(supported_list w _).mpr ⟨v,rfl⟩,
        by simpa,e,rfl⟩
    rwa [AddMonoidHom.mem_ker,map_sub,push,push,sub_eq_zero] at a
  · rintro h _ ⟨u,v,hu,hv,l,e,rfl⟩
    obtain ⟨u,rfl⟩ := (supported_list w _).mp hu
    obtain ⟨v,rfl⟩ := (supported_list w _).mp hv
    change counts (u.map w) - counts (v.map w) ∈ χ.ker
    rw [AddMonoidHom.mem_ker,map_sub,push,push,sub_eq_zero]
    exact h u v (by simpa using l) e

omit [NeZero N] in
private lemma extend {w : X → ZMod N} {f : X → T} (hd : 3 ≤ d) (h : Respects w d f) :
    ∃ χ : Support.Char N, restrictPhase w χ = f := by
  classical
  let g := fun k => if hk : k ∈ Set.range w then f (Classical.choose hk) else 0
  refine ⟨FreeAddCommGroup.lift g,?_⟩
  funext i
  change FreeAddCommGroup.lift g (FreeAddCommGroup.of (w i)) = f i
  have hi : w i ∈ Set.range w := ⟨i,rfl⟩
  rw [FreeAddCommGroup.lift_apply_of]
  unfold g
  rw [dite_eq_left hi]
  simpa using h [Classical.choose hi] [i] (by simp;omega) (by simp [Classical.choose_spec hi])

/-- Every permitted label occurs and precisely the zero label gives a translation. -/
theorem fourier (qs : List ℕ) (pos : ∀ q ∈ qs, 0 < q) (D : ℕ) :
    ∃ (n : ℕ) (_ : NeZero n) (S : Set (ZMod n)) (L : Support.Char n →+ (ℕ → T)),
    ∀ F : Signal n, exactSupport S F → ∀ d, 3 ≤ d → d ≤ D →
      (∀ z, (∃ χ, mixed d F (act χ F) ∧ L χ = z) ↔ Allowed qs z) ∧
      (∀ χ, mixed d F (act χ F) → (L χ = 0 ↔ ∃ t, act χ F = phase t F)) := by
  obtain ⟨n,hn,I,_,w,K,H⟩ := realize qs pos D
  let inst : NeZero n := ⟨hn.ne'⟩
  refine ⟨n,inst,Set.range w,K.comp (restrictPhase w),?_⟩
  intro F hf b hb top
  obtain ⟨im,ker⟩ := H b hb top
  constructor
  · intro z
    rw [← im]
    constructor
    · rintro ⟨χ,m,e⟩
      exact ⟨_,(phase_test hf χ).mp m,e⟩
    · rintro ⟨f,r,e⟩
      obtain ⟨χ,rfl⟩ := extend hb r
      exact ⟨χ,(phase_test hf χ).mpr r,e⟩
  · intro χ m
    rw [AddMonoidHom.comp_apply,ker _ ((phase_test hf χ).mp m)]
    constructor
    · intro h
      exact phase_of_mixed ((phase_test hf χ).mpr (h n))
    · rintro ⟨t,ht⟩ b
      apply (phase_test hf χ).mp
      rw [ht]
      exact phase_mixed F t b

private lemma witness_word (hq : 0 < q) (p : ℕ) :
    ∃ u : List (Digit q p), u.length = p ∧ (u.map raw).sum = size q p := by
  let g : Fin p → Digit q p := fun i => (⟨0,hq⟩,i)
  refine ⟨(List.finRange p).map g,by simp,?_⟩
  rw [List.map_map,← List.sum_toFinset _ (List.nodup_finRange p)]
  simp only [List.toFinset_finRange,Function.comp_def,g,raw,zero_add,one_mul]
  exact Fin.sum_univ_eq_sum_range (fun i => (q+1)^i) p

/-- The product over the p unit digits removes the entire finite ambiguity. -/
theorem collapse (hq : 0 < q) (hp : 0 < p) (hd : 3 ≤ d) (top : p ≤ d)
    {f : Digit q p → T} (r : Respects (freq (size q p)) d f) :
    ∀ b, Respects (freq (size q p)) b f := by
  apply (single_kernel hq hd hp r).mp
  obtain ⟨u,l,e⟩ := witness_word hq p
  have z := r u [] (by simpa [l]) (by rw [cast_sum,e,natCast_self];rfl)
  obtain ⟨a,_,h⟩ := necessary hq hp hd r
  rw [funext h,sum_smul,e] at z
  unfold label
  rw [h]
  simpa [raw,digit] using z

end FiniteSpectrum.Ambiguity
