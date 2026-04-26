# MacMiniBot Retrieval MVP

맥미니봇용 blocked-site retrieval escalation wrapper입니다.

## 목표
- 기본 검색은 기존 도구를 유지
- 막힌 페이지/차단된 페이지/특수 소스만 escalation
- vendor로 들여온 insane-search 원본은 reference snapshot으로 보존
- 실제 실행은 맥미니봇 전용 hard-fetch MVP가 담당

## 포함 파일
- `install_check.py` : 의존성 진단만 수행
- `run_insane_fetch.py` : hard-fetch runner 진입점
- `hard_fetch_engine.py` : 실제 fetch 복구 체인 MVP
- `fetch_methods.py` : 개별 fetch method 구현
- `block_detector.py` : soft-block 감지
- `url_variants.py` : URL 변형 생성
- `result_normalizer.py` : 결과 축약/정규화
- `smoke_tests.py` : 기본 스모크 테스트
- `WRAPPER_SPEC.md` : 정책 경계 문서

## 기본 원칙
- auto-install 기본 비활성
- 전용 vendor 경로 사용
- hard timeout 적용
- soft block 감지
- raw HTML/JSON을 agent에 직접 주입하지 않음
- Playwright와 고급 identity spoofing은 1차 MVP에서 제외
- vendor snapshot은 reference/spec 용도로만 유지
