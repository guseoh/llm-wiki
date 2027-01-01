---
id: PRJ-LLM-WIKI
type: project
project: llm-wiki
status: active
created_at: 2026-11-03
updated_at: 2027-01-02
evidence_level: source-verified
sources:
  - https://github.com/guseoh/cs
  - https://github.com/guseoh/cs/pull/10
  - https://github.com/guseoh/cs/actions/runs/44237946734
  - https://github.com/guseoh/cs/actions/runs/41600021909
  - https://github.com/guseoh/cs/pull/19
  - https://github.com/guseoh/cs/pull/112
  - https://github.com/guseoh/cs/actions/runs/45943919468
depends_on: []
supersedes: []
related_to: [WIKI-0001, WIKI-0002, WIKI-0004, WIKI-0005, WIKI-0006, WIKI-0007, WIKI-0008, WIKI-0009, WKL-0001, WKL-0002, WKL-0003]
---

# LLM Wiki 프로젝트 스냅샷

## 현재 상태 (2026-11-24)

- Markdown 중심 Wiki와 첫 검증 도구는 [PR #10](https://github.com/guseoh/cs/pull/10)으로 2026-11-03에 `main`에 병합됐다. 병합 커밋은 [014efc5](https://github.com/guseoh/cs/commit/014efc500aae9fca927ffe822beff7d050cbceef)다.
- [수집 워크플로](../../.github/workflows/wiki-intake.yml)는 예약 실행과 수동 실행을 지원한다. 11월 18일 [실행 기록](https://github.com/guseoh/cs/actions/runs/44237946734)은 성공으로 표시되지만 기존 [후보 PR #19](https://github.com/guseoh/cs/pull/19)가 열려 있어 수집·저널 갱신·PR 생성 단계는 건너뛰었다.
- 소유자가 공개 Issue로 전달한 후보는 [handoff 워크플로](../../.github/workflows/wiki-handoff.yml)를 거쳐 리뷰 PR로 들어간다. [11월 3일 실행](https://github.com/guseoh/cs/actions/runs/41600021909)에서 후보 생성과 PR 생성 단계의 성공을 확인했다.
- 기존 검색의 진입점은 [Wiki 인덱스](../index.md)다. 프로젝트 스냅샷, 결정 ID, 관련 근거를 함께 읽는다.

## 확정된 결정

- [WIKI-0008](../decisions/WIKI-0008.md) — 기존 학습 저장소를 notes로 이름 변경하고 신규 공개 llm-wiki를 구축하며 다중 에이전트 규칙 및 검색을 고도화한다. 이관은 아직 미실행이다.
- [WIKI-0001](../decisions/WIKI-0001.md), [WIKI-0002](../decisions/WIKI-0002.md)는 동일 저장소 운영의 역사적 근거이며 목표 아키텍처 결정에서는 대체되었다.

## 제약 조건

- 공개 자료에서 확인 가능한 근거와 공개 가능한 요약만 기록한다. 비공개 대화와 인증 정보는 제외한다.
- 후보와 기존 결정은 [검토·승인 절차](../capture-policy.md)를 따른다. 클라이언트 간 공유는 GitHub 접근과 현재 문서 조회가 필요하다.
- Vault의 로컬 적용은 [멀티기기 Git 동기화 규칙 (notes)](https://github.com/guseoh/notes/blob/main/.github/OBSIDIAN_SYNC.md)에 따라 개별 확인한다.

## 미해결 질문과 다음 작업

- 후보 PR #19는 종료되었으며 미병합 상태임을 2026-11-24 확인했다. 과거 후보의 실제 반영은 별개로 취급한다.
- Wiki 도구의 CI, GitHub 병합, 기기별 Vault 반영을 각각 검증한다.

## 근거와 검증 범위

- 2026-11-03의 스냅샷은 병합 전 상태를 기록했다. 확인 가능한 현재 근거를 2026-11-18에 대조했으며 [월별 이력](../history/2026-11.md)에 시점을 남겼다.
- 확인 범위는 공개 GitHub의 PR 상태, 실행 단계, 대상 파일과 로컬 검증이다. 비공개 대화 접근이나 운영 런타임을 검증하지 않았다.

## 2026-11-24 Wiki PR 브랜치 수명주기

- [WIKI-0004](../decisions/WIKI-0004.md): 승인된 Wiki PR 병합 후 안전한 일회성 원격 브랜치 삭제 및 재확인을 완료 기준으로 확정했다. 최초 조회 당시 자동 head 브랜치 삭제 설정은 꺼져 있었다. 후속 조회에서 자동 head 삭제 활성화, 원격 main 단독 유지, 열린 PR 0개를 확인했다. 이 상태는 V2 작업 시작 전 스냅샷이며 로컬 동기화는 별도다.

- [WIKI-0005](../decisions/WIKI-0005.md): 공통 규칙과 프로젝트 정책 분리, main 중심 수명주기, 누락 방지 및 생성 후 검증으로 V2 개선을 진행한다. 구현·CI·병합·브랜치 정리는 PR 근거에서 각각 확인한다.

- [WIKI-0006](../decisions/WIKI-0006.md): 한국어 및 문서 유형별 상세 작성 기준을 확정했다. 기존 프로젝트별 기록 범위는 유지하며 중요한 기록의 맥락 복원 가능성을 우선한다.

## 2026-11-27 프로젝트 공통 Obsidian 접근

- [WIKI-0007](../decisions/WIKI-0007.md): 프로젝트 AGENTS.md를 진입점으로 활용하고 공식 스킬·CLI 또는 GitHub 원문으로 접근한다. 기존 정책과 검증 경계는 유지한다. 사용자 보고상 로컬 CLI와 Claude Code·Antigravity 플러그인 활성화가 성공했으나 Codex 실제 활성화, 각 앱의 종단간 연결은 미확인이다. 최초 기록 당시 규칙 변경의 CI·병합·로컬 반영도 미확인이었다.
- 후속 확인: [PR #112](https://github.com/guseoh/cs/pull/112) 검증·병합 및 임시 브랜치 자동 삭제 완료. 사용자가 제공한 실행 결과에서 현재 기기 Git 동기화와 Obsidian CLI를 통한 WIKI-0007 읽기 성공을 확인했다. ChatGPT의 GitHub 경유 접근 및 기록은 검증되었으며 다른 기기와 각 로컬 에이전트의 규칙 로드는 미검증이다.

## 2026-12-24 저장소 분리와 V3 설계

- 사용자 확정: 기존 공개 cs는 notes로 이름 변경, 신규 공개 llm-wiki 생성, 기존 Obsidian 학습 환경과 학습 원칙 보존, Claude Code·Codex·ChatGPT 등의 전역 규칙 및 검색 고도화. [WIKI-0008](../decisions/WIKI-0008.md)을 따른다.
- 확인 범위: 기준 main SHA의 파일 및 브랜치/PR 변경 경로, 현행 정책과 검색 코드, 참고 프로젝트. 마이그레이션·CI 실행·실기기 동기화·전역 규칙 설치·검색 구현은 미실행이며, 기존 cs/main이 전환 전 운영 정본이다.
- 다음 작업: 최신 refs/미병합 작업 및 ID 충돌 원장, 백업·쓰기 경로 검증부터 진행한다. 이후 신규 Wiki 이관을 검증한 뒤 학습 저장소 정리와 이름 변경을 수행한다.

### 분리 준비 점검

[분리 준비 원장](../history/2026-12-24-llm-wiki-migration-phase-0.md)에 원격 기준 SHA, 13개 PR, 3개 중복 ID, 파일 및 자동화 이관 대상과 백업 검증을 기록했다. 15개 브랜치 Git 백업은 복원 검증을 통과했다. 초안 PR 최신 ref와 양 기기 Vault 전체 백업, 쓰기 정지가 남아 이관은 대기 중이다.

## 2026-12-24 분리 전환 및 V3 기반 반영

- 기존 `guseoh/cs`를 [`guseoh/notes`](https://github.com/guseoh/notes)로 이름 변경(공개 유지)하고 [분리 PR #175](https://github.com/guseoh/notes/pull/175)로 Wiki 전용 492개 파일을 분리했다.
- 독립 공개 저장소 [`guseoh/llm-wiki`](https://github.com/guseoh/llm-wiki)에 492개 파일 이력(`9a00077e`)을 추출하고, [PR #1](https://github.com/guseoh/llm-wiki/pull/1)(V3 기반, SQLite FTS5 + trigram 파생 색인, 교차 저장소 링크 정리, 전역 에이전트 템플릿) 및 [PR #2](https://github.com/guseoh/llm-wiki/pull/2)(`WIKI-0008`, Phase 0 원장)를 CI 검증 후 병합했다.
- `PWL-0049`를 색인 표에 정식 등록하고 파생 색인의 불릿 링크 인식을 보강했다.


## 2027-01-01 Wiki 기록 스킬 일원화

- [WIKI-0009](../decisions/WIKI-0009.md): `agent-skills`의 `wiki-capture`를 폐기하고 Wiki 기록 지침을 `llm-wiki` 스킬로 일원화하기로 확정했다. 반영 PR은 작성 시점에 필수 CI 성공·미병합 상태였으며 설치본 제거는 별개다.

## 2027-01-01 자동 수집 멈춤 표시

- [WKL-0002](../lessons/WKL-0002.md): 열린 수집 PR 때문에 건너뛴 실행도 성공으로 표시돼 11월과 12월 말에 멈춤을 놓치기 쉬웠다. [PR #57](https://github.com/guseoh/llm-wiki/pull/57)부터 건너뛰면 경고하고, 3일 이상 막히면 실패로 표시한다. 새 수집 항목은 저널의 병합 PR 목록 안에 추가한다.
- 병합 후 수동 실행의 정상 수집은 확인했다. 예약 실행에서의 경고·실패 표시는 미확인이다.
- 수집 PR은 봇이 만들어 검증 실행에 승인이 필요했다(#48, #58). CI 승인과 병합은 사용자가 결정한다.

## 2027-01-01 임베딩 없는 새 기록의 검색 순위

- [WKL-0003](../lessons/WKL-0003.md): 기본 검색이 임베딩 없는 새 기록을 키워드 검색보다 못 찾던 문제를 [PR #60](https://github.com/guseoh/llm-wiki/pull/60)에서 고쳤다. 새 기록 평가 문항 8개는 상위 5위 기준 0개에서 6개로 늘었다.
- 같은 PR에서 여러 프로세스가 동시에 검색할 때의 색인 교체 실패도 고쳤다. 로컬 재현에서 24건 중 4건이던 실패가 0건이 됐다.
- 임베딩은 2027-01-01 기준 34건이 없고 7건이 오래됐다. 채우는 작업은 하지 않았다.

## 2027-01-02 검색 결합 방식 변경

- 기본 검색이 키워드와 의미 검색의 순위만 합치던 방식을, 점수를 0~1로 맞춰 절반씩 더하는 방식으로 바꿨다([PR #62](https://github.com/guseoh/llm-wiki/pull/62)). 110문항의 상위 5위 적중은 96개에서 105개, 1위 적중은 77개에서 87개로 늘었다. 근거와 한계는 [WKL-0003](../lessons/WKL-0003.md)에 있다.
- 임베딩은 2027-01-01에 한 기기에서 386개 기록을 모두 채웠다. 색인은 Git에 올리지 않으므로 다른 기기는 따로 채워야 한다.
- `--scope all` 검색에서 점수 크기가 달라 한쪽이 밀리던 문제도 고쳤다. 각 묶음의 최고점을 기준으로 섞는다. 기본 검색의 상위 5위에서 기록은 60문항 중 11개에서 54개로 늘고, Journal·이력은 40문항 중 31개에서 25개로 줄었다. 키워드 검색에서는 기록이 46개에서 44개로 줄고, Journal·이력이 3개에서 22개로 늘었다.

## 2027-01-02 키워드 점수 결함 수정

- 두 글자 단어가 다른 단어의 일부에 걸리던 문제, 키워드 결과를 30위에서 자르던 문제, 결과 개수에 따라 순위가 바뀌던 문제를 고쳤다([PR #64](https://github.com/guseoh/llm-wiki/pull/64)). 47문항의 상위 5위 적중은 43개에서 45개가 됐다. 원인과 한계는 [WKL-0003](../lessons/WKL-0003.md)에 있다.
- 평가용 질문 벡터를 로컬에 저장해 다시 쓴다. 이전에는 전체 평가 한 번에 API를 60회 호출했다.
- 확인하지 못한 것: 하루 한도를 모두 써서 60문항 전체의 하이브리드 평가는 실행하지 못했다.
