---
id: PRJ-CSFORGE
type: project
project: csforge
status: active
created_at: 2026-11-03
updated_at: 2026-12-07
evidence_level: source-verified
capture_mode: full
sources:
  - https://github.com/guseoh/csforge/commit/536668229e6540ef39539a23c0d5c153448c8687
  - https://github.com/guseoh/csforge/commit/c6d108cff8224c531d5d82e148ef35d9055075e0
  - https://github.com/guseoh/csforge/pull/344
  - https://github.com/guseoh/csforge/actions/runs/45946929715
  - https://github.com/guseoh/csforge/actions/runs/45947830785
  - https://github.com/guseoh/csforge/pull/301
  - https://github.com/guseoh/csforge/pull/303
  - https://github.com/guseoh/csforge/actions/runs/43705932453
  - https://github.com/guseoh/csforge/actions/runs/43706478668
  - https://github.com/guseoh/csforge/pull/298
  - https://github.com/guseoh/agent-skills/pull/3
  - https://github.com/guseoh/csforge/pull/293
  - https://github.com/guseoh/csforge/pull/295
  - https://github.com/guseoh/csforge/pull/295#issuecomment-7195510720
  - https://github.com/guseoh/csforge/pull/288
  - https://github.com/guseoh/csforge/blob/main/.github/workflows/content-sync.yml
depends_on: []
supersedes: []
related_to: [CSF-0001, CSF-0002, CSF-0003, CSF-0004, CSF-0005, CSF-0006, CSF-0007, CSK-0001, CSF-0008, CSF-0009, CSF-0010]
---
# CSForge — 검증된 프로젝트 현황

## 최신 상태 (2026-12-07)
Phase 0~6 아키텍처 개선 전체 병합 완료. main `53666822`, #369 merged / #368 closed. [최종 결정 CSF-0010](../decisions/CSF-0010.md), [후속 기존 성능 부채 #370](https://github.com/guseoh/csforge/issues/370) open. 최신 PR CI 성공, 병합 후 운영 배포·실제 smoke 미확인. 다음 작업은 [CSF-0009](../decisions/CSF-0009.md)에 따른 강의식 학습이다. 이전 기록은 각 시점 상태로 보존한다.

## Current state (latest merge checks 2026-11-09; earlier entries noted separately)
- **2026-12-06 소스 확인:** 최신 main [c6d108c](https://github.com/guseoh/csforge/commit/c6d108cff8224c531d5d82e148ef35d9055075e0) 기준 AuthGate가 세션 확인 중 AppShell 전체를 차단하는 원인을 확인했다. 운영 배포 SHA·응답 지연 원인·성능은 미측정이다. [초기 진입 및 Hybrid Rendering 설계 분석](../knowledge/CSK-0001.md)을 참고한다. 후속 Phase 0~1은 아래 PR #359 검토 기록을 따른다. 공개 캐싱 및 선택적 Hybrid Rendering은 아직 도입되지 않았다.
- **2026-11-27 최신 source-verified main:** [`0be6da81`](https://github.com/guseoh/csforge/commit/0be6da81037c123844ecea46b0025f811e0c9c55) — release [#344](https://github.com/guseoh/csforge/pull/344)로 퀴즈·복습 루프(#320)와 15개 영역 콘텐츠 확충(#321~#340, canonical 문항 2,549 → 3,176), 기준 개수 테스트 교정(#343·#346, [CSF-0007](../decisions/CSF-0007.md))을 반영했다. main push [Validation·Cloud Run 배포](https://github.com/guseoh/csforge/actions/runs/45946929715) 성공(리비전 `csforge-00132-zus` 100%), [운영 content-sync](https://github.com/guseoh/csforge/actions/runs/45947830785)의 4개 Job 실행 성공. **Job 내부 건수·운영 DB 실제 문항 수·배포 화면 사용 확인은 미확인**이다. 11-08 [#300](https://github.com/guseoh/csforge/issues/300) 실패 이후 자동 동기화는 3회 연속 성공했지만 #300의 원인 확정과는 별개다. [작업 기록](../journal/csforge/2026-11.md)
- **2026-11-15 Database G1의 별도 검증 상태:** [Draft PR #301](https://github.com/guseoh/csforge/pull/301)은 Database 38개 Concept에서 17개 SVG를 작성했고 [격리 QA #43705932453](https://github.com/guseoh/csforge/actions/runs/43705932453)에서 PostgreSQL 16.4 Import/재import·Spring API·Frontend 테스트를 통과했습니다. Vercel Preview 배포 READY는 신규 canonical Markdown의 DB 동기화나 실제 Reader #122 화면을 증명하지 않습니다. 운영 DB·Neon 정합성·실배포 E2E는 그 시점 미확인입니다. [작업 기록](../journal/csforge/2026-11.md)을 참고합니다.
- **2026-11-15 Network G1 refactor 선별 통합:** [PR #303](https://github.com/guseoh/csforge/pull/303)은 Network 53개 도식의 필수 연결만 옮기면서 Reference 메타데이터 충돌로 발생한 재import `UNCHANGED` 불일치를 교정했습니다. [CI #43706478668](https://github.com/guseoh/csforge/actions/runs/43706478668) PASS 및 `refactor` squash `8f01a8ba`는 해당 소스 브랜치 검증이며, G2 재개·운영 DB 동기화 및 Production 배포의 증거가 아닙니다. [CSF-0006](../decisions/CSF-0006.md)을 참고합니다.

- **2026-11-09 Network 최종 품질 게이트: BLOCKED** — [Issue #278](https://github.com/guseoh/csforge/issues/278), [Draft PR #299](https://github.com/guseoh/csforge/pull/299), [전수 감사 보고서](https://github.com/guseoh/csforge/blob/8e098edc301daef7438b94dc95329349d6a8b4d2/docs/content-audit/issue-278/network-final-quality-gate-2026-11-09.md). 실제 Network Concept **127개**는 아직 Issue가 요구하는 합쇼체가 아니라 대부분 `~이다/~한다` 서술체이다. 383 Question(129 MC·127 descriptive·127 scenario)은 키/연결/정답 구조 오류는 없지만 짧은 객관식 선택지 rationale **33개**, 짧은 scenario prompt **22개**, 매우 짧은 descriptive model answer **3개**가 재검토 후보이다. 기존 56개 manifest 외 현재 원문에 2개 한국 기술 블로그 링크를 확인한 Reference **58 URL**, 직접 열기 54개/HTTP 429로 미확인 4개. 각 Answer의 RFC 주장별 독립 최종 승인 및 Reference claim relevance는 미완료. 신규 Draft 소스에서 [RFC 9520](https://www.rfc-editor.org/rfc/rfc9520.html)의 DNS failure cache MUST(1~300초)와 재시도 상한만 국소 교정; 미병합이다. **별도 P0 운영 사고 [#300](https://github.com/guseoh/csforge/issues/300)**: [main Validation #42494810524](https://github.com/guseoh/csforge/actions/runs/42494810524)·Cloud Run backend deploy/readiness SUCCESS이나 [Production sync #42495542007](https://github.com/guseoh/csforge/actions/runs/42495542007)은 기본 APPLY 성공 뒤 `ALL_CONCEPTS` execution `csforge-content-sync-8z57t` FAIL. 애플리케이션 내부 로그/DB 영향 미확인. Production canonical parity는 검증되지 않았고 재실행은 보류.
- **2026-11-09 최신 source-verified main:** [`425872f7`](https://github.com/guseoh/csforge/commit/425872f7c64cbddf214954e102f2e419adab229f) — [Network DIAGRAM 53/53 및 15개 문항 교정 PR #298](https://github.com/guseoh/csforge/pull/298) **squash 병합 완료**. 병합 직전 HEAD `0275ff1f`에서 [Repository Validation #42493209664](https://github.com/guseoh/csforge/actions/runs/42493209664), [Reader #42493209538](https://github.com/guseoh/csforge/actions/runs/42493209538), TCP/Heap 모두 PASS. **Issue #278은 OPEN**: Java·Network 전체 Concept 문체/깊이, 254개 모범답안의 주장별 공식 규격 대조 및 Reference 링크↔주장 전수 검토는 미완료이다. [병합 후 main Validation](https://github.com/guseoh/csforge/actions/runs/42494810524)은 확인 당시 in_progress. main Push는 Cloud Run deploy와 Production content-sync를 **조건부 트리거**하므로 실제 실행·완료·DB 동기화 결과는 따로 확인해야 한다. *병합 성공은 운영 배포·동기화 성공의 증거가 아니다.*
- Previously verified main (before #298): [5a675754](https://github.com/guseoh/csforge/commit/5a6757545a0ee16b845c5a83924e4b1b9e7840e9) (squash merge of pilot PR #297 on 2026-11-08). Previously observed main 5f7f5593 was 2026-10-31.
- Java G3 editorial diagrams: [PR #293](https://github.com/guseoh/csforge/pull/293) merged into main on 2026-10-31.
- Java G3 P2 후속 [PR #295](https://github.com/guseoh/csforge/pull/295)는 2026-11-26 사용자 승인으로 **CLOSED / 미병합** 처리했다. 기존 격리 QA 기록과 refactor 변경사항은 보존했다. 아래 최신 기록 참조.
- Cross-area Topic/Concept/Question guarded canonical sync implementation: [PR #288](https://github.com/guseoh/csforge/pull/288) merged; actual runtime sync is gated by role and repository variables in the content-sync workflow.
- Source evidence does not prove current production canonical DB alignment, active sync flags, Vercel deployment SHA, authenticated Reader usage or latest production data state.

- [CSForge Draft PR #298](https://github.com/guseoh/csforge/pull/298): **Network Curriculum 127 Concept 중 DIAGRAM 53/53 구현 및 격리 QA 완료**. 추가 HTTP/TCP 시각화 1개는 TEXT 분류. 검증 HEAD [`8c8355c3`](https://github.com/guseoh/csforge/commit/8c8355c3b61695832548feea049cd1b952c65da0)에서 [Repository Validation #42479815423](https://github.com/guseoh/csforge/actions/runs/42479815423)와 [Reader Chromium #42479815419](https://github.com/guseoh/csforge/actions/runs/42479815419) 모두 통과: 신규 SVG 196건, Pilot 20건, 실제 React Reader 라우트 Guest 212건·Owner 대표 4건. 격리 PostgreSQL 16.4 테스트는 **합성 도식 이전 상태**에서 53 UPDATED → 전체 Network Pack 재import UNCHANGED를 검증하며 9종 개인 이력, Concept/Question ID, Reference·관계 보존 및 53건 실제 Spring Concept HTTP 조회를 확인. 데스크톱 Reader 오른쪽 도식 가림/가로 스크롤도 교정해 시각 검증했다. **Production DB 동기화·실운영 인증 Reader 및 실제 운영 프런트/백엔드 연결 E2E는 미검증**, 전체 127 Concept/Question 내용 최종 감사(#278)도 별도다. PR은 Draft/미병합, 운영 쓰기·배포 없음. [최종 QA 근거](https://github.com/guseoh/csforge/pull/298#issuecomment-6721491434).
- [CSForge Issue #278, Network content audit checkpoint](https://github.com/guseoh/csforge/pull/298#issuecomment-6722386067): 127 Network Concept와 383 Question(객관식 129·서술형 127·시나리오 127)의 구조·핵심 기술 품질을 살펴보는 과정에서 **TLS ECDHE 연산 그림 `a + B`/`b + A` 오류**를 발견해 스칼라 곱셈 `a·B=b·A=ab·G`로 고쳤다. 기존 7개 Question은 ID·정답 키·유형을 그대로 유지하고 DNS 권한 데이터 동기화, 위험한 GET 자동호출, TCP rwnd/cwnd, MITM 연결 분리를 중심으로 시나리오·해설을 수정했다. 새 `NetworkContentAuditContractTest`는 127/383 inventory, Concept·Question 연결·정답 구조와 ECDHE 재발 방지를 검사한다. PR #298 1차 감사 HEAD [`34f470e1`](https://github.com/guseoh/csforge/commit/34f470e1773a9a7dbef15c771e82b7846ba0bf38), [Repository Validation #42486768738](https://github.com/guseoh/csforge/actions/runs/42486768738)와 Network/TCP/Heap QA PASS. [검토 보고서](https://github.com/guseoh/csforge/blob/34f470e1773a9a7dbef15c771e82b7846ba0bf38/docs/content-audit/issue-278/network-full-area-review.md)는 **254개 서술·시나리오 모범답안 각각의 독립 1차 자료 대조와 현행 Reference 링크↔주장 전수 검증이 미완료**라고 기록한다. 전체 127개 Concept의 기술 내용 최종 승인, 실제 운영 동기화·배포·배포 Reader E2E를 완료했다고 주장하지 않는다. Issue #278은 Java 범위를 포함하며 OPEN, PR #298은 Draft/미병합, 운영 쓰기 없음.
- [CSForge Issue #278, Network 심화 정확성 감사](https://github.com/guseoh/csforge/blob/bbf2590dcf0c6184af3addea04089d550773b50b/docs/content-audit/issue-278/network-full-area-review.md): 후속 RFC 9110·9112·9113·9846 대조로 **기존 Question 총 14개**의 모범답안·시나리오·선택지 해설을 국소 개선하고, 관련 Concept의 GET/HEAD, ETag 동시 수정, HTTP/2 윈도, TLS KeyShare, HTTP/1.1 본문 완전성 설명을 보강했다. **RFC 9846 §4.3.8**은 TLS 양 끝이 연결 간 KeyShare를 재사용하지 못하게 하지만 이전 구현을 위한 수신 호환성은 허용해야 한다. **RFC 9112 §8** 기준 `Content-Length` 1000/수신 600의 정상 FIN은 여전히 불완전 HTTP 응답이고, **RFC 9113 §5.2·§6.9.1**은 스트림·연결 양쪽 윈도를 요구한다. 세 Cookie Concept에 남아 있던 오래된 6265bis 초안 확인 시점도 2026-11-08 기준으로 정리했다. [최신 소스 HEAD `bbf2590d`](https://github.com/guseoh/csforge/commit/bbf2590dcf0c6184af3addea04089d550773b50b). 새 회귀 테스트에는 Reference URL 존재/HTTPS/URI 문법, 정규화된 질문 문장 중복 검사가 포함된다. **이 Wiki 기록 시점의 새 HEAD CI는 진행 중(미검증)**. 254개 모든 서술·시나리오 답안의 개별 RFC 주장 대조와 현재 Reference 전 링크 접근성 검증은 아직 미완료이며 Production 동기화·배포·병합 없음.
- [CSForge Network RFC 9112 공유 Reference 장애 복구, 2026-11-08](https://github.com/guseoh/csforge/pull/298#issuecomment-6722929612): 신규 TCP Concept가 이미 여러 HTTP Concept과 공유하는 RFC 9112 URL의 `title`·`depth`·`recommendation`을 서로 다르게 지정해 전체 Canonical 재import의 5항목이 반복 `UPDATED`로 남고 [초기 CI #42490320835](https://github.com/guseoh/csforge/actions/runs/42490320835)가 실패했다. 공통 메타데이터를 기존 canonical 값과 일치시키고 §8 전용 설명은 Concept별 `relationNote`로 분리해 해결했다. 최신 소스 [`ef1acef6`](https://github.com/guseoh/csforge/commit/ef1acef60618de25e499b24b5c636d67aac13252), [전체 Validation #42491023202](https://github.com/guseoh/csforge/actions/runs/42491023202)와 [Network Reader #42491023289](https://github.com/guseoh/csforge/actions/runs/42491023289)·TCP·Heap QA **PASS**. 감사에서 정리된 Question 수정 총 14개, 원래 contentKey·정답·개인 이력 보호. **254개 답안별 규격 대조 및 Reference 실시간 링크/주장 전수 확인은 미완료**, PR #298 Draft, Issue #278 Open, 운영 DB/배포/병합 없음.
- [CSForge Network Reference/Question deep audit — 2026-11-08](https://github.com/guseoh/csforge/blob/0275ff1f17b1cf58fbfe7163ddb021ddba61f2b6/docs/content-audit/issue-278/network-full-area-review.md): `guseoh/csforge` [Draft PR #298](https://github.com/guseoh/csforge/pull/298) HEAD [`0275ff1f`](https://github.com/guseoh/csforge/commit/0275ff1f17b1cf58fbfe7163ddb021ddba61f2b6)에서 **기존 Question 15개**(ID·유형·난도·정답 키·Concept 연결 보존)를 정확성·중복 학습 목표 기준으로 교정했다. 마지막 추가 교정은 `cache-control.q3`의 **Authorization+public**과 `private-shared-cache.q3`의 **Set-Cookie+개인화된 CDN 응답** 사례를 분리한 것이다([RFC 9111 §7.3](https://www.rfc-editor.org/rfc/rfc9111.html#section-7.3)). [RFC 9113 §6.9.1](https://www.rfc-editor.org/rfc/rfc9113.html#section-6.9.1)의 **흐름 제어 윈도 0에서도 0바이트 END_STREAM DATA 허용** 예외를 본문·시나리오와 회귀 검사에 반영했다. 동일 URL의 Reference 공통 메타데이터를 Canonical 전체 재import 전에 검사하도록 127 Concept 범위의 빠른 회귀 검사도 추가했다. 15 Topic의 254개 서술·시나리오 모범답안을 읽고 고위험 차이를 검토했으나 **254개 각각의 모든 주장에 대한 독립 RFC 조항 확인은 미완료**다. 과거 manifest의 56개 고유 Reference URL 중 16개를 직접 조회하여 13개는 접근 확인·3개는 HTTP 429 rate limit으로 미확인, 다른 URL 접근성·claim relevance 전수 검증도 미완료. [이전 전체 PASS CI #42491023202](https://github.com/guseoh/csforge/actions/runs/42491023202)는 보존된 근거이고, `0275ff1f` 기준 상태는 **latest source HEAD fully PASS — [Repository Validation #42493209664](https://github.com/guseoh/csforge/actions/runs/42493209664), [Network Reader #42493209538](https://github.com/guseoh/csforge/actions/runs/42493209538), [TCP #42493209688](https://github.com/guseoh/csforge/actions/runs/42493209688), [Heap #42493209704](https://github.com/guseoh/csforge/actions/runs/42493209704) all SUCCESS; Cloud Run deploy skipped**. PR Draft, Issue #278 Open, 운영 DB/배포/병합 없음.

## 2026-11-25 통합 도식 QA

- [최종 refactor eccdd24](https://github.com/guseoh/csforge/commit/eccdd24bf56a50d0239ee1fcc720dc07e8cc6aee)의 15개 영역에서 SVG 290개, Reader 1,644조건, 격리 PostgreSQL 3,410항목의 재가져오기와 개인 이력 보존을 확인했습니다. [통합 QA 기록](../journal/csforge/2026-11-25-visual-qa.md)
- [최종 저장소 CI](https://github.com/guseoh/csforge/actions/runs/45567289167)와 [Java Chromium](https://github.com/guseoh/csforge/actions/runs/45567289161)은 통과했습니다. [PR #295](https://github.com/guseoh/csforge/pull/295)의 main 충돌, 콘텐츠 의미 전수 검수와 [운영 동기화 #300](https://github.com/guseoh/csforge/issues/300)의 실제 예외 확인이 남았습니다.

## 2026-11-26 — PR #295 종료 및 통합 작업 보존

- 사용자 승인에 따라 [PR #295](https://github.com/guseoh/csforge/pull/295#issuecomment-7195510720)를 병합 없이 종료했다. 기존 Java G3 P2 도식 개선 PR이 전체 영역 작업을 포함하는 24개 커밋, 729개 파일로 확장되었고 main과 분기(24 ahead / 3 behind)하여 병합 불가 상태였다.
- 종료 후 GitHub에서 Closed / merged=false와 `refactor` HEAD `eccdd24bf56a50d0239ee1fcc720dc07e8cc6aee` 보존을 재확인했다. 기준 main은 `425872f7c64cbddf214954e102f2e419adab229f`. 브랜치 삭제·코드 변경·배포 없음.
- 기존 HEAD의 [저장소 CI](https://github.com/guseoh/csforge/actions/runs/45567289167) 및 [Java Chromium QA](https://github.com/guseoh/csforge/actions/runs/45567289161)는 동일 SHA에서 SUCCESS임을 재확인했다. 충돌 해결 이후 통합 SHA의 검증, 실제 운영 동기화와 인증 Reader 검증은 별도다.
- 후속 권장 순서: 기존 refactor 보존 → 별도 통합 브랜치에서 main 충돌 해결 및 #304 회귀 테스트 검토 → 최종 SHA의 전체 QA·격리 Import → 새 통합 PR. #292·#278·#300은 미완료 유지. 새 PR 생성, 병합, 운영 APPLY는 이번 작업에 포함하지 않았다.

## Accepted decisions
- [CSF-0009](../decisions/CSF-0009.md): 남은 아키텍처 개선 작업은 ChatGPT가 직접 구현·검증·PR 관리. 전체 완료 후 강의식 학습 계약은 [CSF-0008](../decisions/CSF-0008.md)에서 승계한다.
- [CSF-0007](../decisions/CSF-0007.md): 콘텐츠 개수 테스트는 고정값 대신 콘텐츠 선언에서 기대값을 계산하고, 정본 근거가 없는 값은 하한선으로 둔다.
- [CSF-0005](../decisions/CSF-0005.md): build and review N-01–N-05 together without serial user approval checkpoints.
- [CSF-0004](../decisions/CSF-0004.md): prioritize five compact Network diagram units beginning with N-01.
- [CSF-0003](../decisions/CSF-0003.md): user-approved textbook-style SVG-first visualization approach and three pilot quality gates, separate from Reader deployment.
- [CSF-0001](../decisions/CSF-0001.md): protected canonical content sync.
- [CSF-0002](../decisions/CSF-0002.md): semantically appropriate Java editorial visualization.

## Constraints
- Preserve personal learning progress and history-bearing question semantics.
- Do not treat merged code, green CI, and live data synchronization as equivalent.
- PR #295 excludes Reader typography issue #294; it requires separate resolution.

## Open questions and next actions
- [agent-skills PR #3](https://github.com/guseoh/agent-skills/pull/3) merged after explicit security hardening and [final Skill validation #42448379475](https://github.com/guseoh/agent-skills/actions/runs/42448379475). ChatGPT plugin installation/usage and separate plugin SVG fixture browser QA remain **unverified**.
- [CSForge PR #297](https://github.com/guseoh/csforge/pull/297) merged into main as [5a675754](https://github.com/guseoh/csforge/commit/5a6757545a0ee16b845c5a83924e4b1b9e7840e9). The user confirmed the Heap preview's design direction; Java/TCP before/after views and the standalone three-example preview were added. Final branch [Chromium QA #42447737670](https://github.com/guseoh/csforge/actions/runs/42447737670) and Repository Validation passed. **Actual Reader integration/deployment and user acceptance of the final Java revision remain pending.**
- #295 종료 후 별도 통합 PR로 대체하는 방향을 검토한다. 실제 인증 Reader/PWA 검증은 미완료다.
- Inspect current production content-sync runs and data audit before claiming alignment.
- Confirm live backend/frontend revisions when a production-specific question arises.

- Final design-pilot evidence: [CSForge Java coordinate-fix QA #42447737670](https://github.com/guseoh/csforge/actions/runs/42447737670) and [agent-skills security/skill QA #42448379475](https://github.com/guseoh/agent-skills/actions/runs/42448379475) passed. Both implementation PRs are merged; plugin installation, visual acceptance beyond approved Heap direction, and Reader integration remain outside completed checks.

## Evidence and verification limits
GitHub PR HEAD/main and verification workflows for #297, #298 and agent-skills #3 rechecked 2026-11-08; older project context remains sourced to 2026-11-03. The #298 evidence now also covers Testcontainers isolated full-pack import/reimport and mocked-API Chromium actual React Reader routes, plus real Spring Concept GET with the isolated DB; it does not verify a single live frontend-to-DB environment, authenticated production Reader, actual production DB/digest or cloud-control-plane state. CI success does not prove production canonical DB alignment.

## 2026-12-03 공개 학습 흐름 검토

공개 홈·Java 영역·개념 본문을 확인했다. 인증 화면과 모바일의 확인 범위, dev에 병합된 UI 변경, 후속 제안은 [화면 검토 기록](../journal/csforge/2026-12-03-public-learning-ux.md)에 정리했다.

## 2026-12-06 초기 진입 및 렌더링 아키텍처 검토

[CSK-0001](../knowledge/CSK-0001.md)에 CSR/SSR/SSG/ISR, 인증 경계, CDN·HTTP 캐시, Import 트랜잭션과 콘텐츠 revision, 장애·동시성·PWA, 성능 비교 및 단계별 실험 계획을 기록했다. 당시 다음 후보는 AuthGate 개선과 기준선 계측이었으며, 별도 도입 승인 전에는 프레임워크나 백엔드를 변경하지 않는다. [12월 작업 기록](../journal/csforge/2026-12.md)을 참고한다.

## 2026-12-06 후속 강의 학습 결정

[CSF-0008](../decisions/CSF-0008.md)에 학습 시점 및 방식, 역할 분담, 강의 목차 후보, 증거 보존 및 시작 조건을 확정 기록했다. 다음 단계는 Codex의 개선 PR 및 검증이며, 전체 작업 완료 전에는 강의 착수하지 않는다. 실제 완료된 범위를 확인하여 목차를 조정한다. 학습 정책 승인과 Hybrid Rendering 채택 승인은 별개다.

## 2026-12-06 Phase 0~1 PR 재검토

[PR #359](https://github.com/guseoh/csforge/pull/359)의 HEAD [0908a4ee](https://github.com/guseoh/csforge/commit/0908a4eece5cdf44f4ac5ce8bfac0a4a85c48026)에서 인증 경계 개선·세션 신선도·공통 401·generation 및 저장 초안 복구를 확인했다. 이전 P1/P2 수정과 CI 성공, 합성 측정 원본 재집계 결과는 [12월 작업 기록](../journal/csforge/2026-12.md)에 보존했다. 병합 권장 상태이나 Draft이며 실제 운영 및 병합은 미확인/미완료다. 사용자 승인 후 병합·운영 확인을 진행하고 Phase 2는 별도로 결정한다. 전체 완료 후 강의 원칙은 유지한다.

## 2026-12-06 — Phase 0~1 병합 및 Phase 2 착수 결정

사용자 승인 후 [CSForge PR #359](https://github.com/guseoh/csforge/pull/359)의 HEAD 0908a4ee와 base/main c6d108cf, 최신 CI 성공 및 리뷰 스레드를 재확인하고 Draft 해제 및 squash merge했다. 병합 커밋 [d399d166](https://github.com/guseoh/csforge/commit/d399d16627f839a14a2d23ea71efea5fd27de21f)이 main에 존재함을 확인했다. Vercel 커밋 상태 success를 확인했으나 실제 운영 브라우저 진입·OAuth·서버 지연은 독립 검증하지 않았다.

[Phase 2 Issue #360](https://github.com/guseoh/csforge/issues/360)을 생성했다. 공개 읽기 API의 ETag/304, 보안·캐시 키 격리, 실험용 CDN HIT/MISS 및 원본 비용 측정이 범위다. 성공한 공개 응답만 명시적으로 허용하며 긍정 TTL 공유 캐시는 격리 실험에서만 활성화하고 운영 적용은 Phase 3 정합성/게시 철회 계약 이후 검토한다. SpaCsrfTokenRequestHandler의 eager csrfToken.get()에 따른 Set-Cookie 가능성을 검증한다. Redis/Kafka/SSR/신규 유료 인프라 제외. Codex 구현 및 PR 검증은 미착수/미확인 상태이며 강의는 전체 개선 완료 후 시작한다.

## 2026-12-06 Phase 2 리뷰

[PR #361](https://github.com/guseoh/csforge/pull/361)의 HEAD ecd1c91a를 검토했다. 공개 GET 3개 Shallow ETag/304, 캐시·CSRF 격리 및 합성 Vercel TTL 실험을 확인했다. 본문 전송량 감소와 Hibernate SQL 유지, 실험 한계 및 P2 집계 명확화는 [12월 작업 기록](../journal/csforge/2026-12.md)에 보존했다. P1 없음, 병합 권장, Draft/Open 상태이며 운영 검증·병합은 미완료. Phase 3 정합성 계약 확정 이전에 운영 양의 공유 TTL을 켜지 않는다.

## 2026-12-06 — Phase 2 병합 및 Phase 3 착수

사용자 승인 후 [PR #361](https://github.com/guseoh/csforge/pull/361)의 HEAD ecd1c91a, base/main d399d166, 최신 CI·Vercel 성공 및 미해결 리뷰 스레드 부재를 확인하고 Draft 해제 후 squash merge했다. 병합 커밋 [94aa65f5](https://github.com/guseoh/csforge/commit/94aa65f5246882e6c6eef91256e06330f6a2b962)이 main에 존재하며 [Issue #360](https://github.com/guseoh/csforge/issues/360)은 Closed다. 병합 SHA의 Vercel 상태는 success이나 백엔드 배포 및 운영 브라우저/API 검증은 별도 미확인이다.

[Phase 3 Issue #362](https://github.com/guseoh/csforge/issues/362)를 생성했다. 공개 표현 의존성 감사, 전역 public content revision 후보, Import와 동일 트랜잭션에서 버전 갱신, 일관된 snapshot의 early conditional GET, no-op/rollback/동시 읽기·쓰기, 게시 철회 및 cache invalidation 실험이 범위다. 버전은 Git SHA·contentKey와 구분하며 representation version 및 DB 복구 시 재사용 위험을 검토한다. 기존 ImportGuard·checkpoint·개인 이력 보호를 유지한다. ContentSyncService의 outer transaction과 bootstrap의 배치별 commit은 서로 다른 경계다. 단순 AFTER_COMMIT 이벤트는 내구성 있는 전달이 아니며 DB/CDN 원자적 commit이나 purge의 즉시 전파를 가정하지 않는다.

현재 코드 및 문서에 근거한 설계 후보이지 구현 결과가 아니다. 전역 revision의 무효화 범위 및 200 경로 추가 비용과 304 절감량을 실측하여 채택 여부를 결정한다. 운영 positive TTL·purge·부하 실험, Redis/Kafka/Outbox 런타임, SSR/SSG/ISR은 제외한다. 게시 철회 요구가 해결되지 않으면 max-age=0,must-revalidate 유지. Phase 2 집계 문서 보완 포함. Codex 구현·검증 후 PR 검토 예정이며 전체 개선 완료 후 강의 진행 원칙은 유지한다.

## 2026-12-06 Phase 3 리뷰

[PR #363](https://github.com/guseoh/csforge/pull/363) HEAD d6a79cb8의 V22 DB trigger, revision ETag, REPEATABLE READ, CDN 철회 실험 및 CI를 검토했다. 304 SQL 5→1, 200 SQL 5→6, 전역 revision false miss와 trigger 쓰기 비용의 한계를 [12월 Journal](../journal/csforge/2026-12.md)에 보존했다. P1 없음/병합 권장이나 Draft/Open 및 운영 미검증. Phase 4는 병합 승인 이후 별도 설계. 운영 양의 TTL은 여전히 보류한다.

## 2026-12-06 — Phase 3 병합 및 Phase 4 착수

사용자 승인 후 [PR #363](https://github.com/guseoh/csforge/pull/363)의 HEAD d6a79cb8, base/main 94aa65f5, 최신 CI·Vercel 성공과 리뷰 스레드 부재를 확인했다. Draft 해제 후 squash merge, [5d69f141](https://github.com/guseoh/csforge/commit/5d69f1413c0b00114c51e0bb54b7d61fbca5ab71) main 반영 및 [Issue #362](https://github.com/guseoh/csforge/issues/362) Closed 확인. 병합 커밋 Vercel status success, Cloud Run/V22 운영 migration 및 실제 API smoke는 미확인.

[Phase 4 Issue #364](https://github.com/guseoh/csforge/issues/364)를 생성했다. 기존 SessionPage는 인증 결과를 기다린 뒤 공개 Reader를 마운트하며 이후 공개 API를 조회한다. 비교군 A 기존 Phase 3 CSR, B 공개 데이터 선조회 CSR, C 대표 공개 Concept의 요청 시 HTML SSR/hydration. 렌더링 이득과 waterfall 제거 이득을 분리한다. 현재 React/Vite/TanStack Router/Query 기반 manual SSR과 TanStack Start selective SSR을 비교하며 전체 migration은 승인하지 않았다. 기존 public Reader/Markdown/도식·CSS 재사용, 요청별 router/QueryClient, 서버 공개 REST만 사용, 개인 데이터·쿠키 직렬화 금지, 인증 후 기존 개인 CSR 전환. SSG/ISR은 비교 설계이며 제한 실험 선택 가능. 기본 운영 CSR 유지, pilot HTML no-store, 양의 TTL 및 운영 SSG/ISR 금지. JSON ETag를 HTML validator와 혼동하지 않는다. 게시 철회 404/원본 실패·PWA·OAuth·라우팅·hydrate·local-first 회귀 및 동일 환경의 성능·서버 비용 검증을 계약에 포함했다. SSR 미채택도 유효한 실험 결론이다. 현재 구현은 Codex 착수 전, Phase 5~6 및 전체 완료 후 ChatGPT 강의는 후속 상태다.

## 2026-12-06 Phase 4 리뷰

[PR #365](https://github.com/guseoh/csforge/pull/365) HEAD a01ba903, A/B/C 280건 재집계, manual SSR 격리·공개 데이터 보호·revision 철회 및 CI 검토. ADR은 기본 CSR 유지, 선조회 CSR 후속 후보, 운영 SSR 보류이며 리뷰어 동의(병합 승인 전). Phase 3 main Cloud Run 배포/readiness는 성공 확인, 운영 validator smoke는 작성자 원본. 세부 실측과 실패·복구 및 후속 P2는 [12월 Journal](../journal/csforge/2026-12.md). P1 없음/병합 권장, Draft/Open. Phase 5 안정성 및 Phase 6 벤치마크는 이후 별도 설계.

## 2026-12-06 — 직접 구현 전환 및 Phase 5 첫 Slice

[CSF-0009](../decisions/CSF-0009.md)에 따라 ChatGPT 직접 구현으로 전환했다. #365는 Draft/Open, main 5d69f141로 유지한다. [Issue #366](https://github.com/guseoh/csforge/issues/366) 생성, [Draft PR #367](https://github.com/guseoh/csforge/pull/367) HEAD a39ef84a에 배포 identity 조회의 5초 timeout·single-flight·검증된 SHA만 상태 반영·online 재확인·UNKNOWN local 요청 생략 및 Vitest 회귀 추가. 기존 PWA 저장/업데이트 계약 유지. 최신 CI 조회 시 Repository Validation 진행 중/Visual QA 대기, 독립 테스트 실행 및 실제 배포 전환 미검증. Phase 5 첫 Slice이며 #365 승인/병합 후 통합 검증 필요.

## 2026-12-06 Phase 5 후속 구현

[PR #367](https://github.com/guseoh/csforge/pull/367) HEAD aa89cfef, CI 회귀 교정, PWA activation/reload 저장 보호 및 native SW 등록, HTTP read timeout/retry 정책 추가. [12월 Journal](../journal/csforge/2026-12.md)에 실패 및 근거를 기록했다. 최신 CI 진행 중, 실제 브라우저/원본 장애 검증은 남아 있다. #365와 #367 미병합.

## Phase 5 브라우저 복구 검증 착수

[PR #367](https://github.com/guseoh/csforge/pull/367) HEAD 7eceef85. Vite 환경 타입 회귀 교정 및 실제 base/head SHA의 PWA 전환·Note/Quiz 복구 harness 추가. [12월 Journal](../journal/csforge/2026-12.md)에 CI 실패와 검증 한계 기록. 최신 CI 진행 중, 원본 미병합.

## 2026-12-07 Phase 4 병합 및 Phase 5 통합

#365 squash merge main 0bf08811, #364 closed. #367 HEAD 5888ef16에서 최신 main 통합 및 실패한 PWA QA의 모달 클릭 경계 교정. [12월 Journal](../journal/csforge/2026-12.md)에 실제 실패 증거와 미검증 범위 기록. #367 미병합, Phase 5 미완료.

## Phase 5 PWA 자동 저장 테스트 교정

#367 HEAD 8d2e193b. 5888ef16 PWA QA의 실패 screenshot에서 초안 복원·저장됨을 확인, 자동 저장보다 먼저 장애를 해제한 테스트 순서를 교정했다. [12월 Journal](../journal/csforge/2026-12.md)에 근거와 검증 한계 기록. 최신 CI 미확인, 미병합.

## Phase 5 PWA 통과 및 후속 복구

#367 8d2e193b 전체 CI·6개 PWA 시나리오 성공. 17c620e8 Lazy Chunk 자동 reload 방어 및 8개 PWA 시나리오 성공. 최신 4d4b180f 다중 탭 복구 구현·검증 추가. [12월 Journal](../journal/csforge/2026-12.md)에 근거와 한계 기록. 최신 CI 진행 중, #367 미병합.

## Phase 5 API 및 DB 장애 복구 검증

#367 4d4b180f 전체 CI와 PWA 10개 성공, 75ba29b2 실제 Chromium HTTP/인증 장애 포함 18개 성공. 최종 378f6bf3에 격리 PostgreSQL 연결 장애·generation 복구 테스트 추가. [12월 Journal](../journal/csforge/2026-12.md)에 원본 시간·검증 한계 기록. 최신 전체 CI 및 DB 결과 미확인, 미병합.

## Phase 5 DB 장애 주입 교정

#367 378f6bf3 PWA/API·Visual·Vercel 성공, Backend tests 1개 실패. 879847c3에서 postgres maintenance 연결과 대상 DB 세션 종료 검증으로 교정. [12월 Journal](../journal/csforge/2026-12.md)에 원인·수정·미검증 범위 기록. 최종 CI 미확인, 미병합.

## 2026-12-07 Phase 5 병합 및 Phase 6 착수

#367 squash merge main 2998f6ab, #366 closed, 최종 전체 CI·18개 browser scenario 성공. #368 및 Draft #369 d4f14de0에 고정 SHA 종합 실측 harness 추가. [12월 Journal](../journal/csforge/2026-12.md) 참조. Phase 6 측정 및 ADR 미완료, 운영 smoke 미확인. Wiki PR은 별도 검토 대상.

## 2026-12-07 Phase 6 첫 실측 성공 및 후속 검증

#369 d4f14de0 전체 CI, browser 80건/origin 363건 성공. e46f6da1에 실제 browser raw/집계, Revision write·lock·WAL, 공통 원본 Reader cold/warm, daily audit 비교 추가. [12월 Journal](../journal/csforge/2026-12.md) 참조. 최신 47751715978 실행 중, 최종 ADR 미확정·미병합. Phase 5 main 배포/readiness CI 성공, 직접 운영 smoke 미확인.

## Phase 6 Revision 쓰기·Reader 실측

#369 e46f6da1에서 write 66건/Reader 80건 성공, daily 역사적 기준선 한도 위반 실패. 4dd3a1dd에 기존 위반과 신규 회귀를 구분하는 gate 및 write/origin raw 보존. [12월 Journal](../journal/csforge/2026-12.md) 참조. 최신 CI 및 최종 ADR 미완료.

## Phase 6 종합 실측 완료 및 ADR 후보

#369 4dd3a1dd 전체 CI 성공, Daily 26조건 신규 SQL 회귀 0. 기존 Quiz result/Review budget 위반 등 #370으로 후속 추적. 0f0aeab0에 실측 원본·ADR·누락 검출 보강. [12월 Journal](../journal/csforge/2026-12.md) 참조. 최신 전체 CI와 병합 승인 대기, #369 미병합. 운영 측정의 한계 및 강의 시작 조건 유지.
