import Neo.Dictionary

namespace Neo.LossMargin

/-- Entrywise telescoping on three axes, with separate diagonal entries. -/
theorem cube_split (a b c u v w : ℝ) :
    a*b*c = (a-u)*(b-v)*(c-w) + u*b*c + (a-u)*v*c + (a-u)*(b-v)*w := by
  ring

theorem cube_switch (x p w z : ℝ) (hw : x*w = p)
    (hz : 2*(1+x)*z = 1-2*x) :
    (1+z)*x/3 = (1-2*z)/6 ∧
    w*(1/2-z) = p*(1+z) ∧
    w*(1-2*z)/6 + 2*p*(1+z)/3 = p*(1+z) := by
  have e : (1+z)*x/3 = (1-2*z)/6 := by linarith
  have g : w*(1/2-z) = p*(1+z) := by
    rw [← hw]
    linear_combination -3*w*e
  exact ⟨e,g,by linarith⟩

theorem cube_endpoint (x p z : ℝ) (hp : p = 2-x)
    (hz : 2*(1+x)*z = 1-2*x) :
    (2*(1+x)/3)*(5/2+p*(1+z)+z) = 4 ∧
    4 - 3/2*(2*(1+x)/3) = 1+p := by
  subst p
  constructor
  · linear_combination (3-x)/3 * hz
  · ring

theorem cube_width (a q : ℝ) (ha : 0 ≤ a) (hq : q^2 ≤ a) :
    q^2*q^2*a ≤ q^2*a*a ∧ q^2*q^2*q^2 ≤ q^2*a*a := by
  constructor
  · gcongr
  · rw [mul_assoc, mul_assoc]
    gcongr

/-- Excess of a term at the outer band, with prefix, current and suffix sizes. -/
theorem axis_excess (a b f c e s j : ℝ) (h : a+b+f=1) :
    s + (3*a/2+(j-1)*s/2) + (c+3/2)*(b-s) + (3/2+e)*f -
      (3/2+5*s/2) = c*b+e*f-(c+7/2-j/2)*s := by
  linear_combination 3/2 * h

/-- Dual certificate for the ordered three-axis budget. -/
theorem axis_dual (a b f c e r k s : ℝ) (h : a+b+f=1)
    (hr : c*r = c-e) (hp : 0 ≤ r)
    (h₁ : c*a+e*(b+f) ≤ (k+1)*s)
    (h₂ : c*b+e*f ≤ (k+1/2)*s) (h₃ : c*f ≤ k*s) :
    c ≤ (k+1+r*(k+1/2)+r^2*k)*s := by
  have g : c*a+e*(b+f)+r*(c*b+e*f)+r^2*(c*f) = c := by
    linear_combination c*h + (b+f+r*f)*hr
  rw [← g] -- only the left side contains c
  nlinarith only [h₁, mul_le_mul_of_nonneg_left h₂ hp,
    mul_le_mul_of_nonneg_left h₃ (sq_nonneg r)]

theorem axis_primal (r k : ℝ) :
    let f := k
    let b := k+1/2-(1-r)*f
    let a := k+1-(1-r)*(b+f)
    a+b+f = k+1+r*(k+1/2)+r^2*k := by
  dsimp
  ring

theorem axis_strict (r v k : ℝ) (hr : 0 ≤ r) (hv : r < v) (hk : 0 < k) :
    k+1+r*(k+1/2)+r^2*k < k+1+v*(k+1/2)+v^2*k := by
  have g : 0 < (v-r)*(k+1/2+(v+r)*k) := by
    have : 0 < v := lt_of_le_of_lt hr hv
    exact mul_pos (sub_pos.mpr hv) (by positivity)
  linarith

end Neo.LossMargin
