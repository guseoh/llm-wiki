# LLM Wiki (guseoh/llm-wiki)

AI 에이전트(Claude Code, Codex, ChatGPT, Antigravity)가 프로젝트의 의사결정·설계 근거·검증 결과·교훈을 재사용하는 **공개 Markdown 장기 기억 정본**이다. 학습 노트와 Obsidian Vault는 별도 저장소 [`guseoh/notes`](https://github.com/guseoh/notes)에서 관리한다.

> **주의**: 실제 저장소 전환(`guseoh/cs` → `guseoh/notes` 이름 변경 및 `guseoh/llm-wiki` 게시)이 완료되기 전까지 운영 정본은 기존 `guseoh/cs/main`이다.

## 구조

| 경로 | 역할 |
| --- | --- |
| `Wiki/` | Markdown 정본 (decisions, knowledge, lessons, projects, journal, history, inbox) |
| `scripts/wiki_*.py` | 검증, 검색, SQLite FTS5 파생 색인, 공개 PR 수집, Issue 인수인계 |
| `agent-configs/` | Claude Code·Codex·ChatGPT 전역 에이전트 규칙 템플릿 및 안전한 설치 스크립트 |
| `.github/workflows/` | 검증(`wiki-validation.yml`), 공개 PR 수집(`wiki-intake.yml`), Issue 인수인계(`wiki-handoff.yml`) |

## 빠른 실행

```bash
# 구조·메타데이터·관계·링크 검증
python scripts/wiki_validate.py

# 파생 SQLite FTS5 + trigram 검색 색인 생성 및 상태 점검
python scripts/wiki_index.py build
python scripts/wiki_index.py check

# 검색 (한국어 조사/부분 문자열, ID 직접 조회, 대체 결정 우선, 메타데이터 필터)
python scripts/wiki_query.py search "저장소 분리" --project llm-wiki --status accepted --json
python scripts/wiki_query.py relations PWC-0011 --relation supersedes --depth 3
python scripts/wiki_query.py audit
python scripts/wiki_query.py evaluate --engine fts5

# 단위 테스트
python -m unittest discover -s scripts -p 'test_wiki_*.py' -v
```

- **Markdown이 유일한 정본**이다. `.wiki-index/wiki.sqlite`는 Git에서 제외되며, 파일 변경·손상·스키마 불일치 감지 시 임시 파일 생성 후 원자적으로 재빌드된다.
- 공개 저장소이므로 비공개 대화 원문, 개인정보, 인증 정보, 백업 파일을 기록하지 않는다.
- 작업 규칙과 PR·병합 경계는 [AGENTS.md](AGENTS.md) 및 [Wiki/AGENTS.md](Wiki/AGENTS.md)를 따른다.
