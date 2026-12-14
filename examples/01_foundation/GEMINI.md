---
description: OrderFlow 백엔드 서비스 코딩·보안·테스트 프로젝트 규칙
---

# OrderFlow 프로젝트 규칙 (`GEMINI.md`)

## 1. 보안 필수 규칙
- 모든 SQL 쿼리는 반드시 파라미터 바인딩(`?`)을 사용하며 문자열 포매팅(`f"..."`, `%`, `+`)을 금지합니다.
- API 키, JWT 시크릿, 토큰은 소스 코드에 하드코딩하지 않고 `os.getenv()`로 주입합니다.
- 로그 및 외부 응답 필드(`gateway_ref` 등)에 시크릿의 일부라도 포함하지 않습니다.

## 2. 도메인 불변식 (Business Invariants)
- 주문 수량(`quantity`)은 `1` 이상의 정수, 단가(`unit_price`)는 `0` 이상의 정수여야 합니다.
- 이미 `PAID` 상태인 주문은 중복 결제할 수 없으며, 결제 요청 금액은 주문의 `total_amount`와 일치해야 합니다.

## 3. 검증 규칙
- 코드 수정 후 반드시 `PYTHONPATH=examples/sample_app pytest -q examples/sample_app/tests`를 실행해 회귀 테스트 통과를 확인합니다.
- 광범위한 코드베이스 탐색이 필요할 때는 메인 컨텍스트를 오염시키지 말고 `research` 서브에이전트에 위임합니다.
