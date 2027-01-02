---
id: PRJ-HERMIT
type: project
project: shared
status: active
created_at: 2026-11-27
updated_at: 2027-01-02
evidence_level: source-verified
capture_mode: manual
sources:
  - https://github.com/guseoh/hermit
  - https://github.com/guseoh/hermit/commit/dc07cb3
  - https://github.com/guseoh/hermit/commit/b12629b
  - https://github.com/guseoh/hermit/blob/b12629b/docs/design/hermit-master-plan.md
  - https://github.com/guseoh/hermit/blob/e893b27b975f4695cac6865ca533669eb8b43850/docs/handoff.md
  - https://github.com/guseoh/hermit/blob/e893b27b975f4695cac6865ca533669eb8b43850/main.cjs
  - https://github.com/guseoh/hermit/blob/e893b27b975f4695cac6865ca533669eb8b43850/renderer.js
  - https://github.com/guseoh/hermit/blob/e893b27b975f4695cac6865ca533669eb8b43850/workspace.js
  - https://github.com/guseoh/hermit/blob/e893b27b975f4695cac6865ca533669eb8b43850/panels.js
  - https://github.com/guseoh/hermit/blob/e893b27b975f4695cac6865ca533669eb8b43850/renderer/agents/orchestrator.mjs
  - https://github.com/guseoh/hermit/blob/59712bf060192dbd8aac59339d2d8dec827c8500/renderer/agents/orchestrator.mjs
  - https://github.com/guseoh/hermit/blob/59712bf060192dbd8aac59339d2d8dec827c8500/renderer/views/approval-dock.mjs
  - https://github.com/guseoh/hermit/blob/59712bf060192dbd8aac59339d2d8dec827c8500/renderer/core/composer-queue.mjs
  - https://github.com/guseoh/hermit/blob/59712bf060192dbd8aac59339d2d8dec827c8500/renderer/views/composer-dock.mjs
  - https://github.com/guseoh/hermit/blob/59712bf060192dbd8aac59339d2d8dec827c8500/renderer/views/chat-tab.mjs
  - https://github.com/guseoh/hermit/blob/59712bf060192dbd8aac59339d2d8dec827c8500/renderer/views/agent-usage.mjs
  - https://github.com/guseoh/hermit/blob/59712bf060192dbd8aac59339d2d8dec827c8500/renderer/core/statusbar-config.mjs
  - https://github.com/guseoh/hermit/blob/59712bf060192dbd8aac59339d2d8dec827c8500/workspace.js
  - https://github.com/guseoh/hermit/blob/59712bf060192dbd8aac59339d2d8dec827c8500/palette.js
  - https://github.com/guseoh/hermit/blob/59712bf060192dbd8aac59339d2d8dec827c8500/main/handoff-context.cjs
  - https://github.com/guseoh/hermit/pull/31
  - https://github.com/guseoh/hermit/pull/27
  - https://github.com/guseoh/hermit/pull/106
  - https://github.com/guseoh/hermit/pull/107
  - https://github.com/guseoh/hermit/pull/113
  - https://github.com/guseoh/hermit/pull/132
  - https://github.com/guseoh/hermit/pull/143
  - https://github.com/guseoh/hermit/pull/147
  - https://github.com/guseoh/hermit/pull/148
  - https://github.com/guseoh/hermit/pull/149
  - https://github.com/guseoh/hermit/pull/156
  - https://github.com/guseoh/hermit/pull/158
depends_on: []
supersedes: []
related_to: [PRJ-DEVELOPMENT-TOOLING, SHD-0001, SHK-0003, SHD-0002, SHK-0004, SHD-0015, SHL-0001, SHD-0016, SHD-0017, SHD-0018, SHL-0002, SHL-0003, SHL-0006, SHK-0025, SHL-0007, SHD-0020, SHD-0021, SHL-0012, SHD-0022, SHK-0026]
---

# Hermit (Windows 에이전트 IDE)

## 현재 상태 (2026-12-04)

> **후속 사용자 기준:** 사용자가 제공한 2026-12-04 재설계 문서를 이후 검토의 우선 기준으로 삼는다. 핵심 방향은 프로젝트/작업 중심에서 터미널 중심으로 전환하고 기존 실행 모델과 저장소를 재사용하며 Electron을 유지하는 것이다. 앞선 독립 Daemon·Tauri·세션 분리 제안은 현행 계획의 필수 범위가 아니므로 참고 후보로만 취급한다. 문서 전체 및 비공개 세부 사항은 중앙 Wiki에 복제하지 않는다. 구현 완료와 실측은 원본 작업 브랜치에서 별도 확인한다.

- 기준 소스: [Hermit main 커밋 e893b27](https://github.com/guseoh/hermit/commit/e893b27b975f4695cac6865ca533669eb8b43850); 주요 실행·UI 파일 및 인수인계 문서 부분 정적 검토.
- **현행 제품은 Terminal-first**: 11월 30일~12월 1일 UI 개편 기록(PR #6)과 현재 `workspace.js`는 자체 채팅 UI 제거, Codex·Claude Code·agy 실제 TUI 사용, Claude session ID와 Codex thread ID 재개를 명시한다. `codex-host.cjs`는 사용량 조회용이다. README의 과거 채팅 설명은 현행 코드와 불일치한다.
- `panels.js`는 통합 분할 트리 및 탭 모델, `renderer/core/pty-bridge.mjs`는 명시적 대상 터미널 붙여넣기, `renderer/agents/orchestrator.mjs`는 Hook 및 Handoff 기반 다단계 파이프라인을 이미 제공한다. 신규 기능으로 다시 계획하지 않는다.
- `main.cjs`는 Pane ID로 PTY를 소유하고 출력을 IPC로 즉시 전달하며 창이 실제 닫힐 때 세션을 종료한다. 트레이 숨김은 실제 종료와 다르다. `renderer.js`의 Pane 제거는 PTY 종료 요청과 연결된다. 대량 출력·재연결·메모리 위험은 후보이며 런타임에서 재현하지 않았다.
- 인수인계 문서상 배포 기준 v0.1.15, 패키지 파일 표기 0.1.2. 인수인계 문서의 166개 테스트 통과 및 11월 29일 성능 수치는 과거 보고이며 이번 작업에서 다시 실행하지 않았다.
- **다음 구조 변경 제안(미확정):** 기존 Terminal-first 및 단일 분할 트리 유지, PTY Session과 View 식별자 분리, 출력 큐·흐름 제어, 명시적인 attach/detach/terminate 계약, 기존 orchestration의 런타임 책임 분리. 독립 Daemon 및 Tauri 전환은 측정과 PoC 이후 판단한다. 상세 외부 구현 대조는 [SHK-0003](../knowledge/SHK-0003.md)의 12월 4일 보충 기록 참조.
- 이번 작업에서 구현 변경, 설치, 테스트, 성능 측정, 출시를 수행하지 않았다. 과거 개선안의 현재 완료 여부는 소스별 검증이 필요하며 아래 11월 27일 기록을 최신 미해결 목록으로 해석하지 않는다.

## 과거 상태 (2026-11-27)

- **저장소 및 기준 버전:** 공개 저장소 [guseoh/hermit](https://github.com/guseoh/hermit) 기준 커밋 `dc07cb3`(배포본 v0.1.7, `package.json` 로컬 버전 표기는 `0.1.2`이며 CI에서 동적 계산)의 전체 코드를 심층 검토하고, 개선·확장 마스터 플랜을 [docs/design/hermit-master-plan.md](https://github.com/guseoh/hermit/blob/b12629b/docs/design/hermit-master-plan.md)(커밋 `b12629b`)로 `main`에 반영했다.
- **확인된 구현 범위:** Electron 45 기반 프레임워크·번들러 없는 바닐라 구조(`node-pty`, `@xterm/xterm` 6, `electron-updater`, 지연 로드 TipTap 3) 위에 공용 Codex App Server 멀티플렉싱(`codex-host.cjs`), 지속 Claude Code stream-json 세션(`claude.cjs`), Named Pipe TUI 훅(`agent-hooks.cjs`), Git worktree 격리·임시 인덱스 기반 체크포인트(`checkpoints.cjs`), PowerShell 5.1 OSC 777 명령 결과 구조화(`prompt.ps1`), 통합 WorkArea 탭/분할(`panels.js`), Orca 기반 단색 디자인 시스템(`styles.css`)이 구현되어 있다.
- **미구현·제안 상태:** [SHK-0003](../knowledge/SHK-0003.md) 및 `docs/design/hermit-master-plan.md`에 정리된 Stage A~D 개선안(버그 수정, 10대 UI/UX 마찰 해소, 점진적 ES 모듈 분리, 파일 탐색기·경량 코드 탭, Google Antigravity `agy` 3번째 프로바이더 연동 등)은 **설계·제안 단계**이며 코드 구현·테스트·런타임 검증은 아직 수행하지 않았다.

## 확정된 결정

- 현재까지 `guseoh/hermit`의 개별 구현 범위나 Stage 착수 순서를 확정하는 독립 Decision은 아직 등록하지 않았다.
- 공통 개발 환경 도구의 기존 결정은 [SHD-0001](../decisions/SHD-0001.md)을 유지한다.
- 마스터 플랜 작성 과정에서 사용자와 **점진적 모듈 분리(수정·신규 도메인부터 번들러 없는 ES Modules + 경량 Store로 분리)** 방향과 **타 에이전트 IDE(Orca, T3 Code, Conductor, Codex App, Claude Code Desktop, Google Antigravity) 패턴의 선별 반영** 원칙에 합의했다([SHK-0003](../knowledge/SHK-0003.md)).

## 제약 조건

- **Windows PowerShell 5.1 · 초경량 메모리 · 로컬 BYOS CLI 원칙:** 클라우드 VM·SSH 원격 호스트·모바일 앱·Slack 봇·Monaco 에디터·다국어 i18n·플러그인 마켓 등은 범위 밖으로 제외한다.
- **패키징 및 데이터 호환:** `node-pty`와 `.ps1` 스크립트 제약으로 `asar: false`를 사용하며, 앱 데이터 경로(`%APPDATA%\powershell-workbench`)와 `appId`는 기존 설치본 호환을 위해 유지한다.
- **11월 27일 당시 코드 결함(현재 재검증 필요):** 공용 Codex 세션에서 `turn/completed` 시 타 스레드 대기 승인이 초기화되는 버그(`agent.cjs:176-180`), `changes.cjs:588`의 실제 `0x00` NUL 바이트, Claude 프로세스 트리 미정리(`claude.cjs`), Claude TUI 복귀 시 대화 미동기화, 체크포인트 되돌리기 취소 중 턴 시작 경합, 매초 `localStorage` 전체 직렬화(`renderer.js:26-35`), 3,757줄 단일 전역 `workspace.js` 구조가 확인되었다.

## 당시 미해결 질문과 다음 작업 (2026-11-27)

- **Q1 (터미널 모델 통합):** 작업 하단 접이식 터미널(또는 에디터 분할 탭) 1원화 + 플로팅 단축키 보조 유지 vs 2트랙 유지(중복 버튼 3곳 정리).
- **Q2 (Worktree 환경 자동화):** `.worktreeinclude` 파일 복사 + Windows 디렉터리 정션(`node_modules`) 선택 공유 도입 여부.
- **Q3 (경량 코드 뷰어/편집기):** CodeMirror 6 지연 로드 도입 vs 외부 에디터 연동 + 내부 읽기 전용 뷰어 유지.
- **Q4 (착수 우선순위):** Stage A(치명 버그·성능·즉시 체감 UX) 선행 여부.
- **Q5 (Google Antigravity 연동 범위):** 벤치마크 UX 패턴 선별 도입에 더해 `agy` CLI를 3번째 에이전트 프로바이더로 연동할지 여부.

## 11월 27일 당시 근거와 검증 범위

- **소스 검증 완료:** `guseoh/hermit` 커밋 `dc07cb3`의 메인·프리로드·렌더러·PowerShell·스타일·문서(`docs/handoff.md`, `docs/history.md`, `docs/STYLEGUIDE.md`, `docs/design/`) 전수 정독 및 `changes.cjs` NUL 바이트(588행) 직접 확인. 문서 커밋 `b12629b`의 `main` 반영 확인.
- **미검증:** 이번 분석·문서화 과정에서 Hermit 앱 실행, `npm test`, `node test/ui-smoke.cjs`, 자동 업데이트 및 실제 Codex·Claude·`agy` CLI 호출은 새로 실행하지 않았다.

## 2026-12-05 — 터미널 중심 재설계 배포 후 점검

기준: [main 6dce2c0](https://github.com/guseoh/hermit/commit/6dce2c0369e403cf595ebff16660290e4127faac), [개편 PR #17](https://github.com/guseoh/hermit/pull/17), [CI 경로 수정 PR #18](https://github.com/guseoh/hermit/pull/18). 기준 e893b27 이후 29개 커밋이며 두 PR 병합 및 해당 main의 Release 실행 #27 성공을 확인했다. 워크플로 버전 계산상 v0.1.29이다. 실제 설치 파일·사용자 PC는 독립 확인하지 않았다.

- 구현 확인: 공통 터미널 표시 모델의 네 상태 축, 터미널 중심 목록, 탭 배치 프리셋 및 최대화, 출력 펌프와 ACK 흐름 제어, WebGL 해제, 청크 기반 사용량 집계, 업데이트 정보, 구조화 인계 및 파이프라인 저장/복원, 외부 PowerShell 상태 조회. 기존 독립 Daemon·전면 프레임워크 전환은 필수 범위가 아니다.
- 실제 기본 패널 단축키는 Alt+1/Alt+2이며 기존 Ctrl+B/Ctrl+L 제안과 다르다. 이는 소스에서 확인한 구현 상태이지 별도 사용자 정책 변경을 확정하는 기록이 아니다.
- 검증 범위: 병합 PR에서 단위 테스트 255개 및 UI 스모크 통과를 보고했다. 실제 CLI 전체 파이프라인, 실제 재시작 복원, Zellij 실기는 미확인이라고 명시했다. 정적 분석에서 기능 완성도와 동작 보장을 구분한다.
- 후속 후보(미확정): 붙여넣기와 자동 제출 간 확인 가능한 경계, 병렬 결과 선택과 실제 반영 증거 연결, 파이프라인 저장 오류 및 이벤트 중복 처리, 터미널 목록의 안정적인 키 기반 부분 갱신, 프로젝트 경로 정규화, 외부 제어 권한·ACL 검증, Windows IME·대량 출력·업데이트 중 작업 보존 실기. 상세 재사용 원리는 [SHK-0003](../knowledge/SHK-0003.md)의 후속 절 참조.

## 2026-12-07 — OMH 비교 재검토와 V2 범위

- 최신 기준 [Hermit main 59712bf](https://github.com/guseoh/hermit/commit/59712bf060192dbd8aac59339d2d8dec827c8500), [PR #31](https://github.com/guseoh/hermit/pull/31), [v0.1.46](https://github.com/guseoh/hermit-releases/releases/tag/v0.1.46). 위의 채팅 제거 이력은 과거 상태이며 M3에서 Claude·Codex 네이티브 채팅과 터미널 양방향 전환이 다시 도입됐다.
- 현재 구현: Spaces 트리/우선순위·상태 필터·셸 숨김, 통합 팔레트, 칸반, 분할과 레이아웃 프리셋, 글로벌 승인, 스마트 컴포저/큐, 체크포인트, CLI/Skill 진단, Worktree hooks, localhost 미리보기, 기존 파이프라인·역할·경쟁형 병렬·지문 기반 검증·전달 확인. 신규 구현으로 중복 계획하지 않는다.
- 사용자 확정: [SHD-0002](../decisions/SHD-0002.md) — 푸터 사용량 디자인과 표시·설정 유지. V1 U19 제외.
- 남은 제안: P0 승인 구분·큐 전송 실패/불명 복구, P1 협업형 DAG 및 실행 계약/Evidence, 역할 정책, P2 Issue 기반 실행 및 제한적 UI 개선. 기존 Wiki/Handoff 활용 우선. 별도 기억 저장소와 프레임워크 변경 제외 후보. 상세 근거와 Phase 0~6은 [SHK-0003의 후속 기록](../knowledge/SHK-0003.md#2026-12-07--oh-my-hermes-비교-및-v2-중복-제거).
- Release CI 성공과 PR #31 테스트 322/322 보고를 확인했다. 소스 정적 검토만 수행했으며 V2 구현, 실제 Windows 실행 및 최신 전체 CLI 검증은 미수행이다. 기존 과거 기록은 이력으로 보존한다.

## 2026-12-07 — 기술 글 주제 추출

- Hermit·OMH 비교에서 출발한 [독립 기술 블로그 글 주제 51개](../knowledge/SHK-0004.md)를 별도 기록했다. 사용자는 연재가 아닌 독립 글 작성 방식을 확정했다. 우선 추천 15개와 DAG 첫 글 목차는 제안이며 실제 글 작성 및 발행은 미확인이다. 프로젝트 구현 계획과 분리한다.

- 2026-12-07 확장 벤치마킹: [SHK-0003의 멀티 에이전트 하네스 비교](../knowledge/SHK-0003.md#2026-12-07--멀티-에이전트-하네스-확장-벤치마킹)에서 Crewplane의 DAG/노드 fanout 분리, Bernstein의 코드 기반 스케줄러, OMC의 안전한 worktree 수명주기, AO의 PR 피드백, Gas Town의 지속 작업 원장을 검토했다. 기존 V2의 구현 승인이나 변경은 없으며 푸터 보존 결정을 유지한다.

## 2026-12-25 — 이어받기와 채팅 정리

- 기준: [PR #106](https://github.com/guseoh/hermit/pull/106). 위의 12월 7일까지의 기록 뒤에 있었던 화면 재설계는 이 문서에 옮기지 않았으므로, 현재 화면 구조는 저장소에서 확인한다.
- 구현: 이어받을 때 에이전트·모델·추론 수준을 함께 고른다. 채팅에서도 같은 창을 쓴다. 채팅의 파일 고치기 권한, 답의 표와 번호 목록, 탭 이름을 고쳤다.
- 확정: [SHD-0015](../decisions/SHD-0015.md) — 한 대화는 한 곳에서만 실행한다. 교훈은 [SHL-0001](../lessons/SHL-0001.md)에 남겼다.
- 검증: 단위 시험 1,177개와 핵심 화면 시험 31개(이전·새 화면) 통과. 실제 에이전트 턴, 전체 화면 시험, 설치한 앱은 확인하지 않았다.
- 다음: 에이전트 CLI가 보내는 터미널 상태 신호를 받아 화면 상태에 쓰는 작업을 시작한다.

## 2026-12-25 — 터미널 상태 신호

- 기준: [PR #107](https://github.com/guseoh/hermit/pull/107), 배포 v0.1.133.
- 구현: 에이전트 CLI가 알리는 상태를 목록, 패널 머리, 관제에 쓴다. Claude의 고르기 질문이 승인 요청으로 보이던 것과 Codex의 제목 짓기를 완료로 세던 것을 고쳤다.
- 확정: [SHD-0016](../decisions/SHD-0016.md) — 신호는 표시에만 쓰고 자동 진행은 훅 확인을 기다린다.
- 검증: 단위 시험 1,216개와 핵심 화면 시험 통과, 실제 CLI에 요청 하나씩. Claude가 턴 중에 보내는 신호, 전체 화면 시험, 설치한 앱은 확인하지 않았다.
- 다음: 대화 화면의 연결은 [SHD-0017](../decisions/SHD-0017.md)에 따라 ACP로 만든다. 아직 배포한 화면은 없다.

## 2026-12-25 — 터미널을 열 때 메인 프로세스가 멈추던 문제

- 구현: `node-pty`를 `1.2.0-beta.19`로 고정하고, 시작을 확인한 터미널만 넘긴다. [PR #113](https://github.com/guseoh/hermit/pull/113)으로 병합해 [v0.1.139](https://github.com/guseoh/hermit-releases/releases/tag/v0.1.139)로 배포했다.
- 확정: [SHD-0018](../decisions/SHD-0018.md) — 베타를 고정해 쓰고 터미널은 한 함수로만 연다.
- 검증: 단위 시험 1,299개, 핵심·터미널 화면 시험 39개 통과(둘은 다시 돌려 통과). PR·`main`의 CI와 배포 작업 통과. 전체 화면 시험과 설치한 앱은 확인하지 않았다.
- 다음: CI의 화면 시험이 다시 멈추는지 지켜본다. 정식 1.2.0이 나오면 옮긴다.

## 2026-12-26 — 가끔 실패하던 단위 시험과 그 뒤의 결함

- 구현: 작업 조정자가 다시 시작하다 연결 파일을 못 바꿔 죽던 문제를 [PR #121](https://github.com/guseoh/hermit/pull/121)([v0.1.147](https://github.com/guseoh/hermit-releases/releases/tag/v0.1.147))로, 실행 서비스의 유휴 시간과 에이전트 조사를 [PR #122](https://github.com/guseoh/hermit/pull/122)([v0.1.148](https://github.com/guseoh/hermit-releases/releases/tag/v0.1.148))로 고쳤다.
- 교훈: [SHL-0002](../lessons/SHL-0002.md), [SHL-0003](../lessons/SHL-0003.md).
- 검증: 단위 시험 1,343개 통과. PR·`main`의 CI와 배포 작업 통과. 전체 화면 시험과 설치한 앱은 확인하지 않았다.

## 2026-12-28 — UI·UX 컴포넌트 개선 후속 (로컬 구현)

- [기존 설계](../knowledge/SHK-0003.md)를 보완한다. [Hermit 기준 커밋](https://github.com/guseoh/hermit/commit/8ea9310) 이후 로컬 작업분이며, 아래 변경은 기준 커밋이나 설치판에 포함됐다는 뜻이 아니다. 원안 25개 묶음의 78개 항목을 정적으로 대조했을 때 36개는 핵심 동작이 있었고, 20개는 부분 반영, 3개는 다른 방식, 19개는 판단 보류였다. 이는 후속 구현 전의 분류다.
- P0. 파일과 선택 줄의 폐기는 백업 확인과 실제 적용을 구분한다. 실패한 행에서 다시 확인할 때 대상 파일과 선택 내용을 다시 대조한다. 백업을 만들지 못해 변경을 유지한 경우와 파일의 최종 상태를 모르는 경우를 구분한다.
- P1. 보고·검사·리뷰·병합 조건은 각기 독립된 사실이다. 빈 검토 탭은 다음 행동을 제공하고, 사이드바는 상태와 최근 그룹별로 접힘을 보존한다.
- P2. 홈의 보조 도구를 분리하고, 대화 전송 실패 시 새 초안을 덮어쓰지 않는다. PR 조회 실패 시 마지막 성공 자료의 시점을 유지하고, Issue 본문은 사용자 요청과 구분한다. 단계별 재시도 제한은 전체 상한을 넘기지 않는다. 쓰기 범위 지침은 에이전트에게 전달되는 설명이며 파일 접근을 강제하는 권한 경계가 아니다. 설정 가져오기 전 변경 범위와 복구가 어려운 동작을 안내한다.
- P3. 근거에서 요약으로 돌아오는 위치를 기억한다. 순차 검토 중 새 요청은 끝에 추가하고 교체된 질문에 이전 보류를 넘기지 않는다. 대기 해제는 자동으로 처리 성공으로 집계하지 않는다. 지원되지 않는 인계 모델은 다시 선택한다.
- 구현 직후의 분류와 아래 실행 결과를 구분한다. 78개 항목과 UI 시나리오는 일대일 관계가 아니다. Hermit 변경은 로컬 작업본에만 있으며 설치판의 동작과 배포 상태를 보증하지 않는다.

## 2026-12-28 — UI 위계와 좁은 화면 점검

- 사이드바와 홈은 현재 작업·주요 동작이 먼저 보이게 하고, 설정의 연결 정보와 환경 변수는 펼쳐서 읽게 했다. 글자 크기와 하단 사용량 바는 유지했다.
- 승인할 명령은 생략 부호로 잘라 숨기지 않고 줄바꿈한다. 기록 필터, Git 검토·리드 버튼, 대화 복사, 워크트리 메뉴의 높이는 26px로 맞췄다. 워크트리 표는 좁아지면 끝 열이 가려져 메뉴가 있어도 찾기 어려웠다. 메뉴 열을 오른쪽에 고정하고 아이콘에 브랜치별 이름을 부여했다.
- 크기만 검사하면 화면 밖으로 밀린 버튼도 통과한다. 워크트리는 화면 캡처와 스크롤 영역 안의 버튼 좌표를 함께 확인한다. 관련 근거는 Hermit의 `test/smoke/9zz-g2-worktrees.cjs`, `test/smoke/gl-design.cjs`, `docs/design/hermit-redesign-progress.md`에 있다.
- 좁은 검토 패널에서는 탭을 옮겨 누르는 실수를 줄이기 위해 결과·변경 배지 자리를 확보한다. 360px에서는 여섯 이름을, 320px에서는 선택한 이름과 나머지 아이콘을 확인했다. 사이드바 실행 칩과 Git 변경 그룹도 26px 높이로 맞췄다.
- 별도 프로필로 Electron 기본 UI 184개 중 첫 실행에서 176개 통과, 8개 실패. 시험 간 사용량·저장소 상태 분리, 클릭 영역과 탭 간격 수정 뒤 실패 항목을 소그룹으로 재실행해 통과했다. 두 세션의 프롬프트 대기는 분리 실행에서 재현되지 않아 장시간 연속 실행의 원인은 미확정이다. 최종 수정 뒤 전체를 한 번 더 연속 실행한 결과는 아니다.
- 추가 4개에서 실제 CLI 휠, 배율 100·125·150%의 IME 조합, 분할·탭 선택, Git과 스크래치 배치를 확인했다. 28개 화면에서 보이는 버튼의 최소 24px와 아이콘 전용 버튼 이름을 검사했다. 유료 에이전트 요청과 수동 Windows 알림 클릭, 성능 전용 3개는 제외했다. 실제 사용자 프로필과 설치판은 시험하지 않았다.

## 2026-12-29 — Claude 훅의 403

- 구현: 실행 서비스가 띄운 터미널의 Claude가 훅을 창의 주소로 보내 거절되던 문제를 [PR #132](https://github.com/guseoh/hermit/pull/132)로 고쳐 `main`에 병합했다. 사용자 설치본을 바꾸지 않으려고 병합할 때 자동 배포는 건너뛰었다.
- 교훈: [SHL-0006](../lessons/SHL-0006.md).
- 검증: 단위 시험 1,408개와 관련 화면 시험 13개, PR의 CI 통과. 실제 Claude CLI, 전체 화면 시험, 설치한 앱은 확인하지 않았다.
- 다음: 배포한 뒤 새 터미널의 Claude에서 403이 사라졌는지 확인한다.

## 2026-12-29 — omher와 비교한 디자인·사용성 개선안

- 기준: `main` [`957fd33`](https://github.com/guseoh/hermit/commit/957fd33b7a010f2f1b1acd5f34fad9628fb59a2b)과 oh-my-hermes의 omher 1.4.0.
- 제안(미확정·미구현): [SHK-0025](../knowledge/SHK-0025.md)에 개선안 11개를 우선순위, 완료 기준, 진행 순서와 함께 기록했다. P0는 대화 작업의 목록 연결, 다음 요청 순서 통일, 터미널 닫기·붙여넣기 실수 방지, 기본 크기의 화면 깨짐이다.
- 검증: 관련 화면 시험 9개와 스타일 시험 24개 통과. 전체 시험, 린트, 타입 검사는 돌리지 않았고 코드는 바꾸지 않았다.
- 다음: 사용자가 구현 범위를 정한다. 정하면 4번(화면 깨짐)부터 시작하기를 권한다.

## 2026-12-29 — 모델 선택과 응답 표시 불일치

- [SHL-0007](../lessons/SHL-0007.md)에 Codex의 구형 선택지가 남는 경로, Claude 별칭이 다른 대화로 전파되는 원인, 모델 ID가 실행 인수에서 빠지는 조건을 기록했다.
- `957fd33`의 함수와 임시 화면에서 재현했다. 실제 계정 요청과 설치본은 검증하지 않았다. 제품 코드 수정은 남아 있다.

## 2026-12-29 — 개선안 통합

- [SHK-0025](../knowledge/SHK-0025.md)에 [SHL-0007](../lessons/SHL-0007.md)(모델 표시)과 [SHL-0006](../lessons/SHL-0006.md)(훅 403)을 합쳐 개선안을 13개로 늘리고 순서를 다시 정했다. 모두 제안이며 구현한 것은 없다.
- 훅 403 수정은 [v0.1.158](https://github.com/guseoh/hermit-releases/releases/tag/v0.1.158)로 배포됐다. 설치한 앱의 새 터미널에서 403이 사라졌는지는 아직 확인하지 않았다.
- 다음: 위의 '4번부터' 권고를 대신해, 별칭이 다른 대화로 번지는 문제(12번의 일부)부터 시작하기를 권한다. 구현 범위는 사용자가 정한다.

## 2026-12-31 — 대화 읽기, 흐르는 시간, Markdown 고치기

- 구현: [PR #143](https://github.com/guseoh/hermit/pull/143)으로 병합하고 [v0.1.161](https://github.com/guseoh/hermit-releases/releases/tag/v0.1.161)로 배포했다.
- 대화: 도구를 쓰고 나서 온 글이 앞 문장에 붙어 제목과 목록이 깨지던 결함을 고쳤다. 새 소식이 올 때만 바뀌던 작업 시간은 1초마다 흐른다.
- 확정: [SHD-0020](../decisions/SHD-0020.md)(Markdown 파일은 원문 그대로 고치고 저장은 사용자가 할 때만), [SHD-0021](../decisions/SHD-0021.md)(노트는 한 가지).
- 문서: 반영을 마친 설계 문서를 정리하고 남은 일을 Hermit 저장소의 `docs/design/hermit-redesign-progress.md` 끝에 모았다.
- 검증: 단위 시험 1,454개와 관련 화면 시험, PR의 CI 통과. 전체 화면 시험과 설치한 앱은 확인하지 않았다.
- 다음: 2027-01-02 무렵까지 써 본 뒤 새 작업의 기본을 '대화'로 바꿀지 사용자가 정한다. → 2027-01-02에 바꾸기로 정했다(아래 '새 작업의 기본을 채팅으로').
- 시험: 릴리스 첫 실행을 멈춘 git 종료와 순서에 따라 실패하던 화면 시험을 [PR #144](https://github.com/guseoh/hermit/pull/144)로 고쳤다. 아직 배포하지 않았다. git을 무엇이 끝냈는지는 모른다([SHL-0012](../lessons/SHL-0012.md)).

## 2027-01-01 — 답변 중 입력 지연

- 구현: 글자를 치는 동안 답변을 글자 다음 프레임에 그리고, 긴 대화에서 다시 그리고 판정하는 양을 줄였다. 앱 시작도 가볍게 했다. [PR #145](https://github.com/guseoh/hermit/pull/145)로 병합하고 [v0.1.164](https://github.com/guseoh/hermit-releases/releases/tag/v0.1.164)로 배포했다.
- 교훈: [SHL-0013](../lessons/SHL-0013.md) — 느린 키는 그리기가 아니라 다음 화면 주기를 기다렸다.
- 검증: 단위 시험 1,486개, PR의 CI와 배포 작업 통과. 화면 시험 205개는 `main`과 처음 합친 코드에서 나눠 돌려 통과했고, 그 뒤의 수정은 핵심 목록과 관련 시험만 다시 돌렸다. 실제 유료 에이전트 호출과 설치한 앱은 확인하지 않았다.
- 다음: 설치한 앱에서 답변 중 입력이 나아졌는지 써 보고 확인한다.

## 2027-01-02 — 모델 창 정리와 프롬프트 제안

- 구현: [PR #147](https://github.com/guseoh/hermit/pull/147)과 [PR #148](https://github.com/guseoh/hermit/pull/148)을 병합하고 [v0.1.165](https://github.com/guseoh/hermit-releases/releases/tag/v0.1.165) 하나로 배포했다.
- 모델 창: Antigravity에서 추론 수준마다 따로 나오던 같은 모델을 한 줄로 묶었다. '기본'이라고만 적던 값을 '내 설정'과 '권장'으로 나눴다.
- 확정: [SHD-0022](../decisions/SHD-0022.md)(프롬프트 제안은 CLI가 만들 때만 보이고 모델을 따로 부르지 않는다). 지금은 Claude만 되고 기본은 꺼짐이다.
- 검증: PR의 CI와 배포 작업 통과. 실제 Claude에서 제안이 오는 것을 확인했다. 전체 화면 시험, Antigravity 실제 요청, 설치한 앱은 확인하지 않았다.

## 2027-01-02 — 2차 개선안 21개와 단계별 설계

- 기준: `main` [`2caed58`](https://github.com/guseoh/hermit/commit/2caed5861c77a05f9e760f290a353841d7a9e9c0)(v0.1.165)과 oh-my-hermes [`840b255`](https://github.com/rlaope/oh-my-hermes/commit/840b255c28fab3f4f78885db1824546279c6d886).
- 설계: [SHK-0026](../knowledge/SHK-0026.md)에 수정 6개, 개선 9개, 확장 6개를 적고 여덟 단계로 나눴다.
- 구현: 여덟 PR([#149](https://github.com/guseoh/hermit/pull/149)~[#156](https://github.com/guseoh/hermit/pull/156))을 병합하고 [v0.1.166](https://github.com/guseoh/hermit-releases/releases/tag/v0.1.166) 하나로 배포했다. 18개를 구현했고, 프로젝트별 도구 규칙(17번)과 새 창(20번)은 조사만 했다. Antigravity 끼워 넣기(4번)는 만들지 않았다.
- 1차 개선안: [SHK-0025](../knowledge/SHK-0025.md)의 13개는 [PR #134](https://github.com/guseoh/hermit/pull/134)~[#142](https://github.com/guseoh/hermit/pull/142)로 병합되고 [v0.1.160](https://github.com/guseoh/hermit-releases/releases/tag/v0.1.160)으로 배포됐다. 그 기록의 상태를 바로잡았다.
- 검증: PR마다 단위 시험과 관련 화면 시험, CI가 통과했다. 화면 시험 전체, 실제 agy 요청, 설치한 앱은 확인하지 않았다.
- 배포 뒤 확인: 실제 Codex로 읽기 전용 리뷰(12번)를 확인했다. 리뷰 지시문과 단계 시작 순서의 결함 두 개를 [PR #157](https://github.com/guseoh/hermit/pull/157)로 고치고 [v0.1.167](https://github.com/guseoh/hermit-releases/releases/tag/v0.1.167)로 배포했다.
- 보류: agy를 구독하지 않는 동안 끼워 넣기(4번) 구현과 갈라내기(18번)의 실제 확인을 하지 않는다.

## 2027-01-02 — 새 작업의 기본을 채팅으로

- 결정: 새 작업 창에서 에이전트를 고르면 터미널 대신 채팅이 기본이다. 사용자가 정했다. 원래 조건은 일주일 동안 승인 유실과 끊긴 대화가 0건인 에이전트만 바꾸는 것이었으나, 세어 둔 기록이 없어 조건을 확인하지 않고 세 에이전트 모두 바꿨다.
- 구현: [PR #158](https://github.com/guseoh/hermit/pull/158)로 병합하고 [v0.1.168](https://github.com/guseoh/hermit-releases/releases/tag/v0.1.168)로 배포했다. 새 작업 창에서 마지막으로 연 방식은 따로 기억하므로 터미널로 시작하면 다음에도 터미널이다. 새 탭 창은 바꾸지 않았다.
- 까닭: 예전 저장값은 사용자가 고른 것이 아니라 시작할 때마다 적힌 값이었다. 기본값만 바꾸면 이미 쓰던 사람에게는 적용되지 않아 저장하는 칸을 나눴다.
- 남은 점: 새 작업 창의 worktree 선택은 터미널을 골랐을 때만 나온다. Codex와 Antigravity 채팅에서 일하는 중에 승인을 묻는 기능은 여전히 따로 켜는 실험 기능이다.
- 검증: 단위 시험, 관련 화면 시험, CI가 통과했다. 화면 시험 전체, 설치한 앱, 실제 에이전트 요청은 확인하지 않았다.
