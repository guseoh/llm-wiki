---
id: PRJ-DEVELOPMENT-TOOLING
type: project
project: shared
status: active
created_at: 2026-11-21
updated_at: 2026-11-30
evidence_level: user-confirmed
capture_mode: manual
sources:
  - https://orca.dev/
  - https://orca.dev/docs/settings
  - https://github.com/guseoh/cs/pull/127
  - https://github.com/guseoh/cs/actions/runs/46387149543
depends_on: []
supersedes: []
related_to: [SHD-0001]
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
- 운영 및 복구: [플러그인 README](../../.obsidian/plugins/auto-svg-attachments/README.md)의 로컬 QA 절차에 따라 Pull 후 플러그인을 다시 로드하고 재붙여넣기 또는 현재 노트 변환 명령을 실행한다.
