# Part 4. [초급] 커스텀 서브에이전트 설계, 워크스페이스 격리 및 비동기 메시징

> **학습 목표 (Level 2 · Beginner)**
> - `define_subagent`로 최소 권한 원칙이 적용된 전문 서브에이전트 타입을 설계하고 동적으로 등록합니다.
> - `invoke_subagent`의 **워크스페이스 격리 3모드(`inherit` / `share` / `branch`)** 차이를 정확히 이해하고 병렬 편집 충돌을 방지합니다.
> - `send_message`로 기존 서브에이전트 세션을 재사용하고, `manage_subagents`로 격리 리소스를 안전하게 정리하는 수명주기를 체득합니다.

---

## 1. 왜 커스텀 서브에이전트와 워크스페이스 격리가 필요한가?

Level 1에서 사용한 내장 `research` / `self` 서브에이전트만으로는 실무에서 두 가지 한계에 부딪힙니다.

1. **전문 페르소나 및 권한 경계의 부재**: 보안 감사관에게 불필요한 파일 쓰기 권한을 주면 분석 도중 임의로 코드를 건드릴 위험이 있고, 반대로 구현 워커에게 매번 장황한 보안·성능 지침을 반복 입력하면 비효율적입니다.
2. **병렬 코드 편집 시 파일 경합(Race Condition)**: 두 개의 쓰기 가능한 서브에이전트가 동일한 워크스페이스(`inherit`)에서 `app/orders.py`나 `tests/test_orders.py`를 동시에 수정하면 서로의 변경을 덮어쓰고 테스트가 깨집니다.

Antigravity는 이를 **`define_subagent` (역할·권한 캡슐화)** + **`Workspace` 격리 3모드** + **비동기 리액티브 메시징(`send_message`)**의 조합으로 해결합니다.

![그림 4-1: 커스텀 서브에이전트, 워크스페이스 격리 모드 및 비동기 메시징 시퀀스](../assets/images/09_level2_subagent_workspace.png)

*도판 해설: 상단은 `inherit`, `share`, `branch` 세 가지 워크스페이스 격리 모드의 동작과 주의사항을 비교하고, 하단은 Parent Agent가 `define_subagent`로 3개 전문 에이전트를 등록한 뒤 병렬 `invoke_subagent` 호출, Reactive Wakeup 수신, `send_message`를 통한 기존 세션 재지시, 최종 패치 통합 및 `kill_all` 정리까지의 전체 시퀀스를 보여줍니다.*

---

## 2. `define_subagent` & `invoke_subagent` 핵심 스펙

### 2.1 `define_subagent` 설계 파라미터

| 파라미터 | 타입 | 설계 가이드 및 최소 권한 원칙 |
| :--- | :--- | :--- |
| `Name` | `string` (필수) | 역할이 드러나는 고유 소문자 ID (예: `security-auditor`, `perf-optimizer`, `backend-fixer`) |
| `Description` | `string` (필수) | 이 에이전트를 언제 호출해야 하는지 명확한 트리거 조건 기술 |
| `SystemPrompt` | `string` (필수) | 전문 도메인 지식, 금지 사항, 출력 포맷(JSON/마크다운 표/git diff)을 구체적으로 명시 |
| `EnableWriteTools` | `boolean` | **기본 `false` 권장**. 파일 수정·명령 실행이 필요한 구현/패치 에이전트에만 `true` 부여 |
| `EnableMCPTools` | `boolean` | 외부 DB·Notion·Google Workspace 연동이 필요한 경우에만 `true` |
| `EnableSubagentTools` | `boolean` | 계층적 위임(서브에이전트가 다시 하위 에이전트 생성)이 꼭 필요한 경우에만 `true` |

### 2.2 `invoke_subagent` 호출 파라미터

| 파라미터 | 선택값 / 설명 | 실무 선택 기준 |
| :--- | :--- | :--- |
| `TypeName` | `research`, `self`, 또는 `define_subagent`로 등록한 이름 | 정의한 전문 타입 지정 |
| `Role` | 2~5단어 직무 라벨 (예: `"Security Fixer"`) | 형제 서브에이전트들을 UI/로그에서 명확히 구분 |
| `Model` | `inherit`(기본), `flash_lite`, `flash`, `pro` | 정적 스캔·분류는 `flash`, 복잡한 아키텍처/보안 패치는 `pro`로 비용·품질 균형 |
| `Workspace` | `inherit`(기본), `share`, `branch` | 아래 격리 모드 비교표 참조 |

---

## 3. 워크스페이스 격리 3모드 완벽 비교

| 모드 | 내부 메커니즘 | 생성 속도 / 디스크 비용 | 병렬 쓰기 안전성 | 종료(`kill`) 시 동작 | 최적 활용 시나리오 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`inherit`** | 부모의 작업 디렉토리를 그대로 공유 | 즉시 / 0 | **위험** (동시 쓰기 시 충돌) | 부모 디렉토리 유지 | 읽기 전용 감사·탐색, 단일 순차 작업 |
| **`share`** | 부모 Git 저장소 스토리지를 공유하는 독립 작업 사본 | 빠름 / 낮음 | **안전** (격리된 워킹 트리) | **격리 폴더 자동 삭제** | 다중 기능/버그 병렬 수정 (**쓰기 워커 권장 기본값**) |
| **`branch`** | 부모 워크스페이스의 완전 독립 클론 생성 | 보통 / 높음 | **완전 안전** (완전 분리) | **클론 폴더 자동 삭제** | 의존성 교체, 파괴적 리팩터링, 대규모 구조 실험 |

> [!WARNING]
> **격리 워크스페이스 데이터 유실 주의!**
> `manage_subagents(Action="kill")` 또는 `kill_all`을 호출하면 해당 서브에이전트의 `share` / `branch` 워크스페이스가 **영구 삭제**됩니다(로그와 아티팩트만 보존). 반드시 서브에이전트가 보고한 `git diff` 패치나 브랜치 커밋을 부모 워크스페이스에 **먼저 통합·검증한 뒤** `kill`을 호출하십시오.

---

## 4. 비동기 메시징(`send_message`)과 수명주기 관리

Antigravity의 서브에이전트 통신은 **이벤트 기반 비동기 모델(Reactive Wakeup)**로 동작합니다.

1. **폴링 금지(No Polling)**: `invoke_subagent`를 호출하면 백그라운드에서 실행되며, 완료 또는 차단(Blocked) 시 시스템이 자동으로 부모 에이전트를 깨워 메시지를 전달합니다. 루프를 돌며 `manage_subagents(Action="list")`를 반복 호출하지 마십시오.
2. **기존 세션 재사용(`send_message`)**: 이미 실행했던 워커에게 추가 수정이나 누락 확인을 요청할 때 **새 서브에이전트를 띄우지 마십시오**. 반환받은 `conversationId`로 `send_message(Recipient=convId, Message=...)`를 보내면 워커가 기존 파일 컨텍스트와 작업 상태를 그대로 유지한 채 즉시 후속 작업을 수행합니다.
3. **명시적 정리(`manage_subagents`)**: 모든 작업이 통합 완료되면 `manage_subagents(Action="list")`로 활성 워커를 확인하고 `kill` 또는 `kill_all`로 정리합니다.

---

## 5. [따라하기 실습] 커스텀 전문 감사팀 구성 및 격리 병렬 패치

실습 명세 전문은 `examples/02_beginner/subagent_specs.md`에 저장되어 있습니다.

### 실습 2-1: 3대 전문 감사 서브에이전트 정의 & 모델 티어 분리 병렬 실행

Antigravity CLI(`agy`)에 아래 프롬프트를 입력합니다.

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

**확인 포인트:**
* 3개의 `define_subagent` 호출 후 3개의 `invoke_subagent`가 병렬로 실행됩니다.
* 읽기 전용(`EnableWriteTools: false`)이므로 `Workspace: "inherit"`로 안전하고 즉시 실행됩니다.
* `security-auditor`·`perf-optimizer`는 `flash` 티어로 빠르게 스캔하고, 정교한 테스트 설계가 필요한 `qa-test-designer`만 `pro` 티어를 사용해 비용과 품질을 동시에 최적화합니다.

---

### 실습 2-2: `share` / `branch` 격리 병렬 패치 & `send_message` 후속 지시

이제 쓰기 권한을 가진 워커 2명을 **서로 다른 격리 워크스페이스**에 투입해 동시 패치를 진행하고, `send_message`로 기존 세션을 재사용하는 흐름을 실습합니다.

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

**예상 실행 흐름 검증 체크리스트:**
1. 워커 A(`share`)와 워커 B(`branch`)가 각자의 격리 사본에서 동시에 `pytest`를 통과시키며 서로의 파일 편집에 전혀 간섭하지 않습니다.
2. 부모 에이전트가 워커 A의 `conversationId`를 기억해 `send_message`로 추가 보안 패치를 지시합니다(새 컨텍스트를 다시 읽지 않아 빠르고 정확함).
3. 두 패치를 메인 워크스페이스에 통합해 전체 `pytest` 통과를 확인한 뒤에만 `kill_all`을 호출합니다.

---

## 6. 초급 단계 핵심 점검표 (Level 2 → Level 3 전환 신호)

다음과 같은 상황이 반복된다면 이제 **Level 3 (`run_workflow` Dynamic Workflow)**로 올라갈 시점입니다.
* 서브에이전트를 수동으로 10~50개 파일마다 일일이 호출해야 하는 **대규모 Fan-out**이 필요할 때
* 서브에이전트 출력이 자유 텍스트여서 파싱이 흔들리고, **엄격한 JSON Schema 검증**이 필요할 때
* "리뷰 → 수정 → `pytest` 실행 → 통과할 때까지 최대 3회 반복" 같은 **결정론적 루프 제어**가 필요할 때
