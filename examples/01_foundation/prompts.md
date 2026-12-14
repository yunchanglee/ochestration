# Level 1 (기초) 따라하기 실습 프롬프트 모음

## 실습 1-1: 단일 에이전트 탐색 + 테스트 실행 (Sandbox 체험)
```text
examples/sample_app 디렉토리의 구조를 파악하고,
PYTHONPATH=examples/sample_app pytest -q examples/sample_app/tests 명령을 실행해
현재 테스트 통과 여부와 각 모듈의 역할을 표로 정리해줘.
```

## 실습 1-2: Rules + Skill 점진적 공개(Progressive Disclosure) 확인
```text
examples/01_foundation/GEMINI.md 규칙과
examples/01_foundation/.agents/skills/orderflow-audit/SKILL.md 절차를 따라
examples/sample_app 전체에 대한 배포 전 코드 감사 리포트를 작성해줘.
(파일은 수정하지 말고 분석 리포트만 출력해.)
```

## 실습 1-3: 내장 `research` 서브에이전트로 컨텍스트 격리 위임
```text
메인 컨텍스트를 깔끔하게 유지하기 위해, `research` 서브에이전트 2개를 병렬로 실행해줘:
- 서브에이전트 1 (Role: "Security Researcher"): examples/sample_app/app/에서 보안 취약점(SQLi, 시크릿 노출)만 찾아 파일:줄번호와 함께 요약
- 서브에이전트 2 (Role: "Business Logic Researcher"): 주문/결제 도메인 로직의 경계값·성능(N+1)·멱등성 결함만 찾아 요약
두 서브에이전트의 결과가 돌아오면 하나의 우선순위 표로 통합해줘.
```
