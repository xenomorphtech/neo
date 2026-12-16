import MaskedOracle

open MaskedOracle

def main : IO Unit := do
  IO.println s!"n = {exampleModulus}"
  IO.println s!"TV = {tvFormula exampleModulus}"
