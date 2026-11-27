<img src="sheets/00-title.svg" width="100%" alt="김찬호 Kim Chanho. 설계를 먼저 그리고, 코드는 그다음에 씁니다. Java와 Spring으로 백엔드를 만들고, 학원 관리 서비스와 강사 커뮤니티를 직접 만들어 운영합니다. 2022년 비전공에서 시작했습니다.">

<img src="sheets/01-stack.svg" width="100%" alt="표준 구성도와 부품표. 언어 Java 17, 21, 25. 프레임워크 Spring Boot 3, 4. 보안과 인증 Spring Security, Keycloak, OAuth2. 영속성 JPA, QueryDSL, Flyway. 구조 Spring Modulith, ElastiCORE DSL. 배치 Spring Batch, Quartz. 데이터베이스 PostgreSQL, MySQL. 캐시와 락 Redis, Redisson. 메시징 Kafka. 테스트 JUnit 5, Testcontainers, Playwright. 배포와 관측 Docker, Caddy, AWS, Prometheus. 화면 React, Vue 3, TypeScript.">

## 운영 중인 서비스

<img src="sheets/02-eduedit.svg" width="100%" alt="EduEdit 구성도. 직원용 PC 웹, 모바일 웹, 운영자 웹이 AWS EC2의 Caddy를 거쳐 Spring Boot 4.1 API 서버로 들어가고, API 서버는 PostgreSQL과 Keycloak에 연결됩니다. 상태 운영 중, 주소 eduedit.kr, 저장소 비공개.">

[eduedit.kr](https://eduedit.kr)에서 운영하고 있습니다. 저장소는 비공개입니다.

- 학원마다 데이터를 PostgreSQL Row-Level Security로 나눠, 한 데이터베이스에서 여러 학원을 다룹니다.
- 직원용 PC 웹, 학부모 리포트를 보는 모바일 웹, 플랫폼 운영 웹을 따로 만들었습니다.
- 백엔드 테스트가 OpenAPI 3.1 명세를 만들고, 화면의 API 클라이언트는 orval로 생성합니다. 화면은 Playwright로 점검합니다.

<br>

<img src="sheets/03-ssaemmadang.svg" width="100%" alt="쌤마당 구성도. YAML 모델에서 Java API 코드와 TypeScript 클라이언트를 생성합니다. React Router 7 웹이 Caddy를 거쳐 Spring Boot 4 API와 PostgreSQL에 연결되고, 카카오와 네이버 로그인을 씁니다. 상태 운영 중, 주소 ssaemmadang.com, 저장소 비공개.">

[ssaemmadang.com](https://ssaemmadang.com)에서 운영하고 있습니다. 저장소는 비공개입니다.

- 엔티티, 권한, 상태 이동을 YAML 모델에 먼저 적고, ElastiCORE로 Java API와 TypeScript 클라이언트를 함께 생성합니다.
- 공개 게시판만 서버에서 그려 검색에 노출하고, 회원 전용 글은 자격이 확인된 브라우저에서만 불러옵니다.
- 카카오, 네이버 로그인과 쿠키 세션을 쓰려고 화면과 API를 같은 출처로 묶었습니다.

## 만들고 있는 것

<img src="sheets/04-realestate.svg" width="100%" alt="부동산 실거래가 추적 구성도. Quartz 스케줄이 Spring Batch 수집 잡을 실행해 PostgreSQL에 저장하고, 변동을 감지해 알림을 보냅니다. Vue 3 웹은 Spring Boot API를 통해 데이터를 봅니다. 상태 개발 중, 저장소 비공개.">

아직 배포 전입니다. 저장소는 비공개입니다.

- 관심 지역, 단지, 조건을 등록해 두면 신규 실거래와 가격 변동을 알려 줍니다.
- 실거래 수집은 Quartz 스케줄로 Spring Batch 잡을 돌려 처리합니다.
- 화면에서 데이터베이스까지 한 기능이 관통하는 최소 뼈대를 먼저 만들고, 그 위에 기능을 단계적으로 얹고 있습니다.

<br>

<img src="sheets/05-auto-trading.svg" width="100%" alt="오토 트레이딩 구성도. 데스크톱 앱 안에서 React 콘솔 화면과 Spring Boot 4.1 API 서버가 같은 출처로 통신하고, API 서버가 토스증권 Open API를 호출합니다. 상태 개발 중, 저장소 비공개.">

내 컴퓨터에서 쓰는 개인용 앱이라 공개 주소는 없습니다. 저장소는 비공개입니다.

- 토스증권 Open API 토큰을 발급받아 캐시하고, 계좌와 보유 종목 조회를 화면용 REST로 제공합니다.
- 비밀번호는 PBKDF2 해시로 저장하고, HttpOnly, SameSite=Strict 세션 쿠키와 연속 실패 잠금을 둡니다.
- 백엔드가 화면 빌드를 직접 서빙하도록 해서 데스크톱 앱 하나로 묶었습니다.

## 지난 작업

<img src="sheets/06-ecommerce.svg" width="100%" alt="항해 플러스 이커머스 구성도. Spring Boot API 서버가 MySQL, Redis, Kafka와 연결되고, 통합 테스트에서는 Testcontainers로 이들을 띄웁니다. 상태 보관, 저장소 공개.">

항해 플러스 백엔드 과정에서 만든 과제입니다. 소스: [K-CHANHO/hanghae99_2](https://github.com/K-CHANHO/hanghae99_2)

- 쿠폰 발급, 주문 재고, 잔액 충전에서 생기는 동시성 문제를 낙관적 락, 비관적 락, Redisson 분산 락으로 다뤘습니다.
- Redis 락으로 처리하던 쿠폰 발급의 한계를 분석하고, Kafka 기반 구조로 바꾸는 설계를 문서로 남겼습니다.
- 캐시 전략과 쿼리 분석 보고서를 함께 정리했습니다.

<a href="https://hhpluscertificateofcompletion.oopy.io/"><img src="https://static.spartacodingclub.kr/hanghae99/plus/completion/badge_brown.svg" alt="항해 플러스 수료증"></a>

<br>

<img src="sheets/07-filmo.svg" width="100%" alt="감상회(Filmo) 구성도. Spring Boot 3 API 서버가 MySQL, Redis, AWS S3, TMDB API와 연결됩니다. 상태 보관, 저장소 공개.">

영화 감상문 SNS '감상회'의 백엔드입니다. 소스: [K-CHANHO/Filmo](https://github.com/K-CHANHO/Filmo)

- TMDB로 영화를 검색해 감상문을 쓰고, 태그, 댓글, 좋아요, 북마크를 남길 수 있습니다.
- 팔로우, 알림, 차단, 신고 같은 SNS 기능을 만들었습니다.
- 조회수는 Redis에 모았다가 스케줄러로 데이터베이스에 반영합니다.

<br>

그 밖에 이런 것들도 만들었습니다.

| 작업 | 내용 | 저장소 |
| --- | --- | --- |
| 문서 분석기 | Spring AI와 OpenAI로 문서를 읽고 요약하는 서비스 (Apache Tika) | 비공개 |
| E-StoreManager | 온라인 스토어 관리 플랫폼, Spring Security와 JWT | [보기](https://github.com/K-CHANHO/E-StoreManager) |
| 풍선 | 비전공자 다섯 명이 만든 첫 팀 프로젝트, 산책 커뮤니티 (2022.12) | [보기](https://github.com/K-CHANHO/BalloonProject) |

## 연락

- 메일: [cksgh1565@gmail.com](mailto:cksgh1565@gmail.com)
- 블로그: [chano-s-blog.tistory.com](https://chano-s-blog.tistory.com)
- LinkedIn: [linkedin.com/in/chanos0901](https://www.linkedin.com/in/chanos0901)

<sub>이 페이지의 도면은 <a href="tools/build_sheets.py">tools/build_sheets.py</a>로 만듭니다.</sub>
