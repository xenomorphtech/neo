import Neo.JointLoss

/-! A three-way obstruction for power scores on the likelihood-ratio interval
[1/2,2]. The separating hyperplane applies to arbitrary finite real laws.
The feasible projections are certified by rational endpoint splits. -/
namespace Neo.LossHierarchy
open Finset Neo.Sufficiency
noncomputable section

def quartic (x : ℝ) := ((x-3/4)*(x-7/4))^2
def poly (x : ℝ) := 71/8*x^2 - 5*x^3 + x^4

lemma quartic_max {x : ℝ} (h : x ∈ Set.Icc (1/2 : ℝ) 2) :
    quartic x ≤ 25/256 := by
  have hu : (x-3/4)*(x-7/4) ≤ 5/16 := by
    nlinarith [mul_nonneg (sub_nonneg.mpr h.1) (sub_nonneg.mpr h.2)]
  have hl : -(5/16) ≤ (x-3/4)*(x-7/4) := by nlinarith [sq_nonneg (x-5/4)]
  unfold quartic
  nlinarith [mul_nonneg (sub_nonneg.mpr hu) (sub_nonneg.mpr hl)]

lemma separation {x : ℝ} (h : x ∈ Set.Icc (1/2 : ℝ) 2) (y : ℝ) :
    poly x + -poly y ≤ 25/256 + 0*(y-1) + 105/16*(x-y) := by
  have hi := quartic_max h
  have lo : 0 ≤ quartic y := sq_nonneg _
  unfold quartic at hi lo
  unfold poly
  linarith

variable {A B : Type*} [DecidableEq B] (s : Finset A) (f : A → B) (p q : A → ℝ)

def momentLoss (k : ℕ) :=
  score s p q (fun x => x^k) -
    score (s.image f) (group s f p) (group s f q) (fun x => x^k)

lemma expand_score :
    score s p q poly = 71/8 * score s p q (fun x => x^2) -
      5 * score s p q (fun x => x^3) + score s p q (fun x => x^4) := by
  unfold score poly
  rw [mul_sum, mul_sum, ← sum_sub_distrib, ← sum_add_distrib]
  exact sum_congr rfl fun _ _ => by ring

theorem power_bound (hp : ∑ i ∈ s, p i = 1) (hq : ∑ i ∈ s, q i = 1)
    (pos : ∀ i ∈ s, 0 < q i) (h : ∀ i ∈ s, p i / q i ∈ Set.Icc (1/2 : ℝ) 2) :
    71/8 * momentLoss s f p q 2 - 5 * momentLoss s f p q 3 +
      momentLoss s f p q 4 ≤ 25/256 := by
  have bound := Neo.JointLoss.support_le f hp hq pos poly (fun x => -poly x)
    (fun _ => 105/16) 0 (25/256) (fun _ _ i hi _ => separation (h i hi) _)
  have neg (t : Finset B) (r u : B → ℝ) :
      score t r u (fun x => -poly x) = -score t r u poly := by
    simp [score, sum_neg_distrib]
  rw [neg, expand_score, expand_score] at bound
  unfold momentLoss
  linarith

theorem joint_impossible (hp : ∑ i ∈ s, p i = 1) (hq : ∑ i ∈ s, q i = 1)
    (pos : ∀ i ∈ s, 0 < q i) (h : ∀ i ∈ s, p i / q i ∈ Set.Icc (1/2 : ℝ) 2) :
    ¬ (momentLoss s f p q 2 = 321/1024 ∧ momentLoss s f p q 3 = 35/32 ∧
       momentLoss s f p q 4 = 715/256) := by
  rintro ⟨h2,h3,h4⟩
  linarith [power_bound s f p q hp hq pos h]

end

/-- Each output class is specified by its Q-mass and its ratio. -/
def nodes : Fin 4 → ℚ := ![23/32,25/32,55/32,57/32]
def low (w : Fin 4 → ℚ) (i : Fin 4) := w i * (2-nodes i)/(3/2)
def high (w : Fin 4 → ℚ) (i : Fin 4) := w i - low w i

def Valid (w : Fin 4 → ℚ) : Prop :=
  (∑ i, w i) = 1 ∧ (∑ i, w i * nodes i) = 1 ∧
  ∀ i, 0 < low w i ∧ 0 < high w i ∧ low w i + high w i = w i ∧
    low w i * (1/2) + high w i * 2 = w i * nodes i

def drop (w : Fin 4 → ℚ) (k : ℕ) :=
  ∑ i, (low w i * (1/2)^k + high w i * 2^k - w i * nodes i^k)

theorem omit_two : ∃ w, Valid w ∧ drop w 3 = 35/32 ∧ drop w 4 = 715/256 := by
  refine ⟨![652891/1797376,204793/528640,9551/75520,220875/1797376], ?_⟩
  unfold Valid
  decide +kernel

theorem omit_three : ∃ w, Valid w ∧ drop w 2 = 321/1024 ∧ drop w 4 = 715/256 := by
  refine ⟨![112189/348160,132931/307200,30269/307200,51011/348160], ?_⟩
  unfold Valid
  decide +kernel

theorem omit_four : ∃ w, Valid w ∧ drop w 2 = 321/1024 ∧ drop w 3 = 35/32 := by
  refine ⟨![319/1088,149/320,21/320,191/1088], ?_⟩
  unfold Valid
  decide +kernel

end Neo.LossHierarchy
