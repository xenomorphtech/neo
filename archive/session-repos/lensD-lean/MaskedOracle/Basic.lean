import Std

namespace MaskedOracle

/-- A finite sample space, enumerating every element exactly once. -/
structure Space (α : Type) where
  univ : List α
  nodup : univ.Nodup
  complete : ∀ a, a ∈ univ

namespace Space
variable {α β : Type}

def card (A : Space α) := A.univ.length

def count (A : Space α) (E : α → Prop) [DecidablePred E] :=
  A.univ.countP (fun a => decide (E a))

def prob (A : Space α) (E : α → Prop) [DecidablePred E] : Rat :=
  (A.count E : Rat) / A.card

/-- Counting an event gives the length of the list filtered by that event. -/
theorem count_filter (A : Space α) (E : α → Prop) [DecidablePred E] :
    A.count E = (A.univ.filter fun a => decide (E a)).length :=
  List.countP_eq_length_filter

/-- Transport an enumeration along a map with a two-sided inverse. -/
def transport (A : Space α) (f : α → β) (g : β → α)
    (gf : ∀ a, g (f a) = a) (fg : ∀ b, f (g b) = b) : Space β where
  univ := A.univ.map f
  nodup := List.pairwise_map.mpr (A.nodup.imp fun {a b} h e =>
    h (by simpa only [gf] using congrArg g e))
  complete b := List.mem_map.mpr ⟨g b, A.complete _, fg b⟩

/-- A bijection preserves cardinality. -/
@[simp] theorem card_transport (A : Space α) (f : α → β) (g : β → α) (gf fg) :
    (A.transport f g gf fg).card = A.card := List.length_map f

def prod (A : Space α) (B : Space β) : Space (α × β) where
  univ := A.univ.flatMap fun a => B.univ.map (Prod.mk a)
  nodup := by
    apply List.pairwise_flatMap.mpr
    constructor
    · intro a _
      exact List.pairwise_map.mpr (B.nodup.imp fun h e => h (congrArg Prod.snd e))
    · apply A.nodup.imp
      intro a b hab x hx y hy
      obtain ⟨u, _, rfl⟩ := List.mem_map.mp hx
      obtain ⟨v, _, rfl⟩ := List.mem_map.mp hy
      exact fun e => hab (congrArg Prod.fst e)
  complete p := List.mem_flatMap.mpr
    ⟨p.1, A.complete _, List.mem_map.mpr ⟨p.2, B.complete _, rfl⟩⟩

/-- A product of finite spaces has the product of their cardinalities. -/
@[simp] theorem card_prod (A : Space α) (B : Space β) :
    (A.prod B).card = A.card * B.card := by
  simp only [card, prod, List.length_flatMap, List.length_map, List.map_const',
    List.sum_replicate_nat]

/-- Lists of all tables, built by adjoining one arbitrary value to each shorter table. -/
def tables (B : Space β) : (m : Nat) → Space (Fin m → β)
  | 0 => {
      univ := [fun i => Fin.elim0 i]
      nodup := by simp
      complete := by
        intro f
        apply List.mem_singleton.mpr
        funext i
        exact Fin.elim0 i }
  | m+1 => (B.prod (B.tables m)).transport
      (fun p => Fin.cases (motive := fun _ => β) p.1 p.2)
      (fun f => (f 0, fun i => f i.succ))
      (by intro p; simp)
      (by intro f; funext i; cases i using Fin.cases <;> simp)

/-- There are b^m functions from m indices into a space of size b. -/
@[simp] theorem card_tables (B : Space β) (m : Nat) :
    (B.tables m).card = B.card ^ m := by
  induction m with
  | zero => rw [tables, Nat.pow_zero]; rfl
  | succ m ih => erw [tables, card_transport, card_prod, ih, Nat.pow_succ, Nat.mul_comm]

/-- An involution on a finite space preserves every event count under pullback. -/
theorem count_involution (A : Space α) (f : α → α) (hf : ∀ a, f (f a) = a)
    (E : α → Prop) [DecidablePred E] :
    A.count (fun a => E (f a)) = A.count E := by
  let B := A.transport f f hf hf
  have hp := (List.perm_ext_iff_of_nodup B.nodup A.nodup).mpr
    (fun a => iff_of_true (B.complete a) (A.complete a))
  have h := (hp.filter (fun a => decide (E a))).length_eq
  rw [← List.countP_eq_length_filter, ← List.countP_eq_length_filter] at h
  unfold B transport at h
  rw [List.countP_map] at h
  exact h

/-- Logically equivalent events have equal counts. -/
theorem count_congr (A : Space α) {E F : α → Prop} [DecidablePred E] [DecidablePred F]
    (h : ∀ a, E a ↔ F a) : A.count E = A.count F :=
  List.countP_congr fun a _ => by simp only [decide_eq_true_eq, h]

/-- Each point occurs once in the enumeration. -/
theorem count_singleton [DecidableEq α] (A : Space α) (a : α) :
    A.count (fun x => x = a) = 1 := by
  have h := A.nodup.count (a := a)
  rw [ite_eq_left (A.complete a), List.count_eq_countP] at h
  exact (List.countP_congr (fun x _ => by simp : ∀ x, x ∈ A.univ →
    (decide (x = a) = true ↔ (x == a) = true))).trans h

/-- Increasing a sum by one at every matching index adds the number of matches. -/
private theorem sum_increment (l : List β) (g : β → Nat) (p : β → Bool) :
    (l.map fun b => g b + if p b then 1 else 0).sum =
      (l.map g).sum + l.countP p := by
  induction l with
  | nil => simp
  | cons a l ih =>
    simp only [List.map_cons, List.sum_cons, List.countP_cons, ih]
    omega

/-- Summing the sizes of all fibers counts each sample once. -/
theorem sum_fibers [DecidableEq β] (A : Space α) (B : Space β) (f : α → β) :
    (B.univ.map fun b => A.count (fun a => f a = b)).sum = A.card := by
  unfold count card
  induction A.univ with
  | nil => simp [List.map_const']
  | cons a l ih =>
    simp only [List.countP_cons, List.length_cons]
    rw [sum_increment, ih]
    have h : B.count (fun b => f a = b) = 1 :=
      (B.count_congr fun b => eq_comm).trans (B.count_singleton (f a))
    exact congrArg (l.length + ·) h

/-- Equal fiber sizes imply that the sample count is the output count times one fiber. -/
theorem balanced [DecidableEq β] (A : Space α) (B : Space β) (f : α → β) (b : β)
    (h : ∀ c, A.count (fun a => f a = c) = A.count (fun a => f a = b)) :
    A.count (fun a => f a = b) * B.card = A.card := by
  have e := A.sum_fibers B f
  rw [List.map_congr_left (fun c _ => h c), List.map_const', List.sum_replicate_nat] at e
  rw [Nat.mul_comm]
  exact e

/-- If there are s samples and c favorable ones with c·b = s, the probability is 1/b. -/
theorem prob_of_count (A : Space α) (E : α → Prop) [DecidablePred E] {b : Nat}
    (hs : 0 < A.card) (hb : 0 < b) (h : A.count E * b = A.card) :
    A.prob E = 1 / (b : Rat) := by
  have sb : (b : Rat) ≠ 0 := Rat.ne_of_gt (Rat.natCast_pos.mpr hb)
  have ss : (A.card : Rat) ≠ 0 := Rat.ne_of_gt (Rat.natCast_pos.mpr hs)
  have e : (1 / (b : Rat)) * A.card = A.count E := by
    rw [← h, Nat.mul_comm, Rat.natCast_mul, ← Rat.mul_assoc, Rat.div_mul_cancel sb,
      Rat.one_mul]
  unfold prob
  rw [← e, Rat.mul_div_cancel ss]

end Space

abbrev D := BitVec 256
abbrev N : Nat := 2 ^ 256
abbrev Ω := D × (D → D)

def xor (d a : D) : D := d ^^^ a
def twoStep (H : D → D) (d a : D) : D := H (xor d a)

-- These finite enumerations are symbolic. Skip code generation so importing
-- the module never tries to allocate all 2^256 words at startup.
noncomputable def words : Space D :=
  (Space.mk (List.finRange N) (List.nodup_finRange N) List.mem_finRange).transport
    BitVec.ofFin BitVec.toFin (fun _ => rfl) (fun _ => rfl)

noncomputable def functions : Space (D → D) :=
  (words.tables N).transport (fun f x => f x.toFin) (fun H i => H (BitVec.ofFin i))
    (fun _ => rfl) (fun _ => rfl)

noncomputable def samples : Space Ω := words.prod functions

/-- The number of words is 2^256. -/
@[simp] theorem card_words : words.card = N := by
  simp only [words, Space.card, Space.transport, List.length_map, List.length_finRange]

/-- The word space is nonempty. -/
theorem N_pos : 0 < N := by decide

/-- The function space has N^N elements. -/
theorem card_functions : functions.card = N ^ N := by
  unfold functions
  rw [Space.card_transport, Space.card_tables, card_words]

/-- The independent product has N·N^N samples. -/
theorem card_samples : samples.card = N * N ^ N := by
  rw [samples, Space.card_prod, card_words, card_functions]

/-- XOR by a fixed word is its own inverse. -/
theorem xor_twice (d a : D) : xor d (xor d a) = a := by
  simp only [xor, ← BitVec.xor_assoc, BitVec.xor_self, BitVec.zero_xor]

def Bijective {α β : Type} (f : α → β) : Prop :=
  (∀ a b, f a = f b → a = b) ∧ (∀ b, ∃ a, f a = b)

/-- T1. For every d, XOR by d is a bijection of the words. -/
theorem xor_bijective (d : D) : Bijective (fun a => xor d a) :=
  ⟨fun _ _ => (BitVec.xor_right_inj d).mp, fun y => ⟨xor d y, xor_twice d y⟩⟩

/-- T1. Exactly one mask maps d to any given target y. -/
theorem xor_count (d y : D) : words.count (fun a => xor d a = y) = 1 :=
  (words.count_involution (xor d) (xor_twice d) (fun a => a = y)).trans
    (words.count_singleton y)

/-- XOR with the difference of two targets exchanges them. -/
private theorem shift_eq (u v z : D) : xor (xor u v) z = u ↔ z = v := by
  have h : xor (xor u v) v = u := by
    simp only [xor, BitVec.xor_assoc, BitVec.xor_self, BitVec.xor_zero]
  exact ⟨fun e => (xor_bijective _).1 _ _ (e.trans h.symm), fun e => e ▸ h⟩

/-- T2. Prescribing one value of a function leaves N−1 free entries. -/
theorem eval_count (x y : D) :
    functions.count (fun H => H x = y) = N ^ (N - 1) := by
  have h := functions.balanced words (fun H => H x) y (by
    intro c
    let t := fun (H : D → D) z => xor (xor c y) (H z)
    have ht : ∀ H, t (t H) = H := fun H => funext fun _ => xor_twice _ _
    exact (functions.count_involution t ht (fun H => H x = c)).symm.trans
      (functions.count_congr fun H => shift_eq c y (H x)))
  rw [card_words, card_functions] at h
  apply Nat.mul_right_cancel N_pos
  rw [h]
  simpa only [Nat.pow_one] using (Nat.pow_sub_mul_pow N (show 1 ≤ N from N_pos)).symm

/-- T2. Evaluating a uniform function at a fixed point gives probability 1/N per word. -/
theorem eval_prob (x y : D) :
    functions.prob (fun H => H x = y) = 1 / (N : Rat) := by
  apply functions.prob_of_count _ _ N_pos
  · rw [eval_count, card_functions]
    simpa only [Nat.pow_one] using Nat.pow_sub_mul_pow N (show 1 ≤ N from N_pos)
  · rw [card_functions]
    exact Nat.pow_pos N_pos

/-- T3. Exactly N·N^(N−1) mask and function pairs give the desired result. -/
theorem twoStep_count (d y : D) :
    samples.count (fun p => twoStep p.2 d p.1 = y) = N * N ^ (N - 1) := by
  unfold Space.count samples Space.prod
  rw [List.countP_flatMap]
  have h := fun a => eval_count (xor d a) y
  simp only [Function.comp_def, List.countP_map]
  change (words.univ.map (fun a => functions.count (fun H => H (xor d a) = y))).sum = _
  rw [List.map_congr_left (fun a _ => h a), List.map_const', List.sum_replicate_nat]
  exact congrArg (· * N ^ (N - 1)) card_words

/-- T3. Independent uniform mask and function give probability 1/N for every d and y. -/
theorem twoStep_prob (d y : D) :
    samples.prob (fun p => twoStep p.2 d p.1 = y) = 1 / (N : Rat) := by
  apply samples.prob_of_count _ _ N_pos
  · rw [twoStep_count, card_samples, Nat.mul_assoc]
    exact congrArg (N * ·) (by
      simpa only [Nat.pow_one] using Nat.pow_sub_mul_pow N (show 1 ≤ N from N_pos))
  · rw [card_samples]
    exact Nat.mul_pos N_pos (Nat.pow_pos N_pos)

/-- T3. Changing the fixed word leaves the entire output distribution unchanged. -/
theorem twoStep_independent (d d' y : D) :
    samples.prob (fun p => twoStep p.2 d p.1 = y) =
    samples.prob (fun p => twoStep p.2 d' p.1 = y) :=
  (twoStep_prob d y).trans (twoStep_prob d' y).symm

/-- T4. Every ordered output pair at distinct inputs has the same number of preimages. -/
theorem pair_count (x x' : D) (hne : x ≠ x') (y y' : D) :
    functions.count (fun H => H x = y ∧ H x' = y') * N^2 = N^N := by
  let f := fun (H : D → D) => (H x, H x')
  have h := functions.balanced (words.prod words) f (y, y') (by
    intro c
    let mask := fun z => if z = x then xor c.1 y else xor c.2 y'
    let t := fun (H : D → D) z => xor (mask z) (H z)
    have ht : ∀ H, t (t H) = H := fun H => funext fun _ => xor_twice _ _
    rw [← functions.count_involution t ht (fun H => f H = c)]
    apply Space.count_congr
    intro H
    cases c
    simp only [t, mask, f, ite_true, Ne.symm hne, ite_false, Prod.mk.injEq, shift_eq])
  rw [Space.card_prod, card_words, card_functions] at h
  rw [Nat.pow_two, ← h]
  exact congrArg (· * (N * N)) (functions.count_congr fun H => by simp only [f, Prod.mk.injEq])

/-- T4. At distinct inputs the joint probability is 1/N², including equal targets. -/
theorem pair_prob (x x' : D) (hne : x ≠ x') (y y' : D) :
    functions.prob (fun H => H x = y ∧ H x' = y') = 1 / ((N^2 : Nat) : Rat) := by
  apply functions.prob_of_count _ _ (Nat.pow_pos N_pos)
  · rw [card_functions]
    exact pair_count x x' hne y y'
  · rw [card_functions]
    exact Nat.pow_pos N_pos

/-! ## Reduction modulo n -/

/-- An initial segment of one block contains k exactly when k lies in the segment. -/
private theorem partial_block {r n : Nat} (hr : r ≤ n) (k : Nat) :
    (List.range r).countP (fun i => decide (i % n = k)) = if k < r then 1 else 0 := by
  have h := (List.nodup_range (n := r)).count (a := k)
  simp only [List.mem_range, List.count_eq_countP] at h
  refine Eq.trans (List.countP_congr ?_) h
  intro i hi
  have hi' := Nat.lt_of_lt_of_le (List.mem_range.mp hi) hr
  simp [Nat.mod_eq_of_lt hi']

/-- In q full blocks followed by r entries, residues below r appear once more. -/
private theorem block_count {r n k : Nat} (hr : r ≤ n) (hk : k < n) (q : Nat) :
    (List.range (n * q + r)).countP (fun i => decide (i % n = k)) =
      q + if k < r then 1 else 0 := by
  induction q with
  | zero => simpa using partial_block hr k
  | succ q ih =>
    rw [Nat.mul_succ, Nat.add_comm (n * q) n, Nat.add_assoc, List.range_add,
      List.countP_append, partial_block (Nat.le_refl n), ite_eq_left hk, List.countP_map]
    simp only [Function.comp_def, Nat.add_mod_left, ih]
    omega

/-- Reading the enumeration as natural numbers gives 0 through N−1 in order. -/
theorem words_toNat : words.univ.map BitVec.toNat = List.range N := by
  simp only [words, Space.transport, List.map_map]
  apply List.ext_getElem
  · simp
  · intro i h₁ h₂
    rw [List.getElem_map, List.getElem_finRange, List.getElem_range]
    rfl

noncomputable def residueCount (n k : Nat) : Nat :=
  words.count (fun y => y.toNat % n = k)

/-- T5. A residue k has floor(N/n) preimages, plus one if k < N mod n. -/
theorem residue_count_split {n k : Nat} (hn : 0 < n) (hk : k < n) :
    residueCount n k = N / n + if k < N % n then 1 else 0 := by
  have h := block_count (Nat.le_of_lt (Nat.mod_lt N hn)) hk (N / n)
  rw [Nat.div_add_mod, ← words_toNat, List.countP_map] at h
  exact h

/-- T5. For a valid residue k, the preimage size is the ceiling of (N−k)/n. -/
theorem residue_count {n k : Nat} (hn : 0 < n) (hN : n ≤ N) (hk : k < n) :
    residueCount n k = (N - k + n - 1) / n := by
  rw [residue_count_split hn hk]
  have hq := Nat.div_add_mod N n
  rw [Nat.mul_comm n] at hq
  have hr := Nat.mod_lt N hn
  symm
  split <;> apply Nat.div_eq_of_lt_le <;> simp only [Nat.add_mul, Nat.one_mul,
    Nat.zero_mul] <;> omega

noncomputable def residueProb (n k : Nat) : Rat :=
  words.prob (fun y => y.toNat % n = k)

/-- Half the sum of absolute differences from the uniform probabilities on [0,n). -/
noncomputable def totalVariation (n : Nat) : Rat :=
  ((List.range n).map fun k => (residueProb n k - 1 / (n : Rat)).abs).sum / 2

/-- A nonnegative factor can be moved inside an absolute value. -/
private theorem abs_scale (x d : Rat) (hd : 0 ≤ d) : x.abs * d = (x * d).abs := by
  rcases (Rat.le_total : 0 ≤ x ∨ x ≤ 0) with hx | hx
  · rw [Rat.abs_of_nonneg hx, Rat.abs_of_nonneg (Rat.mul_nonneg hx hd)]
  · have h := Rat.mul_le_mul_of_nonneg_right hx hd
    rw [Rat.zero_mul] at h
    rw [Rat.abs_of_nonpos hx, Rat.abs_of_nonpos h, Rat.neg_mul]

/-- Multiplying a probability difference by N·n clears both denominators. -/
private theorem clear_denominators (c n : Nat) (hn : 0 < n) :
    ((c : Rat) / N - 1 / (n : Rat)) * ↑(N * n) = ↑(c * n) - (N : Rat) := by
  have hN' := Rat.ne_of_gt (Rat.natCast_pos.mpr N_pos)
  have hn' := Rat.ne_of_gt (Rat.natCast_pos.mpr hn)
  rw [Rat.sub_eq_add_neg, Rat.add_mul, Rat.neg_mul, Rat.natCast_mul,
    ← Rat.mul_assoc, Rat.div_mul_cancel hN', Rat.mul_comm (N : Rat) (n : Rat),
    ← Rat.mul_assoc, Rat.div_mul_cancel hn', Rat.one_mul, Rat.natCast_mul,
    Rat.sub_eq_add_neg]

/-- If a = e + b, then the rational absolute difference of a and b is e. -/
private theorem abs_gap {a b e : Nat} (h : a = e + b) :
    ((a : Rat) - b).abs = ↑e := by
  rw [h, Rat.natCast_add, Rat.add_sub_cancel, Rat.abs_of_nonneg Rat.natCast_nonneg]

/-- On the common scale N·n the absolute errors are n−r below r and r elsewhere. -/
theorem scaled_error {n k : Nat} (hn : 0 < n) (hk : k < n) :
    (residueProb n k - 1 / (n : Rat)).abs * ↑(N * n) =
      ↑(if k < N % n then n - N % n else N % n) := by
  have hp : residueProb n k = (residueCount n k : Rat) / N := by
    unfold residueProb Space.prob residueCount
    rw [card_words]
  rw [hp, abs_scale _ _ Rat.natCast_nonneg, clear_denominators _ _ hn,
    residue_count_split hn hk]
  have hq := Nat.div_add_mod N n
  rw [Nat.mul_comm n] at hq
  have hr := Nat.mod_lt N hn
  split
  · apply abs_gap
    rw [Nat.add_mul, Nat.one_mul]
    omega
  · rw [← Rat.abs_neg, Rat.neg_sub, Nat.add_zero]
    apply abs_gap
    omega

/-- Summing pointwise scaled rational values gives the cast of the integer sum. -/
private theorem sum_scaled (l : List Nat) (f : Nat → Rat) (g : Nat → Nat) (d : Rat)
    (h : ∀ k, k ∈ l → f k * d = ↑(g k)) :
    (l.map f).sum * d = ↑(l.map g).sum := by
  induction l with
  | nil => simp only [List.map_nil, List.sum_nil, Rat.zero_mul]; rfl
  | cons a l ih =>
    simp only [List.map_cons, List.sum_cons, Rat.add_mul, Rat.natCast_add]
    rw [h a (by simp), ih (fun k hk => h k (List.mem_cons_of_mem _ hk))]

/-- The two groups of residues contribute equal total scaled errors r·(n−r). -/
private theorem sum_errors {r n : Nat} (hr : r ≤ n) :
    ((List.range n).map (fun k => if k < r then n - r else r)).sum =
      r * (n - r) * 2 := by
  have h : List.range n = List.range r ++
      (List.range (n - r)).map (fun i => r + i) := by
    rw [← List.range_add, Nat.add_sub_of_le hr]
  rw [h, List.map_append, List.sum_append, List.map_map]
  have hlo : ∀ i, i ∈ List.range r → (if i < r then n - r else r) = n - r :=
    fun _ hi => ite_eq_left (List.mem_range.mp hi)
  rw [List.map_congr_left hlo]
  simp only [Function.comp_def, Nat.not_lt_of_ge (Nat.le_add_right r _), ite_false,
    List.map_const', List.sum_replicate_nat, List.length_range]
  rw [Nat.mul_comm (n - r), Nat.mul_two]

/-- Closed form for computing the distance without enumerating any words. -/
def tvFormula (n : Nat) : Rat :=
  (↑(N % n * (n - N % n)) : Rat) / ↑(N * n)

/-- T5. With r = N mod n the exact total variation is r·(n−r)/(N·n). -/
theorem totalVariation_eq {n : Nat} (hn : 0 < n) :
    totalVariation n = tvFormula n := by
  unfold tvFormula
  have hd := Rat.ne_of_gt (Rat.natCast_pos.mpr (Nat.mul_pos N_pos hn))
  have hs := sum_scaled (List.range n)
    (fun k => (residueProb n k - 1 / (n : Rat)).abs)
    (fun k => if k < N % n then n - N % n else N % n)
    (↑(N * n)) (fun _ hk => scaled_error hn (List.mem_range.mp hk))
  rw [sum_errors (Nat.le_of_lt (Nat.mod_lt N hn)), Rat.natCast_mul _ 2] at hs
  have h : totalVariation n * ↑(N * n) = ↑(N % n * (n - N % n)) := by
    unfold totalVariation
    rw [Rat.div_def, Rat.mul_assoc, Rat.mul_comm (2 : Rat)⁻¹, ← Rat.mul_assoc, hs,
      ← Rat.div_def]
    exact Rat.mul_div_cancel (show (2 : Rat) ≠ 0 by decide)
  rw [← h, Rat.mul_div_cancel hd]

def exampleModulus : Nat := N - (2^129 + 2^32 + 977)

/-- The specified modulus lies in the requested range and leaves the stated remainder. -/
theorem example_parameters :
    0 < exampleModulus ∧ exampleModulus ≤ N ∧
    N % exampleModulus = 2^129 + 2^32 + 977 := by decide

/-- Exact rational value of the distance at the specified modulus. -/
theorem example_exact : totalVariation exampleModulus =
    (39402006196394479212279040100392275479385899827022834474741846060999395193926044939037509265902943296472366011477855 : Rat) /
    6703903964971298549787012499102923063700280904099802209649501681760489739556924420216965049827015583843975936260024753447577027629366759796038365995859968 := by
  rw [totalVariation_eq example_parameters.1]
  decide +kernel

/-- The distance lies strictly between 5.877471754111437 and 5.877471754111438 times 10⁻³⁹. -/
theorem example_bounds :
    (5877471754111437 : Rat) / ↑(10^54 : Nat) < totalVariation exampleModulus ∧
    totalVariation exampleModulus < (5877471754111438 : Rat) / ↑(10^54 : Nat) := by
  rw [example_exact]
  decide +kernel

end MaskedOracle
