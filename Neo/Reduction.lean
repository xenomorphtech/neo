import Std

namespace Reduction

-- In a domain of size n + r, with r ≤ n, these are all the
-- representatives of residue y. The second exists precisely when y < r.
theorem fiber {n r x y : Nat} (hr : r ≤ n) (hy : y < n) :
    (x < n + r ∧ x % n = y) ↔ x = y ∨ (y < r ∧ x = n + y) := by
  by_cases hx : x < n
  · rw [Nat.mod_eq_of_lt hx]
    omega
  · have hs : x ≥ n := by omega
    constructor
    · rintro ⟨bound, eq⟩
      rw [Nat.mod_eq_sub_mod hs, Nat.mod_eq_of_lt (by omega : x - n < n)] at eq
      omega
    · intro h
      have bound : x < n + r := by omega
      rw [Nat.mod_eq_sub_mod hs, Nat.mod_eq_of_lt (by omega : x - n < n)]
      omega

def order : Nat := 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141

theorem digest_fiber {x y : Nat} (hy : y < order) :
    (x < 2^256 ∧ x % order = y) ↔
    x = y ∨ (y < 2^256 - order ∧ x = order + y) := by
  have h := fiber (x := x) (r := 2^256 - order) (by decide) hy
  rw [Nat.add_sub_cancel' (show order ≤ 2^256 by decide)] at h
  exact h

-- Index each nonzero sign pair by its smaller scalar. Selecting the
-- even-Y representative is a choice of label for the same pair.
theorem sign_pair_fiber {x y : Nat} (hy : 0 < y) (half : 2*y < order) :
    (x < 2^256 ∧ (x % order = y ∨ x % order = order - y)) ↔
    x = y ∨ x = order - y ∨ (y < 2^256 - order ∧ x = order + y) := by
  have gap : 2 * (2^256 - order) < order := by decide
  have small := digest_fiber (x := x) (y := y) (by omega)
  have large := digest_fiber (x := x) (y := order - y) (by omega)
  omega

end Reduction
