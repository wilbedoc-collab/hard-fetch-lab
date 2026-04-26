# Wrapper Spec

## 역할 분리
- vendor/insane-search: 원본 엔진
- macminibot_retrieval: 호출 정책, timeout, cleanup, 결과 축약

## 현재 확인된 전제
현재 vendor snapshot은 실행 엔진이라기보다 skill/reference bundle에 가깝다.
따라서 실제 실행은 맥미니봇 native hard-fetch MVP가 담당하고, vendor는 reference snapshot으로 보존한다.

## Aggressive hard-fetch 책임
1. 의존성 진단
2. direct HTTP fetch
3. URL variants fan-out (.json, /feed, /rss, mobile where safe)
4. curl_cffi real path
5. Jina reader fallback
6. domain-aware helper routing (GitHub / YouTube / Naver / Medium)
7. first-200 stop 금지, 더 usable한 결과 후보 비교
8. hard timeout
9. soft block 감지
10. AUTH_OR_ACCESS_REQUIRED 엄격 판정 유지
11. method trace 표준화
12. 결과 normalization

## 1차 MVP 비포함
- 정교한 circuit breaker
- 도메인별 장기 cooldown 저장
- 고급 confidence scoring
- 자동 업데이트

## 실패 코드
- OK
- PARTIAL_OK
- AUTH_OR_ACCESS_REQUIRED
- SOFT_BLOCK_DETECTED
- TIMEOUT
- LOW_QUALITY_OR_EMPTY_CONTENT
- ENV_NOT_READY
- METHOD_DEPENDENCY_MISSING
- ENGINE_ERROR
