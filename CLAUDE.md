# CLAUDE.md

이 저장소의 공통 에이전트 계약은 [AGENTS.md](AGENTS.md)와 [Wiki/AGENTS.md](Wiki/AGENTS.md)가 정본이다. 작업 전 반드시 두 문서를 읽고, 특히 다음 경계를 준수한다.

- 조회 우선: `llm-wiki` MCP 도구(`wiki_context`, `wiki_search`, `wiki_get`, `wiki_relations`) 또는 `Wiki/indexes/README.md` + `python scripts/wiki_query.py context/search`
- 기록 보조: 새 기록 작성 전 `wiki_next_id` / `wiki_similar` 또는 `scripts/wiki_capture.py`로 ID 충돌·중복 점검 후 `scripts/wiki_build_index.py` 갱신
- 공개 안전성: 비공개 대화·개인정보·비밀정보·개인 로컬 경로·백업 업로드 금지
- 변경 경계: 최신 `main`에서 분기한 검토 PR만 생성 (승인 없는 병합·강제 push 금지)
- 정본 구분: 학습 자료/Obsidian 환경은 `guseoh/notes`, AI 장기 기억은 `guseoh/llm-wiki`
- 파생 색인: `.wiki-index/wiki.sqlite`는 Git 제외 캐시(커밋 금지)
