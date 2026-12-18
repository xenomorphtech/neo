import Mathlib

open scoped BigOperators
noncomputable section
namespace Neo3.T5

def hamming {ι : Type} [Fintype ι] (x y : ι → Bool) : ℕ :=
  ∑ i, if x i = y i then 0 else 1

/-- T5.2a: Symmetry of Hamming distance on arbitrary finite bit cubes. -/
theorem hamming_symm {ι : Type} [Fintype ι] (x y : ι → Bool) :
    hamming x y = hamming y x := by
  unfold hamming
  refine Finset.sum_congr rfl ?_
  intro i _
  cases x i <;> cases y i <;> rfl

/-- T5.2b: Exact shift-invariant kernel character diagonalization lemma. -/
theorem character_row {α : Type} [Fintype α] (e : α ≃ α)
    (k κ χ : α → ℝ) (c : ℝ)
    (hk : ∀ u, k (e u) = κ u) (hc : ∀ u, χ (e u) = c * χ u) :
    (∑ y, k y * χ y) = c * ∑ u, κ u * χ u := by
  calc
    _ = ∑ u, k (e u) * χ (e u) :=
      (e.sum_comp (fun y => k y * χ y)).symm
    _ = _ := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl ?_
      intro u _
      rw [hk u, hc u]
      ring

def bitSign {ι : Type} (i : ι) (x : ι → Bool) : ℝ :=
  if x i then -1 else 1

inductive Walsh (ι : Type) : ℕ → ((ι → Bool) → ℝ) → Prop where
  | const (d : ℕ) (a : ℝ) : Walsh ι d (fun _ => a)
  | lin {d : ℕ} {f g : (ι → Bool) → ℝ} (a b : ℝ) :
      Walsh ι d f → Walsh ι d g →
      Walsh ι d (fun x => a * f x + b * g x)
  | raise {d : ℕ} {f : (ι → Bool) → ℝ} :
      Walsh ι d f → Walsh ι (d + 1) f
  | bit {d : ℕ} {f : (ι → Bool) → ℝ} (i : ι) :
      Walsh ι d f → Walsh ι (d + 1) (fun x => bitSign i x * f x)

inductive Tree (ι : Type) : ℕ → Type where
  | leaf {d : ℕ} (a : ℝ) : Tree ι d
  | node {d : ℕ} (i : ι) (l r : Tree ι d) : Tree ι (d + 1)

def Tree.eval {ι : Type} : {d : ℕ} → Tree ι d → ((ι → Bool) → ℝ)
  | _, .leaf a => fun _ => a
  | _, .node i l r => fun x => if x i then r.eval x else l.eval x

/-- T5.2c: Every depth-d axis-aligned binary decision tree lies in the Walsh degree-d subspace V_d. -/
theorem depth_degree {ι : Type} {d : ℕ} (t : Tree ι d) :
    Walsh ι d t.eval := by
  induction t with
  | leaf a => exact Walsh.const _ a
  | node i l r hl hr =>
    have h :
        (Tree.node i l r).eval =
          (fun x => (1 / 2 : ℝ) * (1 * l.eval x + 1 * r.eval x) +
            (1 / 2 : ℝ) * (bitSign i x * (1 * l.eval x + (-1) * r.eval x))) := by
      funext x
      cases hx : x i <;> simp [Tree.eval, bitSign, hx] <;> ring
    rw [h]
    exact Walsh.lin (1 / 2) (1 / 2)
      (Walsh.raise (Walsh.lin 1 1 hl hr))
      (Walsh.bit i (Walsh.lin 1 (-1) hl hr))

/-- T5.1: Weighted Pythagorean energy decomposition across pairwise orthogonal feature subspaces. -/
theorem orthogonal_energy {ι Ω : Type} [Fintype ι] [Fintype Ω]
    (w : Ω → ℝ) (u : ι → Ω → ℝ)
    (orth : ∀ i j, i ≠ j → (∑ x, w x * (u i x * u j x)) = 0) :
    (∑ x, w x * (∑ i, u i x) ^ 2) =
      ∑ i, ∑ x, w x * (u i x) ^ 2 := by
  classical
  calc
    _ = ∑ i, ∑ j, ∑ x, w x * (u i x * u j x) := by
      simp only [pow_two, Finset.sum_mul]
      simp only [Finset.mul_sum]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl ?_
      intro i _
      rw [Finset.sum_comm]
    _ = _ := by
      refine Finset.sum_congr rfl ?_
      intro i _
      rw [Finset.sum_eq_single i]
      · simp only [pow_two]
      · intro j _ hji
        exact orth i j (Ne.symm hji)
      · simp

/-- T5.4: Exact simultaneous confidence-rectangle upper bound on max_i |a_i|. -/
theorem rectangle {ι : Type} (s : Finset ι) (hs : s.Nonempty)
    (a l u : ι → ℝ) (lo : ∀ i ∈ s, l i ≤ a i)
    (hi : ∀ i ∈ s, a i ≤ u i) :
    s.sup' hs (fun i => |a i|) ≤
      s.sup' hs (fun i => max |l i| |u i|) := by
  apply Finset.sup'_le
  intro i h
  refine le_trans ?_ (Finset.le_sup' (fun j => max |l j| |u j|) h)
  apply abs_le.mpr
  constructor
  · have hl : |l i| ≤ max |l i| |u i| := le_max_left _ _
    exact (neg_le_neg hl).trans ((neg_abs_le (l i)).trans (lo i h))
  · exact (hi i h).trans ((le_abs_self (u i)).trans (le_max_right _ _))

end Neo3.T5
end
