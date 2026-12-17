import Neo.Geometry
import Lean.Elab.Command

/-! Emit the declaring module and public theorem name for each export root.
Lean can generate a congruence lemma in the namespace of a dependency. -/

open Lean
run_cmd do
  let env ← getEnv
  for name in env.header.moduleNames, data in env.header.moduleData do
    if !(`Neo.Geometry).isPrefixOf name then continue
    for info in data.constants do
      if info.isTheorem && !info.name.isInternal && !isPrivateName info.name then
        IO.println s!"{name}\t{info.name}"
