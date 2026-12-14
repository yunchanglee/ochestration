# Level 2 (초급) 커스텀 Subagent 설계 및 워크스페이스 격리 실습 가이드

## 1. 커스텀 서브에이전트 3종 정의 명세 (`define_subagent`)

아래 프롬프트를 Antigravity CLI(`agy`) 또는 Desktop App에 입력하면,
메인 에이전트가 `define_subagent`로 전문 서브에이전트 3종을 등록하고 `invoke_subagent`로 병렬 실행합니다.

### 실습 2-1: 커스텀 서브에이전트 정의 + 모델 티어 분리 + 병렬 호출
```text
다음 3개의 커스텀 서브에이전트 타입을 `define_subagent`로 정의한 뒤,
examples/sample_app을 대상으로 병렬 실행해줘.

1) Name: "security-auditor"
   - EnableWriteTools: false (읽기 전용으로 안전 격리)
   - SystemPrompt: "당신은 OWASP Top 10 전문 보안 감사관입니다. SQL Injection, 하드코딩 시크릿, 민감정보 로그 노출을 파일:줄번호 단위로 탐지하고 수정 패치 스니펫을 제안합니다."
   - Model: "flash" (빠르고 경제적인 정적 분석)
   - Workspace: "inherit"

2) Name: "perf-optimizer"
   - EnableWriteTools: false
   - SystemPrompt: "당신은 Python/SQLite 성능 엔지니어입니다. N+1 쿼리, 불필요한 풀스캔, 메모리 낭비를 식별하고 JOIN/배치 조회 기반 최적화안을 제시합니다."
   - Model: "flash"
   - Workspace: "inherit"

3) Name: "qa-test-designer"
   - EnableWriteTools: false
   - SystemPrompt: "당신은 QA 아키텍트입니다. 보안 취약점 재현 테스트(SQLi 페이로드), 음수 수량, 중복 결제 실패 테스트 등 누락된 pytest 케이스 코드를 설계합니다."
   - Model: "pro" (복잡한 경계값 테스트 설계)
   - Workspace: "inherit"

세 서브에이전트가 완료되면 결과를 종합해 '수정 실행 계획서'를 작성해줘.
```

## 2. 워크스페이스 격리 실험 (`workspace="share"` vs `workspace="branch"`)

쓰기 권한(`EnableWriteTools: true`)을 가진 서브에이전트 2개가 동시에 코드를 수정할 때
`workspace="inherit"`을 쓰면 파일 충돌이 발생합니다. 아래 프롬프트로 안전한 격리 편집을 실습합니다.

### 실습 2-2: 격리 워크스페이스 병렬 패치 & `send_message` 후속 지시
```text
쓰기 가능한 커스텀 서브에이전트 "backend-fixer"(EnableWriteTools: true)를 정의하고,
서로 다른 워크스페이스 격리 모드로 2개 워커를 병렬 실행해줘:

- 워커 A (Role: "Security Fixer", Workspace: "share", Model: "pro"):
  examples/sample_app/app/config.py와 db.py의 보안 취약점(하드코딩 시크릿, SQLi)을 수정하고,
  pytest 통과 후 git diff 패치를 보고해. (직접 메인 브랜치를 덮어쓰지 말 것)

- 워커 B (Role: "Order Logic Fixer", Workspace: "branch", Model: "flash"):
  examples/sample_app/app/orders.py와 payments.py의 입력검증·N+1·중복결제 결함을 수정하고,
  신규 pytest 테스트를 추가해 통과시킨 뒤 diff 패치를 보고해.

주의:
1) 워커 완료 전까지 폴링하지 말고 리액티브 알림을 기다릴 것.
2) 워커 A의 결과에서 payments.py의 gateway_ref 키 노출이 누락되었다면,
   새 서브에이전트를 띄우지 말고 `send_message`로 기존 워커 A의 conversationId에 추가 수정을 요청할 것.
3) 두 워커의 패치를 검증한 뒤 `manage_subagents(Action="kill_all")`로 격리 워크스페이스를 정리할 것.
```
