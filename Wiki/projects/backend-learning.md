---
id: PRJ-BACKEND-LEARNING
type: project
project: backend-learning
status: active
created_at: 2026-11-04
updated_at: 2026-12-26
evidence_level: user-confirmed
capture_mode: manual
sources:
  - https://github.com/guseoh/cs/blob/main/Wiki/decisions/BLR-0026.md
  - https://github.com/guseoh/cs/blob/main/Wiki/decisions/BLR-0027.md
  - https://github.com/guseoh/cs/blob/main/Wiki/knowledge/BLK-0004.md
  - https://github.com/guseoh/cs/blob/main/Wiki/decisions/BLR-0025.md
  - https://github.com/guseoh/cs/blob/main/Wiki/decisions/BLR-0024.md
  - https://github.com/guseoh/cs/blob/main/Wiki/knowledge/BLK-0002.md
  - https://docs.spring.io/spring-framework/reference/
  - https://docs.spring.io/spring-boot/reference/
depends_on: []
supersedes: []
related_to: [BLK-0006, BLR-0034, BLK-0005, BLR-0033, SHK-0022, BLR-0032, BLR-0031, BLR-0030, BLR-0029, BLR-0028, BLR-0025, BLR-0024, BLR-0023, BLR-0022, BLR-0021, BLR-0001, BLR-0002, BLR-0003, BLR-0004, BLR-0005, BLR-0006, BLR-0007, BLR-0008, BLR-0009, BLR-0010, BLR-0011, BLR-0012, BLK-0001, BLK-0002, BLK-0003, AGT-0001, AGK-0001, BLR-0013, BLR-0014, BLR-0015, BLR-0016, BLR-0017, BLR-0018, BLR-0019, BLR-0020, PRJ-LOGISTICS-LEARNING, LGR-0001, LGK-0001, PRJ-BACKEND-SYSTEMS-LAB, BSL-0001, BSL-0002, BSL-0003, BSK-0001, SHK-0002, BLR-0026, BLR-0027, BLK-0004]
---

# 백엔드 학습 — 프로젝트 공통 현황

## 2026-12-24 — Spring Security 학습 트랙: 로드맵 재구성과 강의 자료 기준

[BLR-0033](../decisions/BLR-0033.md)에 따라 Security는 [6부 24강 로드맵](../knowledge/BLK-0005.md)을 순서대로 진행한다. 강의마다 그림, 링크를 열지 않아도 되는 자료 요약, 적용 코드와 확인 테스트를 담은 강의 자료를 만들며 코드는 실행하지 않고 검토한다. 다음 작업은 01강(인증·인가와 위협 모델) 작성이다. 강의 작성과 학습 진도는 아직 없다.

## 2026-12-23 — 새 프로젝트 후보 재검토

[SHK-0022](../knowledge/SHK-0022.md)에 대규모 시스템 설계와 측정·개선을 중심으로 한 후보를 기록했다. 1순위 제안은 웹훅·알림 전달 플랫폼이며 착수 주제는 미확정이다. 아래의 B 우선 결정([BLR-0032](../decisions/BLR-0032.md))은 대체하지 않았다.

## 2026-12-22 — 데이터 스토어 진행 순서

[BLR-0032](../decisions/BLR-0032.md)에 따라 [B 상품 검색 검증·복구](../knowledge/SHK-0017.md)를 먼저 진행한다. [A 사용량 원장](../knowledge/SHK-0016.md)과 [C 웹훅 전달](../knowledge/SHK-0018.md)은 독립 후속 주제이며 순서는 미정이다. D00의 후보 선정과 합성 반례 검토를 마쳤다. D01에서는 검색 담당자가 새 색인으로 전환하기 전 어떤 증거가 필요한지 정의한다. 첫 시연은 반영 지연과 실제 누락을 구분하는 읽기 전용 검사를 제안한다. 실제 검색 연동, 제품 수요, 자체 엔진 채택은 미확정이다.

## 2026-12-14 — Spring 전용 강의 트랙·이론 및 완성 코드 중심 운영

[최신 확정 결정 BLR-0025](../decisions/BLR-0025.md)에 따라 이 학습 트랙은 김영한 Spring 7개 과정·34개 주제만 다룬다. 모든 주제에서 L1(Practical Usage)을 확보하고, 지정된 22개 주제는 L2(Design & Mechanism)까지 강의한다. L3(Internals & Research)는 후속 심화로 둔다. 기존 커리큘럼의 주제 순서와 17개 최우선 심화 순서는 유지한다. 주제와 깊이의 정본은 [BLK-0002](../knowledge/BLK-0002.md) 및 [BLR-0025](../decisions/BLR-0025.md)다.

### 강의 역할과 전달 방식

ChatGPT는 강사이고 사용자는 Java/Spring 백엔드 개발자 취업을 준비하는 학습자다. 강의는 **이론 설명 + 완성된 권장 코드 + 코드 해설**로 진행한다. 강사는 문제와 요구사항에서 출발해 단순한 접근의 한계, Spring의 해결 방식, 객체의 역할·책임·의존 방향, 핵심 실행 흐름과 설계 이유를 Bottom-up으로 설명한다.

코드가 핵심인 주제에서는 가능한 한 파일 단위의 완성된 코드를 제시하고 클래스·메서드·애노테이션·설정·의존관계를 해설한다. 강의 예제의 한계와 개선안을 비교할 때도 개선된 최종 코드를 함께 제공한다. 테스트 코드가 설명에 도움이 되면 완성된 예제와 검증 의도를 설명한다. 사용자의 코드 작성·수정, 서버·테스트 실행, 로그 수집, 결과 제출을 강의 조건으로 삼지 않으며 과제나 퀴즈로 강의를 끝내지 않는다. 실제로 실행하지 않은 코드를 실행·검증했다고 주장하지 않는다.

### 과정별 채팅과 PDF 운영

김영한 Spring 강의 PDF 모음은 원본 자료로 보관한다. 실제 학습에서는 7개 과정마다 프로젝트 안에 새 채팅을 만들고, 해당 과정의 PDF 파일(필요하면 여러 파일)만 첫 메시지에 첨부한다. 같은 과정 안에서는 같은 채팅에서 주제별 강의를 이어가며, 다음 과정으로 이동할 때 새 채팅을 만든다. 94개 PDF 전체를 매번 첨부하거나 ZIP을 프로젝트의 상시 참조 파일로 등록할 필요는 없다. ChatGPT 프로젝트에는 공통 MD 지침·커리큘럼을 등록하고, PDF는 해당 과정의 채팅 첨부 자료로 사용한다.

각 과정의 첫 수업에서 첨부 PDF의 제목·목차·페이지를 확인하고 34개 주제와 연결한다. 별도 PDF는 제작하지 않는다.

### 강의 이미지와 공식 문서

강의 PDF의 실제 이미지·개념도·아키텍처 그림·객체 관계도·요청 처리 흐름·코드 실행 그림을 적극적으로 확인하고 설명과 함께 채팅 본문에 직접 배치한다. Spring Framework 및 Spring Boot 공식 문서에도 현재 주제와 관련된 이미지나 구조도가 있으면 함께 찾아 본문에 배치하고 출처를 표시한다.

그림의 구성 요소, 연결 방향, 호출 순서와 개념적 의미를 해설한다. PDF 이미지가 텍스트 추출에서 누락되면 원본 페이지를 이미지로 확인한다. 확인하지 못한 그림을 추측하지 않는다. 자체 제작 도식은 원본 그림을 대체하지 않고 필요한 경우 보조 자료로 사용한다.

### 범위와 제외 항목

Spring Framework와 Spring Boot에 집중한다. JPA 상세 학습, Spring Security, 데이터베이스 심화, 동시성 및 다른 기술 영역은 각각의 별도 학습 트랙에서 진행하고 이 Spring 학습에서는 필요한 연결 맥락만 최소한으로 설명한다. DevPedia도 별도로 운영한다. 주제 19에서는 데이터 접근 기술의 역할과 선택 기준만 다루고 JPA·QueryDSL 상세 사용법은 제외한다.

### 새 채팅 시작점과 진도

새 과정 채팅은 해당 과정 PDF의 목차·페이지를 확인한 뒤 커리큘럼 순서에 따라 시작한다. 현재 첫 시작점은 Spring Core 01 — 객체지향 설계와 IoC·DI이며 목표 깊이는 L2다.

진도는 사용자의 코드 제출이나 실행 여부가 아니라 강의에서 목표 내용을 설명했는지를 기준으로 관리한다.
- L1 강의 완료: 기능의 목적·사용 조건·주요 API·기본 동작과 권장 코드의 역할을 설명했다.
- L2 강의 완료: L1에 더해 객체 책임·의존 방향·실행 흐름·대표 실패 상황·설계 대안을 설명했다.
- L3 완료: 별도 내부 분석·대체 구현·실험 결과가 실제로 존재하는 경우에만 표시한다.

사용자의 이해를 강제로 시험하거나 코드 제출을 완료 조건으로 삼지 않는다.

## 이전 범위 — DevPedia 직접 구현을 중심으로 한 Spring 실무 우선 학습 (BLR-0023, 대체됨)

2026-12-14 이전에는 DevPedia를 Spring 학습의 Output으로 연결하는 방안을 검토했다. 사용자가 DevPedia와 Spring 학습을 별도로 운영하기로 확정하면서 해당 결정은 대체됐다. 당시 판단 근거와 상세 경위는 [BLR-0023](../decisions/BLR-0023.md)에 보존한다. 현재 학습 범위에는 적용하지 않는다.

## 2026-12-08 — 설명 품질 유지와 범위 제한의 절충안

[BLR-0022](../decisions/BLR-0022.md)를 현재 우선 기준으로 적용한다. 핵심 주제의 설명 품질·정확한 원리·점진적 코드 개선·도식과 강의 이미지·한국어 기술 자료를 유지하며, 학습 범위 및 반복 정리를 줄인다. 추가 학습은 주제 이름만 제시하고 질문에 따라 설명한다. 기존 로드맵과 프로젝트 계약은 보존하고 코드 실습은 주제별로 선택하며 이전 학습 지점에서 이어간다. 학습 목적은 탑다운으로 파악하고 개별 개념은 필요한 기본 요소부터 바텀업으로 발전시키는 방식은 운영 제안이며, 실제 학습 효과는 미검증이다.

## 2026-12-08 — 핵심·구현 우선 개념 학습 (이전 결정)

[BLR-0021](../decisions/BLR-0021.md)을 현재 개념 학습의 우선 기준으로 적용한다. Java·Spring 등은 핵심 이해와 당장 필요한 사용법을 먼저 학습하고, 내부 구현·설계 원리·상세 정리는 이해가 막히거나 실제 구현에 필요하거나 질문이 발생할 때만 확장한다. 이전 개념 학습 방식의 상충하는 규칙보다 우선하며 기존 목차·프로젝트 계약·노트는 보존한다. 실제 진도와 효과는 미검증이다.

## 2026-12-17 — Large-scale Board 실무 수준 완성 코드 기준

[BLR-0029](../decisions/BLR-0029.md)에 따라 모든 Slice의 권장 코드는 현재 요구와 확정된 후속 로드맵을 고려하여 OOP·SOLID·Spring 관례·필수 방어·예외·데이터 무결성·검증을 처음부터 반영한다. 정상 동작만을 목표로 품질 보완을 미루지 않고, 불필요한 미래 추상화도 강제하지 않는다. 시스템 규모나 요구 변화에 따른 기술 실험은 유지한다. 사용자 직접 앱 코드 작성과 AI 검증 지원 역할은 동일하다.

원본 Board PR #11 병합 및 main 7bdb5c74b357fa61ed7573ed32aff80e8126db67의 문서 상태를 확인했다. C03-S01은 사용자 보고이며 원격 진행표 및 로컬 코드와의 대조는 미완료다. 페이지 응답 계약 및 회원 가입 예외 처리 구조의 구체 설계는 검토 후보이며 코드 변경·테스트는 수행하지 않았다. 다음 작업은 원본 지침의 품질 기준 반영과 C01~C03의 기존 코드 검토다.

후속 검토: [PR #12](https://github.com/guseoh/large-scale-board/pull/12)에 실무 코드 품질 게이트와 지침 v3을 반영했다. [BLR-0030](../decisions/BLR-0030.md)에 따라 Flyway는 미도입하고 Docker 의존 신규 실습은 후속 도입한다. 현재 Board main 1cace3c6824a19e9ae4e7a44423be7bea347a409에서 Article CRUD/목록과 회원 엔티티·서비스 일부, 초기 DDL의 작성자 FK를 확인했다. CI #29 빌드 성공, test NO-SOURCE. 원본 지침 PR이 미병합이며 코드·DB 변경과 테스트 실행은 수행하지 않았다. 다음은 C03-S01까지 필요한 코드 품질 보완·회귀 검증 후 C03-S02 재개다.

후속 결정 [BLR-0031](../decisions/BLR-0031.md): 테스트 작성·실행과 앱/DB 검증은 사용자가 요청할 후속 단계로 미룬다. 정적 설계/품질 검토와 기존 검증 완료 기준은 유지한다. C03-S01은 예외 처리부터 검토하며 다른 개선은 후속이다. Board PR #12의 f74f886118a35c715f5ba26d3afe84405d9e0555에서 지침 v3.1을 대조했으며 원본 PR 미병합, 실제 구체 예외 구현 및 테스트는 미수행이다.

후속 확정(2026-12-17): 사용자는 예외 처리에 한정하지 않고 모든 코드 품질 기준을 지침에 반영하도록 명확히 요청했다. [통합 품질 지침 v4](https://github.com/guseoh/large-scale-board/blob/28a385a059e737608d5e3ad2b9338c72f3dd730d/docs/PROJECT_HANDOFF.md)를 [PR #12](https://github.com/guseoh/large-scale-board/pull/12)로 main `28a385a059e737608d5e3ad2b9338c72f3dd730d`에 병합했다. 독립된 품질 기준은 OOP/SOLID와 계층 책임, Java 및 가독성·유지보수, API/DTO/조회 계약 및 확장성, 적정 방어·보안, 예외 설계, Spring/JPA·트랜잭션, 데이터 무결성·동시성·성능이다. 모든 Slice의 코드 제시 전 정적 품질 게이트에 적용한다. 현재 요구에 적절한 설계를 택하며 추상화·패턴을 강제하지 않는다. 문서 6개만 변경했고 18개 Chapter/77개 Slice ID/순서를 보존했다. PR head 자동 CI 성공을 확인했으나 앱/DB 변경·수동 테스트·기능 및 실험 검증은 수행하지 않았다. Flyway 미도입, Docker 후속 도입, 테스트/앱 검증의 별도 진행([BLR-0030](../decisions/BLR-0030.md), [BLR-0031](../decisions/BLR-0031.md))은 유지한다. C03-S01의 예외 처리를 먼저 검토하되 통합 품질 기준으로 이후 코드를 설계한다.

## 2026-12-16 — Large-scale Board 실전 교재형 기술 실험 트랙

[BLR-0028](../decisions/BLR-0028.md)의 사용자 확정 방향을 적용한다. 게시판은 다양한 백엔드 기술·설계·성능·장애 실험을 경험하는 강의형 프로젝트다. 파일별 완성 권장 코드를 먼저 제시하고 해당 코드 바로 아래 해설한다. 사용자가 앱 코드를 직접 작성하며, AI는 검증·실험 도구를 지원한다. Lombok을 적용하고 JPA 관계/ERD 전수 학습을 위한 테이블 확대는 별도 과정으로 분리한다. 필요한 데이터 품질·보안·트랜잭션은 그대로 유지하며 기술 블로그는 선택 심화다. 독립 Spring 이론 트랙의 운영 결정과 혼동하지 않는다.

[Board PR #11](https://github.com/guseoh/large-scale-board/pull/11)은 기존 Phase 0~13의 실험 기준을 보존한 18개 Chapter/77개 Slice 개정안과 강의 지침을 포함한다. 세부 목차는 검토안이며 개별 기능·기술 적용·실험이 끝났다는 뜻이 아니다. 문서 7개 원격 대조 및 기존 Phase 내용·검증 기록 보존을 확인했다. 원본 PR은 미병합이고 실행 코드/설정이나 애플리케이션 검증은 이번 작업에 포함되지 않았다. 다음 수업은 C01-S01 Lombok 전환, 이어서 미완료 Article 수정·삭제·목록이다. 실제 진도와 이후 PR 상태는 [Board 진행표](https://github.com/guseoh/large-scale-board/blob/main/docs/LEARNING_PROGRESS.md)와 원본 PR에서 재확인한다.

후속 문서 정리(2026-12-16): [프로젝트 Wiki Home](https://github.com/guseoh/large-scale-board/wiki), [Roadmap](https://github.com/guseoh/large-scale-board/wiki/Roadmap), 사이드바, [이전 인수인계](https://github.com/guseoh/large-scale-board/wiki/Handoff-Continue-On-Another-PC), [Decisions](https://github.com/guseoh/large-scale-board/wiki/Decisions)를 실제 원격 페이지에서 갱신하고 저장 후 표시를 확인했다. 기존 31개 Wiki 페이지를 삭제하지 않았고, 이전 Roadmap 원문은 접기 영역·수정 이력에 보존했다. README는 PR #11의 e2c3c4f5d18ab98f31271c8eb46d4d5890a6541e에서 소개·기술 학습 범위·문서 탐색 중심으로 정리했다. 두 PR의 병합 및 실제 실행 변경은 별도다.

## 2026-12-03 — Large-scale Board 시스템 설계·장애 실험과 기술 학습

[BLR-0019](../decisions/BLR-0019.md)에 따라 게시판 기능을 직접 구현하면서 Spring MVC·DI·검증·예외·테스트를 학습하고, JPA의 데이터 접근·트랜잭션과 Spring Security의 인증·인가를 실제 기능에 적용한다. 프로젝트 로드맵을 따라 요구사항과 제약을 정리하고 설계 대안을 비교하며, 성능과 장애 시 동작을 재현·측정한다. 인프런 강의는 참고 자료로 사용한다.

첫 구현은 Article REST API이며, 이후 정합성·규모·복구 요구가 생기는 시점에 설계를 발전시킨다. Spring Batch와 추가 기술은 후속 학습 범위이며 구체 기능·순서는 미확정이다. 이번 기록의 검증 범위는 학습 방향의 확정이다. 코드와 실험 진행은 프로젝트 저장소에서 확인한다.

[BLR-0020](../decisions/BLR-0020.md)에 따라 게시판을 상태 전이와 업무 규칙이 있는 도메인으로 확장하고, 신입~3년차 Java·Spring 채용공고의 필수·우대 역량을 기능·실험·검증에 연결한다. 기술 커뮤니티 모임과 정원제 신청을 첫 확장 후보로 검토한다. 구체적인 기능, 기술 확장 순서 및 일정은 제안 단계다.

다른 세션에서는 프로젝트의 `docs/LEARNING_PROGRESS.md`에서 현재 작업, 최신 검증 근거와 다음 작업을 확인한다. 학습 로드맵과 Phase 체크리스트는 [프로젝트 PR #10](https://github.com/guseoh/large-scale-board/pull/10)에 추가됐다. Phase 완료 여부와 근거는 프로젝트 진행표를 따른다.

## 2026-12-02 — Large-scale Board 3일 집중 구현·Slice 학습 및 점진적 설계

[확정 결정 BLR-0018](../decisions/BLR-0018.md) 및 [Board README PR #10](https://github.com/guseoh/large-scale-board/pull/10)을 따른다. 하루 10시간 이상, 3일간 기존 S01~S08과 Phase 0~13 전체 구현·실험 완료를 목표로 한다. 이전 하루 2시간 계획은 이번 스프린트에 적용하지 않는다. Java/Spring/JPA/Security 개념 학습을 병행한다.

- **참고 자료:** [쿠케의 대규모 시스템 설계 - 게시판](https://www.inflearn.com/course/%EC%8A%A4%ED%94%84%EB%A7%81%EB%B6%80%ED%8A%B8%EB%A1%9C-%EB%8C%80%EA%B7%9C%EB%AA%A8-%EC%8B%9C%EC%8A%A4%ED%85%9C%EC%84%A4%EA%B3%84-%EA%B2%8C%EC%8B%9C%ED%8C%90?cid=334365) 공개 커리큘럼을 참고한다. Phase 0~7의 단일 시스템과 Phase 8~13의 분산 시스템은 프로젝트의 요구사항과 실험 목표에 맞춰 구현·검증하고, MVC/OOP 설계를 첫 Slice부터 적용한다. 강의의 활용 범위는 [BLR-0019](../decisions/BLR-0019.md)를 따른다.
- **학습 단위:** 하나의 Slice에 필요한 모든 파일의 완성 코드와 구현 순서·이유·요청 흐름·실행/검증을 한 번에 안내한다. 사용자가 직접 코드를 작성하고 모르는 부분만 질문한다. 파일별 진행 요청 및 강제 퀴즈/재구현은 하지 않는다.
- **설계:** 초기에는 단순하고 올바른 구현을 우선하며 요구사항 없는 중복 방어·추상화·디자인 패턴을 추가하지 않는다. 필수 보안, 데이터 정합성, 트랜잭션과 실제 불변식은 유지한다. MVC와 기본 OOP(캡슐화·책임 분리·도메인 행위·DI 등)는 첫 Slice부터 정상 적용하며 현재 요구에 적합한 SOLID 원칙·패턴도 초기부터 사용할 수 있다. 의도적으로 나쁜 코드나 절차지향 코드를 작성하지 않는다. 이후 OOP/디자인 패턴 심화 학습은 실제 한계와 대안의 트레이드오프를 경험한 뒤 리팩터링과 연결한다.
- **다음 작업:** 기존 구현을 보존하고 깨끗한 학습 기준점에서 재시작하는 방안을 검토한다. 시작 커밋·브랜치·실제 초기화는 미확정이며, 문서 반영 외 실행 코드 변경과 테스트/실험 결과는 이번 결정으로 확인되지 않았다.
- 기존 로드맵, 측정·장애 실험 완료 기준, 사용자 직접 구현 및 AI 테스트 지원 역할을 보존한다. 3일 목표의 달성 여부는 미검증이다.


## 2026-11-25 — Obsidian 학습 도식화 저장 방식 개선

Java 학습 노트에서 인라인 SVG 6개의 편집 모드 잔상·색상·크기 조절 문제를 확인 대상으로 삼고, 독립 SVG 첨부와 폭 지정 링크로 전환하는 방향을 적용한다. 원격 원본에서 인라인 데이터와 관련 CSS는 확인했으나 실제 로컬 렌더링 검증은 미완료다. 수동 파일 저장 없이 기존 복사·붙여넣기를 유지하기 위해 Vault 전용 자동 SVG 첨부 플러그인을 추가한다. SHA-256 중복 방지, 실패 시 원문 유지, 현재 노트 변환 명령을 제공하며 실제 Obsidian 이벤트 동작은 미검증이다. 후속 로컬 QA에서는 SVG 자동 첨부 및 렌더링과 콜아웃 문단 간격이 정상으로 보고되었다. H6 간격과 초기 실행 화면은 추가 검증이 필요하며, 누락 PNG 1개는 병합 전 원격 트리에도 존재하지 않았다. 코드 블록은 사용자 요청에 따라 모든 언어에서 IntelliJ New UI Dark 기반 공통 팔레트를 사용하도록 변경한다. 읽기 모드의 Prism과 쓰기 모드의 CodeMirror에 같은 색상 변수를 매핑하고 언어별 중복 팔레트는 제거한다. 실제 IDE의 의미 분석과 사용자 개인 색상 설정을 복제한 것은 아니며, 다중 언어 및 읽기·쓰기 모드의 화면 QA는 미완료다. [학습 운영 가이드](../knowledge/BLK-0003.md#학습-도식화의-저장-방식-2026-11-25)를 따른다. 기존 학습 범위와 진도 판정은 바꾸지 않는다.

### 후속 로컬 QA 및 교정

PR #103 병합 후 사용자 QA에서 읽기 모드의 IntelliJ 팔레트는 정상이나 쓰기 모드 코드가 회색으로 표시되었고 초기 툴바 깨짐은 지속 시간이 줄었지만 재현되었다. CSS의 `.cm-hmd-codeblock` 공통 선택자가 후행 회색 규칙에 포함되어 있었으므로 코드 본문에서 제거하고 펜스/언어 표시만 별도로 지정한다. CodeMirror 토큰 별칭도 보완한다. 초기 툴바는 Editing Toolbar 4.1.12의 로컬 번들에 작은 생성 시점 가드를 추가하여 스타일 적용 확인 전 화면 표시를 제한하고, 연속 두 프레임 준비 확인 또는 1.5초 제한 후 원래 스타일을 복원한다. 타이밍이 유일한 원인인지는 미확정이며 플러그인 업데이트 시 이 로컬 패치가 덮어써질 수 있다. 사용자에게 보고된 누락 PNG는 기존 정상 화면의 객체 생성 도식 영역을 추출한 437×120px 회색조 복원본으로 동일 첨부 경로에 등록한다. 원본 바이너리 복구가 아니며 노트 참조는 변경하지 않는다. 정적 CSS 범위 검사, 가드 모의 테스트, PNG Git blob SHA 일치를 확인하였고 실제 Obsidian 화면 및 콜드 스타트는 재검증 필요하다. 근거: [PR #103](https://github.com/guseoh/cs/pull/103), [교정 전 main](https://github.com/guseoh/cs/tree/dd785e6545853d7bb64b43de588d225a07abf774).

### 시작 성능 및 읽기·쓰기 코드 색상 일치 교정 (2026-11-25)

PR #104 후 사용자 QA에서 PNG 및 나머지 개선은 정상으로 보고되었으나, 초기 화면 깨짐과 시작 지연 및 `int`·`println` 등의 편집기/읽기 구문 색상 차이는 남았다. 경고는 Linter가 아니라 Obsidian Git이며, 원격 설정에서 시작 Pull과 7초 상태 갱신 설정을 확인했다. 시작 Pull을 비활성화하고 30초로 조정하며 15분 자동 백업/수동 Commit-and-sync/Push 전 Pull은 유지한다. 기기 전환 시 작업 전 수동 Pull은 필수다. Linter의 자동 저장/변경 검사는 이미 꺼져 있으며 제거하지 않는다. 시작 지연의 원인·개선 시간은 미측정이다.

읽기 모드의 IntelliJ Dark 팔레트와 CSS는 그대로 유지한다. 쓰기 모드는 공식 Obsidian `loadPrism` 및 CodeMirror 편집기 확장 API로 지원되는 가시 영역의 일반 fenced code에만 읽기와 같은 Prism 토큰 분류를 적용한다. 기존 Editing Toolbar의 로컬 수정에 포함하며 새 플러그인/외부 의존성은 추가하지 않는다. 레이아웃 준비 후 등록, 180ms 디바운스, 문서 256,000자·블록 12,000자·회당 24,000자/10,000범위 제한, 불지원/실패 시 기본 CodeMirror와 공통 CSS 변수 유지. 중첩 Markdown·미등록 언어·대형 블록에서 완전 일치는 보장하지 않는다. 이전 1.5초 툴바 가드는 실제 플러그인 CSS 준비 표시를 사용하도록 교정하고 상단·팝오버 양쪽에 적용한다. CSS 미로드 상태에서 시간만으로 깨진 화면을 노출하지 않으며 100ms 검사/최대 10초 이후 CSS 변수 fallback을 사용한다. 이전 중복 툴바 레이아웃 CSS는 제거한다. 플러그인 업데이트가 로컬 패치를 덮어쓸 수 있다. 펜스/토큰 매핑 및 가드 모의 테스트, JSON/변경 범위 정적 검사와 실제 Obsidian 화면/성능 QA는 구분한다. 근거: [PR #104](https://github.com/guseoh/cs/pull/104), [Obsidian API](https://github.com/obsidianmd/obsidian-api/blob/master/obsidian.d.ts).

### 안정화·성능 진단과 설정 정리 (2026-11-27)

공식 Obsidian CLI로 실측한 결과 시작 시간은 2.1~4.8초(11-25 단일 측정 7,655ms), 콘솔 오류는 0건이었다. Dataview는 Daily Tech 대시보드가 사용하므로 유지하고 사용하지 않는 인라인 기능만 껐다. Excalidraw AI와 미설정 코어 Sync를 끄고, 사용자 요청으로 시작 자동 Pull을 다시 켰다. 설정 정리의 시작 시간 효과는 측정 편차 안이었다. Editing Toolbar 로컬 패치는 대기 중인 4.1.14 업데이트로 사라질 수 있어 업데이트를 보류한다. 측정 방법·수치·채택하지 않은 대안은 [SHK-0002](../knowledge/SHK-0002.md)를 따른다.

## 2026-11-21 — Large-scale Board의 REST API 기본기 우선순위 확정

사용자는 `large-scale-board`가 Spring REST API의 기본 구현 전에 Snowflake·대용량 데이터 생성·장애 훈련·정교한 예외 처리 및 인프라 구성을 먼저 진행해, 학습의 중심이 바뀌었다고 판단했습니다. **앞으로는 Article REST API의 HTTP 요청·응답, DTO/Validation, JPA CRUD, 트랜잭션, 목록·페이징, 최소 예외·테스트부터 학습**합니다. [최신 결정 BLR-0017](../decisions/BLR-0017.md)과 [소스 PR #7](https://github.com/guseoh/large-scale-board/pull/7)을 따릅니다.

- **새 진행 원칙:** 먼저 작동하는 작은 API를 만들고, 실제 요구사항이나 관측된 실패가 생긴 뒤 고급 기술을 도입합니다. Pure Java J01~J05는 필요 시 복습하며 전체 설계 문서·미래 아키텍처를 선행 조건으로 두지 않습니다. S06 인증은 필요한 기능 단계에서 진행합니다.
- **보존:** 기존 Phase 0~13의 로드맵과 완료된 DB 적재·장애 실험 및 Snowflake·`BaseEntity`·모니터링 관련 코드·ADR은 폐기하지 않습니다. 실패/성능 테스트의 확인된 근거를 무효화하거나 자동 재실행하지 않습니다.
- **안전 경계:** 입력 검증, DB 무결성, 필요 인증·인가, 트랜잭션, 정보 노출 방지는 필수입니다. 대신 계약·문제 증거 없이 방어 코드·오류 분류·추상화를 늘리지 않습니다.
- **역할 유지:** [BLR-0015](../decisions/BLR-0015.md)의 사용자 `src/main` 직접 구현과 AI의 테스트/도구 지원은 변경하지 않았습니다. 이번 작업은 문서만 수정하며 코드 완성이나 실행 결과를 주장하지 않습니다.
- **원격 확인:** 2026-11-21 기준 `main`에는 Article CRUD가 확인되지 않았고, 2026-11-19 `main` CI가 성공했습니다. 별도 `phase/1b-signup` 작업과 미완료 테스트는 기본 REST API 완료로 간주하지 않습니다.
- **다음:** 환경(S01) 간단 확인 후 **S02 Article Controller와 HTTP API**를 시작합니다. `guseoh/large-scale-board`의 최신 `README.md`/`AGENTS.md`/`docs/PROJECT_HANDOFF.md`를 진행 기준으로 사용합니다.

기존 [BLR-0003](../decisions/BLR-0003.md)의 *초기 필수 순서*만 후속 결정으로 대체되고, 기존 Phase 로드맵 보존 및 실험 중심 학습의 근거는 역사적 기록으로 유지됩니다.

## 2026-11-20 — Spring 개념 학습 형식 개편 (사용자 확정)

[BLR-0016](../decisions/BLR-0016.md): **장문의 설명글 중심에서 구조화된 개념 정리·문제 해결·점진적 코드 개선 중심으로 전환**한다. 문제 코드의 원인과 개선 이유를 먼저 보여주고, 불필요하게 오래된 코드를 반복하지 않으면서 이전 방식 → 개선된 방식 → 공식 문서로 검증한 현행 Spring 구현으로 연결한다. PDF 코드·도식을 적극 활용하고 한글 기술 블로그와 국내 IT 기업 기술 블로그를 참고하며, 버전 차이는 Spring 공식 문서로 검증한다. 글머리 기호·표·그림을 적극 사용하되 필수 동작 원리는 생략하지 않는다.

[확정 7과정·34주제·17개 우선 심화](../knowledge/BLK-0002.md)는 변경하지 않는다. 이전 01·02번 설명은 학습 완료로 처리하지 않고 다시 01부터 진행한다. Obsidian 문서 완성, 일괄 심화, 자동 퀴즈·실습은 요구하지 않는다. 학습법만 확정했으며 개별 PDF의 모든 코드에 대한 현행 버전 호환성, 실제 예제 실행·학습 완료는 미검증이다. Java·JPA·Security의 별도 학습 방식과 다른 프로젝트의 작업 계약도 변경하지 않는다.

## Current plan (user-confirmed 2026-11-04)

**Primary objective:** build deep Java/Spring backend development, design, testing and problem-solving ability first. AI-assisted software development and cloud/infrastructure engineering are important but receive **dedicated deeper study later**. Already gained AI/infra experience remains in use; this is not a freeze on deployment or tooling.

The learning tracks have intentionally different formats:

| Track | Method and boundary |
| --- | --- |
| CS | University-style independent subject/chapter learning; revisit when concepts recur in projects. Theory notes and project evidence remain distinct. |
| Java / Spring / OOP | Foundation and direct coding understanding take priority. |
| [Large-scale Board](https://github.com/guseoh/large-scale-board) | Historical ~2 hours/day plan (superseded for the 2026-12-02 sprint), user-written Java/Spring code and progressively deeper metrics, performance/concurrency and failure experiments. **Preserve** existing Pure Java → Design Baseline → Spring → Phase 0–13 and source completion criteria. |
| System design books | Study the design reasoning chapter by chapter in **가상 면접 사례로 배우는 대규모 시스템 설계 기초** volumes 1 and 2; not a requirement to implement each chapter. |
| Domain-based design & AI | Separate domain candidates for architectural choices and AI-assisted implementation/verification; logistics, event analytics and video streaming are **candidates**, not a final selection. |
| Sentry | Learning integration planned in Board; portfolio adoption only after comparing trade-offs and actual need. |
| Ubuntu / Linux / web server | First-phase scope: Linux fundamentals, web-server architecture, single Ubuntu server operations. Theory plus direct hands-on practice; learn commands in context, not by memorizing all commands. |

## 2026-11-05 clarification — design and AI roles

System-design ability is treated as **CS + Java/Spring + database/operations foundations + domain knowledge applied to actual requirements, constraints, trade-offs and tests**. The two system-design volumes remain a reasoning curriculum, while logistics/streaming-oriented exercises combine hands-on design with AI-assisted implementation and verification. The selection of one fully scoped new system has not been established.

AI coding prompts, task delegation, harness practices, code review and verification are trained in those **existing domain project plans**, rather than in a new duplicate vibe-coding curriculum. [AgentLab](agentlab.md) has a different role: study LLM/Agent internals and Java/Spring AI feature integration using Spring AI and selected Hermes comparisons. This does not replace the backend-first priority or authorize full-time AI-specialist depth.

See [BLR-0005](../decisions/BLR-0005.md), [AGT-0001](../decisions/AGT-0001.md) and [AI adoption Q&A](../knowledge/AGK-0001.md).

## 2026-11-08 — bounded Ubuntu / Linux learning scope

The user confirmed a first phase covering **Linux fundamentals, the web-server request path and operation of a single Ubuntu server**. The delivery format combines **conceptual explanation and hands-on Ubuntu practice**, without rote memorization of an exhaustive command list. This supplements the Java/Spring-first plan rather than changing the separate in-depth cloud study priority.

The user reviewed the full Windows-host/WSL2-to-Ubuntu-VM curriculum and requested that the direction and roadmap be recorded and used for the immediate start. The chosen practice path is **no app project for early Linux fundamentals -> Nginx static HTML -> minimal Java/Spring Boot API -> single-server operational and failure-recovery exercises**. The cross-cutting learning spine is the request lifecycle through naming, TCP/ports, TLS, Nginx proxy, the Java process and HTTP response, with OS/socket/systemd/log evidence and layered incident diagnosis. This builds web-service operating-environment literacy, **not complete infrastructure/network/kernel specialization**. Preserve advanced cloud and multi-node subjects as deferred. See [BLR-0007](../decisions/BLR-0007.md), [BLR-0008](../decisions/BLR-0008.md), and [BLK-0001 roadmap](../knowledge/BLK-0001.md). **No lab setup or phase completion has yet been verified.**

## 2026-11-08 — selective Spring Framework / Spring Boot curriculum method

The user confirmed a Spring-first learning approach using the seven selected Kim Young-han course tracks **only as a progression scaffold**, with supplied PDFs and sample code as references. The learning output is a standalone, causally connected Spring explanation centered on modern REST API backend coding, component behavior, IoC/DI, MVC, transactions, AOP, Boot configuration and operations. Depth varies with engineering value rather than lecture length.

A full lecture-by-lecture summary is rejected: omit XML-configuration exercises, Thymeleaf template syntax and repeated teaching-domain implementation when not needed; preserve just enough handwritten Servlet/MVC evolution to explain Spring MVC. Do not infer these technologies are unsupported. Add current essential Spring behavior missing from a PDF, using official sources, and avoid duplicating the separate JPA, database, HTTP and Security tracks. No mandatory quizzes or new test exercises.

**Planning boundary:** the precise filtered syllabus, per-topic depth and additional topics remain **unverified/proposed** until the user-directed full-source review in ChatGPT Work. The supplied `Spring.zip` archive listing (72 PDFs plus example project files) was inspected, but the PDF contents were not comprehensively evaluated in this Wiki task. See [BLR-0009](../decisions/BLR-0009.md). No course completion, new source code or curriculum approval is implied.

## 2026-11-08 — draft Spring Core/Boot 34-unit learning syllabus

A follow-up assistant design proposed [BLK-0002](../knowledge/BLK-0002.md), a **draft** with **7 course tracks, 34 selected learning units and 17 priority deep-dive units**. It incorporates 15 Spring Advanced PDFs in addition to the original 72-PDF archive, and lists proposed omissions, consolidation, and modern Spring API/operations additions. The plan centers on current REST API backend work and reuses [the accepted teaching method](../decisions/BLR-0009.md). This is a proposed **topic map**, not 34 mandatory long essays.

**Authority boundary:** the specific 34-unit split, depth choices, additional Spring topics and original-PDF mappings are **not yet explicitly approved by the user**. The prior assistant reported 87 PDFs/2,206 pages, but this Wiki update did not re-audit every PDF or execute code against Spring Boot 4. File contents and up-to-date API differences must be checked before presenting uncertain mappings as verified facts. Do not replace the accepted [BLR-0009](../decisions/BLR-0009.md) learning-method decision with the draft.

## 2026-11-08 — approved Spring Core/Boot 34-unit learning syllabus

The user **approved the detailed curriculum** documented in [BLK-0002](../knowledge/BLK-0002.md): seven tracks, 34 concept units, 17 priority deep dives and targeted exclusions/additions. The earlier draft record has become **published / user-confirmed**, with a separate acceptance decision [BLR-0010](../decisions/BLR-0010.md). The older draft discussion remains in historical sections only.

**Reset for a new ChatGPT session:** start again from **topic 01 (object-oriented design and IoC/DI)**, even though an earlier explanation exists. Do not mark topic 01 or any other unit completed from prior draft writing. The syllabus is approved, but PDF-to-topic evidence and exact Spring Boot version-specific behavior require topic-local source verification; user approval is not an execution or PDF-audit claim.

## 2026-11-17 — Java·Spring 재시작과 네 과정 학습 운영 경량화 (확정)

**현재 학습 방향:** Java와 Spring을 기초부터 다시 공부하며, JPA·Spring Security는 나중에 각각 독립된 과정으로 학습한다. 인프라·네트워크 전문직 준비는 당장 병행하지 않는다. 핵심 개념을 정확히 이해하고 코드·실무·코딩 테스트(별도 문제 풀이 필요)와 연결하는 것이 우선이다.

- **완료 기준:** 개념이 필요한 이유, 코드의 동작과 결과, 언제 사용하고 주의할지 설명할 수 있으면 우선 다음으로 진행한다. 모든 세부 구현을 암기하거나 매번 긴 설명을 완성할 필요는 없다.
- **AI 설명:** 핵심 원리와 실행 흐름은 충분히 설명하지만 비핵심 내부 구조·자료·이미지 수집은 필요에 따라 선별한다. 요청하지 않은 퀴즈·실습·일일 진도는 강제하지 않는다.
- **Obsidian:** 기존 Study 노트를 유지한다. 전체 내용을 완벽하게 다시 정리하지 않고, 혼동한 부분이나 재사용할 실무 판단만 선택적으로 기록한다.
- **로드맵:** 기존 Spring 7과정·34개 주제·17개 우선 심화는 변경하지 않는다. Java의 김영한 7과정, JPA·Security의 별도 과정도 유지한다. JPA 43개·Security 25개 상세 원본 목차는 이 Wiki 작업에서 재대조하지 않았으므로 개수 자체를 학습 의무량으로 삼지 않는다.
- **학습 재개:** Java 입문부터, Spring 01 「객체지향 설계와 IoC·DI」부터. 두 과정을 정해진 시간표로 반드시 병행하지 않는다. JPA·Security 시작 날짜와 실제 학습 진도는 아직 확정·검증되지 않았다.

근거: [확정 운영 결정 BLR-0012](../decisions/BLR-0012.md), [과정별 학습 가이드 BLK-0003](../knowledge/BLK-0003.md). 과거 지침 [BLR-0009](../decisions/BLR-0009.md)과 [BLR-0010](../decisions/BLR-0010.md)의 **주제 선택·현대 REST 백엔드 중심 방향은 계속 유효**하며, 과도한 장문 문서/도식 작성 의무에 대한 **최신 운영 방식만 갱신**한다.

## 2026-11-19 — 신규 대규모 도메인 프로젝트의 AI 공동 설계·구현 방식 확정

신규 도메인 기반 프로젝트는 **AI 기본 틀 + 전 영역 공동 설계·구현 + 사용자 최종 의사결정** 방식으로 진행한다. 요구사항·도메인·핵심 로직·알고리즘·트랜잭션·동시성·Kafka·장애 복구·데이터 처리·캐싱·성능 분석까지 함께 검토하고 코드를 작성할 수 있다. 처음 접하는 기술은 AI가 문제와 개념을 설명하고 힌트·대안을 제시한 다음 사용자가 결정하도록 안내한다. 직접 코딩을 필수 통과 조건으로 두지 않고, 의사결정의 근거와 검증 결과를 이해하는지를 중심으로 학습한다.

[확정 결정 BLR-0014](../decisions/BLR-0014.md)는 기존 [BLR-0005](../decisions/BLR-0005.md)의 협업 역할을 구체화한다. 구체적인 도메인, 구현·배포 여부는 **미확정**이다. Large-scale Board·DevPedia·PawCycle의 기존 프로젝트별 구현 규칙 및 Wiki capture mode는 자동으로 바뀌지 않는다.

## 2026-11-19 — 별도 물류 학습 프로젝트의 범위·채팅 진행 확정

사용자는 이전의 물류·이벤트 분석 등 도메인 후보 중 **물류 시스템**을 선택하고 현재 채팅 세션에서 학습을 시작하기로 했다. [프로젝트 현황](logistics-learning.md)과 [확정 결정 LGR-0001](../decisions/LGR-0001.md)을 따른다. 이 프로젝트는 처음에는 **포트폴리오가 아닌 학습 목적**이며, 결과가 고도화되었을 때 포트폴리오 전환 여부를 검토한다.

[BLR-0014](../decisions/BLR-0014.md)의 AI 협업 방식은 **채팅에 완성 코드를 제공하고 사용자가 빠르게 로컬에서 작성·실행**하는 형태로 구체화되었다. 요구사항·도메인 모델·핵심 비즈니스 로직·알고리즘·트랜잭션·동시성·성능과 기술적 판단은 공동 설계하되 사용자가 최종 결정한다. Kafka·장애 복구·데이터 파이프라인·캐시·고급 최적화는 **첫 경험에서 힌트를 우선** 제공하고, 필요하면 정답 코드를 제시한다. 중요한 결정·실험·진척은 중앙 Wiki에 기록하며 새 원본 저장소·프로젝트 Wiki가 준비되면 그곳에도 상세 기록한다.

**확인 한계:** 새 저장소·코드·테스트·GitHub Wiki는 아직 없다. 첫 제품 범위(출고센터 결정·재고 할당)는 [제안 단계](../knowledge/LGK-0001.md)이다. 기존 Large-scale Board·PawCycle·DevPedia 규칙은 바뀌지 않는다.

## 2026-11-19 — Large-scale Board 1단계 1-A 완료, 1-B 진행 중

**확인된 상태(저장소 근거):** [large-scale-board PR #5](https://github.com/guseoh/large-scale-board/pull/5)를 병합했다(`main` `5631212`, 테스트 72개 통과). 0단계는 이미 완료([PR #4](https://github.com/guseoh/large-scale-board/pull/4)). 1단계(회원과 인증)는 6개 묶음(1-A~1-F) 중 **1-A와 1-B-3이 완료, 1-B-1/1-B-2는 사용자의 main 코드 작성 대기**다.

| 스텝 | 결과 | 근거 |
| --- | --- | --- |
| 1-A-1 시간 탐침 | `Instant` + UTC `DATETIME(6)` 채택. `LocalDateTime`은 KST JVM에서 DB 값이 9시간 어긋나는데 같은 JVM에서 읽으면 정상처럼 보인다(변환 상쇄) | [ADR-008](https://github.com/guseoh/large-scale-board/wiki/ADR-008-Instant-and-UTC-Datetime) |
| 1-A-2 `BaseEntity` | 직접 할당 ID의 `save()`는 SQL 2번(SELECT+INSERT), `Persistable` 구현 후 1번. JPA Auditing을 `Clock` 기반으로 사용 | [ADR-009](https://github.com/guseoh/large-scale-board/wiki/ADR-009-BaseEntity-Persistable-Auditing) |
| 1-A-3 `Member` | 직접 쓴 DDL과 Hibernate 생성 DDL이 같아지려면 enum을 `VARCHAR`로 고정하고 유니크 제약에 이름을 붙여야 한다 | [Step-1-Plan §11.3](https://github.com/guseoh/large-scale-board/wiki/Step-1-Plan) |
| 1-A-4 ID 문자열화 | 응답 DTO의 ID는 `String`, ArchUnit R7로 누락을 막는다 | ADR-005, R7 |
| 1-B-2 안티패턴 | UNIQUE 없이 선조회하면 동시 요청 두 개가 모두 통과해 중복 행이 생긴다(테스트로 재현) | `CheckThenActAntiPatternTest` |
| 1-B-3 트랜잭션 실험 | self-invocation·private·체크 예외 커밋·삼킨 예외의 `UnexpectedRollbackException`·`REQUIRES_NEW` 8가지를 테스트로 고정 | `TransactionTrapTest` |

**운영 방식:** [BLR-0015](../decisions/BLR-0015.md) — 사용자는 `src/main`, AI는 테스트·스크립트·측정 도구를 작성한다.

**다음 작업(다른 PC에서 1-B부터 이어서 진행하기로 함, 2026-11-19):** 사용자가 1-B 가입 API main 코드(7개 중 5개 남음)를 작성하고 보류된 테스트 4개로 검증한 뒤, 1-C(Spring Security 필터 체인, 401/403 통일) → 1-D(JWT·Refresh 회전) → 1-E(인가) → 1-F(100만 건 데이터, BCrypt·인덱스 실험, 장애 훈련 2건). 이어갈 정확한 지점과 정답 코드는 Board Wiki의 [Handoff §4](https://github.com/guseoh/large-scale-board/wiki/Handoff-Continue-On-Another-PC)와 [Step-1-Plan §11](https://github.com/guseoh/large-scale-board/wiki/Step-1-Plan)이 정본이다.

**미검증:** 로그인·JWT·Security는 아직 구현되지 않았다. BCrypt 강도·인덱스·부하 실험 수치는 없다. 위 테스트 결과는 사용자 PC(Windows, Testcontainers MySQL 8.4)에서의 실행 기준이며 배포 환경 검증이 아니다.

## 2026-11-19 — 여섯 도메인과 설계 교재 1·2권의 통합 저장소 운영 확정

사용자는 물류·대중교통 경로 검색·실거래가 분석·티켓팅·주차장·이벤트 분석을 **서로 독립 실행할 수 있는 여섯 Spring Boot 앱**으로 개발하되 **하나의 신규 GitHub 저장소**에서 모듈별로 관리하기로 확정했다. [통합 학습 프로젝트 현황](backend-systems-lab.md), [6개 앱 결정 BSL-0001](../decisions/BSL-0001.md).

기존 [두 권의 시스템 설계 학습 결정 BLR-0004](../decisions/BLR-0004.md)는 유지한다. 두 권의 장별 설계 실습도 **같은 저장소의 별도 설계 트랙**으로 배치하며 매 장을 개별 애플리케이션으로 구현할 의무는 없다. [교재 통합 결정 BSL-0002](../decisions/BSL-0002.md), [교재-도메인 대응 초안](../knowledge/BSK-0001.md).

이 통합 학습 프로젝트는 AI 채팅의 정답 코드 제공·사용자 로컬 작성과 어려운 기술의 힌트 우선 방식을 따른다. 물류는 [기존 세부 학습 기록](logistics-learning.md)을 보존한 **첫 도메인 앱**이다. 다른 [Large-scale Board의 1단계 역할 분담 결정 BLR-0015](../decisions/BLR-0015.md)는 별개이며 **변경하지 않는다**.

**검증 경계:** 저장소 이름 `backend-systems-lab`은 가칭이다. 새 저장소, GitHub Wiki, Gradle 멀티 프로젝트, 6개 실행 앱, 교재 장별 실습/테스트는 아직 생성·검증되지 않았다.

## 2026-11-19 — 백엔드·시스템 설계·RAG 중심으로 학습 축 구체화

신규 통합 연구실의 현재 중심은 **Backend Engineering(Java/Spring) + System Design + RAG**로 사용자 확정되었다. 여섯 개 독립 실행 도메인 앱은 유지하면서 RAG 검색·임베딩·벡터/하이브리드 검색·평가를 새로운 학습 대상으로 추가한다. RAG 구현 위치(별도 앱 또는 실험)는 아직 선택되지 않았다.

두 권의 시스템 설계 교재는 **같은 저장소에서 공부하기로 한 과거 결정은 유지하되 즉시 착수하지 않는 후순위 항목**으로 변경했다. 프로젝트/저장소 명칭은 `backend-systems-lab` 등이 **추천 후보**이고 아직 선택되지 않았다. [최신 학습 운영 결정 BSL-0003](../decisions/BSL-0003.md) 및 [통합 학습 프로젝트 현황](backend-systems-lab.md)을 참조한다.

## Accepted decisions

- [BLR-0001](../decisions/BLR-0001.md): CS subject/chapter curriculum with later contextual review.
- [BLR-0002](../decisions/BLR-0002.md): Java/Spring backend-first, later dedicated AI/cloud depth.
- [BLR-0003](../decisions/BLR-0003.md): retain the actual Large-scale Board roadmap, hands-on and incident experiments.
- [BLR-0004](../decisions/BLR-0004.md): chapter-by-chapter system-design reasoning from both volumes.
- [BLR-0005](../decisions/BLR-0005.md): separate user-led domain design plus AI-assisted implementation.
- [BLR-0006](../decisions/BLR-0006.md): learning Sentry vs portfolio-specific trade-off decision.
- [BLR-0007](../decisions/BLR-0007.md): bounded Ubuntu/Linux/web-server fundamentals with theory and direct practice.
- [BLR-0008](../decisions/BLR-0008.md): whole web request path as the cross-layer learning spine; advanced infra is deferred.
- [BLR-0009](../decisions/BLR-0009.md): selectively study modern Spring concepts from PDFs; this method decision preceded the detailed syllabus approval.
- [BLR-0010](../decisions/BLR-0010.md): accept the 7-track / 34-unit Spring learning curriculum and restart from topic 01.
- [BLR-0011](../decisions/BLR-0011.md): explain the whole project at a job-seeker level and study portfolio-worthy design choices in depth using code and evidence.
- [BLR-0012](../decisions/BLR-0012.md): Java/Spring 처음부터 재시작, JPA/Security 별도 운영, 핵심 이해와 선택적 Obsidian 정리.
- [BLR-0014](../decisions/BLR-0014.md): AI 채팅의 코드 제공·사용자 로컬 작성, 설계 공동 검토·사용자 결정, 어려운 기술은 힌트 우선.
- [BLR-0015](../decisions/BLR-0015.md): Large-scale Board 1단계 — 사용자는 main 코드, AI는 테스트·스크립트·측정 도구, 정답 코드 우선 제시.
- [LGR-0001](../decisions/LGR-0001.md): 물류 학습 프로젝트를 현재 채팅에서 시작하고 중앙·프로젝트 Wiki에 결정·진척·실험 기록.

## Existing project boundaries (not re-authorized or changed here)

- [DevPedia](devpedia.md) remains the user-implemented project with **design-only** Wiki capture; AI may support explanations and reviews but must not claim code authorship.
- [PawCycle](pawcycle.md) retains its existing AI-assisted/harness/reverse-engineering/operations track and **full** Wiki capture policy. Historical audit belongs in [merged PR #18](https://github.com/guseoh/cs/pull/18), separate from this learning decision set.
- CSForge remains on its existing **full** mode and Dark Todo on **manual** capture; this learning note does not change them.

## Open questions and next actions

- **Spring curriculum:** start the [approved BLK-0002 curriculum](../knowledge/BLK-0002.md) in a new ChatGPT session from **unit 01**. At each unit, check the supplied PDF against current official Spring reference material where necessary; avoid marking any unit complete solely because an earlier draft explanation exists.

- **Ubuntu track:** start [BLK-0001 phase 0](../knowledge/BLK-0001.md) by discovering the actual Windows/WSL installation state, then proceed only from observed outputs. The local Ubuntu version, VM product, installed tools, completed exercises and real configuration are **not yet verified**.

- **새 통합 학습 프로젝트는 여섯 독립 앱 및 설계 교재 1·2권 트랙으로 확정**했다. 첫 집중 분야는 물류이며 실제 저장소·코드·세부 기술 스택과 각 영역의 일정/완료 기준은 아직 미정이다.
- Sentry installation milestone, portfolio tool selection and measured benefits are **not verified**.
- Cloud and AI study expansion has no fixed start date. Backend-versus-adjacent-role boundaries may be refined through actual requirements.
- Economic-literacy study appeared in the original planning diagram, but a specific curriculum or schedule was **not confirmed** and is not an accepted decision here.

## Evidence and verification limits

The learning intent and priorities come from the 2026-11-04 discussion plus user clarifications on 2026-11-05. Linked Large-scale Board source documents were checked to preserve the existing order and scope; this does **not** certify actual daily study, completed phases, successful experiments, the existence of a newly built domain service, a Sentry deployment or live portfolio observability. No private conversation transcript or image is published.


## 2026-11-06 학습 운영 결정 보존 — 2026-11-19 ID 충돌 조정

- [BLR-0013](../decisions/BLR-0013.md): 독립적 시스템 설계 이전에 설명형 아키텍처 학습과 Java/Spring 실행 예제, 국내 기술 사례, 역설계 및 점진적 가이드 설계를 결합합니다. 공개 강의의 8개 섹션·59개 주제는 주제 목차의 참고 근거이고, 6단계 교수법 구성은 별도의 미확정 세부 제안입니다.
- 원래 [#35](https://github.com/guseoh/cs/pull/35)·[#36](https://github.com/guseoh/cs/pull/36)은 이 결정을 `BLR-0007`로 기록하려 했으나 해당 ID는 Ubuntu 학습 결정과 충돌합니다. 기존 Ubuntu 기록은 수정하지 않았습니다.
- [BLR-0012](../decisions/BLR-0012.md)의 Java/Spring 핵심 집중·선택적 심화 원칙을 우선해 적용하며, 실제 강의 수강/개별 예제 실행/학습 완료 여부는 별도입니다.

## 2026-12-14 — Spring 커리큘럼 V2 확정·강사형 수업
[최신 확정 결정 BLR-0026](../decisions/BLR-0026.md)과 [커리큘럼 정본 BLK-0004](../knowledge/BLK-0004.md)에 따라 Spring 학습 트랙을 **8과정·37개 챕터**로 재설계했다. 전체 챕터에서 L1(Practical Usage)을 목표로 하고, 24개 핵심 챕터는 L2(Design & Mechanism)까지 학습한다. L3(Internals & Research)는 후속 심화로 두며 선행 조건으로 삼지 않는다. 이전 7과정·34주제는 [BLK-0002](../knowledge/BLK-0002.md)에 역사적 이력으로 보존한다.
### 현재 과정 구조
| 과정 | 이름 | 챕터 |
|---|---|---:|
| 01 | Spring Boot 시작과 프로젝트 구성 | 2 |
| 02 | Spring Core — 객체 관리와 IoC Container | 6 |
| 03 | Spring MVC — HTTP 요청 처리와 REST API | 9 |
| 04 | Spring Testing — 애플리케이션 테스트 | 2 |
| 05 | Spring JDBC — 데이터 접근 | 3 |
| 06 | Spring Transaction — 트랜잭션 관리 | 4 |
| 07 | Spring AOP — 프록시와 선언적 횡단 기능 | 5 |
| 08 | Spring Boot — 설정과 운영 | 6 |
### 학습 기준 버전과 범위
2026-12-14 공식 문서 확인 기준 신규 예제는 Java 25, Spring Framework 7.1.x, Spring Boot 4.2.x, Gradle 9.x를 기준으로 한다. Servlet 기반 Spring MVC REST API에 집중한다. JPA, Spring Security, DB 심화, WebFlux/Reactive, Spring Batch·Cloud·AI 등은 별도 학습 트랙에 유지한다. 기존 PDF의 구버전 예제는 원본과 현재 API를 구분하고 변경 이유를 설명한다.
### 강의 역할과 전달 방식
ChatGPT는 강사이고 사용자는 학습자다. 강의는 **이론 설명 + 완성된 권장 코드 + 코드 해설**로 완결한다. 문제·요구사항에서 출발해 단순한 접근의 한계, Spring의 해결 방식, 객체 책임·의존 방향, 핵심 실행 흐름과 설계 이유를 Bottom-up으로 설명한다.
코드가 핵심인 주제에서는 가능한 한 파일 단위의 완성 코드를 제시하고 클래스·메서드·애노테이션·설정·의존관계를 해설한다. 테스트 예제가 도움이 되면 검증 의도를 설명하되, 사용자의 코드 작성·수정·실행·결과 제출을 강의 조건으로 삼지 않는다. 실제 실행하지 않은 코드를 검증했다고 주장하지 않는다.
### 과정별 PDF와 시각 자료
각 과정에 맞는 김영한 PDF가 있으면 해당 자료의 목차·페이지·코드·그림을 확인한다. Course 01과 Course 08은 같은 Spring Boot PDF를 각기 다른 목적으로 활용할 수 있다. PDF에 충분히 수록되지 않은 신규 항목은 Spring 공식 문서로 보완한다. 강의 PDF와 공식 문서의 관련 도식은 실제 확인 후 본문에 배치하고, 구성 요소·연결 방향·호출 순서를 설명한다. 확인하지 못한 그림을 추측하지 않으며, 저작권·라이선스가 불분명한 이미지는 무단 복제하지 않는다.
### 첫 시작점과 진도
새 커리큘럼의 첫 강의는 **Course 01.1 — Spring Boot 프로젝트와 의존성 구성**이다. 이후 Course 01.2에서 실행 구조의 개요를 파악하고 Course 02에서 IoC·DI와 Container를 깊게 학습한다.
진도는 사용자의 코드 제출 여부가 아니라 강의에서 목표 내용을 설명했는지를 기준으로 관리한다.
- L1 완료: 기능의 목적·사용 조건·주요 API·기본 동작과 완성 코드의 역할을 설명했다.
- L2 완료: L1을 포함하고 객체 책임·의존 방향·실행 흐름·대표 실패·설계 대안을 설명했다.
- L3 완료: 별도 내부 분석·대체 구현·실험 결과가 실제로 존재하는 경우에만 표시한다.
## 2026-12-14 — Spring 강의 설명 품질·시각 자료 기준 V3
[BLR-0027](../decisions/BLR-0027.md)에 따라 기존 Spring 강의 지침을 실제 설명 품질을 보장하도록 구체화했다. 강의는 요약 노트가 아닌 문장형 기술 교재를 지향하며, 핵심 개념의 배경·문제·정의·구성·동작·설계 이유를 충분히 연결한다. L1은 축약형 설명이 아니고, L2는 L1 위에 설계·실행 메커니즘·실패 원인·대안을 추가한다.

시각 자료는 김영한 PDF와 Spring 공식 문서뿐 아니라 국내외 기술 블로그·기업 엔지니어링 블로그의 실제 이미지와 도식을 적극적으로 탐색한다. 이미지 출처·페이지·버전·구성 요소·화살표·코드와의 대응을 해설한다. 강의는 이론과 완성된 권장 코드로 완결하며 사용자의 코드 작성·실행·테스트 제출·과제·퀴즈를 요구하지 않는다.
V3 패키지는 /Spring Boot/ Library 폴더에 업로드했다. 8개 Markdown 파일과 README, ZIP 패키지를 포함한다. 실제 ChatGPT 프로젝트 지침란에 01_PROJECT_INSTRUCTIONS.md를 복사하고 기존 프로젝트 소스 파일을 V3로 교체하는 작업은 사용자 UI에서 수행해야 하며, 현재 완료 여부는 확인되지 않았다.

## 2026-12-26 — 데이터베이스 학습 트랙

[9부 36회 로드맵](../knowledge/BLK-0006.md)과 [교재형 설명 기준](../decisions/BLR-0034.md)을 적용한다. 현재 요청은 **01.1 관계형 모델과 데이터의 의미**이다. 주문과 주문 항목을 같은 표본으로 비교하며 한 행의 의미, 식별자, 선택과 투영, SQL 중복을 다룬다. 실습과 과제는 없다. 학습 완료 여부는 확인하지 않았다. 후속 회차는 01.2 키와 제약조건이다.
