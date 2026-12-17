-- Standalone finite witness. Run with lean research/prism/Witness.lean
import Std

namespace Prism
abbrev Label := Fin 4
abbrev Goal := Label × Label
inductive Request where
  | direct | fan | beam
  deriving DecidableEq

def reply (g : Goal) : Request → Option Label
  | .direct => none
  | .fan => some g.1
  | .beam => some g.2

theorem refusal (g : Goal) : reply g .direct = none := rfl

def submit (a b : Option Label) : Option Goal := do
  return (← a, ← b)

theorem joint (g : Goal) :
    submit (reply g .fan) (reply g .beam) = some g := rfl

-- A deterministic decoder seeing one fixed channel cannot be exact on all goals.
-- Repeated identical observations can be folded into the decoder.
theorem one_channel (d : Option Label → Goal) (q : Request) :
    ¬ ∀ g : Goal, d (reply g q) = g := by
  intro h
  cases q with
  | direct | fan =>
    have a := h (0,0)
    have b := h (0,1)
    exact (by decide : ((0,0) : Goal) ≠ (0,1)) (a.symm.trans b)
  | beam =>
    have a := h (0,0)
    have b := h (1,0)
    exact (by decide : ((0,0) : Goal) ≠ (1,0)) (a.symm.trans b)

end Prism
