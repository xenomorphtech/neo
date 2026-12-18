import Mathlib
import Neo.Canonical
import Neo.Sufficiency

open Finset
namespace Neo3.T1

/-- T1.1: Total variation of two uniform empirical pushforwards equals half the sum of
    normalized fiber-count differences. -/
theorem empirical_tv {A B : Type*} [DecidableEq B]
    (s : Finset A) (t : Finset B) (f g : A → B) :
    Neo.Canonical.dist t
      (Neo.Canonical.push s f (fun _ => (1 : ℚ) / s.card))
      (Neo.Canonical.push s g (fun _ => (1 : ℚ) / s.card)) =
    (∑ b ∈ t, |((s.filter fun x => f x = b).card : ℚ) / s.card -
                ((s.filter fun x => g x = b).card : ℚ) / s.card|) / 2 := by
  unfold Neo.Canonical.dist
  simp only [Neo.Canonical.uniform]

/-- T1.2: Any single fiber's cancellation loss lower-bounds the total TV contraction. -/
theorem fiber_loss_le {A B : Type*} [DecidableEq B]
    {s : Finset A} {t : Finset B} {f : A → B}
    (h : ∀ x ∈ s, f x ∈ t) (p q : A → ℚ) {b : B} (hb : b ∈ t) :
    Neo.Canonical.loss (s.filter fun x => f x = b) p q ≤
      Neo.Canonical.dist s p q -
      Neo.Canonical.dist t (Neo.Canonical.push s f p)
        (Neo.Canonical.push s f q) := by
  rw [Neo.Canonical.exact_loss h p q]
  let g := fun y => Neo.Canonical.loss (s.filter fun x => f x = y) p q
  have hg : ∀ y ∈ t, 0 ≤ g y := fun _ _ => Neo.Canonical.loss_nonneg _ _ _
  exact Finset.single_le_sum hg hb

/-- T1.3a (Hall-Paige abelian sum obstruction): Whenever the sum of all elements of a finite
    abelian group G is nonzero (e.g. ZMod (2^w) for w >= 1), NO permutation e : Perm G makes
    the feed-forward map x ↦ x + e(x) bijective. -/
theorem sum_obstruction {G : Type*} [AddCommGroup G] [Fintype G]
    (e : Equiv.Perm G) (hn : (∑ x : G, x) ≠ 0) :
    ¬ Function.Bijective (fun x => x + e x) := by
  intro h
  let d : G ≃ G := Equiv.ofBijective (fun x => x + e x) h
  have he : (∑ x : G, e x) = ∑ x : G, x :=
    Equiv.sum_comp e (fun x : G => x)
  have hd : (∑ x : G, (x + e x)) = ∑ x : G, x :=
    Equiv.sum_comp d (fun x : G => x)
  rw [Finset.sum_add_distrib, he] at hd
  exact hn (add_left_cancel (hd.trans (add_zero _).symm))

/-- T1.3b: Explicit orthomorphism / complete mapping on (ZMod (2^w))^2 for every w : ℕ. -/
theorem block_two (w : ℕ) :
    ∃ e d : Equiv.Perm (ZMod (2 ^ w) × ZMod (2 ^ w)),
      ∀ x, d x = x + e x := by
  let R := ZMod (2 ^ w)
  let e : Equiv.Perm (R × R) :=
    { toFun := fun x => (x.2, x.1 + x.2)
      invFun := fun y => (y.2 - y.1, y.1)
      left_inv := by
        rintro ⟨x, y⟩
        exact Prod.ext (by dsimp; abel) (by dsimp)
      right_inv := by
        rintro ⟨x, y⟩
        exact Prod.ext (by dsimp) (by dsimp; abel) }
  let d : Equiv.Perm (R × R) :=
    { toFun := fun x => (x.1 + x.2, x.2 + (x.1 + x.2))
      invFun := fun y => (y.1 - (y.2 - y.1), y.2 - y.1)
      left_inv := by
        rintro ⟨x, y⟩
        exact Prod.ext (by dsimp; abel) (by dsimp; abel)
      right_inv := by
        rintro ⟨x, y⟩
        exact Prod.ext (by dsimp; abel) (by dsimp; abel) }
  exact ⟨e, d, fun _ => rfl⟩

/-- T1.3c: Explicit orthomorphism / complete mapping on (ZMod (2^w))^3 for every w : ℕ. -/
theorem block_three (w : ℕ) :
    ∃ e d : Equiv.Perm (ZMod (2 ^ w) × ZMod (2 ^ w) × ZMod (2 ^ w)),
      ∀ x, d x = x + e x := by
  let R := ZMod (2 ^ w)
  let e : Equiv.Perm (R × R × R) :=
    { toFun := fun x => (x.2.2, x.1 + x.2.2, x.2.1)
      invFun := fun y => (y.2.1 - y.1, y.2.2, y.1)
      left_inv := by
        rintro ⟨x, y, z⟩
        exact Prod.ext (by dsimp; abel) (Prod.ext (by dsimp) (by dsimp))
      right_inv := by
        rintro ⟨x, y, z⟩
        exact Prod.ext (by dsimp) (Prod.ext (by dsimp; abel) (by dsimp)) }
  let d : Equiv.Perm (R × R × R) :=
    { toFun := fun x => (x.1 + x.2.2, x.2.1 + (x.1 + x.2.2), x.2.2 + x.2.1)
      invFun := fun y => (y.1 - (y.1 + y.2.2 - y.2.1), y.2.1 - y.1, y.1 + y.2.2 - y.2.1)
      left_inv := by
        rintro ⟨x, y, z⟩
        exact Prod.ext (by dsimp; abel) (Prod.ext (by dsimp; abel) (by dsimp; abel))
      right_inv := by
        rintro ⟨x, y, z⟩
        exact Prod.ext (by dsimp; abel) (Prod.ext (by dsimp; abel) (by dsimp; abel)) }
  exact ⟨e, d, fun _ => rfl⟩

open Neo.Sufficiency in
/-- T1.4: Mixture-reference KL preservation iff fiberwise likelihood-ratio constancy
    on the union support (avoiding zero-reference singularities). -/
theorem mixture_kl_iff {A B : Type*} [DecidableEq B]
    (s : Finset A) (f : A → B) (p r : A → ℝ)
    (hp : ∀ x ∈ s, 0 ≤ p x) (hs : ∀ x ∈ s, 0 < p x + r x) :
    let q : A → ℝ := fun x => (p x + r x) / 2
    kl (s.image f) (group s f p) (group s f q) = kl s p q ↔
      ∀ x ∈ s, ∀ y ∈ s, f x = f y → p x / q x = p y / q y := by
  intro q
  have hq : ∀ x ∈ s, 0 < q x := by
    intro x hx
    exact div_pos (hs x hx) (by norm_num)
  exact (kl_iff f hp hq).trans (ratio_iff (p := p) f hq)

end Neo3.T1
