#!/usr/bin/env python3
"""Index the local research corpus. Never import or run the material being indexed."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fnmatch import fnmatchcase
from hashlib import sha256
from html import escape
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import subprocess
import sys
import tempfile
from urllib.parse import quote, unquote, urlencode, urlsplit

try:
    from markdown_it import MarkdownIt
except ImportError:
    sys.exit("Install the build dependencies with python3 -m pip install -r wiki/requirements.txt")

BASE = Path(__file__).resolve().parent.parent
SCHEMA = 1
IGNORED = {".git", ".lake", ".venv", "node_modules", "__pycache__", "venv",
           ".tox", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
EXCLUDED = ("experiments/results/sigs/*", "experiments/results/d2_replication_fresh.npz", "lake-manifest.json")
KINDS = {
    "note": "md markdown", "lean": "lean", "script": "py sh c cc cpp jl r ipynb rs",
    "data": "json jsonl csv tsv npz npy parquet gz zip bundle", "record": "log txt",
    "figure": "svg png jpg jpeg webp html", "reference": "bib mediawiki pdf tex rst"
}
EXTENSIONS = {"." + ext: kind for kind, exts in KINDS.items() for ext in exts.split()}
KEY = re.compile(r"[a-z0-9][a-z0-9_-]*")
FRONT = re.compile(r"^\s*<!--\s*neo-wiki\s+(\{.*?\})\s*-->\s*", re.S)
DECL = re.compile(
    r"^\s*(?:@\[[^\]]+\]\s*)*(?:(?:private|protected|noncomputable|partial|unsafe|public|opaque)\s+)*"
    r"(theorem|lemma|def|abbrev|class|structure|inductive|axiom|instance)\s+([\w.⁰-⁹'₀-₉ₐ-ₜ]+)"
)
IMPORT = re.compile(r"^\s*(?:(?:public|private|meta)\s+)*import\s+(.+)$")
PATH_REF = re.compile(
    r"(?<![\w/.~-])((?:\.{1,2}/|[\w.-]+/)*[\w.-]+\.(?:md|lean|py|csv|svg|txt|log|jsonl?|npz|cc|sh|html))"
    r"(?=$|[^\w/-])", re.I
)
LEDGERS = {"information-and-geometry.md", "theory/README.md"}
EVIDENCE = {"link", "mention", "ledger"}
READ_ONLY = {"guide", "report", "plan", "note"}
slug = lambda s: re.sub(r"[^\w -]", "", s.strip().lower()).replace(" ", "-")


def dumps(data, *, pretty=False):
    return json.dumps(data, ensure_ascii=False, sort_keys=True,
                      indent=2 if pretty else None, separators=None if pretty else (",", ":"))


def tag(value):
    return sha256(value).hexdigest()[:16]


def path_href(path):
    return "../" + quote(path, safe="/-_.~")


def route(path, fragment=""):
    fields = {"id": path}
    if fragment:
        fields["at"] = fragment
    return "#/read?" + urlencode(fields, safe="/")


def walk(root):
    """Git includes both tracked and untracked study files, respecting ignored outputs."""
    if (root / ".git").exists():
        out = subprocess.run(["git", "ls-files", "-co", "-z", "--exclude-standard"],
                             check=True, stdout=subprocess.PIPE, cwd=root)
        return sorted(os.fsdecode(p) for p in set(out.stdout.split(b"\0")) if p)
    names = []
    for here, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in IGNORED and not d.startswith(".")]
        names.extend(str((Path(here) / p).relative_to(root).as_posix()) for p in files)
    return sorted(names)


def sources(root):
    for path in walk(root):
        p = PurePosixPath(path)
        if path.startswith("wiki/") and not path.startswith("wiki/notes/"):
            continue
        if any(d in IGNORED or d.startswith(".") for d in p.parts):
            continue
        if p.suffix.lower() not in EXTENSIONS or any(fnmatchcase(path, g) for g in EXCLUDED):
            continue
        absolute = root / path
        if absolute.is_file() and absolute.resolve() == absolute:
            yield path


def strip_lean_comments(line, depth):
    """Skip nested comments and quoted strings while keeping source line numbers."""
    result, i, quoted = [], 0, False
    while i < len(line):
        pair = line[i:i + 2]
        if not quoted and pair == "/-":
            depth += 1
        elif depth and pair == "-/":
            depth -= 1
        elif depth:
            i += 1
            continue
        elif not quoted and pair == "--":
            break
        elif quoted and line[i] == "\\":
            i += 2
            continue
        else:
            if line[i] == '"':
                quoted = not quoted
            result.append(" " if quoted else line[i])
            i += 1
            continue
        result.append(" ")
        i += 2
    return "".join(result), depth


def lean_index(text):
    namespaces, symbols, imports, depth = [], [], [], 0
    for number, raw in enumerate(text.splitlines(), start=1):
        line, depth = strip_lean_comments(raw, depth)
        if m := IMPORT.match(line):
            imports.extend((name, number) for name in m[1].split() if name == "Neo" or name.startswith("Neo."))
        if m := re.match(r"^\s*(namespace|section)\b(?:\s+([\w.']+))?", line):
            namespaces.append(m[2] if m[1] == "namespace" else "")
        elif re.match(r"^\s*end(?:\s|$)", line) and namespaces:
            namespaces.pop()
        elif m := DECL.match(line):
            prefix = ".".join(n for n in namespaces if n)
            name = f"{prefix}.{m[2]}" if prefix else m[2]
            if "_root_." in name:
                name = name.split("_root_.")[-1]
            symbols.append({"name": name, "kind": m[1], "line": number})
    return symbols, imports


def inline_math(state, silent):
    start = state.pos
    if state.src[start] != "$":
        return False
    mark = "$$" if state.src.startswith("$$", start) else "$"
    pos = start + len(mark)
    end = state.src.find(mark, pos)
    while end >= 0 and state.src[end - 1] == "\\":
        end = state.src.find(mark, end + len(mark))
    if end <= pos or end + len(mark) > state.posMax:
        return False
    if mark == "$" and "\n" in state.src[pos:end]:
        return False
    if not silent:
        t = state.push("formula", "span", 0)
        t.content = state.src[pos:end].strip()
        t.markup = mark
    state.pos = end + len(mark)
    return True


def formula(tokens, idx, options, env):
    t = tokens[idx]
    style = "latex block-math" if t.markup == "$$" else "latex"
    return f'<span class="{style}">{escape(t.content)}</span>'


def markdown():
    md = MarkdownIt("commonmark", {"html": False, "maxNesting": 32}).enable(["table", "strikethrough"])
    md.inline.ruler.before("escape", "formula", inline_math)
    md.renderer.rules["formula"] = formula
    return md


def plain(t):
    if t.type != "inline":
        return t.content.strip()
    return "".join((" " if c.type in ("softbreak", "hardbreak") else c.content)
                   for c in t.children if c.type not in ("link_open", "link_close")).strip()


def ledger_text(text):
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    return re.sub(r"[*$" + chr(96) + r"]", "", text).strip()


def summarize(text, limit=245):
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0].rstrip(".,") + "…"


def stem_title(path):
    stem = PurePosixPath(path).stem
    return re.sub("[_-]+", " ", stem).capitalize()


def resolve(path, target, files, *, root_ok=False):
    """Prefer links relative to the note. Allow project-relative inline code references."""
    if target.startswith("/") or "\\" in target or "\0" in target:
        return None
    name = posixpath.normpath(posixpath.join(posixpath.dirname(path), target))
    if not target:
        return path
    for candidate in (name, target) if root_ok else (name,):
        if candidate in files:
            return candidate
        if candidate.rstrip("/") + "/README.md" in files:
            return candidate.rstrip("/") + "/README.md"
    return None


def match_patterns(path, topic):
    return path == topic.get("entry") or any(fnmatchcase(path, g) for g in topic.get("files", []))


def note_kind(path, guides):
    if path in guides or PurePosixPath(path).name.lower() in ("readme.md", "archive.md"):
        return "guide"
    if path == "desc.md" or path.lower().startswith("direction") or "PROMPT" in path or "/briefs/" in path:
        return "plan"
    if path.startswith(("archive/", "musig/", "experiments/")) or path == "REPORT.md":
        return "report"
    return "note"


def safe_id(text, where):
    if not isinstance(text, str) or not KEY.fullmatch(text):
        raise ValueError(f"Use a short lowercase identifier in {where}: {text!r}")
    return text


class Index:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.paths = set(sources(self.root))
        self.stamps = self.input_state(self.paths)
        self.config = json.loads((self.root / "wiki/catalog.json").read_text(encoding="utf-8"))
        self.questions = json.loads((self.root / "wiki/questions.json").read_text(encoding="utf-8"))
        self.md = markdown()
        self.nodes, self.edges, self.pages = {}, {}, {}
        self.topics, self.papers, self.ledger = {}, {}, {}
        self.inline_names = defaultdict(dict)
        self.pending, self.issues, self.custom_summaries = [], [], set()
        self.nodes["@all"] = {"kind": "root", "id": "@all", "title": "All research"}
        self.configure()

    def input_state(self, names):
        def stamp(path):
            info = (self.root / path).stat()
            return info.st_size, info.st_mtime_ns
        return {path: stamp(path) for path in (*names, "wiki/catalog.json", "wiki/questions.json")}

    def current(self):
        return self.stamps == self.input_state(sources(self.root))

    def issue(self, path, reason, target):
        self.issues.append({"source": path, "reason": reason, "target": target})

    def edge(self, source, target, rel, **meta):
        if source == target:
            return
        if source not in self.nodes or target not in self.nodes:
            raise ValueError(f"Missing endpoint for {source} -> {target}")
        key = source, target, rel
        self.edges.setdefault(key, {"source": source, "target": target, "type": rel, **meta})

    def add_topic(self, config, parent, order):
        uid = "@" + safe_id(config["id"], "catalog")
        if uid in self.nodes:
            raise ValueError(f"Duplicate topic {uid}")
        self.topics[uid] = config
        node = {k: config[k] for k in ("title", "entry", "tags", "summary", "catalogOnly")
                if k in config}
        node.update(id=uid, parent=parent, kind="topic", order=order,
                    branch=uid if parent == "@all" else self.nodes[parent]["branch"])
        if node.get("entry") and node["entry"] not in self.paths:
            self.issue(uid, "Missing entry", node.pop("entry"))
        self.nodes[uid] = node
        for n, stem in enumerate(config.get("papers", [])):
            paper = f"theory/{stem}.md"
            if paper in self.papers:
                raise ValueError(f"Two topics claim {paper}")
            if paper not in self.paths:
                self.issue(uid, "Missing study", paper)
            self.papers[paper] = (uid, n)
        return uid

    def configure(self):
        def add_nested(group, parent):
            for j, topic in enumerate(group.get("topics", [])):
                uid = self.add_topic(topic, parent, j)
                add_nested(topic, uid)

        for i, group in enumerate(self.config["directions"]):
            gid = self.add_topic(group, "@all", i)
            add_nested(group, gid)
            if "collections" in group:
                prefix = group["collections"].rstrip("/") + "/"
                names = sorted({p[len(prefix):].split("/")[0] for p in self.paths
                                if p.startswith(prefix) and "/" in p[len(prefix):]})
                for j, name in enumerate(names):
                    folder = prefix + name + "/"
                    key = re.sub("[^a-z0-9_-]+", "-", name.lower())
                    title = name.strip("_").replace("-", " ")
                    info = {"id": f"session-{key}", "title": title, "files": [folder + "*"]}
                    for file in ("REPORT.md", "README.md", "RESULTS.md", "CORRECTION.md"):
                        if folder + file in self.paths:
                            info["entry"] = folder + file
                            break
                    self.add_topic(info, gid, j)
        depths = {"@all": 0}
        for uid in self.topics:
            depths[uid] = depths[self.nodes[uid]["parent"]] + 1
        # Deeper rules specialize the folder or glob of their enclosing topic.
        self.rules = sorted(self.topics, key=lambda uid: -depths[uid])

    def locate(self, path):
        if path == "README.md":
            return "@all"
        if path in self.papers:
            return self.papers[path][0]
        chapter = re.match(r"geometry/(\d+)-", path)
        for uid in self.rules:
            topic = self.topics[uid]
            if match_patterns(path, topic):
                return uid
            if chapter and (interval := topic.get("chapters")):
                if interval[0] <= int(chapter[1]) <= interval[1]:
                    return uid
        return "@inbox"

    def create_files(self):
        for path in sorted(self.paths):
            file = self.root / path
            parent, info, explicit_topic = self.locate(path), {}, False
            kind = EXTENSIONS[file.suffix.lower()]
            if kind == "note":
                kind = note_kind(path, self.config.get("guides", []))
                with file.open(encoding="utf-8", errors="replace") as f:
                    start = f.read(16384)
                if start.lstrip().startswith("<!-- neo-wiki"):
                    header = FRONT.match(start)
                    if not header:
                        raise ValueError(f"Malformed neo-wiki header in {path}")
                    info = json.loads(header[1])
                    if not isinstance(info, dict) or set(info) - {"title", "summary", "tags", "topic", "kind"}:
                        raise ValueError(f"Check the neo-wiki header fields in {path}")
                    if "topic" in info:
                        explicit_topic = True
                        parent = "@" + safe_id(info.pop("topic"), path)
                        if parent not in self.topics:
                            raise ValueError(f"Unknown topic {parent} in {path}")
                    kind = info.pop("kind", kind)
                    if not isinstance(kind, str) or kind not in READ_ONLY or parent not in self.nodes:
                        raise ValueError(f"Unknown topic or note kind in {path}")
                    if not all(isinstance(info.get(k, ""), str) for k in ["title", "summary"]):
                        raise ValueError(f"Invalid title or summary in {path}")
                    if not isinstance(info.get("tags", []), list) or not all(
                            isinstance(k, str) for k in info.get("tags", [])):
                        raise ValueError(f"Expected a list of tags in {path}")
                    if "summary" in info:
                        self.custom_summaries.add(path)
            digest = sha256()
            with file.open("rb") as f:
                for block in iter(lambda: f.read(1024 * 1024), b""):
                    digest.update(block)
            branch = self.nodes[parent].get("branch", "@all")
            title = file.name
            if kind == "lean":
                title = path[:-5].replace("/", ".") if path.startswith("Neo/") else file.name
            elif kind == "figure":
                title = stem_title(path)
            node = {"id":path, "kind":kind, "title":title, "parent":parent, "branch":branch,
                    "bytes":file.stat().st_size, "digest":digest.hexdigest()[:16], **info}
            if path in self.papers:
                node["order"] = self.papers[path][1]
            if chapter := re.match(r"geometry/(\d+)-", path):
                node["order"] = int(chapter[1])
            if (kind == "note" and parent == branch and self.topics.get(parent, {}).get("topics")
                    and not explicit_topic and path not in self.papers and self.topics[parent].get("entry") != path):
                node["needsTopic"] = True
            if kind in READ_ONLY and self.nodes.get(branch, {}).get("catalogOnly"):
                node["catalogOnly"] = True
            self.nodes[path] = node
        for path in sorted(self.paths):
            if self.nodes[path]["kind"] in READ_ONLY:
                raw = (self.root / path).read_text(encoding="utf-8", errors="replace")
                # Keep physical line offsets when hiding the metadata header.
                self.read_note(path, FRONT.sub(lambda m: "\n" * m[0].count("\n"), raw, count=1))

    def read_ledger(self, path, raw):
        for number, line in enumerate(raw.splitlines(), start=1):
            if not line.startswith("| ["):
                continue
            cells = line.strip("|").split("|")
            if len(cells) != 3 or not (link := re.search(r"\]\(([^)]+)\)", cells[0])):
                continue
            target = resolve(path, link[1].split("#")[0], self.paths)
            if not target or self.nodes[target]["kind"] != "note":
                continue
            node = self.nodes[target]
            if "#" not in link[1] and "label" not in node:
                node["label"] = ledger_text(cells[0])
                if target not in self.custom_summaries:
                    node["summary"] = ledger_text(cells[1])
            if path.startswith("theory"):
                node["scope"] = ledger_text(cells[2])
            for href in re.findall(r"\]\(([^)]+)\)", cells[2]):
                if file := resolve(path, href, self.paths):
                    if self.nodes[file]["kind"] in {"lean", "script", "data"}:
                        self.ledger[target, file] = (path, number)

    def reference(self, path, href, line, rel, image=False, section=""):
        try:
            url = urlsplit(href)
        except ValueError:
            return None
        if url.scheme or url.netloc:
            if not image and url.scheme in ("https", "http") and url.netloc:
                return href
            return None
        name, fragment = unquote(url.path), unquote(url.fragment)
        if name == "wiki/index.html" and path == "README.md":
            return "#/map"
        target = resolve(path, name, self.paths, root_ok=rel == "mention")
        if not target:
            if rel == "link" and not self.nodes[path].get("catalogOnly"):
                self.issue(path, "Unresolved reference", href)
            return None
        if image and not target.lower().endswith((".png", ".svg", ".jpg", ".jpeg", ".webp")):
            return None
        where = {"section": section} if section else {}
        if fragment:
            fragment = self.config.get("anchors", {}).get(f"{target}#{fragment}", fragment)
            self.pending.append((path, target, fragment))
            where["anchor"] = fragment
        self.edge(path, target, rel, line=line, **where)
        return path_href(target) if image else route(target, fragment)

    def read_note(self, path, raw):
        node = self.nodes[path]
        catalog_only = node.get("catalogOnly", False)
        # A factor like [g]([x]+[y]) is multiplication in the theory notes.
        raw = re.sub(r"\[(?=[^\[\]\n]{1,20}\]\(\[)", r"\\[", raw)
        if path in LEDGERS:
            self.read_ledger(path, raw)
        env = {}
        tokens = self.md.parse(raw, env)
        lines = raw.splitlines()
        headings, fragments, used, current = [], defaultdict(list), set(), ""
        first_paragraph = ""
        line = 1
        for n, token in enumerate(tokens):
            # Table cells inherit their row's line. Most other inline blocks
            # carry their own position in markdown-it's source map.
            if token.map:
                line = token.map[0] + 1
            if token.type in ("fence", "code_block") and not catalog_only:
                fragments[current].append(token.content.strip())
            if token.type != "inline":
                continue
            text = plain(token)
            prev = tokens[n - 1]
            if prev.type == "heading_open":
                base = slug(text) or "section"
                current, k = base, 0
                while current in used:
                    k += 1
                    current = f"{base}-{k}"
                used.add(current)
                prev.attrSet("id", "sec-" + current)
                headings.append({"id": current, "title": text, "level": int(prev.tag[1]), "line":line})
            elif prev.type == "paragraph_open" and len(text) > 45 and not first_paragraph:
                first_paragraph = text
            if not catalog_only and text:
                fragments[current].append(text)
            def locate_text(value):
                # A wrapped inline code span or a link label can absorb a
                # newline, which markdown-it no longer exposes as a break.
                end = min(len(lines), token.map[1]) if token.map else line
                needle = unquote(value)
                for i in range(line - 1, end):
                    if needle in unquote(lines[i]):
                        return i + 1
                return line

            inside_link = False
            for child in token.children:
                if child.type in ("link_open", "link_close"):
                    inside_link = child.type == "link_open"
                if child.type == "code_inline" and not inside_link and not catalog_only:
                    if re.fullmatch(r"[^\W\d_][\w.']+", child.content):
                        self.inline_names[path].setdefault(child.content, (current, locate_text(child.content)))
                if child.type in ("softbreak", "hardbreak"):
                    line += 1
                if child.type in ("link_open", "image"):
                    image = child.type == "image"
                    attr = "src" if image else "href"
                    href = child.attrGet(attr) or ""
                    new = self.reference(path, href, locate_text(href), "link", image, current)
                    if not new:
                        child.attrs.pop(attr, None)
                        if image:
                            child.type, child.tag = "text", ""
                        continue
                    child.attrSet(attr, new)
                    if new.startswith(("https://", "http://")):
                        child.attrSet("target", "_blank")
                        child.attrSet("rel", "noreferrer noopener")
                if child.type == "code_inline" or (catalog_only and child.type == "text"):
                    for file in PATH_REF.findall(child.content):
                        self.reference(path, file, locate_text(file), "mention", section=current)
        node["headings"] = headings
        if node["title"] == PurePosixPath(path).name:
            node["title"] = next((h["title"] for h in headings if h["level"] == 1),
                                 headings[0]["title"] if headings else stem_title(path))
        if not catalog_only:
            if first_paragraph:
                node.setdefault("summary", summarize(first_paragraph))
            html = self.md.renderer.render(tokens, self.md.options, env)
            self.pages[path] = {"html": html, "sections": [[k, "\n".join(v)] for k, v in fragments.items()]}

    def assign_companions(self):
        """Prefer a study's own subject to the physical directory holding its check."""
        candidates = defaultdict(Counter)
        by_stem = defaultdict(list)
        def namekey(path):
            return re.sub(r"[^a-z0-9]", "", PurePosixPath(path).stem.casefold())
        for path in sorted(self.paths):
            node = self.nodes[path]
            if node["kind"] == "note" and node["branch"] == "@theory":
                by_stem[namekey(path)].append(node["parent"])
        for (source, target), (path, line) in self.ledger.items():
            if not any((source, target, k) in self.edges for k in ("link", "mention")):
                self.edge(source, target, "ledger", via=path, line=line)
        for (source, target, rel) in self.edges:
            if rel not in EVIDENCE:
                continue
            note = self.nodes[source]
            if note["kind"] == "note" and note["branch"] in ("@geometry", "@theory"):
                candidates[target][note["parent"]] += 2 if rel != "mention" else 1
        for path in sorted(self.paths):
            node = self.nodes[path]
            if node["kind"] in READ_ONLY:
                continue
            if node["parent"] not in {"@geometry", "@inbox", "@methods", "@runs"}:
                continue
            choices = candidates[path]
            if path.startswith(("experiments/", "Neo/")) and not path.startswith("Neo/Geometry/"):
                for item in by_stem.get(namekey(path), []):
                    choices[item] += 10
            if not choices:
                continue
            owner = sorted(choices, key=lambda key: (-choices[key], key))[0]
            node.update(parent=owner, branch=self.nodes[owner]["branch"])

    def index_proofs(self):
        for path in sorted(self.paths):
            node = self.nodes[path]
            if node["kind"] != "lean":
                continue
            raw = (self.root / path).read_text(encoding="utf-8", errors="replace")
            symbols, imports = lean_index(raw)
            node["symbols"] = symbols
            node["theorems"] = sum(s["kind"] in {"theorem", "lemma"} for s in symbols)
            if not self.nodes[node["branch"]].get("catalogOnly") and node["branch"] != "@inbox":
                self.pages[path] = {"code": raw}
            if node["branch"] == "@archive":
                continue  # Session repositories use their own module roots.
            for name, n in imports:
                target = name.replace(".", "/") + ".lean"
                if target in self.paths:
                    self.edge(path, target, "import", line=n)
                else:
                    self.issue(path, "Missing Lean import", name)

    def link_names(self, note):
        """Resolve inline names only if one declaration in a cited file matches."""
        modules = note["evidence"].get("lean", [])
        citations = []
        for text, (section, location) in self.inline_names.get(note["id"], {}).items():
            matches = [(target, s) for target in modules for s in self.nodes[target]["symbols"]
                       if s["name"] == text or s["name"].endswith("." + text)]
            if len(matches) != 1:
                continue
            target, symbol = matches[0]
            citations.append({"text": text, "target": target, "name": symbol["name"],
                              "line": symbol["line"], "section": section, "sourceLine": location})
            readers = symbol.setdefault("citedBy", [])
            if note["id"] not in readers:
                readers.append(note["id"])
        if citations:
            note["citations"] = citations

    def editorial(self):
        for source, target, why in self.config.get("related", []):
            if source not in self.paths or target not in self.paths:
                self.issue(source, "Missing editorial link", target)
            else:
                self.edge(source, target, "related", reason=why)
        for q in self.questions:
            uid = "?" + safe_id(q["id"], "questions")
            parent = "@" + q["topic"]
            if uid in self.nodes or parent not in self.topics or not q.get("sources"):
                raise ValueError(f"Check ID, topic and sources in question {uid}")
            if q["state"] not in ("open", "proposed", "active", "answered", "deferred"):
                raise ValueError(f"Invalid question state in {uid}")
            self.nodes[uid] = {"id":uid, "kind":"question", "parent":parent,
                               "branch":self.nodes[parent]["branch"], "state":q["state"],
                               "title":q["title"], "summary":q["summary"]}
            for item in q["sources"]:
                path, _, frag = item.partition("#")
                if path not in self.paths:
                    self.issue(uid, "Missing question source", item)
                    continue
                if frag:
                    self.pending.append((uid, path, frag))
                self.edge(uid, path, "source", anchor=frag)
        for alias, fragment in self.config.get("anchors", {}).items():
            path, _, original = alias.partition("#")
            if not original or path not in self.paths:
                self.issue("wiki/catalog.json", "Missing section alias source", alias)
            else:
                self.pending.append(("wiki/catalog.json", path, fragment))
        for source, target, fragment in self.pending:
            node = self.nodes[target]
            if node["kind"] in READ_ONLY and not node.get("catalogOnly"):
                if not any(h["id"] == fragment for h in node["headings"]):
                    self.issue(source, "Missing section", f"{target}#{fragment}")
            elif node["kind"] == "lean" and target in self.pages and re.fullmatch(r"L\d+", fragment):
                if not 1 <= int(fragment[1:]) <= len(self.pages[target]["code"].rstrip().splitlines()):
                    self.issue(source, "Missing Lean line", f"{target}#{fragment}")
        for uid, node in self.nodes.items():
            if uid != "@all":
                self.edge(node["parent"], uid, "contains")

    def coverage(self):
        # Count distinct notes, never the number of references to a module.
        refs = defaultdict(lambda: defaultdict(set))
        backlinks = defaultdict(set)
        for edge in self.edges.values():
            s, t, k = edge["source"], edge["target"], edge["type"]
            if k in EVIDENCE:
                refs[s][self.nodes[t]["kind"]].add(t)
                if self.nodes[s]["kind"] in READ_ONLY:
                    backlinks[t].add(s)
        groups = defaultdict(list)
        for uid, node in sorted(self.nodes.items()):
            if node["kind"] in {"topic", "root"}:
                continue
            if node["kind"] in READ_ONLY:
                node["evidence"] = {k: sorted(v) for k, v in refs[uid].items()
                                    if k in {"lean", "script", "data", "record"}}
                self.link_names(node)
            if node["kind"] in {"lean", "script"}:
                node["documented"] = bool(backlinks.get(uid))
            parent = node["parent"]
            while parent:
                groups[parent].append(node)
                parent = self.nodes[parent].get("parent")
        rows = {}
        for uid in ["@all", *self.topics]:
            members = groups[uid]
            notes = [n for n in members if n["kind"] == "note"]
            files = [n for n in members if n["kind"] != "question"]
            by_kind = Counter(n["kind"] for n in files)
            missing = {kind: [n["id"] for n in notes if not n["evidence"].get(kind)]
                       for kind in ("lean", "script")}
            missing["symbol"] = [n["id"] for n in notes if not n.get("citations")]
            rows[uid] = {
                "files": len(files), "byKind": dict(by_kind),
                "documents": sum(n["kind"] in READ_ONLY for n in files),
                "notes": len(notes), "noteIds": [n["id"] for n in notes],
                "leanLinked": len(notes) - len(missing["lean"]),
                "scriptLinked": len(notes) - len(missing["script"]),
                "symbolLinked": len(notes) - len(missing["symbol"]),
                "both": len(notes) - len(set(missing["lean"]) | set(missing["script"])),
                "missing": missing,
                "unreferenced": [n["id"] for n in files if n.get("documented") is False],
                "needsTopic": [n["id"] for n in notes if n.get("needsTopic")],
                "questions":dict(Counter(n["state"] for n in members if n["kind"] == "question")),
                "questionStates": {n["id"]:n["state"] for n in members if n["kind"] == "question"},
                "theorems": sum(n.get("theorems", 0) for n in files)
            }
        return rows

    def build(self):
        self.create_files()
        self.assign_companions()
        self.index_proofs()
        self.editorial()
        rows = self.coverage()
        graph = {"schema": SCHEMA, "nodes": list(self.nodes.values()),
                 "edges": [self.edges[key] for key in sorted(self.edges)],
                 "issues": self.issues, "anchors": self.config.get("anchors", {})}
        graph["revision"] = tag(dumps(graph).encode())
        return graph, rows, self.pages


def summary(graph, rows):
    all_files, old = rows["@all"], rows["@archive"]
    print(f"{all_files['files']} indexed sources ({old['files']} archived), "
          f"{len(graph['nodes'])} nodes, {len(graph['edges'])} edges")
    print(f"{all_files['notes']} study notes · {all_files['leanLinked']} link to Lean · "
          f"{all_files['scriptLinked']} link to scripts · {all_files['both']} link to both")
    print(f"{rows['@inbox']['files']} unassigned · {len(all_files['needsTopic'])} awaiting a subtopic · "
          f"{len(graph['issues'])} unresolved references")
    for name in all_files["needsTopic"][:10]:
        print(f"  Choose a topic for {name}")
    for i in graph["issues"][:10]:
        print(f"  {i['source']} → {i['target']} ({i['reason']})")


def graph_json(graph):
    """Keep a node or edge on one line so source control can show local changes."""
    fields = []
    for key, value in sorted(graph.items()):
        if key in ("nodes", "edges"):
            body = "[\n    " + ",\n    ".join(dumps(v) for v in value) + "\n  ]"
        else:
            body = dumps(value)
        fields.append("  " + dumps(key) + ": " + body)
    return "{\n" + ",\n".join(fields) + "\n}\n"


def outputs(graph, rows, pages):
    bundle = {"graph": graph, "coverage": rows, "pages": pages}
    return {
        "index.json": graph_json(graph),
        "coverage.json": dumps({"revision":graph["revision"], "topics":rows, "issues":graph["issues"]},
                               pretty=True) + "\n",
        # An ordinary external script also loads when the reader opens index.html directly.
        "data.js": "window.NEO_INDEX = " + dumps(bundle).replace("</", "<\\/") + ";\n"
    }


def changes(old, new, previous_rows, rows):
    a, b = ({n["id"]: n for n in g["nodes"]} for g in (old, new))
    for title, keys in [("Added", b.keys() - a.keys()), ("Removed", a.keys() - b.keys()),
                        ("Updated", {k for k in a.keys() & b.keys() if a[k] != b[k]})]:
        print(f"{title} ({len(keys)})")
        for name in sorted(keys):
            print(" ", name)
    def pairs(g):
        return {(e["source"], e["type"], e["target"]) for e in g["edges"]}
    before, after = pairs(old), pairs(new)
    print(f"Relationships +{len(after - before)} −{len(before - after)}")
    names = [(k, n["title"]) for k, n in {**a, **b}.items() if n["kind"] in ("root", "topic")]
    print("Coverage changes (current build compared with the last generated index)")
    labels = {"files": "sources", "notes": "notes", "leanLinked": "Lean linked",
              "scriptLinked": "script linked", "both": "both linked", "symbolLinked": "named declarations"}
    for key, name in names:
        past, present = previous_rows.get(key, {}), rows.get(key, {})
        delta = []
        for metric, label in labels.items():
            x, y = past.get(metric, 0), present.get(metric, 0)
            if x != y:
                delta.append(f"{label} {x} → {y} ({y-x:+d})")
        for state in ("open", "active", "answered", "deferred", "proposed"):
            x, y = (snapshot.get("questions", {}).get(state, 0) for snapshot in (past, present))
            if x != y:
                delta.append(f"{state} questions {x} → {y} ({y-x:+d})")
        if delta:
            print(f"  {name} · " + ", ".join(delta))
    if previous_rows.get("@all", {}).get("noteIds"):
        old_all, new_all = previous_rows["@all"], rows["@all"]
        common = set(old_all["noteIds"]) & set(new_all["noteIds"])
        for kind in ("lean", "script", "symbol"):
            if kind not in old_all["missing"]:
                continue
            lost, missing = set(old_all["missing"][kind]), set(new_all["missing"][kind])
            for label, keys in (("Gained", lost - missing), ("Lost", missing - lost)):
                for path in sorted(keys & common):
                    print(f"  {label} {kind} reference · {path}")
    old_states = previous_rows.get("@all", {}).get("questionStates")
    if old_states is not None:
        current_states = rows["@all"]["questionStates"]
        for uid in sorted(old_states.keys() | current_states.keys()):
            if old_states.get(uid) != current_states.get(uid):
                print(f"  Question {uid} · {old_states.get(uid, 'new')} → {current_states.get(uid, 'removed')}")


def write_atomically(path, text):
    fd, tmp = tempfile.mkstemp(prefix=".neo-build-", dir=path.parent, text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


def run(root, *, check=False, diff=False, strict=False):
    # A note and its companions can land in the middle of a build. Re-read the
    # corpus before publishing rather than mixing different file revisions.
    for _ in range(3):
        try:
            batch = Index(root)
            graph, counts, pages = batch.build()
            if batch.current():
                break
        except FileNotFoundError:
            pass
        print("Inputs changed during indexing, reading the updated sources.")
    else:
        sys.exit("Sources kept changing or a required input was missing. No output written.")
    summary(graph, counts)
    folder = root / "wiki"
    index = folder / "index.json"
    if diff:
        previous = json.loads(index.read_text()) if index.exists() else {"nodes": [], "edges": []}
        coverage = folder / "coverage.json"
        older = json.loads(coverage.read_text())["topics"] if coverage.is_file() else {}
        changes(previous, graph, older, counts)
    dirty = []
    for name, body in outputs(graph, counts, pages).items():
        path = folder / name
        if not path.exists() or path.read_bytes() != body.encode():
            dirty.append(name)
            if not (check or diff):
                write_atomically(path, body)
    if dirty:
        print(("Out of date: " if check or diff else "Wrote ") + ", ".join(dirty))
    else:
        print("Index is current.")
    return int((check and bool(dirty)) or (strict and bool(graph["issues"])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Do not write, exit 1 for stale output.")
    parser.add_argument("--diff", action="store_true", help="Preview index changes without writing.")
    parser.add_argument("--strict", action="store_true", help="Exit 1 for unresolved references.")
    sys.exit(run(BASE, **vars(parser.parse_args())))
