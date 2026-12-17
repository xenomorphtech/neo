"""Rebuild and audit the standalone geometry library from any working directory."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parent.parent


def run(*args, **kwargs):
    return subprocess.run(args, cwd=ROOT, check=True, text=True, **kwargs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", action="store_true",
                        help="Check a portable theorem export using Lean4Lean and leanchecker-paranoid.")
    parser.add_argument("--fresh", action="store_true",
                        help="Replay the full import environment into an empty Lean kernel.")
    args = parser.parse_args()
    run("lake", "build", "Neo.Geometry")
    run("lake", "env", "lean", "geometry/Audit.lean")
    sources = sorted((ROOT / "Neo/Geometry").glob("*.lean"))
    theorem = re.compile(r"^(?:private )?(?:@\[simp\] )?theorem\s+", re.MULTILINE)
    count = sum(len(theorem.findall(src.read_text())) for src in sources)
    print(f"{len(sources)} study modules, {count} source theorem declarations", flush=True)
    env = dict(os.environ)
    env.setdefault("LEAN_NUM_THREADS", "2")
    run("lake", "env", "leanchecker", "-v", "Neo.Geometry", env=env)
    run(sys.executable, "geometry/crosscheck.py")
    run(sys.executable, "-B", "geometry/question_checks.py")
    run(sys.executable, "-B", "geometry/learning_checks.py")
    run(sys.executable, "-B", "geometry/affine_checks.py")
    if args.export:
        rows = run("lake", "env", "lean", "geometry/ExportNames.lean",
                   stdout=subprocess.PIPE).stdout.splitlines()
        # Generated congruence lemmas can live outside the project's namespace.
        modules = {"Neo.Geometry"} | {f"Neo.Geometry.{src.stem}" for src in sources}
        names = []
        for row in rows:
            module, _, name = row.partition("\t")
            if module not in modules or not name or "\t" in name:
                raise ValueError(f"Unexpected theorem export record {row!r}")
            names.append(name)
        if not names:
            raise ValueError("Expected public theorem names from ExportNames.lean")
        # Two imports can generate the very same equation lemma independently.
        # The merged environment resolves each name once.
        names = sorted(set(names))
        with tempfile.TemporaryDirectory(prefix="geometry-export-") as folder:
            proof_file = Path(folder) / "theorems.ndjson"
            print(f"Exporting {len(names)} public theorems including generated lemmas", flush=True)
            with proof_file.open("w") as out:
                run("lake", "env", "leanexport", "Neo.Geometry", "--", *names, stdout=out)
            run("lake", "env", "lean4lean", "--import", proof_file)
            run("lake", "env", "leanchecker-paranoid", "--from-export", proof_file)
    if args.fresh:
        run("lake", "env", "leanchecker", "--fresh", "-v", "Neo.Geometry", env=env)
    print("All requested checks passed.")


if __name__ == "__main__":
    main()
