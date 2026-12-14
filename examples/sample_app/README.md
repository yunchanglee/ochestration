# OrderFlow API (Antigravity Orchestration 실습용 샘플 프로젝트)

본 프로젝트는 기초(Level 1) → 초급(Level 2) → 중급(Level 3) → 고급(Level 4) 실습을 관통하는 공통 Python 백엔드 코드베이스입니다.

## 포함된 의도적 결함 목록 (실습 타깃)

| 코드 | 파일 | 결함 유형 | 설명 |
| :--- | :--- | :--- | :--- |
| `SEC-001` | `app/config.py` | P0 보안 | JWT 시크릿, 결제 게이트웨이 API 키, 관리자 토큰 하드코딩 |
| `SEC-002` | `app/db.py` | P0 보안 | `find_orders_by_user()` 내 문자열 포매팅 기반 SQL Injection |
| `BUG-001` | `app/orders.py` | P1 정합성 | `quantity <= 0` 또는 `unit_price < 0` 입력 경계값 검증 누락 |
| `PERF-001` | `app/orders.py` | P1 성능 | `list_orders_with_users()` 내 주문 건수만큼 사용자 테이블 반복 조회(N+1) |
| `BUG-002` | `app/payments.py` | P0 정합성 | 이미 `PAID` 상태인 주문 중복 결제 허용, 금액 불일치 검증 및 멱등성 키 누락 |
| `SEC-003` | `app/payments.py` | P1 보안 | `gateway_ref` 생성 시 `PAYMENT_GATEWAY_API_KEY` 앞 12자리 그대로 노출 |

## 테스트 실행

```bash
PYTHONPATH=examples/sample_app pytest -v examples/sample_app/tests
```
