import Neo.Probability
import Neo.Canonical
import Neo.Sufficiency

/-!
# T14 · Exact Multi-Block Quadratic Energy Decay & JS Data-Processing
Proves:
1. `shared_energy`: each uniform random-map composition multiplies the quadratic
   energy of a zero-sum signed measure by `(1 - 1 / |X|)`.
2. `binary_energy`: two independent first-block maps followed by `n` shared
   blocks have exact expected quadratic energy `(1 - 1 / |X|)^(n + 1)`.
3. `js_fibers`: Jensen–Shannon divergence of any grouped pushforward decomposes
   additively over output fibers via the exact binary cell function.
4. `js_processing`: data-processing inequality for Jensen–Shannon divergence,
   with equality iff the grouping map is sufficient for `p` against the midpoint.
-/

noncomputable section

namespace Neo3.T14HolographicEnergy

open Finset
open scoped Classical

section Energy

set_option linter.unusedSectionVars false

variable {X : Type*} [Fintype X] [DecidableEq X] [Nonempty X]

def avgMap (u : (X → X) → ℚ) : ℚ :=
  (∑ g : X → X, u g) / (Fintype.card (X → X) : ℚ)

def cnt (f : X → X) (y : X) : ℚ :=
  (Neo.fibers f y).card

def energy (d : X → ℚ) : ℚ :=
  (∑ y : X, (d y) ^ 2) / (2 * (Fintype.card X : ℚ))

def after : ℕ → (X → ℚ) → ℚ
  | 0, d => energy d
  | n + 1, d => avgMap (fun g : X → X => after n (Neo.Canonical.push univ g d))

private lemma card_fun_pos : (0 : ℚ) < (Fintype.card (X → X) : ℚ) := by
  exact_mod_cast Fintype.card_pos (α := X → X)

private lemma card_X_pos : (0 : ℚ) < (Fintype.card X : ℚ) := by
  exact_mod_cast Fintype.card_pos (α := X)

private lemma avgMap_const (c : ℚ) : avgMap (fun _ : X → X => c) = c := by
  unfold avgMap
  rw [Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
  exact mul_div_cancel_left₀ c (card_fun_pos (X := X)).ne'

private lemma avgMap_add (u v : (X → X) → ℚ) :
    avgMap (fun g => u g + v g) = avgMap u + avgMap v := by
  unfold avgMap
  rw [Finset.sum_add_distrib, add_div]

private lemma avgMap_sub (u v : (X → X) → ℚ) :
    avgMap (fun g => u g - v g) = avgMap u - avgMap v := by
  unfold avgMap
  rw [Finset.sum_sub_distrib, sub_div]

private lemma avgMap_mul_const (c : ℚ) (u : (X → X) → ℚ) :
    avgMap (fun g => c * u g) = c * avgMap u := by
  unfold avgMap
  rw [← Finset.mul_sum, mul_div_assoc]

private lemma avgMap_sum {ι : Type*} (s : Finset ι) (u : ι → (X → X) → ℚ) :
    avgMap (fun g => ∑ i ∈ s, u i g) = ∑ i ∈ s, avgMap (u i) := by
  unfold avgMap
  rw [Finset.sum_comm, Finset.sum_div]

private lemma card_subtype_eq_of_ne {x z : X} (hxz : x ≠ z) :
    (Fintype.card { g : X → X // g x = g z } : ℚ) =
      (Fintype.card (X → X) : ℚ) / (Fintype.card X : ℚ) := by
  let e : { g : X → X // g x = g z } ≃ ({ u : X // u ≠ z } → X) :=
    { toFun := fun g u => g.1 u.1
      invFun := fun h =>
        ⟨fun u => if hu : u = z then h ⟨x, hxz⟩ else h ⟨u, hu⟩, by
          simp [hxz]⟩
      left_inv := fun g => by
        ext u
        by_cases hu : u = z
        · subst hu; simp [g.2]
        · simp [hu]
      right_inv := fun h => by
        ext u
        simp [u.2] }
  have hcard_eq : Fintype.card { g : X → X // g x = g z } =
      Fintype.card ({ u : X // u ≠ z } → X) := Fintype.card_congr e
  have hcard_sub : Fintype.card { u : X // u ≠ z } + 1 = Fintype.card X := by
    have h1 : Fintype.card { u : X // u = z } = 1 := Fintype.card_unique
    rw [Fintype.card_subtype_compl, h1]
    exact Nat.sub_add_cancel Fintype.card_pos
  have hmul : Fintype.card { g : X → X // g x = g z } * Fintype.card X =
      Fintype.card (X → X) := by
    rw [hcard_eq, Fintype.card_fun, Fintype.card_fun, ← pow_succ, hcard_sub]
  have hmulq : (Fintype.card { g : X → X // g x = g z } : ℚ) * (Fintype.card X : ℚ) =
      (Fintype.card (X → X) : ℚ) := by exact_mod_cast hmul
  exact eq_div_of_mul_eq (card_X_pos (X := X)).ne' hmulq

private lemma avgMap_eq_indicator {x z : X} (hxz : x ≠ z) :
    avgMap (fun g : X → X => if g x = g z then (1 : ℚ) else 0) =
      1 / (Fintype.card X : ℚ) := by
  unfold avgMap
  rw [Finset.sum_boole]
  have hcard : ((Finset.univ.filter (fun g : X → X => g x = g z)).card : ℚ) =
      (Fintype.card { g : X → X // g x = g z } : ℚ) := by
    rw [Fintype.card_subtype]
  rw [hcard, card_subtype_eq_of_ne hxz]
  have hfun : (Fintype.card (X → X) : ℚ) ≠ 0 := (card_fun_pos (X := X)).ne'
  have hX : (Fintype.card X : ℚ) ≠ 0 := (card_X_pos (X := X)).ne'
  field_simp [hfun, hX]

private lemma card_subtype_apply_eq (x y : X) :
    (Fintype.card { g : X → X // g x = y } : ℚ) =
      (Fintype.card (X → X) : ℚ) / (Fintype.card X : ℚ) := by
  let e : { g : X → X // g x = y } ≃ ({ u : X // u ≠ x } → X) :=
    { toFun := fun g u => g.1 u.1
      invFun := fun h =>
        ⟨fun u => if hu : u = x then y else h ⟨u, hu⟩, by simp⟩
      left_inv := fun g => by
        ext u
        by_cases hu : u = x
        · subst hu; simp [g.2]
        · simp [hu]
      right_inv := fun h => by
        ext u
        simp [u.2] }
  have hcard_eq : Fintype.card { g : X → X // g x = y } =
      Fintype.card ({ u : X // u ≠ x } → X) := Fintype.card_congr e
  have hcard_sub : Fintype.card { u : X // u ≠ x } + 1 = Fintype.card X := by
    have h1 : Fintype.card { u : X // u = x } = 1 := Fintype.card_unique
    rw [Fintype.card_subtype_compl, h1]
    exact Nat.sub_add_cancel Fintype.card_pos
  have hmul : Fintype.card { g : X → X // g x = y } * Fintype.card X =
      Fintype.card (X → X) := by
    rw [hcard_eq, Fintype.card_fun, Fintype.card_fun, ← pow_succ, hcard_sub]
  have hmulq : (Fintype.card { g : X → X // g x = y } : ℚ) * (Fintype.card X : ℚ) =
      (Fintype.card (X → X) : ℚ) := by exact_mod_cast hmul
  exact eq_div_of_mul_eq (card_X_pos (X := X)).ne' hmulq

private lemma avgMap_cnt (y : X) : avgMap (fun f : X → X => cnt f y) = 1 := by
  have hcnt : ∀ f : X → X, cnt f y = ∑ x : X, if f x = y then (1 : ℚ) else 0 := by
    intro f
    unfold cnt Neo.fibers
    rw [Finset.sum_boole]
    congr 2; ext x; simp
  simp_rw [hcnt]
  rw [avgMap_sum]
  have hterm : ∀ x : X, avgMap (fun f : X → X => if f x = y then (1 : ℚ) else 0) =
      1 / (Fintype.card X : ℚ) := by
    intro x
    unfold avgMap
    rw [Finset.sum_boole]
    have hcard : ((Finset.univ.filter (fun f : X → X => f x = y)).card : ℚ) =
        (Fintype.card { f : X → X // f x = y } : ℚ) := by
      rw [Fintype.card_subtype]
    rw [hcard, card_subtype_apply_eq x y]
    have hfun : (Fintype.card (X → X) : ℚ) ≠ 0 := (card_fun_pos (X := X)).ne'
    have hX : (Fintype.card X : ℚ) ≠ 0 := (card_X_pos (X := X)).ne'
    field_simp [hfun, hX]
  simp_rw [hterm]
  rw [Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
  exact mul_one_div_cancel (card_X_pos (X := X)).ne'

private lemma sum_push_sq (g : X → X) (d : X → ℚ) :
    ∑ y : X, (Neo.Canonical.push univ g d y) ^ 2 =
      ∑ x₁ : X, ∑ x₂ : X, if g x₁ = g x₂ then d x₁ * d x₂ else 0 := by
  have h1 : ∀ y : X, (Neo.Canonical.push univ g d y) ^ 2 =
      ∑ x₁ ∈ (univ : Finset X), ∑ x₂ ∈ (univ : Finset X),
        if g x₁ = y ∧ g x₂ = y then d x₁ * d x₂ else 0 := by
    intro y
    unfold Neo.Canonical.push
    rw [sq, Finset.sum_mul]
    simp_rw [Finset.mul_sum]
    rw [Finset.sum_filter]
    refine Finset.sum_congr rfl fun x₁ _ => ?_
    by_cases h1 : g x₁ = y
    · simp only [h1, true_and, ↓reduceIte, Finset.sum_filter]
    · simp [h1]
  simp_rw [h1]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun x₁ _ => ?_
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun x₂ _ => ?_
  by_cases h : g x₁ = g x₂
  · simp only [h, ↓reduceIte]
    rw [Finset.sum_eq_single (g x₂)]
    · simp
    · intro y _ hy
      simp [Ne.symm hy]
    · intro hmem; exact (hmem (mem_univ _)).elim
  · simp only [h, ↓reduceIte]
    refine Finset.sum_eq_zero fun y _ => ?_
    by_cases h1 : g x₁ = y
    · have h2 : g x₂ ≠ y := fun h2 => h (h1.trans h2.symm)
      simp [h1, h2]
    · simp [h1]

private lemma avgMap_sum_push_sq (d : X → ℚ) :
    avgMap (fun g : X → X => ∑ y : X, (Neo.Canonical.push univ g d y) ^ 2) =
      (1 - 1 / (Fintype.card X : ℚ)) * (∑ x : X, (d x) ^ 2) +
        (1 / (Fintype.card X : ℚ)) * (∑ x : X, d x) ^ 2 := by
  simp_rw [sum_push_sq]
  rw [avgMap_sum]
  simp_rw [avgMap_sum]
  have hinner : ∀ x₁ x₂ : X,
      avgMap (fun g : X → X => if g x₁ = g x₂ then d x₁ * d x₂ else 0) =
        (if x₁ = x₂ then (1 - 1 / (Fintype.card X : ℚ)) * (d x₁ * d x₂) else 0) +
          (1 / (Fintype.card X : ℚ)) * (d x₁ * d x₂) := by
    intro x₁ x₂
    by_cases h : x₁ = x₂
    · subst h
      simp only [↓reduceIte, avgMap_const]
      ring
    · simp only [h, ↓reduceIte, zero_add]
      have hrew : (fun g : X → X => if g x₁ = g x₂ then d x₁ * d x₂ else 0) =
          (fun g : X → X => (d x₁ * d x₂) * (if g x₁ = g x₂ then 1 else 0)) := by
        funext g; split_ifs <;> ring
      rw [hrew, avgMap_mul_const, avgMap_eq_indicator h]
      ring
  simp_rw [hinner, Finset.sum_add_distrib]
  congr 1
  · rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun x₁ _ => ?_
    rw [Finset.sum_ite_eq]
    simp [sq]
  · rw [sq, Finset.sum_mul, Finset.mul_sum]
    refine Finset.sum_congr rfl fun x₁ _ => ?_
    rw [Finset.mul_sum, Finset.mul_sum]

private lemma sum_push_eq (g : X → X) (d : X → ℚ) :
    ∑ y : X, Neo.Canonical.push univ g d y = ∑ x : X, d x := by
  unfold Neo.Canonical.push
  exact Finset.sum_fiberwise_of_maps_to (fun _ _ => mem_univ _) d

theorem shared_energy (n : ℕ) (d : X → ℚ) (hd : ∑ x : X, d x = 0) :
    after n d = (1 - 1 / (Fintype.card X : ℚ)) ^ n * energy d := by
  induction n generalizing d with
  | zero =>
    simp [after]
  | succ n ih =>
    simp only [after]
    have hstep : ∀ g : X → X,
        after n (Neo.Canonical.push univ g d) =
          (1 - 1 / (Fintype.card X : ℚ)) ^ n * energy (Neo.Canonical.push univ g d) := by
      intro g
      exact ih (Neo.Canonical.push univ g d) (by rw [sum_push_eq, hd])
    simp_rw [hstep]
    rw [avgMap_mul_const]
    have henergy : avgMap (fun g : X → X => energy (Neo.Canonical.push univ g d)) =
        (1 - 1 / (Fintype.card X : ℚ)) * energy d := by
      unfold energy
      have hdiv : (fun g : X → X => (∑ y : X, (Neo.Canonical.push univ g d y) ^ 2) /
            (2 * (Fintype.card X : ℚ))) =
          (fun g : X → X => (1 / (2 * (Fintype.card X : ℚ))) *
            (∑ y : X, (Neo.Canonical.push univ g d y) ^ 2)) := by
        funext g; ring
      rw [hdiv, avgMap_mul_const, avgMap_sum_push_sq, hd]
      ring
    rw [henergy]
    ring

private lemma cnt_eq_push (f : X → X) (y : X) :
    cnt f y = Neo.Canonical.push univ f (fun _ => 1) y := by
  unfold cnt Neo.fibers Neo.Canonical.push
  simp only [Finset.sum_const, nsmul_eq_mul, mul_one]
  congr 2; ext x; simp

private lemma sum_cnt (f : X → X) : ∑ y : X, cnt f y = (Fintype.card X : ℚ) := by
  simp_rw [cnt_eq_push]
  rw [sum_push_eq]
  simp

theorem binary_energy (n : ℕ) :
    avgMap (fun f : X → X => avgMap (fun g : X → X =>
      after n (fun y => cnt f y - cnt g y))) =
      (1 - 1 / (Fintype.card X : ℚ)) ^ (n + 1) := by
  have hzero : ∀ f g : X → X, ∑ y : X, (cnt f y - cnt g y) = 0 := by
    intro f g
    rw [Finset.sum_sub_distrib, sum_cnt, sum_cnt, sub_self]
  have hinner : ∀ f g : X → X,
      after n (fun y => cnt f y - cnt g y) =
        (1 - 1 / (Fintype.card X : ℚ)) ^ n * energy (fun y => cnt f y - cnt g y) :=
    fun f g => shared_energy n _ (hzero f g)
  simp_rw [hinner, avgMap_mul_const]
  have hbase : avgMap (fun f : X → X => avgMap (fun g : X → X =>
      energy (fun y => cnt f y - cnt g y))) = 1 - 1 / (Fintype.card X : ℚ) := by
    have hsq : avgMap (fun f : X → X => ∑ y : X, (cnt f y) ^ 2) =
        2 * (Fintype.card X : ℚ) - 1 := by
      simp_rw [cnt_eq_push]
      rw [avgMap_sum_push_sq]
      simp only [one_pow, Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one]
      have hX : (Fintype.card X : ℚ) ≠ 0 := (card_X_pos (X := X)).ne'
      field_simp [hX]
      ring
    have hcross : avgMap (fun f : X → X => avgMap (fun g : X → X =>
        ∑ y : X, cnt f y * cnt g y)) = (Fintype.card X : ℚ) := by
      have h1 : ∀ f : X → X, avgMap (fun g : X → X => ∑ y : X, cnt f y * cnt g y) =
          ∑ y : X, cnt f y := by
        intro f
        rw [avgMap_sum]
        refine Finset.sum_congr rfl fun y _ => ?_
        rw [avgMap_mul_const, avgMap_cnt, mul_one]
      simp_rw [h1, sum_cnt]
      exact avgMap_const _
    have hexp : ∀ f g : X → X,
        energy (fun y => cnt f y - cnt g y) =
          (1 / (2 * (Fintype.card X : ℚ))) *
            ((∑ y : X, (cnt f y) ^ 2) + (∑ y : X, (cnt g y) ^ 2) -
              2 * (∑ y : X, cnt f y * cnt g y)) := by
      intro f g
      unfold energy
      have hsum : ∑ y : X, (cnt f y - cnt g y) ^ 2 =
          (∑ y : X, (cnt f y) ^ 2) + (∑ y : X, (cnt g y) ^ 2) -
            2 * (∑ y : X, cnt f y * cnt g y) := by
        rw [← Finset.sum_add_distrib, Finset.mul_sum, ← Finset.sum_sub_distrib]
        refine Finset.sum_congr rfl fun y _ => by ring
      rw [hsum]; ring
    simp_rw [hexp, avgMap_mul_const, avgMap_sub, avgMap_add, avgMap_const,
      avgMap_mul_const, hsq, hcross]
    have hX : (Fintype.card X : ℚ) ≠ 0 := (card_X_pos (X := X)).ne'
    field_simp [hX]
    ring
  rw [hbase]
  ring

end Energy

section JensenShannon

open Neo.Sufficiency

variable {A B : Type*} [DecidableEq B]

def midpoint (p q : A → ℝ) (x : A) : ℝ := (p x + q x) / 2

def js (s : Finset A) (p q : A → ℝ) : ℝ :=
  (kl s p (midpoint p q) + kl s q (midpoint p q)) / (2 * Real.log 2)

def cell (x y : ℝ) : ℝ :=
  (x * Real.log x + y * Real.log y -
    (x + y) * Real.log ((x + y) / 2)) / (2 * Real.log 2)

private lemma group_midpoint (s : Finset A) (f : A → B) (p q : A → ℝ) :
    group s f (midpoint p q) = midpoint (group s f p) (group s f q) := by
  funext b
  unfold group midpoint
  rw [← Finset.sum_div, Finset.sum_add_distrib]

private lemma kl_term_expand {a m : ℝ} (ha : 0 ≤ a) (hm : 0 < m) :
    m * ((a / m) * Real.log (a / m)) = a * Real.log a - a * Real.log m := by
  rcases eq_or_lt_of_le ha with rfl | hpos
  · simp
  · rw [Real.log_div hpos.ne' hm.ne']
    field_simp [hm.ne']

theorem js_fibers (s : Finset A) (f : A → B) (p q : A → ℝ)
    (hp : ∀ x ∈ s, 0 ≤ p x) (hq : ∀ x ∈ s, 0 ≤ q x)
    (hm : ∀ x ∈ s, 0 < midpoint p q x) :
    js (s.image f) (group s f p) (group s f q) =
      ∑ b ∈ s.image f, cell (group s f p b) (group s f q b) := by
  unfold js kl score
  rw [← Finset.sum_add_distrib, Finset.sum_div]
  refine Finset.sum_congr rfl fun b hb => ?_
  have hp_b : 0 ≤ group s f p b :=
    Finset.sum_nonneg fun x hx => hp x (Finset.mem_filter.mp hx).1
  have hq_b : 0 ≤ group s f q b :=
    Finset.sum_nonneg fun x hx => hq x (Finset.mem_filter.mp hx).1
  have hm_b : 0 < midpoint (group s f p) (group s f q) b := by
    rw [← group_midpoint]
    exact grouped_pos f hm b hb
  rw [kl_term_expand hp_b hm_b, kl_term_expand hq_b hm_b]
  unfold cell midpoint
  ring

theorem js_processing (s : Finset A) (f : A → B) (p q : A → ℝ)
    (hp : ∀ x ∈ s, 0 ≤ p x) (hq : ∀ x ∈ s, 0 ≤ q x)
    (hm : ∀ x ∈ s, 0 < midpoint p q x) :
    js (s.image f) (group s f p) (group s f q) ≤ js s p q ∧
    (js (s.image f) (group s f p) (group s f q) = js s p q ↔
      Sufficient s f p (midpoint p q)) := by
  have hlog2 : 0 < 2 * Real.log 2 := by
    have : (0 : ℝ) < Real.log 2 := Real.log_pos (by norm_num)
    linarith
  have hmp : group s f (midpoint p q) = midpoint (group s f p) (group s f q) :=
    group_midpoint s f p q
  obtain ⟨hp_le, hp_eq⟩ := criterion f hp hm Real.strictConvexOn_mul_log
  obtain ⟨hq_le, hq_eq⟩ := criterion f hq hm Real.strictConvexOn_mul_log
  have hklp_le : kl (s.image f) (group s f p) (midpoint (group s f p) (group s f q)) ≤
      kl s p (midpoint p q) := by
    simpa only [kl, hmp] using hp_le
  have hklq_le : kl (s.image f) (group s f q) (midpoint (group s f p) (group s f q)) ≤
      kl s q (midpoint p q) := by
    simpa only [kl, hmp] using hq_le
  have hklp_eq : kl (s.image f) (group s f p) (midpoint (group s f p) (group s f q)) =
      kl s p (midpoint p q) ↔ Sufficient s f p (midpoint p q) := by
    simpa only [kl, hmp] using hp_eq
  have hklq_eq : kl (s.image f) (group s f q) (midpoint (group s f p) (group s f q)) =
      kl s q (midpoint p q) ↔ Sufficient s f q (midpoint p q) := by
    simpa only [kl, hmp] using hq_eq
  have hsuff_pq : Sufficient s f p (midpoint p q) → Sufficient s f q (midpoint p q) := by
    rw [ratio_iff f hm, ratio_iff f hm]
    intro h x hx y hy hxy
    have hsum : ∀ z ∈ s, p z / midpoint p q z + q z / midpoint p q z = 2 := by
      intro z hz
      have hmz : 0 < (p z + q z) / 2 := hm z hz
      have hpq : p z + q z ≠ 0 := by linarith
      unfold midpoint
      field_simp [hpq]
    have hx2 := hsum x hx
    have hy2 := hsum y hy
    have hp_xy := h x hx y hy hxy
    linarith
  refine ⟨?_, ?_⟩
  · unfold js
    exact div_le_div_of_nonneg_right (add_le_add hklp_le hklq_le) hlog2.le
  · unfold js
    rw [div_left_inj₀ hlog2.ne']
    constructor
    · intro heq
      have hp_eq' : kl (s.image f) (group s f p) (midpoint (group s f p) (group s f q)) =
          kl s p (midpoint p q) := by linarith
      exact hklp_eq.mp hp_eq'
    · intro hsuff
      have h1 := hklp_eq.mpr hsuff
      have h2 := hklq_eq.mpr (hsuff_pq hsuff)
      linarith

end JensenShannon

end Neo3.T14HolographicEnergy
end
