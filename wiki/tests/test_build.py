"""Exercise the indexer in a temporary corpus without changing the real notes."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build


class IndexTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.catalog = {
            "directions": [
                {"id": "geometry", "title": "Geometry", "files": ["geometry/*", "Neo/Geometry/*"],
                 "entry": "geometry/README.md",
                 "topics": [{"id": "labels", "title": "Labelling", "chapters": [1, 9]}]},
                {"id": "theory", "title": "Theory", "files": ["theory/*"],
                 "topics": [{"id": "bounds", "title": "Bounds", "papers": ["BOUND"]}]},
                {"id": "archive", "title": "Archive", "catalogOnly": True,
                 "files": ["archive/*"], "collections": "archive/old"},
                {"id": "inbox", "title": "Unassigned"}
            ],
            "anchors": {"geometry/01-first.md#old": "result-1"},
            "related": [["theory/BOUND.md", "geometry/01-first.md", "A shared question."]]
        }
        self.questions = [{
            "id": "one", "topic": "labels", "title": "What is the rate?", "state": "open",
            "summary": "An explicit question.", "sources": ["geometry/01-first.md#result-1"]
        }]
        self.config()
        self.put("geometry/README.md", "# Contents\n\n[First note](01-first.md#old)\n")
        self.put("geometry/01-first.md", """<!-- neo-wiki {"tags":["finite"]} -->

# First

## Result

A line of prose
and [one proof](../Neo/Geometry/One.lean#L5) for $x_1$.

## Result

| Test | Purpose |
|---|---|
| [check](check.py) | testing |

Also `Neo/Geometry/One.lean` and `check.py`.
""")
        self.put("geometry/check.py", "raise RuntimeError('this file must never run')\n")
        self.put("Neo/Geometry/One.lean",
                 "import Neo.Geometry.Other\nnamespace Neo\nsection\n/- theorem bogus -/\n"
                 "@[simp] theorem real_one : True := by trivial\nend\nend Neo\n")
        self.put("Neo/Geometry/Other.lean", "def another := 1\n")
        self.put("theory/README.md", """# Theory

| Paper | Result | Scope |
|---|---|---|
| [Bound](BOUND.md) | One unit. | [Lean part](../Neo/Bound.lean) |
""")
        self.put("theory/BOUND.md", '<!-- neo-wiki {"summary":"A custom summary."} -->\n# Bound\n')
        self.put("Neo/Bound.lean", "theorem bound : True := by trivial\n")
        self.put("archive/old/jan/REPORT.md", "# January\n\nHistorical body.\n\n## Evidence\n")

    def put(self, path, contents):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(contents, encoding="utf-8")
        return file

    def config(self):
        self.put("wiki/catalog.json", json.dumps(self.catalog))
        self.put("wiki/questions.json", json.dumps(self.questions))

    def index(self):
        batch = build.Index(self.root)
        graph, rows, pages = batch.build()
        return batch, graph, rows, pages

    def generate(self, **options):
        out = io.StringIO()
        with redirect_stdout(out):
            result = build.run(self.root, **options)
        return result, out.getvalue()

    def test_topics_provenance_and_deduplication(self):
        batch, graph, rows, pages = self.index()
        self.assertFalse(graph["issues"])
        note, code = "geometry/01-first.md", "Neo/Geometry/One.lean"
        self.assertEqual(batch.nodes[note]["headings"][0]["line"], 3)
        self.assertEqual(batch.nodes[note]["tags"], ["finite"])
        self.assertEqual(batch.nodes[code]["parent"], "@labels")
        self.assertEqual(batch.nodes["Neo/Bound.lean"]["parent"], "@bounds")
        self.assertEqual(batch.nodes["archive/old/jan/REPORT.md"]["parent"], "@session-jan")
        self.assertNotIn("archive/old/jan/REPORT.md", pages)
        self.assertIn('id="sec-result-1"', pages[note]["html"])
        self.assertIn("at=result-1", pages["geometry/README.md"]["html"])
        self.assertIn('class="latex"', pages[note]["html"])
        self.assertNotIn("neo-wiki", pages[note]["html"])
        self.assertEqual(batch.edges[note, code, "link"]["line"], 8)
        self.assertEqual(batch.edges[note, code, "link"]["anchor"], "L5")
        self.assertEqual(batch.edges[note, "geometry/check.py", "link"]["line"], 14)
        self.assertEqual(batch.edges[note, "geometry/check.py", "link"]["section"], "result-1")
        self.assertEqual(batch.edges[code, "Neo/Geometry/Other.lean", "import"]["line"], 1)
        self.assertEqual(batch.nodes[code]["symbols"], [{"kind": "theorem", "name": "Neo.real_one", "line": 5}])
        self.assertEqual(batch.nodes["theory/BOUND.md"]["summary"], "A custom summary.")
        self.assertEqual(batch.edges["theory/BOUND.md", "Neo/Bound.lean", "ledger"]["via"], "theory/README.md")
        self.assertEqual(rows["@all"]["notes"], 2)
        self.assertEqual(rows["@all"]["leanLinked"], 2)
        self.assertEqual(rows["@all"]["both"], 1)
        self.assertEqual(rows["@all"]["unreferenced"], ["Neo/Geometry/Other.lean"])
        self.assertEqual(rows["@labels"]["questionStates"], {"?one": "open"})
        self.assertEqual(rows["@theory"]["missing"]["script"], ["theory/BOUND.md"])
        self.assertEqual(rows["@all"]["theorems"], 2)
        self.assertEqual(rows["@archive"]["notes"], 0)
        self.assertEqual(rows["@inbox"]["files"], 0)

    def test_new_notes_and_exclusions(self):
        self.put("wiki/notes/idea.md", '<!-- neo-wiki {"topic":"labels","kind":"plan"} -->\n# Idea\n')
        self.put("elsewhere/new.md", "# New note")
        for path in ["wiki/README.md", "wiki/data.js", "wiki/tests/foo.py", ".lake/tmp.lean",
                     ".venv/library.py", "experiments/results/sigs/run.json", ".private.md",
                     "lake-manifest.json", "foo/__pycache__/data.json"]:
            self.put(path, "ignored")
        (self.root / "alias.md").symlink_to(self.root / "elsewhere/new.md")
        batch, _, rows, _ = self.index()
        self.assertEqual(rows["@inbox"]["noteIds"], ["elsewhere/new.md"])
        self.assertEqual(rows["@labels"]["byKind"]["plan"], 1)
        self.assertEqual(rows["@all"]["files"], 11)
        self.assertNotIn("alias.md", batch.paths)
        self.assertEqual(batch.nodes["wiki/notes/idea.md"]["parent"], "@labels")

    def test_unique_symbol_matches_only_inside_cited_modules(self):
        self.put("Neo/Geometry/Other.lean", "namespace Second\ntheorem real_one : True := by trivial\n")
        self.put("geometry/02-next.md", "# Second\n\n[One](../Neo/Geometry/One.lean) "
                 "[Other](../Neo/Geometry/Other.lean)\n\n`real_one` "
                 "`Second.real_one` [`Neo.real_one`](01-first.md)\n")
        batch, _, rows, _ = self.index()
        ref = batch.nodes["geometry/02-next.md"]["citations"]
        self.assertEqual([c["name"] for c in ref], ["Second.real_one"])
        self.assertEqual(rows["@labels"]["symbolLinked"], 1)
        self.assertEqual(ref[0]["sourceLine"], 5)
        self.assertEqual(batch.nodes[ref[0]["target"]]["symbols"][0]["citedBy"], ["geometry/02-next.md"])

    def test_git_sources_include_untracked_and_respect_ignored(self):
        def git(*args):
            subprocess.run(["git", *args], check=True, cwd=self.root, capture_output=True)
        git("init", "-q")
        git("add", "geometry/01-first.md")
        self.put(".gitignore", "hidden/\n")
        self.put("hidden/record.md", "ignore")
        self.put("not-yet-tracked.md", "visible")
        paths = set(build.sources(self.root))
        self.assertIn("geometry/01-first.md", paths)
        self.assertIn("not-yet-tracked.md", paths)
        self.assertNotIn("hidden/record.md", paths)

    def test_nested_directions_and_review_queue(self):
        self.catalog["directions"].append({
            "id": "signals", "title": "Signals", "files": ["signals/*"],
            "topics": [{"id": "bands", "title": "Bands", "files": ["signals/bands/*"],
                        "topics": [{"id": "windows", "title": "Windows",
                                    "files": ["signals/bands/windows/*"]}]}]
        })
        self.config()
        self.put("signals/bands/windows/test.md", "# Windows\n")
        self.put("signals/bands/test.md", "# Bands\n")
        self.put("signals/first.md", "# First\n")
        self.put("signals/general.md", '<!-- neo-wiki {"topic":"signals"} -->\n# General\n')
        batch, _, rows, _ = self.index()
        self.assertEqual(rows["@signals"]["notes"], 4)
        self.assertEqual(rows["@bands"]["notes"], 2)
        self.assertEqual(rows["@windows"]["notes"], 1)
        self.assertEqual(rows["@all"]["needsTopic"], ["signals/first.md"])
        self.assertEqual(batch.nodes["signals/bands/windows/test.md"]["branch"], "@signals")

    def test_literal_markup_and_local_only_images(self):
        self.put("geometry/02-markup.md",
                 "# Rendering\n\n<script>alert(1)</script>\n\n"
                 "![Remote](https://example.org/1.jpg)\n\n[Offsite](https://example.org/)\n\n"
                 "[Bad](javascript:alert(1))\n\n[Escape](../../../etc/passwd)\n")
        _, graph, _, pages = self.index()
        html = pages["geometry/02-markup.md"]["html"]
        self.assertIn("&lt;script&gt;", html)
        self.assertIn('rel="noreferrer noopener"', html)
        self.assertNotIn('<img', html)
        self.assertNotIn('href="javascript:', html)
        self.assertEqual([i["target"] for i in graph["issues"]], ["../../../etc/passwd"])

    def test_wrapped_mention_and_lean_line_validation(self):
        self.put("geometry/02-next.md", "# Appendix\n\nA `wrapped\nspan` before `check.py`.\n\n"
                 "[Proof](../Neo/Geometry/One.lean#L999)\n")
        batch, graph, _, _ = self.index()
        self.assertEqual(batch.edges["geometry/02-next.md", "geometry/check.py", "mention"]["line"], 4)
        self.assertEqual([i["reason"] for i in graph["issues"]], ["Missing Lean line"])

    def test_invalid_config_and_unresolved_references(self):
        self.put("geometry/02-next.md", "[Link](missing.md)\n[Other](01-first.md#missing)\n")
        self.put("Neo/Geometry/Other.lean", "import Neo.Unknown\n")
        self.questions[0]["sources"].append("missing.md")
        self.catalog["related"].append(["missing.md", "theory/BOUND.md", "stale"])
        self.catalog["anchors"]["geometry/01-first.md#unused"] = "deleted"
        self.config()
        batch, graph, _, _ = self.index()
        self.assertEqual({i["reason"] for i in graph["issues"]}, {
            "Unresolved reference", "Missing section", "Missing Lean import",
            "Missing question source", "Missing editorial link"})
        self.assertTrue(batch.current())
        self.assertEqual(self.generate(check=True, strict=True)[0], 1)
        self.questions[0]["state"] = "invalid"
        self.config()
        with self.assertRaisesRegex(ValueError, "Invalid question state"):
            self.index()
        self.questions[0]["state"] = "open"
        self.catalog["directions"].append({"id": "geometry", "title": "Duplicate"})
        self.config()
        with self.assertRaisesRegex(ValueError, "Duplicate topic"):
            self.index()

    def test_header_validation(self):
        for info in ({"topic": "missing"}, {"kind": "executable"}, {"tags": "bad"}, {"field": 1}):
            with self.subTest(info=info), self.assertRaises(ValueError):
                self.put("geometry/02-next.md", f"<!-- neo-wiki {json.dumps(info)} -->\n# Heading")
                self.index()

    def test_preview_freshness_and_repeatability(self):
        self.assertEqual(self.generate(check=True)[0], 1)
        self.assertFalse((self.root / "wiki/index.json").exists())
        self.assertEqual(self.generate(strict=True)[0], 0)
        old = (self.root / "wiki/index.json").read_bytes()
        self.assertEqual(self.generate(check=True, strict=True)[0], 0)
        batch, *_ = self.index()
        self.put("geometry/01-first.md", "# First\n\n## Result\n\n## Result\n")
        self.put("geometry/02-second.md", "# Second\n")
        self.questions[0]["state"] = "answered"
        self.config()
        self.assertFalse(batch.current())
        status, message = self.generate(diff=True)
        self.assertEqual(status, 0)
        self.assertIn("geometry/02-second.md", message)
        self.assertIn("Lost lean reference · geometry/01-first.md", message)
        self.assertIn("Question ?one · open → answered", message)
        self.assertEqual(old, (self.root / "wiki/index.json").read_bytes())
        self.assertEqual(self.generate(check=True)[0], 1)
        self.assertEqual(self.generate(strict=True)[0], 0)
        self.assertNotEqual(old, (self.root / "wiki/index.json").read_bytes())
        self.assertEqual(self.generate(check=True, strict=True)[0], 0)

    def test_concurrent_changes_retry_or_leave_snapshot_untouched(self):
        with patch.object(build.Index, "current", side_effect=[False, True]):
            self.assertEqual(self.generate()[0], 0)
        snapshot = (self.root / "wiki/data.js").read_bytes()
        self.put("geometry/02-next.md", "# Second\n")
        with patch.object(build.Index, "current", return_value=False):
            with self.assertRaisesRegex(SystemExit, "No output written"):
                self.generate()
        self.assertEqual(snapshot, (self.root / "wiki/data.js").read_bytes())

    def test_lexical_lean_scope_and_comments(self):
        syms, imports = build.lean_index("""import Mathlib Neo.Model
/- Outer /- nested -/
theorem fictitious : False := by sorry
-/
namespace Example
section
private lemma test₁ : True := by trivial -- theorem comment
end
def message := "theorem pretend /-"
@[simp] theorem _root_.Example2.ok : True := by trivial
end Example
""")
        self.assertEqual([(s["name"], s["line"]) for s in syms],
                         [("Example.test₁", 7), ("Example.message", 9), ("Example2.ok", 10)])
        self.assertEqual(imports, [("Neo.Model", 1)])


if __name__ == "__main__":
    unittest.main()
