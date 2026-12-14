# Part 3. [기초] Antigravity 오케스트레이션 입문: 단일 에이전트 제어와 기본 서브에이전트

> **학습 목표 (Level 1 · Foundation)**
> - Antigravity의 **4단계 오케스트레이션 스펙트럼**을 이해하고 작업 복잡도에 맞는 적정 레벨을 선택합니다.
> - **Rules(`GEMINI.md`)**, **Skills(`SKILL.md`)**, **MCP**, **Terminal Sandbox**를 통해 단일 에이전트를 정밀 제어합니다.
> - 내장 서브에이전트(`research`, `self`)로 **컨텍스트 오염 없이** 코드베이스를 병렬 탐색하는 실습을 완료합니다.

---

## 1. Antigravity 오케스트레이션 4단계 스펙트럼

Antigravity는 모든 작업에 무거운 멀티에이전트를 강제하지 않습니다. 문제의 규모와 반복성에 따라 4단계로 자연스럽게 확장할 수 있도록 설계되어 있습니다.

![그림 3-1: Antigravity 오케스트레이션 4단계 스펙트럼 및 아키텍처 선택 가이드](../assets/images/07_antigravity_4tier_decision.png)

*도판 해설: Level 1(단일 에이전트 + 기본 위임)에서 Level 4(Swarm + SDK 거버넌스)까지의 도구 체인과 하단의 3단계 의사결정 플로우차트를 보여줍니다. 과잉 설계를 피하고 병목이 발생할 때 다음 단계로 승격하는 것이 핵심입니다.*

### Antigravity 4대 실행 표면(Surfaces)

| 표면(Surface) | 실행 방식 | 주요 강점 | 추천 단계 |
| :--- | :--- | :--- | :--- |
| **Antigravity CLI (`agy`)** | 터미널 TUI (`agy` 실행, `/help`, `/swarm`) | 초고속 키보드 중심 워크플로, 원격 SSH·리눅스 서버 친화적 | Level 1 ~ 4 전 과정 |
| **Antigravity IDE** | VS Code 기반 AI-first 에디터 | Tab/Supercomplete, Inline Command(`Ctrl+I`), Visual Diff 오버레이 | Level 1 ~ 2 일상 개발 |
| **Antigravity 2.0 App** | 독립 데스크톱 앱 (Electron) | 다중 프로젝트 관리, Auxiliary Pane(Subagents·Tasks·Artifacts 실시간 시각화), Scheduled Tasks | Level 2 ~ 4 모니터링 |
| **Antigravity Python SDK** | `pip install google-antigravity` | CI/CD·백엔드 서비스 임베딩, `thoughts`/`tool_calls` 프로그래밍적 제어 | Level 4 자동화 플랫폼 |

---

## 2. 단일 에이전트 제어 아키텍처와 컨텍스트 위생

멀티에이전트 오케스트레이션을 잘 하려면 먼저 **단일 에이전트의 컨텍스트와 권한을 완벽히 통제**할 수 있어야 합니다.

![그림 3-2: 기초 단계 단일 에이전트 제어, 커스터마이징 계층 및 기본 Subagent 위임](../assets/images/08_level1_foundation_arch.png)

*도판 해설: ① 커스터마이징 주입 계층(Rules/Skills/MCP/Sandbox)이 점진적 공개(Progressive Disclosure) 원칙으로 메인 컨텍스트에 주입되고, ② 메인 세션은 계획-실행-검증 루프를 수행하며, ③ 광범위한 탐색 작업은 읽기 전용 `research` 서브에이전트로 격리해 요약 결과만 돌려받는 전체 구조를 보여줍니다.*

### 2.1 커스터마이징 5대 구성요소 & 로딩 우선순위

| 유형 | 위치 / 파일명 | 적용 방식 | 용도 |
| :--- | :--- | :--- | :--- |
| **Rules** | `GEMINI.md`, `AGENTS.md`, `.agents/rules/*.md` | 상시 또는 조건부 계층 로딩 (CWD → Git 루트) | 코딩 컨벤션, 보안 금기, 검증 명령 강제 |
| **Skills** | `.agents/skills/<name>/SKILL.md` | **점진적 공개(On-Demand)**: 이름·설명만 주입 후 필요 시 본문 로딩 | 반복되는 다단계 절차(감사, 배포, 문서화) |
| **Plugins** | `.agents/plugins/<name>/plugin.json` | 번들 패키징 | 관련 Skills·Rules·MCP 설정을 팀 단위로 배포 |
| **Hooks** | `.agents/hooks.json` | 라이프사이클 이벤트(`PreToolUse`, `PostToolUse` 등) | 위험 명령 차단, 자동 린트·테스트 강제 |
| **MCP Servers** | `mcp_config.json` | 외부 도구 서버 연결 | DB, Google Workspace, Jira, 사내 API 연동 |

**컨텍스트 예산(Context Budget) 필수 숙지 수치:**
* **규칙 파일당 상한**: `24 KB` (`24,000` bytes). 초과 시 줄 경계에서 자동 절단됩니다.
* **상시 규칙 총 예산**: `20,000` 토큰(`defaultRulesBudget`). 예산을 초과하는 규칙은 본문 인라인 대신 파일 경로 포인터로 강등되어 필요할 때 읽게 됩니다.
* **중복 제거(Deduplication)**: 상위·하위 디렉토리나 플러그인에서 동일 파일이 중복 탐색되어도 한 턴에 한 번만 주입됩니다.

### 2.2 Terminal Sandbox 보안 모델

Antigravity의 `run_command`는 기본적으로 **Standard Sandbox Mode(`BypassSandbox: false`)**에서 실행됩니다.
* **허용**: 현재 워크스페이스 읽기/쓰기, `/tmp`, 표준 시스템 바이너리 실행 → 사용자 승인 없이 자동 실행 가능
* **차단**: 외부 네트워크 접근, 워크스페이스 외부 임의 파일 접근 → 필요한 단일 명령에만 `BypassSandbox: true`를 분리 적용(명령 체인 전체에 권한 상승 금지)

### 2.3 내장 서브에이전트 3종

| `TypeName` | 도구 권한 | 핵심 용도 |
| :--- | :--- | :--- |
| **`research`** | 읽기 전용 (파일 탐색, 검색, 웹 검색; 쓰기 불가, 네트워크 제한) | 수십 개 파일의 광범위한 코드베이스 조사, 보안/구조 분석 후 핵심 요약 반환 |
| **`self`** | 부모 에이전트와 동일한 전체 도구·시스템 프롬프트 상속 | 메인 컨텍스트와 분리된 독립 세션에서 복잡한 구현·검증 작업 위임 |
| **`image-generator`** | 이미지 생성·편집 특화 (Nano Banana) | 아키텍처 비주얼, UI 시안, 다이어그램 일러스트 생성 후 파일 경로 반환 |

---

## 3. [따라하기 실습] OrderFlow 코드베이스 탐색 및 기본 위임

이번 교육의 기초→초급→중급→고급 전 과정은 워크스페이스에 준비된 실제 Python 백엔드 프로젝트 **`examples/sample_app/` (OrderFlow API)**를 공통 대상으로 진행합니다.

### 사전 준비: 실습 프로젝트 구조 및 초기 테스트 확인

터미널에서 현재 워크스페이스 루트(`/home/andrew/workspaces/agents_test/ochestration`)로 이동해 초기 테스트가 정상 실행되는지 확인합니다.

```bash
# 1. 실습 프로젝트 구조 확인
ls -R examples/sample_app

# 2. 초기 단위 테스트 실행 (3개 기본 테스트 통과 확인)
PYTHONPATH=examples/sample_app pytest -v examples/sample_app/tests
```

**예상 출력:**
```text
examples/sample_app/tests/test_orders.py::test_create_order_calculates_tax PASSED [ 33%]
examples/sample_app/tests/test_orders.py::test_charge_order_marks_paid PASSED     [ 66%]
examples/sample_app/tests/test_orders.py::test_list_orders_with_users PASSED      [100%]
============================== 3 passed in 0.01s ===============================
```

> [!NOTE]
> 기본 테스트 3개는 모두 통과하지만, `examples/sample_app/app/` 내부에는 **6가지 의도적인 실무 결함**(하드코딩 시크릿, SQL Injection, 음수 수량 검증 누락, N+1 쿼리, 중복 결제 허용, 게이트웨이 키 일부 노출)이 숨겨져 있습니다. 단계별 실습을 거치며 오케스트레이션으로 이를 체계적으로 탐지·수정·확장합니다.

---

### 실습 1-1: 단일 에이전트 탐색 + Sandbox 테스트 실행

`agy` CLI(또는 Antigravity App)를 실행하고 아래 프롬프트(`examples/01_foundation/prompts.md` 수록)를 입력합니다.

```text
examples/sample_app 디렉토리의 구조를 파악하고,
PYTHONPATH=examples/sample_app pytest -q examples/sample_app/tests 명령을 실행해
현재 테스트 통과 여부와 각 모듈의 역할을 표로 정리해줘.
```

**확인 포인트:**
1. 에이전트가 `run_command`를 샌드박스 모드(승인 프롬프트 없이)로 자동 실행하는지 확인합니다.
2. `config.py`, `db.py`, `orders.py`, `payments.py`, `api.py` 5개 모듈의 책임이 표로 정확히 정리되는지 확인합니다.

---

### 실습 1-2: Rules(`GEMINI.md`) + Skill(`SKILL.md`) 점진적 공개 실습

`examples/01_foundation/` 폴더에는 이미 다음 2개 커스터마이징 파일이 준비되어 있습니다.
* **`examples/01_foundation/GEMINI.md`**: SQL 파라미터 바인딩 강제, 시크릿 하드코딩 금지, 주문/결제 도메인 불변식, 테스트 검증 규칙 정의
* **`examples/01_foundation/.agents/skills/orderflow-audit/SKILL.md`**: 격리 탐색 → 4대 영역 점검(SEC/BUG/PERF/TEST) → P0/P1/P2 심각도 분류 → pytest 결과 첨부라는 4단계 표준 감사 절차 정의

아래 프롬프트를 입력해 규칙과 스킬에 따른 정형화된 감사 리포트를 생성합니다.

```text
examples/01_foundation/GEMINI.md 규칙과
examples/01_foundation/.agents/skills/orderflow-audit/SKILL.md 절차를 따라
examples/sample_app 전체에 대한 배포 전 코드 감사 리포트를 작성해줘.
(파일은 수정하지 말고 분석 리포트만 출력해.)
```

**기대 결과:** 에이전트가 `SKILL.md`를 읽은 뒤 6개 의도적 결함을 `P0`(SQL Injection, 하드코딩 시크릿, 중복 결제)와 `P1`(음수 수량, N+1 쿼리, 게이트웨이 키 노출)으로 분류하고 정확한 `파일:줄번호` 근거를 제시합니다.

---

### 실습 1-3: 내장 `research` 서브에이전트 2개 병렬 위임 (컨텍스트 격리)

이제 단일 세션에서 모든 파일을 직접 읽는 대신, **읽기 전용 `research` 서브에이전트 2개**를 병렬로 실행해 메인 컨텍스트를 보호하는 패턴을 실습합니다.

```text
메인 컨텍스트를 깔끔하게 유지하기 위해, `research` 서브에이전트 2개를 병렬로 실행해줘:
- 서브에이전트 1 (Role: "Security Researcher"): examples/sample_app/app/에서 보안 취약점(SQLi, 시크릿 노출)만 찾아 파일:줄번호와 함께 요약
- 서브에이전트 2 (Role: "Business Logic Researcher"): 주문/결제 도메인 로직의 경계값·성능(N+1)·멱등성 결함만 찾아 요약
두 서브에이전트의 결과가 돌아오면 하나의 우선순위 표로 통합해줘.
```

**내부 동작 관찰 포인트:**
* 메인 에이전트가 `invoke_subagent(TypeName="research", Role="Security Researcher", ...)`와 `invoke_subagent(TypeName="research", Role="Business Logic Researcher", ...)`를 **동일 턴에 병렬 호출**합니다.
* 각 서브에이전트는 독립 `conversationId`를 부여받아 백그라운드에서 실행되며, 메인 에이전트는 폴링 없이 **Reactive Wakeup**으로 두 결과를 수신한 뒤 최종 표를 합성합니다.

---

## 4. 자주 하는 실수와 트러블슈팅 (Level 1)

* **실수 1: `GEMINI.md`에 모든 절차를 장황하게 작성해 24KB 초과**
  * **해결**: 상시 준수해야 할 불변 규칙만 `GEMINI.md`에 간결하게 두고, 특정 상황에서만 쓰는 긴 절차서(감사, 배포, 마이그레이션)는 반드시 `.agents/skills/<name>/SKILL.md`로 분리해 **점진적 공개**를 활용하십시오.
* **실수 2: 파일 1~2개만 읽으면 되는 단순 질문에 `research` 서브에이전트 남용**
  * **해결**: 대상 파일 경로를 이미 알고 있고 분량이 작다면 메인 에이전트가 `read_file`로 직접 읽는 것이 훨씬 빠르고 토큰도 절약됩니다. `research`는 **광범위 탐색·다중 파일 조사**에 사용하십시오.
* **실수 3: 서브에이전트 결과에 "파일 경로와 줄 번호" 반환 형식을 명시하지 않음**
  * **해결**: 서브에이전트는 메인 대화를 보지 못하므로 프롬프트에 항상 **"무엇을 어떤 형식으로 반환할지(예: `파일:줄번호`, 심각도, 핵심 코드 스니펫)"**를 명시해야 합니다.
