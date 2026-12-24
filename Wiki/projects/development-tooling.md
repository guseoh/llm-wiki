---
id: PRJ-DEVELOPMENT-TOOLING
type: project
project: shared
status: active
created_at: 2026-11-21
updated_at: 2026-12-19
evidence_level: user-confirmed
capture_mode: manual
sources:
  - https://github.com/guseoh/cs/issues/142
  - https://github.com/guseoh/cs/pull/143
  - https://github.com/guseoh/cs/pull/144
  - https://orca.dev/
  - https://orca.dev/docs/settings
  - https://github.com/guseoh/cs/pull/127
  - https://github.com/guseoh/cs/actions/runs/46387149543
depends_on: []
supersedes: []
related_to: [SHD-0001, SHK-0002, SHD-0014, SHD-0013]
---

# 공통 개발 환경 운영

## 현재 상태 (2026-11-21)

개발 도구의 기본 선택은 **Orca**로 사용자 확정이다. 선택 의사 외에 Orca의 실제 설치·초기화·에이전트 로그인·플러그인 설치·벤치마크가 완료되었다는 증거는 없다.

## 확정된 결정

- [SHD-0001: 개발 작업 도구를 Orca로 통일](../decisions/SHD-0001.md)

## 제약 조건

Java/Spring 프로젝트의 코딩·테스트, 여러 에이전트와 Git Worktree 간 격리, 리뷰·PR 검증을 고려해야 한다. 구체적인 CLI 설정·최대 동시 실행 수·플러그인 선택·성능 수치는 **권고 또는 미검증** 상태다. VS Code 확장 호환이나 IntelliJ 수준의 Java IDE 기능을 전제하지 않는다.

## 미해결 질문과 다음 작업

Orca 실제 설치 버전 및 Windows에서의 터미널·Git·JDK·Gradle·Maven 환경을 점검하고, Claude Code/Codex와 Worktree 동작 및 Java 테스트·디버그 대안을 프로젝트별로 검증한다. 필요할 때만 플러그인을 활성화하고 성능·보안 비용을 확인한다.

## 근거와 검증 범위

사용자 도구 선택 선언과 Orca 공식 문서를 구분해 기록했다. 코드를 실행하거나 로컬 개발환경에 접근하지 않았다.

## 2026-11-30 Obsidian SVG 자동 첨부 호환성 개선

- 증상과 원인: Auto SVG Attachments v1.0.0의 정적 SVG 허용 목록에 `textDecoration` 및 `text-decoration`이 없어 해당 속성이 있는 도식 전체가 변환되지 않았다. 일반 도식과 달리 일부 도식만 실패하는 현상을 원본 코드에서 설명할 수 있다.
- 해결: v1.1.0은 명시적 camelCase 별칭 정규화, 제한된 표시용 CSS, 독립 Data URI·꺾쇠 Markdown 목적지·SVG MIME 클립보드, 실패 이유 표시를 추가한다. 임의 속성 허용 대신 안전한 목록을 유지하며 실패 시 원문을 보존한다. 기존 노트나 첨부는 일괄 수정하지 않는다.
- 검증: [PR #127](https://github.com/guseoh/cs/pull/127)의 소스 변경 HEAD `0c382dc2721ed81ea19ad9098c96541ffc50bc92`에서 [CI](https://github.com/guseoh/cs/actions/runs/46387149543)의 구문 검사 및 Chrome DOM 회귀 테스트 16/16 성공을 확인했다. Obsidian API와 Buffer는 테스트 대역이며 실제 Windows 앱의 클립보드 이벤트, 동기화 및 화면 렌더링은 미검증이다. 병합 상태는 PR에서 별도 확인한다.
- 운영 및 복구: [플러그인 README (notes)](https://github.com/guseoh/notes/blob/main/.obsidian/plugins/auto-svg-attachments/README.md)의 로컬 QA 절차에 따라 Pull 후 플러그인을 다시 로드하고 재붙여넣기 또는 현재 노트 변환 명령을 실행한다.

## 2026-12-01 Obsidian Image Grid 캡션 호환성

- 증상: Image Grid v1.0.1이 이미지 `alt`에 첨부 전체 경로를 저장하고 Image Captions의 일반 이미지 후처리가 이를 캡션으로 사용해 긴 SVG 경로가 노출되었다. 원본 두 플러그인 코드에서 확인했다.
- 결정: Image Grid v1.1.0에서 `![[이미지.svg|설명|350]]`을 지원하고 기존 `![[이미지.svg|350]]`의 의미를 보존한다. 캡션은 선택적 일반 텍스트로 처리한다. Image Grid가 figure/figcaption을 직접 소유해 일반 이미지 캡션 플러그인과 중복 렌더링을 방지한다. 노트 원문과 다른 플러그인은 변경하지 않는다.
- 검증 범위: 파서 사례 11개를 구현 함수로 확인했다. 최종 커밋의 구문 검사와 DOM/API 대역 회귀 테스트는 PR의 Image Grid validation 결과를 확인한다. 실제 Windows Obsidian의 읽기·라이브 프리뷰 및 로컬 동기화는 미검증이다.
- 운영: [사용 문법 및 검증 (notes)](https://github.com/guseoh/notes/blob/main/.obsidian/plugins/image-grid/README.md). 커뮤니티 플러그인 업데이트로 Vault 로컬 패치가 덮어써지지 않도록 주의한다.

## 2026-12-09 Obsidian 성능 최적화 완료

[Issue #142](https://github.com/guseoh/cs/issues/142)의 Phase 0B가 완료되었다는 사용자 보고와 Issue 상태를 확인했다. [상세 성능 기록](../knowledge/SHK-0002.md#2026-12-09-후속-성능-최적화와-기준선)을 정본으로 참조한다. PDF++ 제거(#143), Image Grid 이벤트 생명주기 정리(#144)는 main 병합을 확인했다. 대상 기기의 최종 시작 중앙값 4,096ms, 범위 3,432–4,438ms(5회), 자동 Pull 성공 및 앱 기능 QA가 보고되었다. 다른 기기와 재부팅 직후 및 드문 지연은 미검증이다. 추가 플러그인·CSS·Workspace·첨부 변경 없이 기존 환경 최적화를 종료하고 개인 지식 저장소의 Phase 0C 설계 검토로 넘어간다. Phase 0B 완료 당시 Atlas 코드는 미착수 상태였다. 후속 [Issue #142](https://github.com/guseoh/cs/issues/142)에서 #146~148의 구현·병합과 원격 검증이 진행되었으며 로컬 성능 회귀 및 예약 운영 쓰기 경로는 미검증으로 남겼다.

## 2026-12-18 기술 블로그 Obsidian 작성 호환

VS Code 작성 환경을 유지하면서 Vault Linter·읽기 CSS·발행 가능한 플러그인 문법을 Astro에서 호환한다. [SHD-0013](../decisions/SHD-0013.md)에 결정, 검증 범위와 제한을 기록했다. 블로그 PR #138의 로컬 기능·브라우저 검증(61/61), 원격 전체 CI, main 병합, Pages 배포 성공 및 공개 배포 SHA를 확인했다. 사용자 PC 동기화는 미확인이다. Vault 원본과 기존 공개 게시글은 일괄 수정하지 않았다.
- [SHD-0014: VS Code · Obsidian 기술 블로그 작성 환경 충돌 방지 및 고도화](../decisions/SHD-0014.md)

## 2026-12-18 VS Code · Obsidian 기술 블로그 작성 환경 고도화

[SHD-0014](../decisions/SHD-0014.md)으로 `guseoh/guseoh.github.io`의 VS Code 워크스페이스 설정, `.prettierignore`, `.markdownlint.jsonc`, 스니펫, 작업 명령, `AGENTS.md` 및 작성 문서를 정비했다. 실제 Windows VS Code(`1.150.0`) 설치 확장 스키마를 기준으로 Prettier·markdownlint·Markdown All in One·Markdown Preview Enhanced·Paste Image·cSpell 충돌을 워크스페이스 단위에서 차단했다. [PR #139](https://github.com/guseoh/guseoh.github.io/pull/139)의 원격 CI([run 50269326036](https://github.com/guseoh/guseoh.github.io/actions/runs/50269326036)), `main` 병합(`3e485b0a3685585d36e7e49b5d07201bf81d56cb`), GitHub Pages 배포([run 50269868708](https://github.com/guseoh/guseoh.github.io/actions/runs/50269868708)) 및 공개 `deploy-meta.json` 일치를 확인했다. 실제 VS Code GUI 인터랙티브 조작 확인은 사용자 로컬 확인 절차로 남겼다.


## 2026-12-19 Obsidian 단축키 통일

[SHD-0014](../decisions/SHD-0014.md)의 후속 결정으로 Vault의 사용자 지정 10개 단축키를 블로그 Markdown에 한정한 로컬 VS Code 확장으로 구현했다. [PR #140](https://github.com/guseoh/guseoh.github.io/pull/140)은 최종 Validate 두 job 모두 통과 후 main에 병합되었다. Ctrl+X는 Callout Integrator 인용 중첩이며, 다른 프로젝트의 잘라내기와 전역 설정을 유지한다. 로컬 단위·빌드·VSIX 패키징 및 별도 Chromium 검사 통과를 확인했으며 Playwright E2E 61/61 및 원격 VS Code 확장 호스트·VSIX 패키징 job 통과를 확인했다. 사용자 Windows GUI와 실제 키 입력 우선순위는 아직 확인하지 않았다.
