---
name: orderflow-audit
description: OrderFlow 백엔드 코드베이스의 보안 취약점, 성능 병목(N+1), 도메인 검증 누락을 표준 4단계 절차로 점검하고 우선순위 보고서를 작성하는 스킬.
---

# OrderFlow 표준 코드 감사 스킬 (`orderflow-audit`)

## 적용 조건
사용자가 OrderFlow 서비스의 코드 품질 점검, 보안 감사, 배포 전 체크리스트 수행을 요청할 때 활성화합니다.

## 표준 실행 절차
1. **격리 탐색**: `research` 서브에이전트를 호출해 `examples/sample_app/app/` 내 모든 Python 파일의 구조와 데이터 흐름을 요약받습니다.
2. **4대 영역 점검**:
   - **보안(SEC)**: SQL Injection, 하드코딩 시크릿, 민감정보 로그 노출
   - **정합성(BUG)**: 입력 경계값(0/음수), 상태 전이(중복 결제), 금액 불일치
   - **성능(PERF)**: 반복문 내 DB 쿼리(N+1), 불필요한 전체 테이블 스캔
   - **테스트(TEST)**: 실패/예외 경로 테스트 누락 여부
3. **심각도 분류**: 각 발견 사항을 `P0 (즉시 차단)` / `P1 (배포 전 수정)` / `P2 (개선 권장)`으로 등급화하고 `파일경로:줄번호` 근거를 명시합니다.
4. **기존 테스트 실행**: `PYTHONPATH=examples/sample_app pytest -q examples/sample_app/tests` 결과를 리포트 하단에 첨부합니다.
