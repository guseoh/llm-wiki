#!/usr/bin/env python3
"""Search canonical Markdown (with SQLite FTS5 derived index), inspect relations, and evaluate retrieval."""
import argparse
from collections import Counter
from dataclasses import dataclass
from datetime import date
import json
import math
from pathlib import Path
import re
import sqlite3
import unicodedata

from wiki_validate import RECORD_FOLDERS, RELATIONS, ROOT, WIKI, frontmatter, list_ids

try:
    import wiki_index
except ImportError:
    wiki_index = None


@dataclass
class Record:
    fields: dict
    path: str
    title: str
    text: str
    index_entry: str = ""

    @property
    def id(self):
        return self.fields["id"]


def normalize(text):
    return unicodedata.normalize("NFKC", text).casefold()


def load_records():
    records = {}
    for directory in RECORD_FOLDERS:
        for path in sorted((WIKI / directory).rglob("*.md")):
            fields, text = frontmatter(path)
            heading = re.search(r"^# (.+)$", text, flags=re.M)
            record = Record(fields, path.relative_to(ROOT).as_posix(),
                            heading[1] if heading else fields["id"], text)
            if record.id in records:
                raise ValueError(f"duplicate record ID: {record.id}")
            records[record.id] = record
    for line in (WIKI / "index.md").read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        for record_id in re.findall(r"\[([A-Z][A-Z0-9-]+)\]\(", line):
            if record_id in records and not records[record_id].index_entry:
                records[record_id].index_entry = line
    return records


def lookup(
    records,
    question,
    project=None,
    limit=5,
    record_type=None,
    status=None,
    evidence_level=None,
    since=None,
    exclude_superseded=False,
):
    if since is not None:
        date.fromisoformat(since)
    ignored = {"어떤", "어떻게", "무엇", "있는가", "과거에", "당시", "현재", "무엇인가"}
    terms = set(re.findall(r"[^\W_]{2,}", normalize(question))) - ignored
    ids = set(re.findall(r"\b[A-Z][A-Z0-9]+-[A-Z0-9-]+\b", question.upper()))
    candidates = [
        r for r in records.values()
        if (project is None or r.fields["project"] == project)
        and (record_type is None or r.fields["type"] == record_type)
        and (status is None or r.fields["status"] == status)
        and (evidence_level is None or r.fields["evidence_level"] == evidence_level)
        and (since is None or r.fields["updated_at"] >= since)
        and (not exclude_superseded or r.fields["status"] != "superseded")
    ]
    texts = [(r, normalize(r.title), normalize(r.index_entry), normalize(r.text)) for r in candidates]
    frequency = Counter(term for _, title, index, body in texts for term in terms
                        if term in body or term in index or term in title)
    weight = {term: 1 + math.log((1 + len(texts)) / (1 + frequency[term])) for term in terms}
    ranked = []
    looking_for_replacement = bool(re.search(r"대체|supersed|replacement", normalize(question)))
    for record, title, index, body in texts:
        score = sum(weight[term] * (6 if term in title else 3 if term in index else 1)
                    for term in terms if term in title or term in index or term in body)
        if record.id in ids:
            score += 100
        if looking_for_replacement and ids.intersection(list_ids(record.fields["supersedes"])):
            score += 150
        if score or (not terms and not ids):
            ranked.append((score, record))
    return [r for _, r in sorted(ranked, key=lambda item: (-item[0], item[1].id))[:limit]]


def _search_with_engine(
    records,
    question,
    engine="auto",
    db_path=None,
    project=None,
    record_type=None,
    status=None,
    evidence_level=None,
    since=None,
    exclude_superseded=False,
    scope="records",
    limit=5,
):
    use_fts = engine == "fts5" or (engine == "auto" and wiki_index is not None)
    if use_fts:
        if wiki_index is None:
            raise RuntimeError("wiki_index module unavailable for fts5 engine")
        try:
            target_db = Path(db_path) if db_path else wiki_index.DEFAULT_DB
            rows = wiki_index.search_index(
                question,
                db_path=target_db,
                project=project,
                record_type=record_type,
                status=status,
                evidence_level=evidence_level,
                since=since,
                exclude_superseded=exclude_superseded,
                scope=scope,
                limit=limit,
                auto_rebuild=True,
            )
            return rows
        except (sqlite3.Error, OSError):
            if engine == "fts5":
                raise
    matched = lookup(
        records,
        question,
        project=project,
        limit=limit,
        record_type=record_type,
        status=status,
        evidence_level=evidence_level,
        since=since,
        exclude_superseded=exclude_superseded,
    )
    superseded_by_map = {}
    for rec in records.values():
        for target in list_ids(rec.fields["supersedes"]):
            superseded_by_map.setdefault(target, []).append(rec.id)
    return [
        {
            "id": r.id,
            "type": r.fields["type"],
            "project": r.fields["project"],
            "status": r.fields["status"],
            "evidence_level": r.fields["evidence_level"],
            "created_at": r.fields["created_at"],
            "updated_at": r.fields["updated_at"],
            "path": r.path,
            "title": r.title,
            "sources": source_urls(r),
            "depends_on": list_ids(r.fields["depends_on"]),
            "supersedes": list_ids(r.fields["supersedes"]),
            "superseded_by": sorted(superseded_by_map.get(r.id, [])),
            "related_to": list_ids(r.fields["related_to"]),
            "engine": "scan",
        }
        for r in matched
    ]


def source_urls(record):
    """Read the repository's canonical multiline frontmatter source list."""
    header = record.text.split("---", 2)[1]
    match = re.search(r"^sources:[^\S\n]*\n((?:[ \t]+- .+\n)+)", header, re.M)
    if not match:
        return []
    values = [line.strip()[2:].strip("'\"") for line in match.group(1).splitlines()]
    return [value for value in values if value.startswith("https://")]


def relation_data(records, selected=None, relation=None, depth=1):
    if selected and selected not in records:
        raise ValueError(f"unknown record ID: {selected}")
    edges = [{"source": r.id, "relation": name, "target": target}
             for r in records.values() for name in RELATIONS
             if relation is None or name == relation
             for target in list_ids(r.fields[name])]
    nodes = set(records)
    if selected:
        nodes = {selected}
        selected_edges = []
        for _ in range(depth):
            nearby = [edge for edge in edges
                      if edge["source"] in nodes or edge["target"] in nodes]
            expanded = nodes | {node for edge in nearby
                                for node in (edge["source"], edge["target"])}
            selected_edges = nearby
            if expanded == nodes:
                break
            nodes = expanded
        edges = selected_edges
    return {
        "nodes": [{"id": node, "title": records[node].title, "path": records[node].path,
                   "status": records[node].fields["status"]}
                  for node in sorted(nodes) if node in records],
        "edges": sorted(edges, key=lambda edge: (edge["source"], edge["relation"], edge["target"])),
    }


def audit(records, as_of, max_age, db_path=None):
    titles = {}
    for record in records.values():
        canonical = re.sub(r"[^\w]+", "", normalize(record.title))
        titles.setdefault((record.fields["project"], canonical), []).append(record.id)
    edges = relation_data(records)["edges"]
    issues = []
    for edge in edges:
        if edge["relation"] != "supersedes":
            continue
        source = records[edge["source"]]
        target = records.get(edge["target"])
        if (not target or source.fields["type"] != "decision" or target.fields["type"] != "decision"
                or source.fields["status"] not in {"accepted", "superseded"}
                or target.fields["status"] != "superseded"):
            issues.append(edge)
    superseded_by = {}
    for edge in edges:
        if edge["relation"] == "supersedes":
            superseded_by.setdefault(edge["target"], []).append(edge["source"])
    result = {
        "records": len(records),
        "relation_counts": dict(sorted(Counter(edge["relation"] for edge in edges).items())),
        "duplicate_title_candidates": [ids for ids in sorted(titles.values()) if len(ids) > 1],
        "supersedes_review": issues,
        "multiple_superseding_decisions": {
            tgt: sorted(srcs) for tgt, srcs in sorted(superseded_by.items()) if len(srcs) > 1
        },
        "missing_index_entry": sorted(r.id for r in records.values() if not r.index_entry),
        "source_verified_without_listed_https": sorted(
            r.id for r in records.values()
            if r.fields["evidence_level"] == "source-verified" and not source_urls(r)
        ),
        "stale_project_records": [
            {"id": r.id, "updated_at": r.fields["updated_at"]}
            for r in records.values() if r.fields["type"] == "project" and
            (as_of - date.fromisoformat(r.fields["updated_at"])).days > max_age
        ],
    }
    if wiki_index is not None:
        target_db = Path(db_path) if db_path else wiki_index.DEFAULT_DB
        result["fts_index_status"] = wiki_index.index_status(db_path=target_db)["state"]
    return result


def evaluate(records, limit, engine="auto", db_path=None):
    cases = json.loads((WIKI / "search-cases.json").read_text(encoding="utf-8"))
    passed = 0
    for case in cases:
        results = _search_with_engine(
            records,
            case["question"],
            engine=engine,
            db_path=db_path,
            project=case.get("project"),
            limit=limit,
        )
        ids = [r["id"] for r in results]
        expected = records[case["expected_id"]]
        evidence_matches = (case["evidence"] in expected.text
                            and expected.fields["status"] == case["status"])
        url = case.get("source_url")
        source_matches = url is None or url in source_urls(expected)
        superseded = case.get("supersedes")
        replacement_matches = superseded is None or (
            superseded in records
            and records[superseded].fields["status"] == "superseded"
            and superseded in list_ids(expected.fields["supersedes"])
            and (superseded not in ids or
                 (expected.id in ids and ids.index(expected.id) < ids.index(superseded)))
        )
        ok = expected.id in ids and evidence_matches and source_matches and replacement_matches
        passed += ok
        position = ids.index(expected.id) + 1 if expected.id in ids else "-"
        used_engine = results[0]["engine"] if results else engine
        print(f"{'PASS' if ok else 'FAIL'} [{used_engine}] {case['intent']}: {expected.id} rank={position} "
              f"evidence={evidence_matches} source={source_matches} replacement={replacement_matches}")
    print(f"{passed}/{len(cases)} cases passed at top {limit} (engine={engine})")
    return 0 if passed == len(cases) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    search = commands.add_parser("search")
    search.add_argument("question")
    search.add_argument("--project")
    search.add_argument("--type", dest="record_type")
    search.add_argument("--status")
    search.add_argument("--evidence-level")
    search.add_argument("--since")
    search.add_argument("--scope", choices=("records", "journal", "history", "all"), default="records")
    search.add_argument("--exclude-superseded", action="store_true")
    search.add_argument("--engine", choices=("auto", "fts5", "scan"), default="auto")
    search.add_argument("--db", type=Path)
    search.add_argument("--limit", type=int, default=5)
    search.add_argument("--json", action="store_true")
    relations = commands.add_parser("relations")
    relations.add_argument("record_id", nargs="?")
    relations.add_argument("--relation", choices=RELATIONS)
    relations.add_argument("--depth", type=int, choices=range(1, 6), default=1)
    report = commands.add_parser("audit")
    report.add_argument("--as-of", type=date.fromisoformat, default=date.today())
    report.add_argument("--max-age", type=int, default=14)
    report.add_argument("--db", type=Path)
    benchmark = commands.add_parser("evaluate")
    benchmark.add_argument("--limit", type=int, default=5)
    benchmark.add_argument("--engine", choices=("auto", "fts5", "scan"), default="auto")
    benchmark.add_argument("--db", type=Path)
    args = parser.parse_args()
    if getattr(args, "limit", 1) < 1 or getattr(args, "max_age", 0) < 0:
        parser.error("limit must be positive and max age cannot be negative")
    records = load_records()
    if args.command == "search":
        rows = _search_with_engine(
            records,
            args.question,
            engine=args.engine,
            db_path=args.db,
            project=args.project,
            record_type=args.record_type,
            status=args.status,
            evidence_level=args.evidence_level,
            since=args.since,
            exclude_superseded=args.exclude_superseded,
            scope=args.scope,
            limit=args.limit,
        )
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=2))
        else:
            for row in rows:
                print(f"{row['id']}\t{row['status']}\t{row['evidence_level']}\t{row['path']}\t{row['title']}")
        return 0
    if args.command == "evaluate":
        return evaluate(records, args.limit, engine=args.engine, db_path=args.db)
    try:
        output = (relation_data(records, args.record_id, args.relation, args.depth)
                  if args.command == "relations"
                  else audit(records, args.as_of, args.max_age, db_path=args.db))
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
