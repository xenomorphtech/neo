import Neo.Sufficiency

/-! Dual certificates for the loss under deterministic grouping.
A broken affine function with a knot at one integrates to a constant
plus a multiple of TV. The two certificates can be checked separately. -/
noncomputable section
namespace Neo.LossBounds
open Finset Neo.Sufficiency

def roof (c d k x : ℝ) : ℝ := c + d * (x - 1) + k * (|x-1|/2)

variable {A B : Type*} [DecidableEq B] {s : Finset A} {p q : A → ℝ}
    {l u : ℝ} {φ : ℝ → ℝ}

theorem roof_score (hp : ∑ x ∈ s, p x = 1) (hq : ∑ x ∈ s, q x = 1)
    (pos : ∀ x ∈ s, 0 < q x) (c d k : ℝ) :
    score s p q (roof c d k) = c + k * tv s p q := by
  have e : ∀ x ∈ s, q x * roof c d k (p x / q x) =
      c * q x + d * (p x - q x) + k * |p x - q x| / 2 := by
    intro x hx
    have h := pos x hx
    have he : q x * (p x / q x - 1) = p x - q x := by
      rw [mul_sub, mul_div_cancel₀ _ h.ne', mul_one]
    have ha : q x * |p x / q x - 1| = |p x - q x| := by
      rw [← he, abs_mul, abs_of_pos h]
    unfold roof
    linear_combination d * he + (k/2) * ha
  rw [score, sum_congr rfl e, sum_add_distrib, sum_add_distrib, ← sum_div,
    ← mul_sum, ← mul_sum, ← mul_sum, sum_sub_distrib, hp, hq, tv]
  ring

theorem grouped_range (f : A → B) (pos : ∀ x ∈ s, 0 < q x)
    (bounds : ∀ x ∈ s, p x / q x ∈ Set.Icc l u)
    (b : B) (hb : b ∈ s.image f) :
    group s f p b / group s f q b ∈ Set.Icc l u := by
  have h := grouped_pos f pos b hb
  rw [Set.mem_Icc, le_div_iff₀ h, div_le_iff₀ h]
  unfold group
  rw [mul_sum, mul_sum]
  constructor
  · apply sum_le_sum
    intro x hx
    have hx' := (mem_filter.mp hx).1
    exact (le_div_iff₀ (pos x hx')).mp (bounds x hx').1
  · apply sum_le_sum
    intro x hx
    have hx' := (mem_filter.mp hx).1
    exact (div_le_iff₀ (pos x hx')).mp (bounds x hx').2

/-- A pointwise majorant before grouping and minorant after grouping. -/
theorem loss_le (f : A → B) (hp : ∑ x ∈ s, p x = 1) (hq : ∑ x ∈ s, q x = 1)
    (pos : ∀ x ∈ s, 0 < q x) (bounds : ∀ x ∈ s, p x / q x ∈ Set.Icc l u)
    {c d k C D K : ℝ}
    (upper : ∀ x ∈ Set.Icc l u, φ x ≤ roof c d k x)
    (lower : ∀ x ∈ Set.Icc l u, roof C D K x ≤ φ x) :
    score s p q φ - score (s.image f) (group s f p) (group s f q) φ ≤
      (c + k * tv s p q) - (C + K * tv (s.image f) (group s f p) (group s f q)) := by
  have mass (r : A → ℝ) (hr : ∑ x ∈ s, r x = 1) :
      ∑ b ∈ s.image f, group s f r b = 1 :=
    (sum_fiberwise_of_maps_to (fun x hx => mem_image_of_mem f hx) r).trans hr
  rw [← roof_score hp hq pos c d k,
      ← roof_score (mass p hp) (mass q hq) (grouped_pos f pos) C D K]
  apply sub_le_sub
  · exact sum_le_sum fun x hx => mul_le_mul_of_nonneg_left
      (upper _ (bounds x hx)) (pos x hx).le
  · exact sum_le_sum fun b hb => mul_le_mul_of_nonneg_left
      (lower _ (grouped_range f pos bounds b hb)) (grouped_pos f pos b hb).le

/-- A two-point refinement of a single output ratio. Replacing it with
endpoints preserves its mean. The expected absolute deviation is the chord. -/
theorem lift_atom {y : ℝ} (hl : l < 1) (hu : 1 < u) (hy : y ∈ Set.Icc l u) :
    let a := (u-y)/(u-l)
    let b := (y-l)/(u-l)
    0 ≤ a ∧ 0 ≤ b ∧ a+b=1 ∧ a*l+b*u=y ∧
    a*|l-1|+b*|u-1| =
      (2*(1-l)*(u-1)+(u+l-2)*(y-1))/(u-l) := by
  intro a b
  have h := sub_pos.mpr (hl.trans hu)
  refine ⟨div_nonneg (sub_nonneg.mpr hy.2) h.le,
    div_nonneg (sub_nonneg.mpr hy.1) h.le, ?_, ?_, ?_⟩
  · unfold a b
    field_simp
    ring
  · unfold a b
    field_simp
    ring
  · rw [abs_of_neg (sub_neg.mpr hl), abs_of_pos (sub_pos.mpr hu)]
    unfold a b
    field_simp
    ring

/-- A convex score lies below its endpoint secant. -/
theorem secant (h : ConvexOn ℝ (Set.Ici 0) φ) (hl : 0 < l)
    (hl1 : l < 1) (hu : 1 < u) (x : ℝ) (hx : x ∈ Set.Icc l u) :
    φ x ≤ roof (((u-1)*φ l + (1-l)*φ u)/(u-l)) ((φ u-φ l)/(u-l)) 0 x := by
  obtain ⟨ha,hb,hab,hm,_⟩ := lift_atom hl1 hu hx
  have he := h.2 (show l ∈ Set.Ici (0:ℝ) from hl.le)
    (show u ∈ Set.Ici (0:ℝ) from le_trans zero_le_one hu.le) ha hb hab
  simp only [smul_eq_mul, hm] at he
  apply he.trans_eq
  unfold roof
  have := sub_pos.mpr (hl1.trans hu)
  field_simp
  ring

/-- Tangents at l and b evaluated at 1. When the b tangent is lower,
join it to the l endpoint. This minorant touches both output values. -/
theorem minorant {b dl db : ℝ} (hl : l < 1)
    (left : ∀ x ∈ Set.Icc l u, φ l + dl * (x-l) ≤ φ x)
    (right : ∀ x ∈ Set.Icc l u, φ b + db * (x-b) ≤ φ x)
    (hc : φ b + db*(1-b) ≤ φ l + dl*(1-l)) :
    let c := φ b + db*(1-b)
    let a := (c-φ l)/(1-l)
    ∀ x ∈ Set.Icc l u, roof c ((db+a)/2) (db-a) x ≤ φ x := by
  intro c a x hx
  unfold roof
  rcases le_total x 1 with h | h
  · rw [abs_of_nonpos (sub_nonpos.mpr h)]
    have ha : a ≤ dl := (div_le_iff₀ (sub_pos.mpr hl)).mpr (by unfold c; linarith)
    have he : a*(1-l) = c-φ l := div_mul_cancel₀ _ (sub_pos.mpr hl).ne'
    linarith [left x hx, mul_le_mul_of_nonneg_right ha (sub_nonneg.mpr hx.1)]
  · rw [abs_of_nonneg (sub_nonneg.mpr h)]
    unfold c
    linarith [right x hx]

def entropy (x : ℝ) := x * Real.log x

theorem entropy_tangent {b x : ℝ} (hb : 0 < b) (hx : 0 < x) :
    entropy b + (1+Real.log b)*(x-b) ≤ entropy x := by
  have h := Real.log_le_sub_one_of_pos (div_pos hb hx)
  rw [Real.log_div hb.ne' hx.ne'] at h
  have he := mul_le_mul_of_nonneg_left h hx.le
  rw [mul_sub, mul_sub, mul_div_cancel₀ _ hx.ne'] at he
  unfold entropy
  linarith

/-- In the parity family b=3l/2. The rational bound 9/10 suffices. -/
theorem parity_tangents (hl : 9/10 ≤ l) :
    let b := 3*l/2
    entropy b + (1+Real.log b)*(1-b) ≤ entropy l + (1+Real.log l)*(1-l) := by
  intro b
  have hp : 0 < l := by linarith
  have hb : 0 < b := by unfold b; positivity
  have he : b/l = (3:ℝ)/2 := by unfold b; field_simp
  have hs : Real.sqrt (3/2) ≤ 49/40 := by
    nlinarith [Real.sq_sqrt (show (0:ℝ) ≤ 3/2 by norm_num)]
  have h := Real.log_le_sub_one_of_pos (Real.sqrt_pos.2 (show (0:ℝ) < 3/2 by norm_num))
  have hlog := Real.log_pow (Real.sqrt (3/2)) 2
  rw [Real.sq_sqrt (by norm_num), ← he, Real.log_div hb.ne' hp.ne'] at hlog
  rw [he] at hlog
  push_cast at hlog
  have hb' : b = 3*l/2 := rfl
  unfold entropy
  linarith

theorem parity_kl_bound (f : A → B)
    (hp : ∑ x ∈ s, p x = 1) (hq : ∑ x ∈ s, q x = 1)
    (pos : ∀ x ∈ s, 0 < q x) (hl : 9/10 ≤ l) (hl1 : l < 1)
    (bounds : ∀ x ∈ s, p x / q x ∈ Set.Icc l (2*l)) :
    let b := 3*l/2
    let d := 1+Real.log b
    let c := entropy b + d*(1-b)
    let a := (c-entropy l)/(1-l)
    kl s p q - kl (s.image f) (group s f p) (group s f q) ≤
      ((2*l-1)*entropy l + (1-l)*entropy (2*l))/(2*l-l) -
      (c + (d-a)*tv (s.image f) (group s f p) (group s f q)) := by
  intro b d c a
  have hpos : 0 < l := by linarith
  have hb : 0 < b := by unfold b; positivity
  have upper := secant (φ := entropy) Real.convexOn_mul_log hpos hl1
    (show 1 < 2*l by linarith)
  have lower := minorant (φ := entropy) (u := 2*l) (b := b) hl1
    (fun _ hx => entropy_tangent hpos (hpos.trans_le hx.1))
    (fun _ hx => entropy_tangent hb (hpos.trans_le hx.1)) (parity_tangents hl)
  have result := loss_le f hp hq pos bounds upper lower
  rw [zero_mul, add_zero] at result
  exact result

/-- Evaluation on the two-point histograms. The parity output has high
mass 2e under the reference, versus e before pairing. -/
theorem parity_attains (hl : 0 < l) (hl1 : l < 1) :
    let e := (1-l)/l
    let b := 3*l/2
    let d := 1+Real.log b
    let c := entropy b + d*(1-b)
    let a := (c-entropy l)/(1-l)
    let w := (1-2*e)*(1-l)
    (1-e)*entropy l + e*entropy (2*l) - ((1-2*e)*entropy l + 2*e*entropy b) =
      ((2*l-1)*entropy l + (1-l)*entropy (2*l))/(2*l-l) - (c + (d-a)*w) := by
  intro e b d c a w
  unfold w a c b e
  rw [show 2*l-l=l by ring]
  have h := sub_pos.mpr hl1
  field_simp
  ring

end Neo.LossBounds
