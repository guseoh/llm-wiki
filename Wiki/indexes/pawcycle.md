# `pawcycle` Wiki 색인 (자동 생성)

> 총 225건 · [경량 진입점](README.md) · [전체 색인](../index.md)

## 프로젝트 스냅샷

- [PRJ-PAWCYCLE](../projects/pawcycle.md) (active, updated `2026-12-31`): PawCycle Commerce — source-verified project snapshot

## 유효/제안 결정

| ID | 상태 | 갱신일 | 제목 |
| --- | --- | --- | --- |
| [PWC-0001](../decisions/PWC-0001.md) | accepted | 2026-11-04 | Separate repository readiness from OCI production activation |
| [PWC-0002](../decisions/PWC-0002.md) | accepted | 2026-11-04 | OCI A1 acquisition worker is guarded and time-bounded |
| [PWC-0003](../decisions/PWC-0003.md) | accepted | 2026-11-04 | 첫 수직 MVP는 상품 탐색과 단일 SKU 구독 생성·조회로 범위를 제한한다 |
| [PWC-0004](../decisions/PWC-0004.md) | accepted | 2026-11-04 | 두 번째 MVP는 Pet·PlanVersion·불변 snapshot과 구독 관리로 확장한다 |
| [PWC-0005](../decisions/PWC-0005.md) | accepted | 2026-11-04 | 정기배송 주문 자동화는 대상별 독립 트랜잭션과 DB 제약으로 중복 생성을 방지한다 |
| [PWC-0006](../decisions/PWC-0006.md) | accepted | 2026-11-04 | Subscription V2는 명시 SQL과 유스케이스 트랜잭션 책임을 분리한다 |
| [PWC-0007](../decisions/PWC-0007.md) | accepted | 2026-11-04 | 초기 인증은 사용자 승인 세션·CSRF 계약을 기준으로 구현한다 |
| [PWC-0008](../decisions/PWC-0008.md) | accepted | 2026-11-04 | Commerce 런타임 책임을 분리하되 API·DB·트랜잭션 불변식을 보존한다 |
| [PWC-0009](../decisions/PWC-0009.md) | accepted | 2026-11-04 | Product 목록의 반복 read 비용은 제한된 Redis cache로 우회한다 |
| [PWC-0010](../decisions/PWC-0010.md) | accepted | 2026-11-04 | AI는 구매 가능한 상품을 결정하지 않고 서버 검증 후보만 재정렬한다 |
| [PWC-0012](../decisions/PWC-0012.md) | accepted | 2026-11-04 | Phase 10 Subscription Burst는 Scheduler 튜닝을 유지하고 Kafka·Queue 도입을 선택하지 않는다 |
| [PWC-0014](../decisions/PWC-0014.md) | accepted | 2026-11-04 | 구독 명령의 행 잠금·버전 CAS·고유 제약을 함께 보존한다 |
| [PWC-0015](../decisions/PWC-0015.md) | accepted | 2026-11-04 | AWS 별도 관측 호스트와 OCI 동일 호스트 Lean Observability를 구분한다 |
| [PWC-0016](../decisions/PWC-0016.md) | accepted | 2026-11-04 | 고립된 결제 PROCESSING은 query-only 우선의 단계적 수동 복구로 다룬다 |
| [PWC-0017](../decisions/PWC-0017.md) | accepted | 2026-11-04 | Shared-SKU Checkout에서는 재고 잠금 조회와 version CAS를 함께 유지한다 |
| [PWC-0018](../decisions/PWC-0018.md) | accepted | 2026-11-04 | AWS 알림 전달은 검증했지만 자동 스케줄·중복 억제는 보류한다 |
| [PWC-0019](../decisions/PWC-0019.md) | accepted | 2026-11-04 | Credential 검증은 AuthenticationProvider가 소유하고 Session 계약은 유지한다 |
| [PWC-0020](../decisions/PWC-0020.md) | accepted | 2026-11-04 | AI 호출은 DB 트랜잭션 밖으로 빼고 저장 전에 최신 리뷰를 검증한다 |
| [PWC-0021](../decisions/PWC-0021.md) | accepted | 2026-11-04 | 신규 Wishlist·Cart 시각은 UTC, 기존 행의 표시 재해석은 승인된 대가다 |
| [PWC-0022](../decisions/PWC-0022.md) | accepted | 2026-11-04 | 결제 대사가 장바구니 항목을 변경하면 Cart version을 정확히 한 번 올린다 |
| [PWC-0023](../decisions/PWC-0023.md) | accepted | 2026-11-04 | Backend 일반 Runtime의 직접 JdbcTemplate은 제거하되 Native SQL과 증명된 잠금 의미는 유지한다 |
| [PWC-0024](../decisions/PWC-0024.md) | accepted | 2026-11-04 | Production Catalog는 startup seed 대신 명시적 검증·확인·one-shot apply로 적재한다 |
| [PWC-0025](../decisions/PWC-0025.md) | accepted | 2026-11-04 | OCI Release는 정확한 이미지·소스·DB 호환 근거를 승인하고 불명확한 복구는 차단한다 |
| [PWC-0026](../decisions/PWC-0026.md) | accepted | 2026-11-04 | OCI Host Pull CD는 검증된 main 변경을 서비스별로만 적용하고 위험 변경은 수동 Gate로 보낸다 |
| [PWC-0027](../decisions/PWC-0027.md) | accepted | 2026-11-03 | 첫 구독 MVP UX의 네 가지 제품 정책과 선택하지 않은 화면 흐름 |
| [PWC-0028](../decisions/PWC-0028.md) | accepted | 2026-11-04 | 최초 Harness는 역할별 브랜치·검증·보고 인수인계·사용자 병합권으로 시작했다 |
| [PWC-0029](../decisions/PWC-0029.md) | accepted | 2026-11-04 | 최초 Backend는 공개 상품·Session 로그인·Flyway V1만 제한 승인했다 |
| [PWC-0030](../decisions/PWC-0030.md) | accepted | 2026-11-04 | 최초 공개 상품 API-002 D1~D7의 사용자 승인 계약과 기각 대안 |
| [PWC-0031](../decisions/PWC-0031.md) | accepted | 2026-11-04 | 첫 구독 생성·조회 API-003 D1~D8 승인과 멱등성 미도입의 당시 대가 |
| [PWC-0032](../decisions/PWC-0032.md) | proposed | 2026-11-03 | FOUNDATION-000 최초 기술 버전 추천안은 Proposed였고 일부만 별도 구현 승인했다 |
| [PWC-0033](../decisions/PWC-0033.md) | accepted | 2026-11-03 | 첫 수직 MVP 도메인은 수량·배송 주기를 값 객체로 보호하고 날짜 계산은 Subscription에 둔다 |
| [PWC-0034](../decisions/PWC-0034.md) | accepted | 2026-11-04 | 초기 AI 리뷰는 한국어·선별 반영·사용자 병합권을 유지했다 |
| [PWC-0035](../decisions/PWC-0035.md) | proposed | 2026-11-03 | ARCH-001은 서버·도메인·화면·영속성의 책임 경계를 제안했다 |
| [PWC-0036](../decisions/PWC-0036.md) | proposed | 2026-11-03 | DATA-001의 최소 네 테이블·날짜·구독 가능 여부는 데이터 설계 후보였다 |
| [PWC-0037](../decisions/PWC-0037.md) | proposed | 2026-11-04 | API-001의 다섯 경로·오류·날짜 계약은 후속 승인을 기다린 최초 후보였다 |
| [PWC-0038](../decisions/PWC-0038.md) | proposed | 2026-11-03 | AUTH-001은 인증 컨텍스트·내부 GET 복귀·Open Redirect 검증 경계를 제안했다 |
| [PWC-0039](../decisions/PWC-0039.md) | proposed | 2026-11-03 | Backend 최초 구현 후보는 의존성·DB·인증·CI를 함께 결정해야 했다 |
| [PWC-0040](../decisions/PWC-0040.md) | proposed | 2026-11-04 | AUTH-002는 세션 API·CSRF 전달·credential 최소 계약을 제안했다 |
| [PWC-0041](../decisions/PWC-0041.md) | accepted | 2026-11-04 | 초기 MySQL CI는 mutable 8.4 tag와 실제 버전 검사를 함께 선택했다 |
| [PWC-0042](../decisions/PWC-0042.md) | accepted | 2026-11-04 | 초기 공개 상품 조회는 read model과 두 번의 일괄 조회로 N+1을 막았다 |
| [PWC-0043](../decisions/PWC-0043.md) | accepted | 2026-11-04 | 초기 상세 협업 알림은 신뢰 코드·원본 CI SHA·불확실성·민감정보 경계를 보존했다 |
| [PWC-0044](../decisions/PWC-0044.md) | accepted | 2026-11-04 | 첫 구독은 도메인의 정확한 날짜 등식과 DB의 날짜 순서 제약을 구분했다 |
| [PWC-0045](../decisions/PWC-0045.md) | accepted | 2026-11-04 | Frontend는 CSRF 실패 POST를 재실행하지 않고 인증 응답의 세대를 검증한다 |
| [PWC-0046](../decisions/PWC-0046.md) | accepted | 2026-11-04 | 로컬 QA fixture는 이중 활성화·충돌 실패·회원 한정 reset과 단일 인스턴스로 제한한다 |
| [PWC-0047](../decisions/PWC-0047.md) | accepted | 2026-11-04 | 최초 로컬 성능 측정은 다섯 cohort와 통제된 표본·집계 증거로 범위를 승인했다 |
| [PWC-0048](../decisions/PWC-0048.md) | accepted | 2026-11-04 | 초기 Lean Harness는 위험 등급별 증거와 실제 소비자 기준 인수인계를 선택했다 |
| [PWC-0049](../decisions/PWC-0049.md) | accepted | 2026-11-04 | 역사적 AWS 운영 기반은 비용 알림·T3 standard·SSM과 제한된 네트워크로 준비했다 |
| [PWC-0050](../decisions/PWC-0050.md) | accepted | 2026-11-04 | 역사적 AWS 단일 release는 동일 SHA·digest·런타임 비밀 원자 전환과 DB 보존 rollback을 사용했다 |
| [PWC-0051](../decisions/PWC-0051.md) | accepted | 2026-11-04 | 역사적 HTTPS 활성화는 발급·인증서 검증 이후에만 hostname을 승인했다 |
| [PWC-0052](../decisions/PWC-0052.md) | accepted | 2026-11-04 | AWS 백업은 같은 dump snapshot의 manifest와 S3 격리 복원으로 검증했다 |
| [PWC-0053](../decisions/PWC-0053.md) | accepted | 2026-11-04 | 최초 EC2 장애 알림은 상태 지표의 SNS email 전이만 최소 검증했다 |
| [PWC-0054](../decisions/PWC-0054.md) | accepted | 2026-11-04 | 운영 인증 smoke와 전용 회원 생성은 비밀 전달·one-shot·실행 승인 경계를 분리했다 |
| [PWC-0055](../decisions/PWC-0055.md) | accepted | 2026-11-04 | AWS Application Release와 Production Control은 별도 SHA로 승인하고 호환성을 검사한다 |
| [PWC-0056](../decisions/PWC-0056.md) | accepted | 2026-11-04 | Production DB 복원은 source 보존·candidate 검증·트래픽 차단 후 전환으로 준비했다 |
| [PWC-0057](../decisions/PWC-0057.md) | accepted | 2026-11-04 | PCC V3는 조건부 기록과 경로별 병렬 CI를 선택하고 metadata 성공을 code 검증과 분리했다 |
| [PWC-0058](../decisions/PWC-0058.md) | accepted | 2026-11-04 | MVP2 legacy 가격·종 이행은 손실 없는 전체 사전 검증과 현재 시점 snapshot으로 제한했다 |
| [PWC-0059](../decisions/PWC-0059.md) | proposed | 2026-11-04 | MVP2 API·데이터·정합성 계약은 Proposed로 출발하고 후속 구현과의 차이를 남겼다 |
| [PWC-0060](../decisions/PWC-0060.md) | accepted | 2026-11-04 | AI 도구 비교는 역사 PR 시간 대신 고정 시나리오·독립 arm·미측정 null을 사용한다 |
| [PWC-0061](../decisions/PWC-0061.md) | accepted | 2026-11-04 | GitHub MCP 읽기 단계는 실제 권한과 Tool·저장소 allowlist를 구별해 통제했다 |
| [PWC-0062](../decisions/PWC-0062.md) | accepted | 2026-11-04 | 동일 fixture 실측 후 현재 page의 연관 row를 batch 조회한다 |
| [PWC-0063](../decisions/PWC-0063.md) | accepted | 2026-11-04 | 구독 reconciliation은 구독별 독립 transaction으로 실패를 격리한다 |
| [PWC-0064](../decisions/PWC-0064.md) | accepted | 2026-11-04 | 멱등 성공 결과는 최초 완료부터 30일 보관하고 bounded 정리한다 |
| [PWC-0065](../decisions/PWC-0065.md) | accepted | 2026-11-04 | 관측 metric은 commit 결과를 따르고 scrape DB 비용을 별도 평가한다 |
| [PWC-0066](../decisions/PWC-0066.md) | accepted | 2026-11-04 | 장애 후보 감지와 알림 전달의 검증 단계를 분리한다 |
| [PWC-0067](../decisions/PWC-0067.md) | accepted | 2026-11-04 | 자동화 배포는 OFF로 시작하고 contract·migration 경계는 별도 승인한다 |
| [PWC-0068](../decisions/PWC-0068.md) | accepted | 2026-11-04 | readiness·알림·OIDC 배포는 서로 다른 증거와 승인 단계다 |
| [PWC-0069](../decisions/PWC-0069.md) | accepted | 2026-11-04 | Admin Catalog는 RBAC·상태 전이·공개 SKU와 구독 적격성을 분리한다 |
| [PWC-0070](../decisions/PWC-0070.md) | accepted | 2026-11-04 | Commerce는 공통 주문 snapshot·재고 예약·미확정 결제와 명시 복구를 연결한다 |
| [PWC-0071](../decisions/PWC-0071.md) | accepted | 2026-11-04 | 운영 진단은 두 호스트의 읽기 신호를 결합하고 알림 실패와 분리한다 |
| [PWC-0072](../decisions/PWC-0072.md) | accepted | 2026-11-04 | 성능 측정은 시간창·유입률·환경별 실패 경계를 보존하고 튜닝과 분리한다 |
| [PWC-0073](../decisions/PWC-0073.md) | accepted | 2026-11-04 | Commerce 성능은 승인된 합성 mix와 bounded write로 격리 측정한다 |
| [PWC-0074](../decisions/PWC-0074.md) | accepted | 2026-11-04 | Phase 9는 resource envelope를 재현한 뒤 단일 변수 후보를 채택·기각한다 |
| [PWC-0075](../decisions/PWC-0075.md) | accepted | 2026-11-04 | 상품 목록은 짧은 scalar read transaction과 DTO 조립을 분리했으나 성능 효과는 약했다 |
| [PWC-0076](../decisions/PWC-0076.md) | accepted | 2026-11-04 | JFR 진단은 내장 기능·정확한 runtime·artifact 품질·복구 Gate를 분리한다 |
| [PWC-0077](../decisions/PWC-0077.md) | accepted | 2026-11-04 | Phase 9은 특정 코드 hotspot을 입증하지 못해 추가 최적화 NO CHANGE로 종료한다 |
| [PWC-0078](../decisions/PWC-0078.md) | accepted | 2026-11-04 | One-shot 결과는 실제 시작·역사 identity·durable evidence를 함께 결합한다 |
| [PWC-0079](../decisions/PWC-0079.md) | accepted | 2026-11-04 | 정기배송 직접 관리는 하나의 결합 pending과 기존 주문 transaction으로 적용한다 |
| [PWC-0080](../decisions/PWC-0080.md) | accepted | 2026-11-04 | 판매 Catalog는 manifest와 DB 권위를 분리하고 검증 fixture를 고객 데이터와 격리한다 |
| [PWC-0081](../decisions/PWC-0081.md) | accepted | 2026-11-04 | UX 보조 Skill과 Draft 리뷰는 기존 설계 권위를 유지하며 도입한다 |
| [PWC-0082](../decisions/PWC-0082.md) | accepted | 2026-11-04 | Toss Test는 명시 opt-in과 서버 금액 대조로 준비하며 실결제와 구분한다 |
| [PWC-0083](../decisions/PWC-0083.md) | accepted | 2026-11-04 | Checkout은 최초 요청 identity를 replay하고 서버 재주문은 Cart와 함께 원자 처리한다 |
| [PWC-0084](../decisions/PWC-0084.md) | accepted | 2026-11-04 | Review와 Q&A는 서버 자격·소유권·moderation·동시성으로 공개 신뢰를 보호한다 |
| [PWC-0085](../decisions/PWC-0085.md) | accepted | 2026-11-04 | Catalog 확장은 DB의 상품 관계·동일 SKU predicate와 공개 탐색 metadata를 기준으로 한다 |
| [PWC-0086](../decisions/PWC-0086.md) | accepted | 2026-11-04 | Admin Catalog는 기존 API의 변경 필드 PATCH와 명시적 할당으로 관리한다 |
| [PWC-0087](../decisions/PWC-0087.md) | accepted | 2026-11-04 | 다음 배송 Add-on은 주문·결제·재고와 원자적으로 처리하고 HELD 액션을 제한한다 |
| [PWC-0088](../decisions/PWC-0088.md) | accepted | 2026-11-04 | Warm Utility·Warm Routine을 거쳐 A/R1 Daily Orbit 시각 방향을 채택한다 |
| [PWC-0089](../decisions/PWC-0089.md) | accepted | 2026-11-04 | AWS 임시 Auto-CD는 성공한 main image SHA를 기존 Production Deploy에 전달한다 |
| [PWC-0090](../decisions/PWC-0090.md) | accepted | 2026-11-04 | Catalog 현실성 보정은 stable key와 예상 이전값으로 제한한 원자적 overlay를 쓴다 |
| [PWC-0091](../decisions/PWC-0091.md) | accepted | 2026-11-04 | Backend 구조 리팩터링은 typed 경계에서 JPA semantic repository로 단계별 수렴한다 |
| [PWC-0092](../decisions/PWC-0092.md) | accepted | 2026-11-04 | OCI 초기 계획은 가입·용량 근거에 따라 Tokyo와 Trial E5 bootstrap으로 바뀐다 |
| [PWC-0093](../decisions/PWC-0093.md) | accepted | 2026-11-04 | HTTP validation·status·partial PATCH와 Frontend transport를 함께 검증한다 |
| [PWC-0094](../decisions/PWC-0094.md) | accepted | 2026-11-04 | Lean Harness는 실행 위험의 근거를 남기고 정책·절차·리뷰 상태를 분리한다 |
| [PWC-0095](../decisions/PWC-0095.md) | accepted | 2026-11-04 | 인증서 renewal과 Nginx reload 사이 실패는 영속 pending 상태로 복구한다 |
| [PWC-0096](../decisions/PWC-0096.md) | accepted | 2026-11-04 | 공개 login 방어는 Nginx per-IP rate limit과 공통 Security Header로 제한한다 |
| [PWC-0097](../decisions/PWC-0097.md) | accepted | 2026-11-04 | 회원 소유권과 resource ID를 같은 비관적 잠금 조건에 넣는다 |
| [PWC-0098](../decisions/PWC-0098.md) | accepted | 2026-11-04 | OCI 성능 재기준선 전에 관측 READY/NORMAL과 same-host overhead를 검증한다 |
| [PWC-0099](../decisions/PWC-0099.md) | accepted | 2026-11-04 | Scale Dataset의 cardinality와 discovery·engagement 현실성은 독립 변수로 둔다 |
| [PWC-0100](../decisions/PWC-0100.md) | accepted | 2026-11-04 | OCI Catalog 규모 비교는 별도 schema·계정·loopback Backend의 I0↔I10K로 격리한다 |
| [PWC-0101](../decisions/PWC-0101.md) | accepted | 2026-11-04 | 격리 성능 stage는 같은 UTC 구간의 수집과 OCI expected bucket 완전성을 요구한다 |
| [PWC-0102](../decisions/PWC-0102.md) | accepted | 2026-11-04 | 격리 부하는 evidence 경로를 유지한 single-stage로 승인 단위를 통제한다 |
| [PWC-0103](../decisions/PWC-0103.md) | accepted | 2026-11-04 | Catalog 지연은 aggregate 차이 대신 opt-in phase·TX/JDBC lifecycle로 분해한다 |
| [PWC-0104](../decisions/PWC-0104.md) | accepted | 2026-11-04 | Windows 성능 실행은 Bash SSOT를 유지하고 SSH executable·identity argv만 명시한다 |
| [PWC-0105](../decisions/PWC-0105.md) | accepted | 2026-11-04 | Catalog page-first와 optimizer hint는 list·count별 실제 plan·동일 조건 증거로 갱신한다 |
| [PWC-0106](../decisions/PWC-0106.md) | accepted | 2026-11-04 | Dataset immutable origin과 현재 exact source·DB 호환을 별도로 검증한다 |
| [PWC-0107](../decisions/PWC-0107.md) | accepted | 2026-11-04 | 고부하 warm-up과 measurement를 분리하되 측정 error·drop gate는 보존한다 |
| [PWC-0108](../decisions/PWC-0108.md) | accepted | 2026-11-04 | Checkout capacity는 고정 VU 단계 부하와 workload별 경계로 판정한다 |
| [PWC-0109](../decisions/PWC-0109.md) | accepted | 2026-11-04 | Order read와 Quick Reorder command persistence의 책임을 먼저 분리한다 |
| [PWC-0110](../decisions/PWC-0110.md) | accepted | 2026-11-04 | Querydsl은 복잡한 mapped read에 한정하고 compiled dependency guard를 유지한다 |
| [PWC-0111](../decisions/PWC-0111.md) | accepted | 2026-11-04 | Package topology 이동은 결합 제거와 재분류를 구분해 검증한다 |
| [PWC-0112](../decisions/PWC-0112.md) | accepted | 2026-11-04 | Read model은 query 성격과 시간·결과 동등성으로 persistence를 선택한다 |
| [PWC-0113](../decisions/PWC-0113.md) | accepted | 2026-11-04 | Subscription read는 feature별 typed 경계로 나누고 command facade를 보존한다 |
| [PWC-0114](../decisions/PWC-0114.md) | accepted | 2026-11-04 | Subscription command는 실제 잠금·CAS를 보존하고 Entity를 독립 파일로 둔다 |
| [PWC-0115](../decisions/PWC-0115.md) | accepted | 2026-11-04 | Billing persistence 전환에서도 claim·외부 호출·completion 트랜잭션을 나눈다 |
| [PWC-0116](../decisions/PWC-0116.md) | accepted | 2026-11-04 | 필수 MySQL 물리 잠금 회귀는 실제 JUnit 실행을 fail-closed로 검사한다 |
| [PWC-0117](../decisions/PWC-0117.md) | accepted | 2026-11-04 | Cleanup vendor DML과 격리 유지보수 JDBC는 실행 의미로 유지한다 |
| [PWC-0118](../decisions/PWC-0118.md) | accepted | 2026-11-04 | OCI A1 capacity 조회·전이 알림·감시 건강·VM 생성을 분리한다 |
| [PWC-0119](../decisions/PWC-0119.md) | accepted | 2026-11-04 | Quick Reorder의 순수 정책과 durable replay codec만 분리한다 |
| [PWC-0120](../decisions/PWC-0120.md) | accepted | 2026-11-04 | Subscription 내부 실패는 domain 의미로 전달하고 HTTP는 API가 결정한다 |
| [PWC-0121](../decisions/PWC-0121.md) | accepted | 2026-11-04 | HTTP 입력·응답 변환은 API가 소유하고 내부에는 중립 Command와 완성된 View를 전달한다 |
| [PWC-0122](../decisions/PWC-0122.md) | accepted | 2026-11-04 | Category 최대2단계는 부모 선행·정렬된 행 잠금과 최상위 transaction에서 보호한다 |
| [PWC-0123](../decisions/PWC-0123.md) | accepted | 2026-11-04 | Catalog Import는 중립 Command를 직접 검증하고 실제 apply·rollback을 별도로 확인한다 |
| [PWC-0124](../decisions/PWC-0124.md) | accepted | 2026-11-04 | MVC 입력 오류와 Frontend 도메인 오류는 실제 wire 경계에서 보호한다 |
| [PWC-0125](../decisions/PWC-0125.md) | accepted | 2026-11-04 | Order 반품 wire와 화면 모델 차이는 전용 consumer adapter에서 정규화한다 |
| [PWC-0126](../decisions/PWC-0126.md) | accepted | 2026-11-04 | 분석·설계·저장소 변경·운영 실행은 서로 다른 완료와 권한 경계를 가진다 |
| [PWC-0127](../decisions/PWC-0127.md) | accepted | 2026-11-04 | 반품 입고는 재고 복원·비복원·취소와 결과 불확실성을 분리한다 |
| [PWC-0128](../decisions/PWC-0128.md) | accepted | 2026-11-04 | Desktop UI는 승인된 시안 변화와 fixture·실인증 검증 범위를 함께 남긴다 |
| [PWC-0129](../decisions/PWC-0129.md) | accepted | 2026-11-04 | A1 단기 스케줄러는 조회 호출만 옮기고 실제 실행 연속성을 별도로 검증한다 |
| [PWC-0130](../decisions/PWC-0130.md) | accepted | 2026-11-14 | PR별 학습 노트는 cs Vault로 옮기고 PawCycle 저장소에는 작업 기준 문서와 증거만 둔다 |
| [PWC-0131](../decisions/PWC-0131.md) | accepted | 2026-11-14 | 현재 API 문서는 Spring 매핑에서 만든 색인 검사와 REST Docs로 관리하고 springdoc은 보류한다 |
| [PWC-0132](../decisions/PWC-0132.md) | accepted | 2026-11-14 | 과거 문서는 고치지 않고, 현재 상태는 색인과 현재 상태 문서에서 관리한다 |
| [PWC-0133](../decisions/PWC-0133.md) | accepted | 2026-11-15 | 고립 NORMAL/PROCESSING 결제는 결제사 DONE이 확인된 경우에만 유지보수 명령으로 성공 확정한다 |
| [PWC-0134](../decisions/PWC-0134.md) | accepted | 2026-11-17 | 고립 결제의 확정 실패는 별도 관리자 명령으로 처리한다 |
| [PWC-0135](../decisions/PWC-0135.md) | accepted | 2026-11-17 | SKU 재입고 알림은 신청당 이메일 한 번으로 시작한다 |
| [PWC-0136](../decisions/PWC-0136.md) | accepted | 2026-11-19 | 4단계 규모 측정은 Flyway schema 위에 합성 데이터를 채우고 backend에 직접 요청한다 |
| [PWC-0142](../decisions/PWC-0142.md) | accepted | 2026-11-19 | 결제 뒤 멤버십 재평가는 결제 트랜잭션에 요청만 기록하고 정기 작업이 처리한다 |
| [PWC-0143](../decisions/PWC-0143.md) | accepted | 2026-11-27 | PawCycle은 AWS·RDS 시간제 운영으로 전환하고 구축 과정에서 설계와 운영을 학습한다 |
| [PWC-0144](../decisions/PWC-0144.md) | accepted | 2026-11-27 | PawCycle은 완료 작업의 중앙 Wiki review PR 생성·병합을 기본 위임하고 에이전트·하네스 규칙 중복을 정리한다 |
| [PWC-0145](../decisions/PWC-0145.md) | accepted | 2026-11-27 | PawCycle을 실제 시스템 교재로 활용하고 설계 토론 중심의 세 병렬 트랙을 운영한다 |
| [PWC-0147](../decisions/PWC-0147.md) | accepted | 2026-11-30 | PawCycle 기술 포트폴리오 통합 템플릿 V1 |
| [PWC-0148](../decisions/PWC-0148.md) | accepted | 2026-11-30 | 두 핵심 프로젝트 집중 및 실험·운영·AI 차별화 방향 |
| [PWC-0149](../decisions/PWC-0149.md) | accepted | 2026-11-30 | 통합 이력서·포트폴리오 PDF 출력 규격 및 분량 상한 |
| [PWC-0150](../decisions/PWC-0150.md) | accepted | 2026-11-30 | 기술 경험 서술에 XYZ와 문제·과정·해결 결합 |
| [PWC-0151](../decisions/PWC-0151.md) | accepted | 2026-11-30 | 통합 이력서의 독립 기술 글 영역 제거 |
| [PWC-0152](../decisions/PWC-0152.md) | accepted | 2026-11-30 | 통합 이력서 이름 중심 제목과 페이지 완결성 적용 |
| [PWC-0153](../decisions/PWC-0153.md) | accepted | 2026-12-21 | Desktop UI/UX 정합성 및 백엔드 아키텍처·동시성·예외 처리 리팩토링 경계 확정 |
| [PWC-0154](../decisions/PWC-0154.md) | accepted | 2026-12-29 | PawCycle LLM 기능은 해체 분석 후 사용자가 코드를 직접 다시 다룬다 |
| [PWC-0155](../decisions/PWC-0155.md) | accepted | 2026-12-30 | PawCycle 중심 프로젝트 해체 분석 및 문맥 기반 기본기 학습 |
| [PWC-0156](../decisions/PWC-0156.md) | accepted | 2026-12-31 | PawCycle 해체 분석에서 발견한 개선을 이해 중심 AI 협업 개발로 연결한다 |
| [PWC-0900](../decisions/PWC-0900.md) | accepted | 2026-11-04 | OCI A1 확보는 조회·알림과 수동 생성으로 분리한다 |
| [PWC-0901](../decisions/PWC-0901.md) | proposed | 2026-11-04 | 제안: A1 5분 감시를 호출·실제 조회·용량 알림·장애 감지로 분리한다 |

## 대체된 이전 결정 (`superseded`)

| ID | 갱신일 | 제목 |
| --- | --- | --- |
| [PWC-0011](../decisions/PWC-0011.md) | 2026-11-04 | 역사적 AWS DB 선택: Docker MySQL에서 private RDS Single-AZ를 준비하고 생성한다 |
| [PWC-0013](../decisions/PWC-0013.md) | 2026-11-27 | 장기 운영은 비용 통제가 가능한 OCI Always Free로 전환한다 |
| [PWC-0137](../decisions/PWC-0137.md) | 2026-11-19 | 성능 작업은 AI가 측정하고 사용자가 해석·개선한다 |
| [PWC-0138](../decisions/PWC-0138.md) | 2026-11-27 | PawCycle A1 확보·배포 준비와 로컬 개발을 병렬로 진행한다 |
| [PWC-0139](../decisions/PWC-0139.md) | 2026-11-27 | OCI는 현재 호스팅 후보, AWS는 운영·배포 학습의 주 플랫폼으로 구분한다 |
| [PWC-0140](../decisions/PWC-0140.md) | 2026-11-19 | 백엔드·인프라 코드는 사용자가 직접 구현하고, 스크립트·문서는 AI가 작성한다 |
| [PWC-0141](../decisions/PWC-0141.md) | 2026-11-27 | AI가 구현하고 사용자는 완성된 코드를 검토하며 설계와 코드를 학습한다 |
| [PWC-0146](../decisions/PWC-0146.md) | 2026-12-30 | V11 학습 집중 전략과 프로젝트 해체 분석 방향 |

## 지식 (`knowledge`)

| ID | 상태 | 갱신일 | 제목 |
| --- | --- | --- | --- |
| [PWK-0001](../knowledge/PWK-0001.md) | published | 2026-11-05 | PawCycle 전체 시스템 리버스 엔지니어링 — 학습·설계 분석 가이드 |
| [PWK-0003](../knowledge/PWK-0003.md) | published | 2026-11-19 | PawCycle 4단계 G-1 학습 노트 — 합성 데이터에 backend를 붙이는 규모 측정 환경 |
| [PWK-0004](../knowledge/PWK-0004.md) | published | 2026-11-19 | PawCycle 1단계 학습 노트 — 결제·재고·정기배송 정합성 |
| [PWK-0005](../knowledge/PWK-0005.md) | published | 2026-11-19 | PawCycle 2단계 학습 노트 — 장애 관측과 로깅 |
| [PWK-0006](../knowledge/PWK-0006.md) | published | 2026-11-19 | PawCycle 3단계 학습 노트 — 배포·보안 기반 |
| [PWK-0007](../knowledge/PWK-0007.md) | published | 2026-11-19 | PawCycle 4단계 G-2 학습 노트 — 혼합 부하 측정 도구와 1만 기준선 |
| [PWK-0008](../knowledge/PWK-0008.md) | draft | 2026-11-30 | Java/Spring 백엔드 이력서·포트폴리오 통합 설계 검토 |
| [PWK-0009](../knowledge/PWK-0009.md) | draft | 2026-12-29 | PawCycle LLM 기능의 현재 상태와 도입 후보 |

## 교훈 (`lesson`)

| ID | 상태 | 갱신일 | 제목 |
| --- | --- | --- | --- |
| [PWL-0001](../lessons/PWL-0001.md) | published | 2026-11-04 | 컨테이너 실행과 정적 포트 설정만으로 localhost 접근을 보증할 수 없다 |
| [PWL-0002](../lessons/PWL-0002.md) | published | 2026-11-04 | JFR 파일이 생겼어도 기록 완료·유효 샘플이 없으면 hotspot을 특정할 수 없다 |
| [PWL-0003](../lessons/PWL-0003.md) | published | 2026-11-03 | Provider confirm과 DB 완료가 분리되면 PROCESSING 고립 상태가 남을 수 있다 |
| [PWL-0004](../lessons/PWL-0004.md) | published | 2026-11-04 | 없는 멱등성 행을 잠그면 서로 다른 회원의 INSERT도 Deadlock될 수 있다 |
| [PWL-0005](../lessons/PWL-0005.md) | published | 2026-11-04 | Hikari pending은 pool 증설이 정답이라는 증거가 아니다 |
| [PWL-0006](../lessons/PWL-0006.md) | published | 2026-11-04 | Dropped·fixture·running image가 불일치하면 Before/After는 무효다 |
| [PWL-0007](../lessons/PWL-0007.md) | published | 2026-11-04 | Frontend /products HTTP 200만으로 Backend 정상 상태를 판정할 수 없다 |
| [PWL-0008](../lessons/PWL-0008.md) | published | 2026-11-04 | OCI 최초 운영 전환에서 Python 메서드 이름 충돌이 서비스를 바꾸기 전에 차단됐다 |
| [PWL-0009](../lessons/PWL-0009.md) | published | 2026-11-03 | 최초 Obsidian PR 기록은 신규 파일 감지 누락과 비ASCII 파일명 문제로 후속 수정됐다 |
| [PWL-0010](../lessons/PWL-0010.md) | published | 2026-11-04 | 초기 Discord 협업 알림의 false-green, HTTP 403 및 한글 PR 본문 손상 |
| [PWL-0011](../lessons/PWL-0011.md) | published | 2026-11-04 | 리뷰 반영 커밋이 있어도 본문·인수인계의 의미 일치는 따로 확인해야 한다 |
| [PWL-0012](../lessons/PWL-0012.md) | published | 2026-11-03 | 초기 build 실패는 toolchain·실행 경로·동시 프로세스와 코드 결함을 구별해야 했다 |
| [PWL-0013](../lessons/PWL-0013.md) | published | 2026-11-04 | MySQL CHECK가 거부했어도 Spring 예외 타입을 잘못 단정하면 테스트가 실패한다 |
| [PWL-0014](../lessons/PWL-0014.md) | published | 2026-11-04 | 동일 credential 오류 JSON만으로 BCrypt 경로의 시간 차이를 없앴다고 할 수 없다 |
| [PWL-0015](../lessons/PWL-0015.md) | published | 2026-11-04 | QA 판정은 assertion이 실제 증명한 범위까지만 남겨야 한다 |
| [PWL-0016](../lessons/PWL-0016.md) | published | 2026-11-04 | Webhook HTTP 성공은 실제 메시지의 카드 계약 성공을 증명하지 않는다 |
| [PWL-0017](../lessons/PWL-0017.md) | published | 2026-11-04 | 실행 runner를 막아도 함께 로드되는 profile의 쿠키 완화는 남을 수 있다 |
| [PWL-0018](../lessons/PWL-0018.md) | published | 2026-11-04 | MySQL 프로세스 응답과 실제 애플리케이션 계정의 readiness는 다르다 |
| [PWL-0019](../lessons/PWL-0019.md) | published | 2026-11-04 | 최초 성능 기준선은 계측 실패와 승인 순서 이탈로 끝내 확보되지 않았다 |
| [PWL-0020](../lessons/PWL-0020.md) | published | 2026-11-04 | 운영 문서의 fail-closed·cleanup 보장은 실제 검사 시점과 대상을 확인해야 한다 |
| [PWL-0021](../lessons/PWL-0021.md) | draft | 2026-11-04 | Spring Context 이전 gate는 자신이 보지 못하는 외부 설정 경로까지 고려해야 한다 |
| [PWL-0022](../lessons/PWL-0022.md) | published | 2026-11-04 | 운영 기준선은 실제 검증한 Control 버전에 묶이며 후속 변경에 자동 승계되지 않는다 |
| [PWL-0023](../lessons/PWL-0023.md) | published | 2026-11-04 | 멱등 경합 재조회는 MySQL snapshot 가시성과 응답·reconciliation commit 경계를 함께 검증해야 한다 |
| [PWL-0024](../lessons/PWL-0024.md) | published | 2026-11-04 | MySQL 초기화 환경 변수를 바꿔도 기존 named volume의 계정은 바뀌지 않는다 |
| [PWL-0025](../lessons/PWL-0025.md) | published | 2026-11-04 | Benchmark의 cache·중복 arm·schema drift를 숨기면 비교 수치가 달라진다 |
| [PWL-0026](../lessons/PWL-0026.md) | published | 2026-11-04 | migration predicate 밖의 row와 insert도 locking scan에 막힐 수 있다 |
| [PWL-0027](../lessons/PWL-0027.md) | published | 2026-11-04 | 환경 baseline 실패와 코드 회귀를 분리하고 DDL rollback 호환을 검증한다 |
| [PWL-0028](../lessons/PWL-0028.md) | published | 2026-11-04 | 장애 재현은 disposable 자원·실제 lock·복구 신호까지 확인한다 |
| [PWL-0029](../lessons/PWL-0029.md) | published | 2026-11-04 | 수동 sudo와 SSM Agent root는 Git 신뢰 환경이 다르다 |
| [PWL-0030](../lessons/PWL-0030.md) | published | 2026-11-04 | 운영 도구는 실제 출력·materializer 형식과 실패 경로를 함께 검증한다 |
| [PWL-0031](../lessons/PWL-0031.md) | published | 2026-11-04 | 빠른 502와 TIME_WAIT 압력은 정상 처리량으로 계산하지 않는다 |
| [PWL-0032](../lessons/PWL-0032.md) | published | 2026-11-04 | AWS 250 RPS 실패는 heap 한계가 아닌 container cgroup OOM이었다 |
| [PWL-0033](../lessons/PWL-0033.md) | published | 2026-11-04 | 측정 실패·수집 실패·표본 부재를 구분하고 시작 후 증거를 보존한다 |
| [PWL-0034](../lessons/PWL-0034.md) | published | 2026-11-04 | 검증 값의 freshness는 query 시각이 아니라 실제 scrape 시각으로 판정한다 |
| [PWL-0035](../lessons/PWL-0035.md) | published | 2026-11-04 | 서로 다른 scrape 세대의 counter와 timer를 한 snapshot으로 해석하지 않는다 |
| [PWL-0036](../lessons/PWL-0036.md) | published | 2026-11-04 | Smoke·CI 성공과 전체 사용자 Journey 판정은 다르다 |
| [PWL-0037](../lessons/PWL-0037.md) | published | 2026-11-04 | 같은 fresh DB 기준선으로 환경 실패·공유 상태·제품 회귀를 구분한다 |
| [PWL-0038](../lessons/PWL-0038.md) | published | 2026-11-04 | 자동화 check 성공은 실제 리뷰·배포·안전 종료의 성공 근거가 아니다 |
| [PWL-0039](../lessons/PWL-0039.md) | published | 2026-11-04 | 읽기 전용 archive 권한은 실제 container user의 traverse·read로 검증한다 |
| [PWL-0040](../lessons/PWL-0040.md) | published | 2026-11-04 | 민감 로그 AST 검사는 직접 인자 계약이며 taint·일반 redaction을 보장하지 않는다 |
| [PWL-0041](../lessons/PWL-0041.md) | published | 2026-11-04 | fake lifecycle 통과 뒤에도 실제 승인 image의 main bootstrap 경로를 rehearsal해야 한다 |
| [PWL-0042](../lessons/PWL-0042.md) | published | 2026-11-04 | Hikari queue 증폭 경로와 최초 포화 trigger는 다른 인과 주장이다 |
| [PWL-0043](../lessons/PWL-0043.md) | published | 2026-11-04 | RowMapper와 RowCallbackHandler의 cursor를 다시 이동하면 null 실패나 첫 행 누락이 생긴다 |
| [PWL-0044](../lessons/PWL-0044.md) | published | 2026-11-04 | UTC DATETIME은 Timestamp 변환과 JDBC Calendar 경계까지 비교해야 한다 |
| [PWL-0045](../lessons/PWL-0045.md) | published | 2026-11-04 | 잠금 footprint 비교는 동일한 MVCC 물리 이력과 read-view 수명을 고정해야 한다 |
| [PWL-0046](../lessons/PWL-0046.md) | published | 2026-11-04 | 커밋한 통합 테스트 fixture는 실패·권한 중단 뒤에도 소유 범위에서 정리해야 한다 |
| [PWL-0047](../lessons/PWL-0047.md) | published | 2026-11-04 | 공유 Hikari active 수치 대신 해당 요청의 연결 반환과 트랜잭션 정리를 검증한다 |
| [PWL-0048](../lessons/PWL-0048.md) | published | 2026-11-04 | 같은 HEAD의 후속 성공은 최초 물리 잠금 실패의 원인 규명이 아니다 |
| [PWL-0049](../lessons/PWL-0049.md) | published | 2026-11-04 | 파일을 되돌려도 exact SHA 실행 승인은 자동 복원되지 않는다 |
| [PWL-0050](../lessons/PWL-0050.md) | published | 2026-11-14 | 저장소 파일을 비교하는 테스트는 그 파일을 Gradle 입력으로 등록해야 실제로 다시 실행된다 |
| [PWL-0051](../lessons/PWL-0051.md) | published | 2026-11-15 | 운영 명령은 서비스 테스트가 아니라 실제 진입점으로 한 번은 실행해 봐야 한다 |
| [PWL-0052](../lessons/PWL-0052.md) | published | 2026-11-15 | 외부 연동 설정은 끝까지 한 번 실행해 봐야 키 종류 같은 전제 오류가 드러난다 |
| [PWL-0053](../lessons/PWL-0053.md) | published | 2026-11-15 | 과거 문서 비소급 원칙은 지금도 유효한 계약 원본에는 적용하지 않는다 |
| [PWL-0054](../lessons/PWL-0054.md) | published | 2026-11-19 | GitHub Actions 재실행은 처음 이벤트의 PR 본문을 다시 쓴다 |
| [PWL-0055](../lessons/PWL-0055.md) | published | 2026-11-19 | 측정 도구의 수정도 실제로 한 번 돌려 봐야 한다 — k6 `json(undefined)`는 `json()`과 다르다 |
| [PWL-0056](../lessons/PWL-0056.md) | published | 2026-11-19 | 측정 보고서의 원인 서술은 수치 대조로 뒷받침될 때만 쓴다 |
| [PWL-0057](../lessons/PWL-0057.md) | published | 2026-11-19 | "커밋 뒤에 별도 트랜잭션으로" 옮기는 것만으로는 부족했다 — 틀린 정답 코드와 그 리뷰 |
| [PWL-0058](../lessons/PWL-0058.md) | published | 2026-12-21 | 리팩토링 CI에서 드러난 인코딩 손상·동결 응답 계약·ArchUnit 위임 조합 |
