# Neo research wiki

Open the [published wiki](https://xenomorphtech.github.io/neo/wiki/) or open [index.html](index.html) in a browser from this checkout. The search engine, index, reader, fonts and equation renderer are local. There is no server or build step for reading. Keep the wiki inside the repository so that links to original files and figures work.

## Find a result

| Start with | What to do |
| --- | --- |
| [Research map](index.html#/map) | Select a direction or a dot to inspect its sources. Zoom, drag to pan, and choose **Fit map** to reset. |
| [Topic tree](index.html#/tree) | Expand a direction and its subtopics, or open a branch to search just that part of the library. The [session archive](index.html#/archive) has a separate tree. |
| [Search](index.html#/search) | Press `/`, `Ctrl K` or `⌘ K`. Type to filter, then press Enter to focus the first match. `?` opens the query guide. |
| [Coverage](index.html#/coverage) | Expand the rows, follow a count into the exact result set, or select a review queue. Save a baseline before the next build. |
| [Questions](index.html#/questions) | Filter by subject or state and follow the sources, including specific sections. |
| [Saved](index.html#/saved) | Bookmark a question, file or topic. Bookmarks, theme and baseline stay in the current browser when local storage is available. |

For a worked example, open [the random erasures study](index.html#/read?id=geometry/38-erased-records.md&at=evidence). Follow `random_erasure_score` to its Lean declaration. The citation count on that line takes you back to the articles naming it. From **Connections**, choose **Find a path**. The [example path to Fourier reconstruction](index.html#/links?id=geometry/38-erased-records.md&to=FINITE_SPECTRUM.md) uses a recorded editorial connection. Turn on **Source links only** to exclude editorial and question links.

The map uses one dot per file in its displayed groups. When several relationships connect the same pair, the map draws one curve. The graph retains the directed relationships individually. Dotted curves denote editorial connections. Positions group topics and convey no numerical measure of similarity. Branch-level guides, the inbox and archived sessions may be outside a particular map. Use the tree or file search for complete inventories.

## Search both in the browser and the terminal

All terms are required. Double quotes keep a phrase together. A leading minus excludes a term or filter. Use `|` for alternatives within a filter. Matching folds case, accents and punctuation and splits common forms of Lean and file names. Ranking favors exact declarations, titles, paths and headings over body text. Topic tags are inherited by descendants.

| Query | Matches |
| --- | --- |
| `in:geometry "affine span" -mixed` | An exact phrase in finite geometry with a term excluded |
| `in:erasure kind:note has:both` | Notes in a particular topic citing a Lean file and a script |
| `kind:lean symbol:minimum_distance` | Lean files containing a matching declaration, with the source line |
| `cites:random_erasure_score` | Articles naming a particular declaration. A qualified name narrows the lookup |
| `kind:note has:lean missing:symbol` | Notes citing modules without a resolved inline declaration |
| `kind:script\|data path:finite-spectrum` | Two kinds of file beneath a matching path |
| `tag:"measurement design"` | A tag on a record or one of its topics |
| `from:geometry/38-erased-records.md` | Destinations of outgoing relationships |
| `to:Neo/Geometry/ErasedRecords.lean` | Sources of incoming relationships |
| `state:open` | Open questions. Other states are `proposed`, `active`, `answered` and `deferred` |
| `is:unreferenced` | Scripts and Lean modules with no direct document reference |
| `is:unassigned` | New sources in the inbox |
| `is:unfiled` | Studies filed at the direction level that still need a subtopic |
| `is:archive kind:report` | Reports from the session archive |
| `is:saved` | Browser bookmarks |

`kind:file` selects all physical sources. `kind:document` includes `note`, `guide`, `plan` and `report`. Other kinds include `topic`, `question`, `lean`, `script`, `record`, `data`, `reference` and `figure`. `kind:theorem` selects files containing theorem or lemma declarations. `in:` accepts a topic ID or a quoted topic title. The archive is opt-in through a filter, the archive tree or the **Include archive** checkbox.

The terminal uses the same query engine and displays the first 30 results. Use a modern version of Node.js. Shell quotes preserve spaces, pipes and inner phrase quotes.

```sh
node wiki/search.js 'in:geometry "affine span"'
node wiki/search.js 'cites:random_erasure_score'
node wiki/search.js --archive 'kind:guide'
```

## Update the index

From the repository root, use Python 3.10 or later with [the build dependency](requirements.txt) installed in your preferred environment.

```sh
python3 -m pip install -r wiki/requirements.txt
python3 wiki/build.py --diff
python3 wiki/build.py
python3 wiki/build.py --check --strict
```

* `--diff` previews added, changed and removed nodes, relationship totals, topic counts, evidence changes and question transitions. It leaves the previous snapshot in place.
* A normal build regenerates the three data files and leaves byte-identical outputs untouched. Refresh the browser after rebuilding.
* `--check` writes nothing and exits with status 1 when a generated file is stale or missing. `--strict` additionally fails for broken checked references. Use both flags for a read-only check.
* A build retries when sources change while it is reading. Research programs and Lean files are treated as input data. The indexer does not run them.

**Compare two points in time.** Before adding work, use **Coverage → Save baseline**, or download `coverage.json` to keep a portable snapshot. After rebuilding, open Coverage again or use **Compare JSON** to load that older file locally. The comparison tracks additions, removals, the first or last reference of each kind, and question status changes. Opening Coverage in a particular topic scopes the comparison. A move between topics counts as leaving one topic and entering another. Renaming a file changes its ID. A baseline stored under `file://` may be unavailable in another browser, checkout or HTTP origin.

For optional HTTP access, serve the repository root on loopback. Open `http://127.0.0.1:8000/wiki/` and stop the server with Ctrl C when done.

```sh
python3 -m http.server --bind 127.0.0.1 8000
```

GitHub requires **Check wiki index** on pull requests to `master`. Regenerate and commit `wiki/data.js`, `wiki/index.json` and `wiki/coverage.json` with any changes to their inputs. GitHub Pages publishes successful builds of `master` at `/neo/wiki/`.

## Add a study, topic or question

1. Write a Markdown file in its normal research directory, or under `wiki/notes/`. Give it a level-one heading. Link to related papers, supporting Lean modules, scripts or data using normal relative links. Headings create section targets. Inline `$...$` and display `$$...$$` math use KaTeX.
2. Check the proposed classification with `--diff`. A matched new study inherits its direction. Use [catalog.json](catalog.json) to set durable topic rules. An optional metadata header at the top of a note overrides defaults.
3. Add specific unresolved questions and subsequent answers to [questions.json](questions.json). Rebuild and check the resulting graph.

An example file at `wiki/notes/weighted-erasures.md` could begin as follows.

````md
<!-- neo-wiki {"topic":"erasure","kind":"note","tags":["weighted sampling"],"summary":"A question about nonuniform missing labels."} -->
# Weighted erasures

See [the uniform model](../../geometry/38-erased-records.md#evidence)
and the [original module](../../Neo/Geometry/ErasedRecords.lean).
The declaration `random_erasure_score` gives the reference case.
````

The metadata fields `topic`, `kind`, `title`, `summary` and `tags` are optional. Kinds for Markdown are `note`, `guide`, `report` and `plan`. Use a plan while drafting an investigation to keep it outside the study denominator.

**Catalog rules.** Topic IDs are global, stable lowercase keys using letters, digits, hyphens and underscores. A direction or nested topic has an `id`, `title` and optional `summary`, `tags`, `entry`, `files` and `topics`. A `files` glob matches a repository-relative path, with `*` spanning directories. A `chapters` pair selects an inclusive range of numbered `geometry/` chapters. A `papers` list selects ordered file stems from `theory/`. Explicit note metadata and paper assignments take priority over patterns. Deeper patterns take priority, then catalog order breaks ties. A file has one primary home. Use the catalog’s `related` triples for additional links across subjects, with a short reason. Use `anchors` to redirect a renamed heading without changing an existing source link.

**Question register.** Add an object to the existing array. Each question needs a unique `id`, a valid `topic`, a `state`, a `title`, a `summary` and a nonempty `sources` list of repository paths, optionally followed by a section fragment. Preserve the ID when updating its status. `open` indicates a question recorded in the research, `proposed` marks an editorial suggestion, and `answered` should point to the answer. The register is curated, so counts describe the registered questions.

```json
{
  "id": "weighted-erasure-example",
  "topic": "erasure",
  "state": "proposed",
  "title": "How does the weighting change the observed record count?",
  "summary": "Specify a weighting and compare it with the uniform model.",
  "sources": ["geometry/38-erased-records.md#evidence"]
}
```

## Scope and coverage

The inventory reads supported source, report, record, data, figure and reference extensions listed in [build.py](build.py). Git supplies tracked and non-ignored untracked files. Outside a Git checkout the builder walks the directory tree, so additional locally ignored logs can appear. Hidden files, symlinks, dependency caches, toolchain metadata, raw signature outputs and the fresh replication array are excluded. Files inside `wiki/` are excluded except `wiki/notes/`. The generated bundle contains local material. Keep it with the checkout.

* Mathematical articles have full-text search and rendered prose. The reader embeds mathematical Lean source and indexes named declarations. It uses a lightweight source parser that can miss unusual syntax. It is independent of Lean elaboration.
* Protocol studies and historical sessions are catalog records with paths, titles, headings and references. Scripts, datasets, logs and other artifacts have record pages linking to the originals. These bodies are outside prose search.
* The checked reference set covers local links from rendered articles, their headings, explicit line links into embedded Lean files, configured entries and papers, question sources, editorial links and active local `Neo` imports. Historical repositories can have independent module roots or incomplete supporting files. External URLs, free-text mentions and historical cross-references are outside the strict reference check.
* Coverage counts distinct **study notes**. A Lean or script reference can come from a local link, an inline path, or an explicit association in the geometry or theory results ledger. The topic grouping may use filename or citation matches for companion files. Grouping alone adds no evidence. A script linked only from a guide does not count for each chapter.
* `has:both` requires both evidence types. `missing:both` finds an incomplete pair. `missing:either` finds notes with neither type. `has:symbol` requires an inline code name that resolves uniquely inside a cited Lean file. Repeated mentions count once per article and declaration.
* These measures quantify **traceability**. The existence of a reference establishes neither that a theorem proves the entire claim nor that an experiment has passed. Read the paper’s verification scope and use the original project checks to verify results.

## Data and tests

[index.json](index.json) is the machine-readable graph. `schema` versions its format, `revision` identifies the graph contents, and `issues` lists checked references that could not be resolved. Each `nodes` entry has a unique `id`. The root is `@all`, topics use `@id`, questions use `?id`, and file IDs are repository-relative paths. `parent` defines the tree, `branch` identifies the enclosing direction, and `digest` is a truncated content hash. Headings and declarations carry source lines. Article `citations` include the target path, declaration, source section and both line numbers. A declaration’s `citedBy` lists referring articles.

Each `edges` entry has `source`, `target` and `type`. `contains` records tree membership. `link`, `mention`, `ledger` and `import` come from the sources. `related` stores an editorial reason. `source` connects a registered question to the material behind it. Identical directed links of one type share a single edge with the first recorded location. Path finding can traverse references in either direction. It excludes tree edges, overview guides by default and archived intermediates unless an endpoint is archived.

[coverage.json](coverage.json) groups counts, note IDs, missing references, question states and review queues by topic. `data.js` bundles these two datasets and the rendered pages so the browser can run from a local file. Edit the sources and the two input JSON files, then rebuild. Generated output has no wall-clock timestamps.

```sh
python3 -B -m unittest discover -s wiki/tests
node --test wiki/tests/search.test.js
python3 wiki/build.py --check --strict
```

The optional browser test requires Playwright for Python and Chromium. It opens the local file and a temporary loopback HTTP server, blocks outside network requests, exercises navigation, checks article rendering, and measures layouts at phone, tablet and desktop widths.

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
python3 -B wiki/tests/browser.py
```

For a shorter navigation check with additional Playwright engines, install the corresponding browser and run `python3 -B wiki/tests/browser.py --engine firefox --quick` or `python3 -B wiki/tests/browser.py --engine webkit --quick`.

The reader includes local copies of [KaTeX 0.16.22](vendor/katex/LICENSE) under MIT with WOFF2 fonts, [Inter](vendor/inter/LICENSE) and [Source Serif 4](vendor/source-serif-4/LICENSE) Latin variable fonts under the SIL Open Font License. The text fonts come from the Fontsource variable packages at version 5.2.5.
