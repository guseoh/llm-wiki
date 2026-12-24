# Notes와 LLM Wiki 분리 준비 원장

## 확인 기준

- 2026-12-24 GitHub `main` [기준 커밋](https://github.com/guseoh/cs/commit/40f9721eb5dbb7b45238b8f5c3229511c92ab0ab). 재귀 트리는 잘리지 않았으며 추적 파일 1,490개와 그중 `Wiki/` 478개를 확인했다.
- 원격 브랜치 16개, 열린 PR 13개, Git 태그와 GitHub 릴리스 0개를 확인했다. 아래 PR은 조사 당시의 상태를 나타낸다. 이관 직전에 ref와 변경 내용을 다시 비교한다.
- 저장소 연결은 관리자 권한을 표시했다. 브랜치 보호 상세 조회는 통합 앱에서 403을 반환했고, 일반 rulesets 조회는 빈 배열을 반환했다. 두 결과를 보호 규칙 부재로 해석할 수 없다. 신규 이름 두 개는 조회 시 404였으며 실제 이름 가용성은 생성·이름 변경 시 확정한다.

## 파일 및 워크플로 이동 범위

| 대상 | 기준 파일 수 | 경로 |
| --- | ---: | --- |
| 신규 LLM Wiki | 492 | `Wiki/**` 478개, `scripts/wiki_*.py` 및 `scripts/test_wiki_*.py` 10개, `.github/workflows/wiki-*.yml` 3개, `.github/ISSUE_TEMPLATE/wiki-handoff.md` |
| Notes | 995 | `.obsidian/` 85개, 첨부 107개, 독서 1개, Excalidraw 10개, 프로젝트 365개, 자료 345개, 학습 53개, 템플릿 2개, 비 Wiki 스크립트 19개, 워크플로 5개, Obsidian 운영 문서 2개, 루트 학습 노트 1개 |
| 저장소별 개편 | 3 | 루트 `README.md`, `AGENTS.md`, `.gitignore` |

첫 추출 비교는 이 표의 원본 기준과 커밋의 트리를 사용한다. Notes Atlas 검증의 Wiki 회귀 호출은 정리 작업에서 분리한다. Wiki 인수인계 Issue 번호는 기존 저장소의 번호와 새 저장소의 번호가 같을 수 있으므로 출처의 저장소 식별자를 함께 보존한다.

## 열린 PR과 별도 브랜치

| PR | 확인한 head | 이관 대상 및 내용 |
| --- | --- | --- |
| [#174](https://github.com/guseoh/cs/pull/174) | `5d752623c781995d73eecc7a6c86b31166b5fa67` | Wiki 결정 및 이력 기록 |
| [#171](https://github.com/guseoh/cs/pull/171) | `03872aad2dd12f781743c87981e4c902a09a50bd` | Wiki AgentLab 지식 |
| [#168](https://github.com/guseoh/cs/pull/168) | `82fac424f89650f48fae118af8de35f294d8dcc2` | Wiki 검색 색인 연구 |
| [#166](https://github.com/guseoh/cs/pull/166) | `c74c4de2c8f70143dfa3c516ebc2623a59ef3137` | Wiki 블로그 환경 결정 |
| [#165](https://github.com/guseoh/cs/pull/165) | `7698d8e1ef89cac99af8613298547b75443a6858` | Wiki 블로그 호환 결정 |
| [#160](https://github.com/guseoh/cs/pull/160) | `bfada527746b5052988b7a66b2d7bde88212a767` | Notes Java 코테 학습 자료 |
| [#159](https://github.com/guseoh/cs/pull/159) | `fe41e0ff3b5fae7d7f278cae39e1588b43bc68c5` | Wiki Spring 학습 현황·정책 |
| [#154](https://github.com/guseoh/cs/pull/154) | `1159a1df3b63db767a6d32fe8bedb0dad8a6b291` | Wiki 기술 도구 학습 결정 |
| [#153](https://github.com/guseoh/cs/pull/153) | `aced14306bf1e5875fc33d2b48c8c5ce690916ec` | Wiki 자동 수집 후보·Journal |
| [#152](https://github.com/guseoh/cs/pull/152) | `e24bad1909bb5e683af42f17bdcadedd8594388f` | Wiki 도구 독자성 분석 |
| [#151](https://github.com/guseoh/cs/pull/151) | `05d6355b1b17a680e4f74068b3cb9089dfae3262` | Wiki FCA 연구 기록 |
| [#150](https://github.com/guseoh/cs/pull/150) | `0a2bb0d6e535721f02b378683457b5a54465e12e` | Wiki 기술 R&D 범위 |
| [#149](https://github.com/guseoh/cs/pull/149) | `417297623f6207170d57d249f28b7efec33c8481` | Notes Atlas 코드·문서 |

- `daily-tech`는 기준 main 대비 106개 뒤처졌고 고유 커밋은 0개였다. 활성 작업 여부와 최신 head를 정리 시점에 재확인한다.
- `automation/wiki-intake-46109024878-1`에는 main에 없는 커밋 1개가 있었다. inbox와 PawCycle·CSForge의 11월 Journal 변경을 후보로 보존한다.
- 여러 PR이 `Wiki/index.md`, 월별 이력과 프로젝트 현황을 함께 편집한다. PR별 고유 변경과 main에 반영된 내용을 비교한 뒤 필요한 검토 절차를 거친다.

| 중복 ID | 서로 다른 기록 | 이관 시 ID 후보 |
| --- | --- | --- |
| `SHD-0006` | #150 연구·개발 범위, #165 VS Code 블로그 작성 호환 | #150 기존 ID 유지, #165에 `SHD-0013` |
| `SHD-0007` | #151 FCA 협업 방식, #166 블로그 작성 환경 고도화 | #151 기존 ID 유지, #166에 `SHD-0014` |
| `SHK-0005` | #151 FCA 연구 후보, #152 Vivarium·OMH 독자성 | #151 기존 ID 유지, #152에 `SHK-0024` |

기준 main에 세 중복 ID 파일이 없고, 양쪽 head에서 제목과 내용을 대조해 별개 기록임을 확인했다. 새 ID는 기준 main 및 조사 대상 열린 PR 경로에서 비어 있던 후보이며 아직 적용 전이다. 이전 PR 번호를 우선해 기존 ID를 유지하는 순서를 제안한다. 적용 시 재조회 후 파일명, frontmatter, 색인, 링크 및 관계를 함께 검증한다.

## 쓰기 경로

- Wiki intake는 매일 08:17 KST 예약과 수동 실행이 활성 상태다. Wiki handoff는 Issue 이벤트와 수동 실행으로 후보 브랜치 및 PR을 생성하고, 조사 시점에 활성 상태였다.
- Notes Atlas maintenance는 매일 07:00 및 일요일 09:00 KST 작업을 정의하고 활성 상태였다. 최근 예약 실행은 생성물 갱신·검증 단계에서 실패했다. 이전 상태를 보존하고 이관 검증에서 별도로 다룬다. [실행 기록](https://github.com/guseoh/cs/actions/runs/51488888042)
- 별도 Daily Tech 예약 작업이 일시 중지 상태임을 확인했다. 저장소의 Daily Tech 처리 경로 및 Obsidian Git의 기기별 자동 동기화는 전환 시 각각 확인한다.
- 각 작성자와 자동화의 쓰기 중단 여부를 확인한 뒤 최종 기준 SHA를 고정한다. 기존 Wiki 대상에 대한 새 쓰기는 신규 정본의 검증과 전환이 끝난 뒤 재개한다.

## 파일 이력 추출 리허설

복원본의 기준 main에서 독립된 bare 저장소를 만든 뒤 `git filter-repo`로 허용 목록의 이력을 추출했다. 결과의 **492개 경로, 파일 모드, blob SHA**가 기준 트리의 이관 대상과 전부 일치했다. `git fsck --full`을 통과했고 결과 커밋은 `9a00077e95c582b34ae6a99933efbc6955f19b1e`였다. 이 검증은 기준 main의 파일 보존을 대상으로 하며 미병합 PR과 기기별 파일은 별도 이관 대상이다.

## 백업과 이관 판정

- 현재 PC의 Vault 작업 트리는 깨끗했고 로컬 main은 조회한 GitHub main보다 5커밋 뒤에 있었다. 기존 원격 추적 ref는 조회한 GitHub main과 일치했다. 다른 기기 상태는 별도로 확인해야 한다.
- 로컬에 존재한 원격 브랜치 15개를 Git bundle로 저장했다. 별도 bare 저장소에 복원해 15개 SHA를 모두 대조하고 `git fsck --full`을 통과했다. 이 백업에는 조사 당시 Draft PR #174 head가 빠져 있으며 해당 원본은 [Draft PR #174](https://github.com/guseoh/cs/pull/174)에 보존돼 있다.
- GitHub 연결의 원격 조회는 가능했다. 현재 실행 환경에서 Git과 GitHub CLI는 네트워크 접속에 실패했다. Obsidian CLI도 앱에 연결되지 않아 로컬 복제본의 Git 상태를 읽어 판단했다.
- 이관 준비 판정은 보류다. Draft PR #174의 최신 head를 포함한 전체 ref 백업, 양 기기의 Vault 전체 백업과 복원 확인, 쓰기 경로 정지가 남았다. 백업 복원과 승인된 이관 대상 확인 후 신규 Wiki 추출을 시작한다. 운영 원본은 현재 `guseoh/cs`의 main이다.
