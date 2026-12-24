#!/usr/bin/env python3
"""Collision-proof Wiki record authoring CLI: next-id, duplicate/supersession check, and scaffolding."""
import argparse
from datetime import date
import json
from pathlib import Path
import re
import subprocess
import sys

import wiki_index
from wiki_validate import RECORD_FOLDERS, ROOT, WIKI, check_public_safety, frontmatter, configure_utf8_output

TYPE_TO_FOLDER = {
    "decision": "decisions",
    "knowledge": "knowledge",
    "lesson": "lessons",
}
DEFAULT_STATUS = {
    "decision": "proposed",
    "knowledge": "draft",
    "lesson": "draft",
}
ID_RE = re.compile(r"^([A-Z]+)-(\d+)$")


def existing_ids(wiki_dir=WIKI):
    found = set()
    for folder in RECORD_FOLDERS:
        d = Path(wiki_dir) / folder
        if not d.exists():
            continue
        for p in d.rglob("*.md"):
            try:
                fields, _ = frontmatter(p)
                if "id" in fields:
                    found.add(fields["id"])
            except ValueError:
                pass
    return found


def next_id(prefix, wiki_dir=WIKI, include_remote_prs=False, repo="guseoh/llm-wiki"):
    prefix = prefix.upper().strip()
    if not re.fullmatch(r"[A-Z]{2,8}", prefix):
        raise ValueError(f"invalid ID prefix: {prefix}")
    used = set(existing_ids(wiki_dir=wiki_dir))
    if include_remote_prs:
        try:
            out = subprocess.check_output(
                ["gh", "pr", "list", "-R", repo, "--state", "open", "--limit", "100", "--json", "files"],
                text=True,
                encoding="utf-8",
            )
            for pr in json.loads(out):
                for f in pr.get("files") or []:
                    m = re.search(rf"\b({re.escape(prefix)}-\d+)\.md$", f.get("path", ""))
                    if m:
                        used.add(m.group(1))
        except (OSError, subprocess.CalledProcessError, json.JSONDecodeError):
            pass

    nums = []
    for rid in used:
        m = ID_RE.match(rid)
        if m and m.group(1) == prefix and int(m.group(2)) < 900:
            nums.append(int(m.group(2)))
    nxt = (max(nums) + 1) if nums else 1
    candidate = f"{prefix}-{nxt:04d}"
    while candidate in used:
        nxt += 1
        candidate = f"{prefix}-{nxt:04d}"
    return candidate


def find_similar(query, project=None, limit=5, db_path=wiki_index.DEFAULT_DB, root=ROOT, wiki_dir=WIKI):
    return wiki_index.search_index(
        query,
        db_path=db_path,
        root=root,
        wiki_dir=wiki_dir,
        project=project,
        limit=limit,
        auto_rebuild=True,
    )


def render_template(record_id, record_type, project, title, status=None, evidence_level="user-confirmed",
                    sources=None, depends_on=None, supersedes=None, related_to=None, today=None):
    today_str = (today or date.today()).isoformat()
    status = status or DEFAULT_STATUS[record_type]
    sources = sources or ["https://github.com/guseoh/llm-wiki"]
    dep_str = "[" + ", ".join(depends_on or []) + "]"
    sup_str = "[" + ", ".join(supersedes or []) + "]"
    rel_str = "[" + ", ".join(related_to or []) + "]"
    src_lines = "\n".join(f"  - {u}" for u in sources)

    if record_type == "decision":
        body = (
            f"# {title}\n\n"
            "## 배경\n\n"
            "문제, 제약 조건 및 의사결정 시점의 맥락을 기록한다.\n\n"
            "## 결정\n\n"
            "- 확정 또는 제안된 선택을 구체적으로 기록한다.\n\n"
            "## 선택하지 않은 대안\n\n"
            "- 검토했으나 채택하지 않은 대안과 기각 이유를 기록한다.\n\n"
            "## 결과와 제약\n\n"
            "- 후속 영향, 리스크 및 적용 경계를 기록한다.\n\n"
            "## 검증 및 출처\n\n"
            "- 확인한 근거와 미검증 범위를 구분해 기록한다.\n"
        )
    elif record_type == "lesson":
        body = (
            f"# {title}\n\n"
            "## 상황과 문제\n\n"
            "발생한 실패·오류·혼선의 사실과 증거를 기록한다.\n\n"
            "## 원인\n\n"
            "근본 원인을 기록한다.\n\n"
            "## 교정 및 재발 방지\n\n"
            "적용한 해결책과 이후 검증 기준을 기록한다.\n"
        )
    else:
        body = (
            f"# {title}\n\n"
            "## 요약\n\n"
            "핵심 개념·조사 결과 및 적용 범위를 요약한다.\n\n"
            "## 상세 내용\n\n"
            "재사용 가능한 구조·비교·근거를 기록한다.\n\n"
            "## 한계와 미검증 항목\n\n"
            "추가 확인이 필요한 범위를 명시한다.\n"
        )

    return (
        "---\n"
        f"id: {record_id}\n"
        f"type: {record_type}\n"
        f"project: {project}\n"
        f"status: {status}\n"
        f"created_at: {today_str}\n"
        f"updated_at: {today_str}\n"
        f"evidence_level: {evidence_level}\n"
        "sources:\n"
        f"{src_lines}\n"
        f"depends_on: {dep_str}\n"
        f"supersedes: {sup_str}\n"
        f"related_to: {rel_str}\n"
        "---\n\n"
        f"{body}"
    )


def scaffold_record(
    record_type,
    project,
    prefix,
    title,
    status=None,
    evidence_level="user-confirmed",
    sources=None,
    depends_on=None,
    supersedes=None,
    related_to=None,
    dry_run=False,
    root=ROOT,
    wiki_dir=WIKI,
    db_path=wiki_index.DEFAULT_DB,
):
    if record_type not in TYPE_TO_FOLDER:
        raise ValueError(f"unsupported type: {record_type}")
    rid = next_id(prefix, wiki_dir=wiki_dir)
    similar = find_similar(title, project=project, limit=5, db_path=db_path, root=root, wiki_dir=wiki_dir)
    content = render_template(
        rid,
        record_type,
        project,
        title,
        status=status,
        evidence_level=evidence_level,
        sources=sources,
        depends_on=depends_on,
        supersedes=supersedes,
        related_to=related_to,
    )
    target = Path(wiki_dir) / TYPE_TO_FOLDER[record_type] / f"{rid}.md"
    if target.exists():
        raise FileExistsError(f"target already exists: {target}")
    if not dry_run:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")
        safety = check_public_safety([target], root=root)
        if safety:
            target.unlink(missing_ok=True)
            raise ValueError("public safety check rejected draft: " + "; ".join(safety))
    return {
        "id": rid,
        "path": target.relative_to(root).as_posix(),
        "dry_run": dry_run,
        "similar_existing": [
            {"id": s["id"], "status": s["status"], "title": s["title"], "score": s["score"]}
            for s in similar
        ],
        "content": content if dry_run else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    nid = sub.add_parser("next-id", help="Return next unused ID for a prefix")
    nid.add_argument("prefix")
    nid.add_argument("--remote-prs", action="store_true", help="Also scan open GitHub PRs via gh")

    sim = sub.add_parser("similar", help="Find potential duplicate or supersession targets before writing")
    sim.add_argument("query")
    sim.add_argument("--project")
    sim.add_argument("--limit", type=int, default=5)

    sc = sub.add_parser("scaffold", help="Generate a schema-valid Korean Wiki draft with next unused ID")
    sc.add_argument("--type", dest="record_type", choices=tuple(TYPE_TO_FOLDER), required=True)
    sc.add_argument("--project", required=True)
    sc.add_argument("--prefix", required=True)
    sc.add_argument("--title", required=True)
    sc.add_argument("--status")
    sc.add_argument("--evidence-level", default="user-confirmed")
    sc.add_argument("--source", action="append", dest="sources")
    sc.add_argument("--depends-on", action="append", default=[])
    sc.add_argument("--supersedes", action="append", default=[])
    sc.add_argument("--related-to", action="append", default=[])
    sc.add_argument("--dry-run", action="store_true")

    args = parser.parse_args()
    if args.command == "next-id":
        print(next_id(args.prefix, include_remote_prs=args.remote_prs))
        return 0
    if args.command == "similar":
        hits = find_similar(args.query, project=args.project, limit=args.limit)
        print(json.dumps(hits, ensure_ascii=False, indent=2))
        return 0
    res = scaffold_record(
        record_type=args.record_type,
        project=args.project,
        prefix=args.prefix,
        title=args.title,
        status=args.status,
        evidence_level=args.evidence_level,
        sources=args.sources,
        depends_on=args.depends_on,
        supersedes=args.supersedes,
        related_to=args.related_to,
        dry_run=args.dry_run,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    configure_utf8_output()
    raise SystemExit(main())
