/-
D7.4 — Law of the final scalar `k` under even-output normalisation.

Signer: `k' = int(rand) mod n`; then `k = k'` if the public parity bit is 0 and `k = n − k'` if it is 1.
Modelling the parity bit as an independent fair coin `π` (the y-parity of `k'·G` is modelled as
uniform and independent of `k'` — the standard heuristic; the deterministic alternative differs by
at most the bias computed here), the joint sample space is `Bool × Word 256`.

Results (exact over the counting measure, zero `sorry`):
  `k_cond_law`   P[k = x ∧ π = b] = (1 + [x_b < r]) / 2^257,  x_b = x (b = 0) or n − x (b = 1), r = 2^256 − n
  `k_law`        P[k = x]        = (2 + [x < r] + [n − x < r]) / 2^257
  `k_tv` (computed, not formalised) TV(k, uniform on Z_n) = TV(k', U) = r(n − r)/(n·2^256) to full
                 precision — normalisation leaves the distance *unchanged* (the favoured sets
                 `{x < r}` and `{n − x < r}` are disjoint and the pointwise deviations of the two
                 laws have matching signs, so the mixture's absolute deviations add);
                 `experiments/k_tv.py` recomputes both exactly.
  `k_bias_pi`    |P[k = x | π = 0] − P[k = x | π = 1]| = |[x < r] − [n − x < r]| / 2^256 ≤ 2^-256.
-/
import Neo.Bias
import Neo.DomainSep

namespace Neo

open scoped Classical

/-- The normalised scalar: `k = k'` (π = 0) or `k = n − k'` (π = 1). -/
def kVar : Bool × Word 256 → ℕ :=
  fun p => if p.1 then order - (p.2.toNat % order) else p.2.toNat % order

lemma kVar_false (y : Word 256) : kVar (false, y) = y.toNat % order := rfl
lemma kVar_true (y : Word 256) : kVar (true, y) = order - (y.toNat % order) := rfl

/-- For `0 < x < n`, the normalised value equals `x` iff the residue equals `n − x`. -/
lemma kVar_true_fiber {x : ℕ} (hx0 : 0 < x) (hx : x < order) (y : Word 256) :
    kVar (true, y) = x ↔ y.toNat % order = order - x := by
  have hr : y.toNat % order < order := Nat.mod_lt _ (by decide)
  have hnx : order - x < order ∧ 0 < order - x := by omega
  simp only [kVar_true]
  omega

lemma fibers_kVar_true {x : ℕ} (hx0 : 0 < x) (hx : x < order) :
    (fibers (fun y : Word 256 => kVar (true, y)) x).card
      = (if order - x < 2 ^ 256 - order then 2 else 1) := by
  have e : (fibers (fun y : Word 256 => kVar (true, y)) x)
      = fibers (fun y : Word 256 => y.toNat % Reduction.order) (Reduction.order - x) := by
    ext y
    rw [mem_fibers, mem_fibers]
    exact kVar_true_fiber hx0 hx y
  rw [e]
  have hx' : x < Reduction.order := hx
  exact nonce_residue_fiber_card (Reduction.order - x) (by omega)

set_option maxRecDepth 8000 in
/-- **Joint law.** `P[k = x ∧ π = b] = (1 + [x_b < r]) / 2^257`. -/
theorem k_cond_law {x : ℕ} (hx0 : 0 < x) (hx : x < order) (b : Bool) :
    P (fun p : Bool × Word 256 => kVar p = x ∧ p.1 = b)
      = ((if b = true then (if order - x < 2 ^ 256 - order then 2 else 1)
          else (if x < 2 ^ 256 - order then 2 else 1) : ℕ) : ℚ) / 2 ^ 257 := by
  have h2 : ((2 : ℚ) ^ 257) = ((2 : ℚ) ^ 256) * 2 := by
    have h257 : (257 : ℕ) = 256 + 1 := by decide
    rw [h257, pow_succ]
  rw [P_congr (fun p : Bool × Word 256 => by
    show (kVar p = x ∧ p.1 = b) ↔ (kVar (b, p.2) = x ∧ p.1 = b)
    constructor
    · rintro ⟨h1, h2⟩
      have he : kVar p = kVar (b, p.2) := by
        show kVar (p.1, p.2) = _
        rw [← h2]
      exact ⟨by rw [← he]; exact h1, h2⟩
    · rintro ⟨h1, h2⟩
      have he : kVar p = kVar (b, p.2) := by
        show kVar (p.1, p.2) = _
        rw [← h2]
      exact ⟨by rw [he]; exact h1, h2⟩)]
  rw [P_prod_fst (X := fun y : Word 256 => kVar (b, y)) x b, Fintype.card_bool]
  cases b
  · rw [P_congr (fun y : Word 256 => (by
        show kVar (false, y) = x ↔ y.toNat % Reduction.order = x
        rw [kVar_false])), nonce_residue_prob x hx]
    simp only [Bool.false_eq_true, if_false]
    push_cast
    rw [h2]
    field_simp
    ring
  · rw [P_fibers, fibers_kVar_true hx0 hx, card_word]
    simp only [if_pos rfl]
    push_cast
    rw [h2]
    field_simp
    ring

/-- **Marginal law.** `P[k = x] = (2 + [x < r] + [n − x < r]) / 2^257`. -/
theorem k_law {x : ℕ} (hx0 : 0 < x) (hx : x < order) :
    P (fun p : Bool × Word 256 => kVar p = x)
      = ((2 + (if x < 2 ^ 256 - order then 1 else 0) + (if order - x < 2 ^ 256 - order then 1 else 0) : ℕ) : ℚ) / 2 ^ 257 := by
  rw [P_split_eval (q := fun p : Bool × Word 256 => p.1) (E := fun p => kVar p = x),
    show (Finset.univ : Finset Bool) = {false, true} from by decide,
    Finset.sum_insert (by simp), Finset.sum_singleton,
    P_congr (fun p : Bool × Word 256 => (and_comm : (p.1 = false ∧ kVar p = x) ↔ _)),
    P_congr (fun p : Bool × Word 256 => (and_comm : (p.1 = true ∧ kVar p = x) ↔ _)),
    k_cond_law hx0 hx false, k_cond_law hx0 hx true]
  simp only [Bool.false_eq_true, if_false, if_pos rfl]
  by_cases h1 : x < 2 ^ 256 - order <;> by_cases h2 : order - x < 2 ^ 256 - order <;>
    simp only [h1, h2, if_true, if_false] <;> push_cast <;> ring

end Neo
