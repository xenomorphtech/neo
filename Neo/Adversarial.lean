/-
T7 — The independence hypothesis in T5 is *necessary*.

With the first hash replaced by the identity (`h = a`) and the oracle table `G` public, let
an adversary pick the mask as a function of the table:

    advChoice G = 1 if G 1 = 0 else 2,      advNonce d G = G (d ⊕ advChoice G).

For the honest uniform independent mask, T5 gives `Indep nonceVar secretVar`.  For this
adversarial mask, `Indep` fails already at width 2:

    P[advNonce = 0 ∧ d = 0] = 112/1024 = 7/64
    P[advNonce = 0]         = 256/1024 = 1/4,   P[d = 0] = 256/1024 = 1/4,
    and 7/64 ≠ 1/16.

All counts are evaluated by the kernel (`decide`).  This is the formal counterpart of
lensA's Theorem 9: an adversary choosing `a` after inspecting the table can make the nonce
dependent on the secret (the bias is of order 2^-|Word|, but it is not zero).
-/
import Neo.Rom

set_option maxRecDepth 8000

namespace Neo

/-- `P` evaluated with any decidable instance (the filtered set does not depend on it). -/
lemma P_with_inst {Ω : Type*} [Fintype Ω] (E : Ω → Prop) (inst : DecidablePred E) :
    P E = (@Finset.filter Ω E inst Finset.univ).card / Fintype.card Ω := by
  unfold P
  congr 1
  refine congrArg (fun s : Finset Ω => ((s.card : ℕ) : ℚ)) ?_
  exact (@Finset.filter_congr_decidable Ω Finset.univ E inst (Classical.decPred E)).symm

/-- Adversarial mask selection: test the public table at `1`, pick `a₀ = 1` if the cell is 0
else `a₁ = 2`. -/
def advChoice (G : Table 2) : Word 2 := if G 1 = 0 then 1 else 2

/-- The nonce under the adversarial mask (first hash = identity), width 2. -/
def advNonce (d : Word 2) (G : Table 2) : Word 2 := G (mask d (advChoice G))

/-- Computable decidability instances for the events below (so `decide` can evaluate). -/
def instNonce : DecidablePred (fun p : Word 2 × Table 2 => advNonce p.1 p.2 = 0) :=
  fun p => BitVec.decEq _ _
def instAnd : DecidablePred (fun p : Word 2 × Table 2 => advNonce p.1 p.2 = 0 ∧ p.1 = 0) :=
  fun p => @instDecidableAnd _ _ (BitVec.decEq _ _) (BitVec.decEq _ _)
def instSecret : DecidablePred (fun p : Word 2 × Table 2 => p.1 = (0 : Word 2)) :=
  fun p => BitVec.decEq _ _

/-- Size of the sample space `secret × table` at width 2. -/
lemma card_keyspace2 : Fintype.card (Word 2 × Table 2) = 1024 := by decide

/-- `#(advNonce = 0 ∧ d = 0) = 112` (7/16 of the 256 tables). -/
lemma count_and : (@Finset.filter (Word 2 × Table 2)
    (fun p : Word 2 × Table 2 => advNonce p.1 p.2 = 0 ∧ p.1 = 0) instAnd Finset.univ).card = 112 := by
  decide

/-- `#(advNonce = 0) = 256`. -/
lemma count_nonce : (@Finset.filter (Word 2 × Table 2)
    (fun p : Word 2 × Table 2 => advNonce p.1 p.2 = 0) instNonce Finset.univ).card = 256 := by
  decide

/-- `#(d = 0) = 256`. -/
lemma count_secret : (@Finset.filter (Word 2 × Table 2)
    (fun p : Word 2 × Table 2 => p.1 = (0 : Word 2)) instSecret Finset.univ).card = 256 := by
  decide

/-- **T7.** The adversarial mask makes the nonce dependent on the secret. -/
theorem adversarial_mask_breaks_independence :
    ¬ Indep (fun p : Word 2 × Table 2 => advNonce p.1 p.2) Prod.fst := by
  intro h
  have h00 : P (fun p : Word 2 × Table 2 => advNonce p.1 p.2 = 0 ∧ p.1 = 0)
      = P (fun p : Word 2 × Table 2 => advNonce p.1 p.2 = 0)
        * P (fun p : Word 2 × Table 2 => p.1 = (0 : Word 2)) := h 0 0
  rw [P_with_inst _ instAnd, P_with_inst _ instNonce, P_with_inst _ instSecret,
    count_and, count_nonce, count_secret, card_keyspace2] at h00
  norm_num at h00

end Neo
