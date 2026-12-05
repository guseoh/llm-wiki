# CSForge 공개 학습과 문제 풀이 흐름 검토

## 2026-12-03 확인 범위

- 비로그인 데스크톱에서 [운영 홈](https://csforge-five.vercel.app/), Java 영역, [값 전달 개념](https://csforge-five.vercel.app/concepts/344)을 직접 열었다. 홈은 15개 영역과 727개 공개 개념을 안내한다. 첫 접속 때 인증 상태 문구가 먼저 보였고 공개 홈이 이후 표시되었다. 지연 원인과 반복성은 미측정이다.
- Java 영역은 18개 주제 링크를 먼저 펼치고 검색·레벨·정렬을 접어 둔다. 공개 개념에서는 본문 목차, 비교, 이전·다음 개념과 관련 문제 링크를 확인했다. [기존 타이포그래피 이슈](https://github.com/guseoh/csforge/issues/294)의 과거 CSS 수치를 현재 측정값으로 사용하지 않았다.
- [CSForge PR #350](https://github.com/guseoh/csforge/pull/350)의 병합 대상은 dev다. 비교, 복습 분량과 저장 상태 관련 변경은 이 기준에서 검토했다. 인증 사용자의 운영 동작은 코드에서 확인했다.

## 후속 제안과 판정 기준

1. 공개 읽기 화면이 인증 조회를 기다리는 경로를 계측한다. 비로그인 첫 방문과 재방문에서 첫 개념 링크를 사용할 수 있는 시점을 비교한다. 개인 데이터의 접근 경계는 유지한다.
2. 영역 목록에서는 선택 주제와 결과 수를 한 줄에 보여주고, 검색어로 0건이 되면 현재 조건을 바로 해제할 수 있도록 제안한다. 개념 페이지에서 돌아온 뒤에는 검색 조건과 목록 위치를 확인한다.
3. 공개 개념의 문제 풀이 링크에 로그인 조건을 표시한다. 학습용 본문의 문단·소제목·인라인 코드 위계는 Java 344의 같은 문단을 데스크톱 라이트·다크에서 대조한 뒤 조정한다.
4. 인증 흐름은 코드 검토 기준이다. [문제 결과](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/frontend/src/pages/QuizResultPage.tsx)에서 특정 주제의 오답을 열 때 필터를 계승하고, [복습](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/frontend/src/pages/ReviewPage.tsx)에서는 목록에 선택한 시점과 실제 시작할 문항 범위를 명시하는 방안을 제안한다.

우선순위는 검토 제안이다. 구현, 운영 반영, 성능 개선량은 확정되지 않았다.

## 로그인·학습 상세·왼쪽 패널 단순화 검토

인증 화면과 학습 패널은 dev의 구현을 검토했다. 아래 내용은 화면 설계 제안이며 인증 사용자 데스크톱 세션의 시각 검증 전이다.

| 화면 | 관찰한 구조 | 후속 제안 |
| --- | --- | --- |
| 로그인 | 서비스 소개와 네 단계 학습 흐름 뒤에 Google 로그인 버튼이 나온다. | 제목, 허용 계정 안내, 로그인 버튼, 공개 학습 복귀 링크 순으로 단순화한다. 오류와 복구 동작은 해당 상태에서 표시한다. |
| 영역 상세 | 왼쪽 주제별 진도와 중앙 통계·레벨·이어 읽기·영역/주제 퀴즈·이해도 안내가 함께 있다. | 왼쪽은 주제 선택, 중앙은 현재 주제의 개념 목록으로 역할을 나눈다. 주제 진도와 이어 읽기를 한 줄에 두고 근거와 필터는 요청할 때 연다. |
| 개념 읽기 | 왼쪽 커리큘럼, 가운데 본문, 오른쪽 글 목차가 있고 하단에 기록·자료·이동 도구가 이어진다. | 본문을 기본 화면으로 삼는다. 커리큘럼은 버튼으로 열고, 긴 글의 목차는 본문 탐색에만 쓴다. 읽기 완료와 다음 개념 이동은 분리한다. |
| 패널 상태 | 영역 상세와 개념 읽기가 같은 접힘 설정을 공유한다. | 영역에서는 주제 목록을 펼치고 개념에서는 본문을 우선하도록 기본값과 사용자 선택을 화면별로 분리한다. |

[로그인 구현](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/frontend/src/pages/LoginPage.tsx) · [영역 화면](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/frontend/src/pages/AreaPage.tsx) · [개념 화면](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/frontend/src/pages/ConceptPage.tsx) · [패널 접힘 설정](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/frontend/src/components/useLearningRailCollapsed.ts)

## 데스크톱 전체 영역의 문항·채점·해설 품질 검사

범위는 데스크톱이다. dev `3ff08420`의 15개 영역, 134개 주제, 727개 개념, 3,176문항(객관식 1,822, 단답 134, 서술 614, 시나리오 606)을 집계했다. 객관식 7,288개 보기의 개별 근거를 확인했다. 개념 키·문항 연결, 정답 키, 필수 해설·답안 누락은 0건이다. 커리큘럼과 개념 집합을 대조하고 본문에 직접 연결된 정적 SVG 297개의 파일 존재·XML 구문을 검사했다.

| 영역 | 문항 | 단독 최장 정답 / 객관식 | 확인 사례와 개선안 |
| --- | ---: | ---: | --- |
| 컴퓨터 구조 | 244 | 98 / 122 | [고정폭 오버플로](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/computer-architecture/data-representation/questions.json#L245) · 음수 부호가 사라지는 채점부터 고친다. 시간 계산 문항은 μs 표기와 공백을 함께 검증한다. |
| 자료구조·알고리즘 | 351 | 80 / 106 | [0/1 배낭 갱신 순서](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/dsa/dynamic-programming/questions.json#L573) · 현재 해설은 이전 행과 현재 행을 구분한다. 작은 입력으로 오름차순에서 같은 물건을 두 번 쓰는 첫 칸을 나란히 보여준다. |
| 운영체제 | 395 | 108 / 150 | [cgroup 자원 제한](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/operating-systems/isolation/questions.json#L459) · 정답 보기의 메모리 회수 불가 조건을 최종 해설에도 명시한다. CPU 할당량 제한과 메모리 회수·OOM을 두 줄로 구분한다. |
| 네트워크·HTTP | 413 | 118 / 159 | [HEAD 메서드](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/network-http/http-methods/questions.json#L563) · DELETE에 연결된 문항을 GET·HEAD 개념으로 이동하고, GET과 같은 헤더를 권장하는 규정과 생략 가능한 예외를 구분한다. |
| 데이터베이스 | 152 | 79 / 90 | [트랜잭션 격리](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/database/isolation/questions.json#L267) · READ COMMITTED에 연결한 REPEATABLE READ 비교 문항의 학습 목표를 명시한다. T1 커밋 전후 T2의 대기·재시도 지점을 해설에 표시한다. |
| Java | 862 | 495 / 769 | [CompletableFuture 실행 문맥](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/java/concurrency/questions.json#L3826) · 객관식 769개에서 선지 모양만으로 맞힐 단서를 줄인다. 비동기 후속 단계 문제는 스레드 이름 대신 API가 보장하는 범위를 묻는 방식을 유지한다. |
| Spring | 149 | 80 / 95 | [설정 바인딩 실패](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/spring/production/questions.json#L183) · 바인딩 실패 로그를 근거로 삼는 출제는 유용하다. 로그와 관계없는 오답을 비슷한 설정 오류로 교체해 구체적인 단서를 읽게 한다. |
| Backend Engineering | 160 | 79 / 87 | [Keyset 페이지네이션](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/backend-engineering/list/questions.json#L134) · 핵심 정의를 고르는 보기를 실제 조회 경계 후보로 바꾼다. 같은 정렬값을 가진 두 행으로 다음 페이지 시작점을 설명한다. |
| 캐시 | 50 | 15 / 21 | [캐시 장애 시 대체 경로](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/cache/operations/questions.json#L15) · 500ms 전체 예산과 10초 캐시 타임아웃이 드러나는 사례를 살린다. 해설을 시간 초과 원인과 DB 대체 경로 보호로 나눈다. |
| 메시징·비동기 | 50 | 23 / 28 | [재시도와 DLQ](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/messaging-async/delivery/questions.json#L500) · 오답인 파티션 삭제처럼 쉽게 배제할 보기를 바꾼다. 제한 재시도·격리·오프셋 처리의 순서만 다르게 해 판단 근거를 비교한다. |
| 인프라·Cloud | 50 | 27 / 28 | [객체 저장소와 DB](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/infrastructure-cloud/reliability/questions.json#L281) · 고아 객체 문제에서 성공한 쓰기와 실패한 쓰기를 먼저 표시한다. 보기마다 처리 단계 수를 맞추고 정리 작업의 책임을 해설로 옮긴다. |
| 성능·관측·운영 | 50 | 22 / 27 | [트래픽 급증과 HPA](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/performance-observability-operations/operations/questions.json#L373) · 10초 급증 사례는 이벤트 시각, 관측 시각, 새 인스턴스 준비 시각을 한 줄에 놓아 사전 확장이 필요한 이유를 확인하게 한다. |
| 분산 시스템 | 50 | 26 / 27 | [정족수와 선형화 가능성](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/distributed-systems/consistency/questions.json#L251) · N=3, W=2, R=2에서 노드 교집합을 표시한 뒤, 그 사실만으로 판정할 수 없는 성질을 별도로 묻는다. |
| 시스템 디자인 | 50 | 25 / 27 | [요구사항 분류·비동기 작업](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/system-design/requirements/questions.json#L4) · 질문이 요구하는 두 이름을 정확히 쓴 한국어 답을 허용한다. 결과에는 대표 답 하나를 먼저 표시하고 동치 표현은 접는다. |
| Security | 150 | 82 / 86 | [세션 만료 정책](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/security/session-cookie/questions.json#L222) · 유휴 만료와 절대 만료를 같은 시간축에서 비교한다. 모든 보기가 같은 세션 정책에 답하도록 해 관련 없는 보기로 답을 찾는 단서를 줄인다. |

### 재현 결과

- [단답형 채점 코드](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/backend/src/main/java/com/guseoh/csforge/quiz/application/grading/ShortAnswerGradingStrategy.java)의 정규화 함수를 Java에서 실행하고 실제 허용 답안과 비교했다. 8개 사례 중 5개가 의도한 판정과 달랐다. 8비트 오버플로 문항에서 틀린 `10000000, 128`을 정답 처리했다. 다른 문항은 올바른 `2μs`, `150μs`, ‘주파수의 역수’, ‘기능 요구사항, 비기능 요구사항’을 오답 처리했다.
- 네트워크 HEAD 문항은 DELETE 개념에 연결됐다. 해설의 동일 헤더 단정에는 [RFC 9110 §9.3.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.3.2)의 생략 조건이 필요하다. 운영체제 cgroup 문항은 정답 보기의 회수 불가 조건을 최종 해설에도 반영해야 한다. [Linux cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)
- 정답 원문이 모든 오답보다 긴 객관식은 1,357/1,822다(동률 제외). 보기가 길다는 사실만으로 문항 오류는 아니며, 정답만 여러 조건을 열거하는 선지를 우선 대조한다.
- 문제 설정의 숫자 개념 ID, 정답일 때 중복되는 내 답과 정답, 단답형 표기 전체 노출, 자기채점 대기 전부 펼침은 데스크톱 단순화 대상이다. 단답형 28문항은 허용 답안이 5개 이상이며 최대 15개다.
- 기존 문항 감사와 현재 내용을 해시로 대조한 결과 동일 2,249, 변경 276, 신규 651이다. 이번 전수 구조 검사와 대표 사례의 의미 검토를 구분하며 미검토 기술 주장의 정확성까지 승인하지 않는다. Java 25 프런트엔드 테스트 108파일/1,030개, 타입 검사와 빌드는 통과했다. 로컬 백엔드 실행은 Gradle 배포본 네트워크 접근에서 중단했다. 동일 SHA [GitHub CI](https://github.com/guseoh/csforge/actions/runs/46595060729)의 백엔드 테스트·빌드 성공을 별도로 확인했다.


### 15개 영역별 문항 및 우선 검토

| 영역 | 주제 | 개념 | 문항 | 객관식 | 단답 | 서술 | 시나리오 | 정답만 최장 | 검토 초점 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [컴퓨터 구조](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/computer-architecture/data-representation/questions.json#L245) | 10 | 61 | 244 | 122 | 14 | 49 | 59 | 98 / 122 | 고정폭 오버플로 · 음수 부호가 사라지는 채점부터 고친다. 시간 계산 문항은 μs 표기와 공백을 함께 검증한다. |
| [자료구조·알고리즘](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/dsa/dynamic-programming/questions.json#L573) | 12 | 84 | 351 | 106 | 40 | 109 | 96 | 80 / 106 | 0/1 배낭 갱신 순서 · 현재 해설은 이전 행과 현재 행을 구분한다. 작은 입력으로 오름차순에서 같은 물건을 두 번 쓰는 첫 칸을 나란히 보여준다. |
| [운영체제](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/operating-systems/isolation/questions.json#L459) | 12 | 97 | 395 | 150 | 19 | 126 | 100 | 108 / 150 | cgroup 자원 제한 · 정답 보기의 메모리 회수 불가 조건을 최종 해설에도 명시한다. CPU 할당량 제한과 메모리 회수·OOM을 두 줄로 구분한다. |
| [네트워크·HTTP](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/network-http/http-methods/questions.json#L563) | 15 | 127 | 413 | 159 | 0 | 127 | 127 | 118 / 159 | HEAD 메서드 · DELETE에 연결된 문항을 GET·HEAD 개념으로 이동하고, GET과 같은 헤더를 권장하는 규정과 생략 가능한 예외를 구분한다. |
| [데이터베이스](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/database/isolation/questions.json#L267) | 12 | 38 | 152 | 90 | 22 | 19 | 21 | 79 / 90 | 트랜잭션 격리 · READ COMMITTED에 연결한 REPEATABLE READ 비교 문항의 학습 목표를 명시한다. T1 커밋 전후 T2의 대기·재시도 지점을 해설에 표시한다. |
| [Java](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/java/concurrency/questions.json#L3826) | 18 | 145 | 862 | 769 | 1 | 39 | 53 | 495 / 769 | CompletableFuture 실행 문맥 · 객관식 769개에서 선지 모양만으로 맞힐 단서를 줄인다. 비동기 후속 단계 문제는 스레드 이름 대신 API가 보장하는 범위를 묻는 방식을 유지한다. |
| [Spring](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/spring/production/questions.json#L183) | 12 | 37 | 149 | 95 | 10 | 20 | 24 | 80 / 95 | 설정 바인딩 실패 · 바인딩 실패 로그를 근거로 삼는 출제는 유용하다. 로그와 관계없는 오답을 비슷한 설정 오류로 교체해 구체적인 단서를 읽게 한다. |
| [Backend Engineering](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/backend-engineering/list/questions.json#L134) | 13 | 40 | 160 | 87 | 0 | 36 | 37 | 79 / 87 | Keyset 페이지네이션 · 핵심 정의를 고르는 보기를 실제 조회 경계 후보로 바꾼다. 같은 정렬값을 가진 두 행으로 다음 페이지 시작점을 설명한다. |
| [캐시](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/cache/operations/questions.json#L15) | 3 | 10 | 50 | 21 | 1 | 12 | 16 | 15 / 21 | 캐시 장애 시 대체 경로 · 500ms 전체 예산과 10초 캐시 타임아웃이 드러나는 사례를 살린다. 해설을 시간 초과 원인과 DB 대체 경로 보호로 나눈다. |
| [메시징·비동기](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/messaging-async/delivery/questions.json#L500) | 3 | 10 | 50 | 28 | 1 | 11 | 10 | 23 / 28 | 재시도와 DLQ · 오답인 파티션 삭제처럼 쉽게 배제할 보기를 바꾼다. 제한 재시도·격리·오프셋 처리의 순서만 다르게 해 판단 근거를 비교한다. |
| [인프라·Cloud](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/infrastructure-cloud/reliability/questions.json#L281) | 3 | 10 | 50 | 28 | 2 | 10 | 10 | 27 / 28 | 객체 저장소와 DB · 고아 객체 문제에서 성공한 쓰기와 실패한 쓰기를 먼저 표시한다. 보기마다 처리 단계 수를 맞추고 정리 작업의 책임을 해설로 옮긴다. |
| [성능·관측·운영](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/performance-observability-operations/operations/questions.json#L373) | 3 | 10 | 50 | 27 | 3 | 10 | 10 | 22 / 27 | 트래픽 급증과 HPA · 10초 급증 사례는 이벤트 시각, 관측 시각, 새 인스턴스 준비 시각을 한 줄에 놓아 사전 확장이 필요한 이유를 확인하게 한다. |
| [분산 시스템](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/distributed-systems/consistency/questions.json#L251) | 3 | 10 | 50 | 27 | 1 | 12 | 10 | 26 / 27 | 정족수와 선형화 가능성 · N=3, W=2, R=2에서 노드 교집합을 표시한 뒤, 그 사실만으로 판정할 수 없는 성질을 별도로 묻는다. |
| [시스템 디자인](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/system-design/requirements/questions.json#L4) | 3 | 10 | 50 | 27 | 3 | 10 | 10 | 25 / 27 | 요구사항 분류·비동기 작업 · 질문이 요구하는 두 이름을 정확히 쓴 한국어 답을 허용한다. 결과에는 대표 답 하나를 먼저 표시하고 동치 표현은 접는다. |
| [Security](https://github.com/guseoh/csforge/blob/3ff08420afa21928e20abe4d4550db968181bfdc/content/security/session-cookie/questions.json#L222) | 12 | 38 | 150 | 86 | 17 | 24 | 23 | 82 / 86 | 세션 만료 정책 · 유휴 만료와 절대 만료를 같은 시간축에서 비교한다. 모든 보기가 같은 세션 정책에 답하도록 해 관련 없는 보기로 답을 찾는 단서를 줄인다. |

전체 집계는 15개 영역·134개 주제·727개 개념·3,176문항(객관식 1,822, 단답형 134, 서술형 614, 시나리오형 606)이다. 객관식 보기 근거는 7,288개다. 동일 2,249, 변경 276, 신규 651이다. 객관식 정답이 모든 오답보다 길었던 신호 1,357/1,822는 휴리스틱이며 자동 오류 판정이 아니다. 전체 검색 가능한 질문별 결과 대장은 별도 종합 보고서에 제공한다.
