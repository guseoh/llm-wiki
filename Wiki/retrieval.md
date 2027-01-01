# Wiki 검색과 근거 확인

1. [Wiki 인덱스](index.md)에서 프로젝트를 찾고 스냅샷의 확인 날짜와 범위를 읽는다.
2. 질문에 맞는 결정, 교훈, 이력의 ID를 조회한다. 결정의 배경과 대안은 해당 기록 본문에서 확인한다.
3. `depends_on`은 전제, `supersedes`는 대체, `related_to`는 맥락이다. 대체 기록을 읽을 때 화살표 방향을 확인한다.
4. 근거 링크를 열고 소스·병합·CI·배포·실사용의 검증 범위를 각각 표시한다. 확인일이 오래됐으면 현재 상태를 다시 대조한다.
5. 공개 가능한 새 사실을 반영하려면 [handoff 계약](handoff.md)과 [기록 정책](capture-policy.md)을 따른다.

| 확인할 질문 | 출발점 |
| --- | --- |
| 선택 이유와 대안 | [WIKI-0002](decisions/WIKI-0002.md), [BLR-0012](decisions/BLR-0012.md) |
| 과거 실패와 해결 | [PWL-0010](lessons/PWL-0010.md) |
| 대체된 결정 | [PWC-0013](decisions/PWC-0013.md) → [PWC-0011](decisions/PWC-0011.md) |
| 마지막으로 확인한 상태 | [PRJ-LLM-WIKI](projects/llm-wiki.md)와 공개 실행 내역 |
| 포트폴리오에 설명할 설계 근거 | [PWC-0130](decisions/PWC-0130.md)의 배경·대안·출처 |

## 로컬 클론에서 실행

```bash
python scripts/wiki_query.py search "OCI Always Free 장기 운영" --project pawcycle
python scripts/wiki_query.py relations PWC-0011 --relation supersedes --depth 3
python scripts/wiki_query.py audit
python scripts/wiki_query.py evaluate
```

검색기는 Markdown 인덱스, 제목, 본문을 사용하고 ID를 직접 찾는다. 관계 명령의 JSON 출력은 원본을 수정하지 않으며, 인접한 들어오는·나가는 관계를 확인하거나 인수인계 자료에 활용할 수 있다. `audit`의 중복 후보는 같은 프로젝트의 정규화된 제목을 비교한 결과다. 오래된 스냅샷은 `updated_at`으로 고르는 검토 후보다. 각 후보는 [출처](schema.md)를 대조한 다음 수정 여부를 판단한다.

[검색 회귀 사례](search-cases.json)는 대상 ID, 상태, 근거 문구를 확인한다. 이 평가는 고정된 질의의 후보 탐색을 검증한다. 외부 출처의 현재 가용성과 각 서비스의 답변 정확도는 별도로 확인해야 한다.

[의미 검색 사례](search-cases-semantic.json)는 바꿔 말한 질문으로 찾는지 본다. `recent-record`는 임베딩이 아직 없던 새 기록을 기준으로 골랐고, `sampled`는 무작위로 뽑은 기록에 결합 방식을 비교하기 전 질문을 붙였다. 찾지 못한 질문도 남겨 둔다. 하이브리드 평가는 질문 벡터를 `.wiki-index/eval-query-vectors.json`에 저장해 다시 쓴다. `WARNING`이 나오면 일부 문항이 키워드 검색으로만 처리된 것이므로 하이브리드 결과로 보지 않는다. 통과율을 높이려고 질문을 기록 제목에 맞춰 바꾸지 않는다. `python scripts/wiki_query.py evaluate --suite all --engine hybrid`로 확인한다.

하이브리드 검색은 키워드 점수와 의미 유사도를 질의마다 0~1로 맞춰 절반씩 더한다. 그래서 한쪽에서만 뚜렷하게 맞는 기록도 상위에 남는다. 임베딩이 없는 기록은 키워드 점수만으로 판단하므로, 의미로만 찾을 수 있는 질문에는 여전히 임베딩이 필요하다.

### 첫 검색이 약할 때

결과가 없거나 상위 결과의 제목·요약이 질문과 맞지 않으면 동의어, 한국어↔영어 기술 용어, 핵심 명사로 바꿔 **한 번 더** 검색한다. 다른 프로젝트나 `shared`에 있을 수 있으면 프로젝트 필터를 뺀다. 그래도 없으면 `--scope all`로 Journal과 이력까지 확인하되 미검증 자료로 구분한다. 이때 기록과 Journal·이력은 각자의 최고점을 기준으로 섞이므로, 표시된 `score`를 서로 비교하지 않는다. 끝까지 찾지 못하면 기록이 없다고 밝히고 시도한 검색어를 적는다. 추정으로 채우지 않는다.

`keyword search only (FTS5)` 안내는 의미 검색이 실행되지 않았다는 뜻이며 사유가 함께 표시된다. MCP는 결과 뒤의 별도 안내로, CLI는 표준 오류로 전달하므로 결과가 0건이어도 확인할 수 있다.

## 클라이언트에서 읽기

| 클라이언트 | 접근 경로 |
| --- | --- |
| ChatGPT | GitHub 연결 또는 접근 가능한 공개 [Wiki 인덱스](https://github.com/guseoh/llm-wiki/blob/main/Wiki/index.md) |
| Codex | 로컬 Vault 및 공식 Obsidian CLI(허용 시), 최신 Git 작업 복사본 또는 GitHub 원문 |
| Claude | Claude Code/Cowork에서 허용된 로컬 Vault 또는 GitHub 원문; 일반 채팅은 허용된 연결 |
| Antigravity | 프로젝트 규칙과 설치된 공식 Obsidian 스킬, 허용된 로컬 CLI 또는 GitHub 원문 |

CLI 사용 전 앱 실행·권한·Vault 이름 및 최신성 확인이 필요하다. 접근 방법과 안전 경계는 [실행 계약](AGENTS.md#obsidian-및-클라이언트-접근)을 따른다. 프로젝트 지침을 사용하면 매번 동일 프롬프트를 입력할 필요가 없지만 실제 지침 로드와 권한은 별도로 검증한다.

공통 요청 예시: “최신 `main`의 Wiki 인덱스에서 프로젝트와 관련 ID를 찾고 근거를 읽어줘. 대체 관계, 결정 상태, 확인 날짜를 명시하고 실제 운영 확인 여부를 구분해줘.” 권한이나 연결이 없는 클라이언트는 접근 가능한 원문을 명시하고 이전 대화에서 검색 결과를 추정하지 않는다.

Obsidian에서 [Wiki 결정 탐색 Base](decision-dashboard.base)를 열면 프로젝트별 결정, 관계, 최근 갱신 및 재확인 후보를 볼 수 있다. 편집은 해당 노트와 기존 리뷰 절차에서 이뤄진다.

## 출처와 확인 범위

- `relations --relation supersedes --depth 3`은 선택한 기록부터 대체 관계를 양방향으로 탐색한다. 출력된 간선은 새 결정에서 옛 결정으로 향한다.
- 검색 회귀 사례는 본문 근거에 더해 일부 출처 URL의 frontmatter 등재, 대체 대상 상태와 순위를 확인한다. 출처의 현재 외부 상태는 사용 시 다시 읽는다.
- `audit`의 HTTPS 출처 누락은 검토 후보로 취급한다. 본문 근거를 먼저 확인하며 기록의 승인 상태를 자동 변경하지 않는다.
- PawCycle의 [PR #552](https://github.com/guseoh/pawcycle-commerce/pull/552) 병합, [운영 Issue #470](https://github.com/guseoh/pawcycle-commerce/issues/470) 열림, [재입고 이메일 Issue #548](https://github.com/guseoh/pawcycle-commerce/issues/548)의 설계 승인·구현 대기는 2026-11-18 공개 원본과 각각 대조했다. 이 확인은 운영 동작 검증과 별개다.
