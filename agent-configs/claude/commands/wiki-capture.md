---
description: 현재 세션의 핵심 설계 결정·교훈을 정리해 guseoh/llm-wiki 검토 PR 초안으로 캡처합니다.
---

현재 대화와 작업 내용을 점검해 `guseoh/llm-wiki`에 남길 가치가 있는 결정(`decision`), 교훈(`lesson`), 지식(`knowledge`)을 추출하고 검토 PR 초안을 준비하라.

1. **공개 안전성 및 정책 확인**: `{{LLM_WIKI_PATH}}\Wiki\capture-policy.md`(`full`/`design-only`/`manual`)를 확인하고 비공개 대화 원문, 개인정보, 토큰/비밀값, 개인 로컬 경로(`C:\Users\<name>\...`)를 절대 포함하지 않는다.
2. **중복·ID 충돌 점검**:
   - `llm-wiki` MCP의 `wiki_similar`, `wiki_next_id` 또는 `python scripts/wiki_capture.py similar "<제목>" --project <project>` / `next-id <PREFIX> --remote-prs`를 먼저 실행한다.
   - 기존 기록의 대체(`supersedes`)가 필요한지 판단한다.
3. **사용자 확인 후 초안 PR 생성**:
   - 먼저 추출한 후보(유형, 프로젝트, 제목, 핵심 근거 3줄, `supersedes` 여부)를 보여주고 승인을 받는다. (인자로 `$ARGUMENTS`가 주어졌으면 해당 주제에 집중한다.)
   - 승인 시 최신 `main`에서 임시 브랜치를 분기하고 `wiki_capture.py scaffold`로 작성한 뒤 아래 검증을 모두 통과시킨다:
     - `python scripts/wiki_build_index.py`
     - `python scripts/wiki_validate.py`
     - `python scripts/wiki_index.py build`
     - `python -m unittest discover -s scripts -p 'test_wiki_*.py' -v`
   - 검토 PR만 생성하고 **사용자 명시 승인 없이 병합하거나 강제 push하지 않는다.**
