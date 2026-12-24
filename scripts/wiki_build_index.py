#!/usr/bin/env python3
"""Deterministically generate lightweight AI routing indexes and catalog from canonical Wiki Markdown.

Generates:
  - Wiki/indexes/README.md       (compact <5 KB AI entry point: project router + recent 15 records)
  - Wiki/indexes/<project>.md    (per-project record index: snapshot, active decisions, knowledge, lessons)
  - Wiki/indexes/catalog.json    (machine-readable summary + next unused ID per prefix)

Run with --check in CI to ensure generated indexes stay in sync with Wiki/ frontmatter.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import sys

from wiki_validate import RECORD_FOLDERS, ROOT, WIKI, frontmatter, list_ids, configure_utf8_output

INDEXES_DIR = WIKI / "indexes"
ID_SPLIT_RE = re.compile(r"^([A-Z]+)-(\d+)$")


def collect_records(root=ROOT, wiki_dir=WIKI):
    root = Path(root)
    wiki_dir = Path(wiki_dir)
    records = []
    for folder in RECORD_FOLDERS:
        d = wiki_dir / folder
        if not d.exists():
            continue
        for path in sorted(d.rglob("*.md")):
            fields, text = frontmatter(path)
            heading = re.search(r"^# (.+)$", text, flags=re.M)
            records.append(
                {
                    "id": fields["id"],
                    "type": fields["type"],
                    "project": fields["project"],
                    "status": fields["status"],
                    "evidence_level": fields["evidence_level"],
                    "created_at": fields["created_at"],
                    "updated_at": fields["updated_at"],
                    "path": path.relative_to(root).as_posix(),
                    "rel_from_indexes": "../" + path.relative_to(wiki_dir).as_posix(),
                    "title": heading[1].strip() if heading else fields["id"],
                    "depends_on": list_ids(fields["depends_on"]),
                    "supersedes": list_ids(fields["supersedes"]),
                    "related_to": list_ids(fields["related_to"]),
                }
            )
    return sorted(records, key=lambda r: r["id"])


def next_ids_by_prefix(records):
    max_num = defaultdict(int)
    for r in records:
        m = ID_SPLIT_RE.match(r["id"])
        if m:
            prefix, num = m.group(1), int(m.group(2))
            if num < 900:  # ignore special historical 0900+ range when computing sequential next ID
                max_num[prefix] = max(max_num[prefix], num)
    return {prefix: f"{prefix}-{num + 1:04d}" for prefix, num in sorted(max_num.items())}


def render_outputs(records):
    by_project = defaultdict(list)
    for r in records:
        by_project[r["project"]].append(r)

    outputs = {}
    # 1) Compact AI routing README (< 5 KB)
    router_lines = [
        "# LLM Wiki — 경량 AI 진입점 (자동 생성)",
        "",
        "> `python scripts/wiki_build_index.py`로 자동 생성된다. 전체 `Wiki/index.md`(약 78 KB) 대신 이 문서에서 대상 프로젝트 색인만 열어 컨텍스트 토큰을 절약한다.",
        "",
        "## 프로젝트별 색인",
        "",
        "| 프로젝트 | 스냅샷 | 최신 갱신 | 결정 | 지식 | 교훈 | 프로젝트 색인 |",
        "| --- | --- | --- | ---: | ---: | ---: | --- |",
    ]
    for project in sorted(by_project):
        items = by_project[project]
        snaps = [r for r in items if r["type"] == "project"]
        snap_cell = f"[{snaps[0]['id']}]({snaps[0]['rel_from_indexes']})" if snaps else "—"
        latest = max(r["updated_at"] for r in items)
        d_cnt = sum(1 for r in items if r["type"] == "decision")
        k_cnt = sum(1 for r in items if r["type"] == "knowledge")
        l_cnt = sum(1 for r in items if r["type"] == "lesson")
        router_lines.append(
            f"| `{project}` | {snap_cell} | {latest} | {d_cnt} | {k_cnt} | {l_cnt} | [{project}.md]({project}.md) |"
        )

    router_lines += [
        "",
        "## 최근 갱신 기록 (상위 15건)",
        "",
        "| 갱신일 | ID | 유형 | 상태 | 프로젝트 | 제목 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    recent = sorted(records, key=lambda r: (r["updated_at"], r["id"]), reverse=True)[:15]
    for r in recent:
        safe_title = r["title"].replace("|", "\\|")
        router_lines.append(
            f"| {r['updated_at']} | [{r['id']}]({r['rel_from_indexes']}) | {r['type']} | {r['status']} | `{r['project']}` | {safe_title} |"
        )
    router_lines.append("")
    outputs["README.md"] = "\n".join(router_lines)

    # 2) Per-project indexes
    for project, items in sorted(by_project.items()):
        lines = [
            f"# `{project}` Wiki 색인 (자동 생성)",
            "",
            f"> 총 {len(items)}건 · [경량 진입점](README.md) · [전체 색인](../index.md)",
            "",
        ]
        snaps = [r for r in items if r["type"] == "project"]
        if snaps:
            lines += ["## 프로젝트 스냅샷", ""]
            for r in snaps:
                lines.append(f"- [{r['id']}]({r['rel_from_indexes']}) ({r['status']}, updated `{r['updated_at']}`): {r['title']}")
            lines.append("")

        active_dec = [r for r in items if r["type"] == "decision" and r["status"] != "superseded"]
        sup_dec = [r for r in items if r["type"] == "decision" and r["status"] == "superseded"]
        if active_dec:
            lines += ["## 유효/제안 결정", "", "| ID | 상태 | 갱신일 | 제목 |", "| --- | --- | --- | --- |"]
            for r in sorted(active_dec, key=lambda x: x["id"]):
                lines.append(f"| [{r['id']}]({r['rel_from_indexes']}) | {r['status']} | {r['updated_at']} | {r['title'].replace('|', '\\|')} |")
            lines.append("")
        if sup_dec:
            lines += ["## 대체된 이전 결정 (`superseded`)", "", "| ID | 갱신일 | 제목 |", "| --- | --- | --- |"]
            for r in sorted(sup_dec, key=lambda x: x["id"]):
                lines.append(f"| [{r['id']}]({r['rel_from_indexes']}) | {r['updated_at']} | {r['title'].replace('|', '\\|')} |")
            lines.append("")

        for sec_title, rtype in (("지식 (`knowledge`)", "knowledge"), ("교훈 (`lesson`)", "lesson")):
            subset = [r for r in items if r["type"] == rtype]
            if subset:
                lines += [f"## {sec_title}", "", "| ID | 상태 | 갱신일 | 제목 |", "| --- | --- | --- | --- |"]
                for r in sorted(subset, key=lambda x: x["id"]):
                    lines.append(f"| [{r['id']}]({r['rel_from_indexes']}) | {r['status']} | {r['updated_at']} | {r['title'].replace('|', '\\|')} |")
                lines.append("")

        outputs[f"{project}.md"] = "\n".join(lines)

    # 3) Machine-readable catalog
    catalog = {
        "record_count": len(records),
        "projects": {
            p: {
                "count": len(items),
                "latest_updated_at": max(r["updated_at"] for r in items),
                "snapshot": next((r["id"] for r in items if r["type"] == "project"), None),
            }
            for p, items in sorted(by_project.items())
        },
        "next_ids": next_ids_by_prefix(records),
    }
    outputs["catalog.json"] = json.dumps(catalog, ensure_ascii=False, indent=2) + "\n"
    return outputs


def sync_indexes(root=ROOT, wiki_dir=WIKI, check=False):
    wiki_dir = Path(wiki_dir)
    out_dir = wiki_dir / "indexes"
    records = collect_records(root=root, wiki_dir=wiki_dir)
    desired = render_outputs(records)
    drifts = []

    if check:
        if not out_dir.is_dir():
            return False, ["Wiki/indexes/ directory is missing"]
        existing = {p.name for p in out_dir.iterdir() if p.is_file()}
        for extra in sorted(existing - set(desired)):
            drifts.append(f"unexpected file: Wiki/indexes/{extra}")
        for name, content in sorted(desired.items()):
            path = out_dir / name
            if not path.is_file():
                drifts.append(f"missing file: Wiki/indexes/{name}")
            elif path.read_text(encoding="utf-8").replace("\r\n", "\n") != content.replace("\r\n", "\n"):
                drifts.append(f"out-of-date file: Wiki/indexes/{name}")
        return len(drifts) == 0, drifts

    out_dir.mkdir(parents=True, exist_ok=True)
    for existing_file in list(out_dir.iterdir()):
        if existing_file.is_file() and existing_file.name not in desired:
            existing_file.unlink()
    written = []
    for name, content in sorted(desired.items()):
        path = out_dir / name
        if not path.is_file() or path.read_text(encoding="utf-8").replace("\r\n", "\n") != content.replace("\r\n", "\n"):
            path.write_text(content, encoding="utf-8", newline="\n")
            written.append(name)
    return True, written


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Exit non-zero if Wiki/indexes/ is out of sync")
    args = parser.parse_args()
    ok, details = sync_indexes(check=args.check)
    if args.check:
        if ok:
            print("OK: Wiki/indexes/ is up to date")
            return 0
        for d in details:
            print("DRIFT: " + d, file=sys.stderr)
        return 1
    print(f"Generated Wiki/indexes/ ({len(details)} file(s) updated)")
    return 0


if __name__ == "__main__":
    configure_utf8_output()
    raise SystemExit(main())
