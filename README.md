# LLM Wiki (guseoh/llm-wiki)

AI 에이전트(Claude Code, Codex, ChatGPT, Antigravity)가 프로젝트의 의사결정·설계 근거·검증 결과·교훈을 재사용하는 **공개 Markdown 장기 기억 정본**이다. 학습 노트와 Obsidian Vault는 별도 저장소 [`guseoh/notes`](https://github.com/guseoh/notes)에서 관리한다.

## 구조

| 경로 | 역할 |
| --- | --- |
| `Wiki/` | Markdown 정본 (decisions, knowledge, lessons, projects, journal, history, inbox) |
| `Wiki/indexes/` | 자동 생성 경량 라우팅 인덱스 (`README.md`, 프로젝트별 요약, `catalog.json`) |
| `scripts/wiki_*.py` | 검증, 검색(`wiki_query.py`), SQLite FTS5 증분 색인(`wiki_index.py`), 경량 인덱스 생성(`wiki_build_index.py`), 기록 스캐폴드(`wiki_capture.py`), 로컬 MCP 서버(`wiki_mcp.py`), 공개 PR 수집, Issue 인수인계 |
| `agent-configs/` | Claude Code·Codex·ChatGPT 전역 에이전트 규칙, 포터블 Skill(`skills/llm-wiki/SKILL.md`), 안전한 설치 스크립트 |
| `.github/workflows/` | 검증(`wiki-validation.yml`), 공개 PR 수집(`wiki-intake.yml`), Issue 인수인계(`wiki-handoff.yml`) |

## 빠른 실행

```bash
# 구조·메타데이터·관계·링크·공개 안전성 검증
python scripts/wiki_validate.py

# 경량 라우팅 인덱스(Wiki/indexes/) 생성 및 최신성 검증
python scripts/wiki_build_index.py --check

# 파생 SQLite FTS5 + trigram 증분 색인 생성 및 상태 점검 (선택적 Gemini 하이브리드 임베딩)
python scripts/wiki_index.py build
python scripts/wiki_index.py embed --provider gemini --scope records
# 임베딩이 누락·변경된 기록은 경고로 표시한다 (선택 기능이므로 종료 코드는 바꾸지 않음)
python scripts/wiki_index.py check

# 검색·컨텍스트 브리핑·관계 탐색·건강검진 (records + journal/history + 1-hop 그래프 + 하이브리드 RAG)
python scripts/wiki_query.py context llm-wiki --question "검색 구조" --budget 1200
python scripts/wiki_query.py search "저장소 분리" --project llm-wiki --status accepted --expand-graph --json
python scripts/wiki_query.py search "TLS 만료 갱신 뒤 웹서버 재적용 실패" --engine hybrid --json
python scripts/wiki_query.py search "배치" --scope history --json
python scripts/wiki_query.py relations PWC-0011 --relation supersedes --depth 3
python scripts/wiki_query.py audit
python scripts/wiki_query.py evaluate --engine fts5 --suite all
python scripts/wiki_query.py evaluate --engine hybrid --suite all
python scripts/wiki_lint.py --semantic

# 새 기록 작성 보조 (ID 충돌 방지 · 유사 기록 탐지 · 템플릿 생성)
python scripts/wiki_capture.py next-id WIKI --remote-prs
python scripts/wiki_capture.py similar "SQLite FTS5 증분 색인"

# 로컬 MCP stdio 서버 (표준 라이브러리 전용, 읽기/보조 도구 6종)
python scripts/wiki_mcp.py

# 단위 테스트
python -m unittest discover -s scripts -p 'test_wiki_*.py' -v
```

- **Markdown이 유일한 정본**이다. `.wiki-index/wiki.sqlite`는 Git에서 제외되며, 파일 변경·손상·스키마 불일치 감지 시 증분 갱신 또는 원자적 재빌드가 수행된다.
- 공개 저장소이므로 비공개 대화 원문, 개인정보, 인증 정보, 개인 로컬 경로, 백업 파일을 기록하지 않는다.
- 작업 규칙과 PR·병합 경계는 [AGENTS.md](AGENTS.md) 및 [Wiki/AGENTS.md](Wiki/AGENTS.md)를 따른다.
