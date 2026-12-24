#!/usr/bin/env python3
"""Validate canonical Markdown Wiki record IDs, metadata, relations and links."""
from datetime import date
from pathlib import Path
import re
import sys
from urllib.parse import unquote
from wiki_policy import PROJECTS, MODES

ROOT = Path(__file__).resolve().parents[1]
WIKI = ROOT / "Wiki"
RECORD_FOLDERS = ("projects", "decisions", "knowledge", "lessons")
REQUIRED = ("id", "type", "project", "status", "created_at", "updated_at",
            "evidence_level", "sources", "depends_on", "supersedes", "related_to")
STATUSES = {
    "project": {"active", "paused", "archived"},
    "decision": {"proposed", "accepted", "superseded", "rejected"},
    "knowledge": {"draft", "published"},
    "lesson": {"draft", "published"},
}
RELATIONS = ("depends_on", "supersedes", "related_to")
SECRET_PATTERNS = (
    ("API/token secret", re.compile(r"(?i)\b(?:sk-[a-z0-9_-]{20,}|gh[opusr]_[a-z0-9]{20,}|AKIA[0-9A-Z]{16})\b")),
    ("Private key block", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
    ("Inline credential assignment", re.compile(r"(?i)\b(?:api[_-]?key|password|access[_-]?token|client[_-]?secret)\s*[=:]\s*['\"]?[^\s'\"<>{}]{12,}")),
)
PERSONAL_PATH_RE = re.compile(
    r"(?:[A-Za-z]:\\Users\\(?!(?:<|example|user\b|yourname|placeholder|\{\{))[^\\\s`\"')>]+|"
    r"/(?:Users|home)/(?!(?:<|example|user\b|yourname|runner|placeholder|\{\{))[^/\s`\"')>]+)"
)


def configure_utf8_output():
    """Emit UTF-8 when piped; Windows otherwise uses a legacy code page and crashes on characters such as em dashes."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")


def check_public_safety(paths, root=ROOT):
    """Scan public Markdown documents for leaked secrets or personal local home paths."""
    findings = []
    for path in sorted(paths):
        if not path.is_file():
            continue
        label = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        for kind, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                findings.append(f"{label}: potential secret detected ({kind})")
        if PERSONAL_PATH_RE.search(text):
            findings.append(f"{label}: personal local home path detected")
    return findings


def frontmatter(path):
    text = path.read_text(encoding="utf-8-sig")
    match = re.match(r"\A---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not match:
        raise ValueError("missing YAML frontmatter")
    fields = {}
    for line in match.group(1).splitlines():
        if re.match(r"^[a-z_]+:", line):
            key, value = line.split(":", 1)
            if key in fields:
                raise ValueError("duplicate field " + key)
            fields[key] = value.strip()
    return fields, text


def list_ids(value):
    if not (value.startswith("[") and value.endswith("]")):
        raise ValueError("relation must use an inline ID list")
    return [x.strip().strip("'\"") for x in value[1:-1].split(",") if x.strip()]


def find_errors():
    problems = []
    records = {}
    edges = []
    record_paths = []
    for directory in RECORD_FOLDERS:
        folder = WIKI / directory
        if folder.exists():
            record_paths.extend(folder.rglob("*.md"))
    for path in sorted(record_paths):
        label = path.relative_to(ROOT).as_posix()
        try:
            fields, _ = frontmatter(path)
            for key in REQUIRED:
                if key not in fields:
                    problems.append(label + ": missing " + key)
            record_id = fields.get("id", "")
            if not re.fullmatch(r"[A-Z][A-Z0-9-]{2,60}", record_id):
                problems.append(label + ": invalid record ID")
            elif record_id in records:
                problems.append(label + ": duplicate ID " + record_id)
            else:
                records[record_id] = label
            record_type = fields.get("type", "")
            if record_type not in STATUSES:
                problems.append(label + ": invalid type")
            elif fields.get("status") not in STATUSES[record_type]:
                problems.append(label + ": invalid status")
            if path.parent.name == "decisions" and record_type != "decision":
                problems.append(label + ": decision directory type mismatch")
            if path.parent.name == "projects" and record_type != "project":
                problems.append(label + ": project directory type mismatch")
            if fields.get("evidence_level") not in {"source-verified", "user-confirmed", "unverified"}:
                problems.append(label + ": invalid evidence_level")
            for field in ("created_at", "updated_at"):
                if field not in fields:
                    continue
                value = fields[field]
                try:
                    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                        raise ValueError(value)
                    date.fromisoformat(value)
                except ValueError:
                    problems.append(label + ": invalid " + field)
            if fields.get("created_at", "") > fields.get("updated_at", ""):
                problems.append(label + ": updated_at precedes created_at")
            mode = fields.get("capture_mode")
            if mode is not None:
                if record_type != "project" or mode not in MODES:
                    problems.append(label + ": invalid capture_mode")
                policy = PROJECTS.get(fields.get("project"))
                if policy and mode != policy["mode"]:
                    problems.append(label + ": capture_mode differs from project policy")
            for relation in RELATIONS:
                if relation in fields:
                    targets = list_ids(fields[relation])
                    if len(targets) != len(set(targets)):
                        problems.append(label + ": duplicate " + relation)
                    edges += [(record_id, relation, target) for target in targets]
        except (OSError, ValueError) as error:
            problems.append(label + ": " + str(error))

    for origin, relation, target in edges:
        if target not in records:
            problems.append(origin + ": unresolved " + relation + " => " + target)
        if origin == target:
            problems.append(origin + ": self-reference " + relation)

    for relation in ("depends_on", "supersedes"):
        adjacency = {}
        for origin, rel, target in edges:
            if rel == relation:
                adjacency.setdefault(origin, []).append(target)
        visited, active = set(), set()
        def visit(node):
            if node in active:
                problems.append("Cycle in " + relation + ": " + node)
                return
            if node in visited:
                return
            active.add(node)
            for target in adjacency.get(node, []):
                if target in records:
                    visit(target)
            active.remove(node)
            visited.add(node)
        for node in adjacency:
            visit(node)

    for path in [ROOT / "AGENTS.md", *WIKI.rglob("*.md")]:
        if not path.exists():
            continue
        try:
            content = path.read_text(encoding="utf-8-sig")
            for raw in re.findall(r"\]\(([^)\s]+)(?:\s+[^)]*)?\)", content):
                if raw.startswith(("https://", "http://", "mailto:", "#")):
                    continue
                target = raw.split("#", 1)[0]
                if target and not (path.parent / unquote(target)).resolve().is_file():
                    problems.append(path.relative_to(ROOT).as_posix() + ": broken link " + raw)
        except OSError as error:
            problems.append(str(error))
    receipts = {}
    for path in sorted((WIKI / "journal").rglob("*.md")):
        for marker in re.findall(r"<!-- (wiki-pr:[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+#[1-9][0-9]*) -->", path.read_text(encoding="utf-8-sig")):
            if marker in receipts:
                problems.append("duplicate journal receipt: " + marker)
            receipts[marker] = path
    index = WIKI / "index.md"
    if not index.exists():
        problems.append("Missing Wiki/index.md")
    else:
        content = index.read_text(encoding="utf-8")
        for record in records.values():
            if Path(record).name not in content:
                problems.append("Wiki/index.md missing record: " + record)
    public_md = [p for p in (ROOT / "AGENTS.md", ROOT / "CLAUDE.md", ROOT / "README.md") if p.is_file()]
    public_md.extend(sorted(WIKI.rglob("*.md")))
    problems.extend(check_public_safety(public_md, root=ROOT))
    return problems, len(records)


def main():
    issues, count = find_errors()
    for issue in issues:
        print("ERROR: " + issue, file=sys.stderr)
    print("Validated " + str(count) + " Wiki records: " + str(len(issues)) + " issue(s)")
    return 1 if issues else 0


if __name__ == "__main__":
    configure_utf8_output()
    sys.exit(main())
