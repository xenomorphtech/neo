import Neo.Geometry
import Lean.Util.CollectAxioms
import Lean.Elab.Command

/-!
Run from the repository root after building Neo.Geometry. Verify module coverage
and check every imported geometry declaration, including generated lemmas.
-/

open Lean
set_option maxHeartbeats 4000000 in
run_cmd do
  let env ← getEnv
  let allowed := #[`propext, `Classical.choice, `Quot.sound]
  let mut checked : Nat := 0
  for entry in (← System.FilePath.readDir "Neo/Geometry") do
    if entry.path.extension != some "lean" then continue
    let moduleName := Name.str `Neo.Geometry entry.path.fileStem.get!
    if (env.getModuleIdx? moduleName).isNone then
      throwError "{moduleName} is missing from the library import graph"
  for name in env.header.moduleNames, data in env.header.moduleData do
    if !(`Neo.Geometry).isPrefixOf name then continue
    for info in data.constants do
      let n := info.name
      let deps ← collectAxioms n
      for ax in deps do
        unless allowed.contains ax do
          throwError "{n} depends on {ax}"
      checked := checked + 1
    logInfo m!"{name} passed ({data.constants.size} declarations)"
  if checked == 0 then throwError "No geometry declarations were checked"
  logInfo m!"Verified {checked} declarations including compiler-generated ones. Allowed axioms {allowed}"
