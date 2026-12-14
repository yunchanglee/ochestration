# Google Antigravity Orchestration 실전 교육과정 통합 교재

| 항목 | 내용 |
| :--- | :--- |
| **교육 대상** | 현업 소프트웨어 개발자 · AI 엔지니어 |
| **핵심 환경** | Antigravity CLI (`agy`) · IDE · Antigravity 2.0 App · Python SDK |
| **커리큘럼 구성** | Part 1(개념·발전사) · Part 2(타사 현황) · Part 3(기초) · Part 4(초급) · Part 5(중급) · Part 6(고급) |
| **포함 시각 자료** | 총 12종 고해상도 아키텍처 도식 및 개념 인포그래픽 (`assets/images/`) |
| **실습 코드베이스** | `examples/sample_app/` (OrderFlow API) + 단계별 실행 가능 예제 (`01_foundation` ~ `04_advanced`) |
| **작성 기준일** | 2026-12-14 |

---

## 전체 목차

1. **Part 1. AI 에이전트 오케스트레이션의 개념 및 발전 단계**
   - 오케스트레이션의 정의와 단일 에이전트의 4대 한계
   - 1세대~5세대 오케스트레이션 발전 로드맵
   - 핵심 디자인 패턴 6종과 Antigravity 매핑
2. **Part 2. 각 모델별(타사) 및 오픈소스 오케스트레이션 현황**
   - 2026년 글로벌 오케스트레이션 생태계 포지셔닝
   - Google · Anthropic · OpenAI · Microsoft/GitHub · Cursor · LangGraph/CrewAI 심층 비교
   - MCP(수직) vs A2A(수평) 표준 프로토콜 및 도입 전략
3. **Part 3. [기초] 단일 에이전트 제어와 기본 서브에이전트 입문**
   - Antigravity 4단계 스펙트럼 및 4대 표면(CLI/IDE/App/SDK)
   - Rules · Skills · MCP · Sandbox 및 컨텍스트 예산
   - 따라하기 실습 1-1 ~ 1-3 (`research` 병렬 위임)
4. **Part 4. [초급] 커스텀 서브에이전트와 워크스페이스 격리**
   - `define_subagent` / `invoke_subagent` 최소 권한 설계
   - `inherit` / `share` / `branch` 격리 3모드 및 `send_message` 비동기 협업
   - 따라하기 실습 2-1 ~ 2-2 (격리 병렬 패치 & 세션 재사용)
5. **Part 5. [중급] Dynamic Workflow (`run_workflow`) 프로그래밍적 오케스트레이션**
   - `phase`, `agent`, `parallel`, `pipeline`, `trajectory()`, `call_tool()` 레퍼런스
   - Schema-First 계약 및 Stateless vs Stateful 멀티턴 루프
   - 따라하기 실습 3-1 ~ 3-3 (Fan-out 코드리뷰, Evaluator-Optimizer 루프, Trajectory 디버깅)
6. **Part 6. [고급] Swarm 협업, Python SDK 및 프로덕션 거버넌스**
   - `/swarm` 공유 보드, Sharding(`tasks`), 무중단 모델 전환, `swarm_monitor`
   - Antigravity Python SDK(`google-antigravity`) CI/CD 임베딩
   - Lifecycle Hooks(`hooks.json`) 보안 게이트 및 모델 티어 비용 최적화
   - 따라하기 실습 4-1 ~ 4-3
7. **부록. 실습 프로젝트 파일 인덱스 및 빠른 검증 명령**

---

## Part 1. AI 에이전트 오케스트레이션의 개념 및 발전 단계

> **학습 목표**
> - 단일 LLM 호출의 구조적 한계와 **에이전트 오케스트레이션(Agent Orchestration)**의 본질을 이해합니다.
> - 1세대 단일 프롬프트부터 5세대 자율 협업 Swarm까지 **5단계 발전 과정**과 각 단계의 기술적 돌파구를 파악합니다.
> - 프로덕션 엔지니어링에서 검증된 **6대 오케스트레이션 디자인 패턴**과 Antigravity 기능 매핑을 습득합니다.

---

### 1. 오케스트레이션이란 무엇인가?

소프트웨어 엔지니어링에서 **AI 에이전트 오케스트레이션(Agent Orchestration)**은 단순히 LLM을 여러 번 호출하는 기법이 아닙니다. 복잡한 엔지니어링 목표를 달성하기 위해 **다수의 추론 단계, 외부 도구(파일·터미널·DB·API), 격리된 컨텍스트 창, 작업 공간(Workspace), 그리고 전문화된 에이전트들의 실행 흐름·상태·권한·비용을 체계적으로 조율(Coordinate)하는 시스템 아키텍처**입니다.

단일 에이전트만으로 규모 있는 실무 작업(예: 수십 개 파일의 보안 감사, 대규모 리팩터링, 다중 모듈 신규 기능 개발)을 처리하려 할 때, 개발자는 필연적으로 다음 **4가지 구조적 한계**에 직면합니다.

| 한계 유형 | 현상 및 원인 | 오케스트레이션의 해결 메커니즘 |
| :--- | :--- | :--- |
| **컨텍스트 오염 (Context Bloat)** | 파일 탐색, 방대한 터미널 로그, 테스트 출력이 하나의 컨텍스트 창에 누적되며 주의력 분산(Lost-in-the-Middle)과 환각 증가 | **컨텍스트 격리(Context Isolation)**: 하위 작업을 별도 서브에이전트/워커에 위임하고 핵심 요약 또는 구조화된 JSON만 반환 |
| **직렬 실행 병목 (Serial Bottleneck)** | 파일 20개를 하나씩 읽고 리뷰하면 지연 시간(Latency)이 선형 증가 | **병렬 팬아웃(Fan-out/Fan-in)**: 독립된 모듈·관점을 `parallel()` 또는 다중 워커로 동시 실행 |
| **역할 혼재 및 권한 과다 (Role Dilution)** | 하나의 프롬프트에 보안·성능·구현·테스트 지침을 모두 넣으면 지시 이행률 급락, 읽기 전용 작업에도 쓰기 권한 노출 | **역할 분화 & 최소 권한**: 전문 System Prompt, 도구 제한(`EnableWriteTools: false`), 워크스페이스 격리(`branch`/`share`) |
| **비결정성 및 검증 부재 (Non-determinism)** | LLM의 자유 형식 응답이 다음 단계 파싱 오류를 일으키거나 검증 없이 완료 선언 | **결정론적 제어 & 게이트**: Python 코드 기반 DAG(`run_workflow`), JSON Schema 강제(`finish`), `pytest`·Hooks 검증 게이트 |

> [!IMPORTANT]
> **컨텍스트 경제학(Context Economics)의 핵심 원칙**
> 고성능 에이전트 시스템 설계의 본질은 "모델에게 얼마나 많은 정보를 넣는가"가 아니라, **"각 추론 단위가 지금 결정에 필요한 최소·최적의 정보만 보도록 컨텍스트를 어떻게 격리하고 압축하는가"**에 달려 있습니다.

---

### 2. 오케스트레이션 5단계 발전사

AI 애플리케이션 아키텍처는 2022년 말 생성형 AI의 대중화 이후 불과 4년 만에 **단발성 텍스트 생성기 → 고정 파이프라인 → 단일 도구 에이전트 → 계층형 멀티에이전트 → 자율 협업 Swarm OS**로 급격히 진화했습니다.

![그림 1-1: AI 오케스트레이션 5단계 발전 시각 로드맵](assets/images/01_orchestration_evolution_visual.png)

*도판 해설: 1단계 단일 프롬프트(Prompt)에서 출발해 순차 체인(Chain), 외부 도구를 결합한 단일 에이전트(Agent), 중앙 오케스트레이터가 전문 워커로 분배하는 계층형 멀티에이전트(Multi-Agent), 그리고 공유 보드 중심으로 피어 간 자율 협업하는 Swarm까지 아키텍처의 복잡도와 자율성이 단계적으로 확장되는 진화 경로를 보여줍니다.*

![그림 1-2: AI 에이전트 오케스트레이션 5단계 발전 상세 비교표](assets/images/04_evolution_5stages_table.png)

*도판 해설: 각 세대별 제어 구조, 핵심 기술, 구조적 한계, 대표 플랫폼을 비교한 로드맵입니다. 하단 진화 축이 보여주듯, 발전 방향은 ① 자율성 증가(고정 코드 → 동적 계획), ② 컨텍스트 경제학(단일 창 → 격리/압축), ③ 병렬 처리 및 거버넌스(직렬 → 멀티 워크스페이스·Hooks)라는 세 축으로 수렴합니다.*

#### 세대별 심층 분석

##### 1세대: 단일 프롬프트 (Stateless Prompting, 2022 ~ 2023 초)
* **구조**: `User Prompt → LLM → Text Response`
* **특징**: Few-shot 예시, Chain-of-Thought(CoT), 역할 부여 등 **프롬프트 엔지니어링**에 모든 품질을 의존했습니다.
* **한계**: 외부 시스템(파일, DB, 터미널)과 상호작용할 수 없고, 모델의 학습 시점 이후 지식을 알지 못하며, 생성 결과가 실제로 컴파일·실행되는지 스스로 확인할 수 없었습니다.

##### 2세대: 체인 & RAG 파이프라인 (Deterministic Pipelines, 2023 중 ~ 2024 초)
* **구조**: `Query → Vector Search(RAG) → Prompt Template → LLM #1 → Parser → LLM #2`
* **특징**: 초기 LangChain(LCEL), LlamaIndex 등이 대중화되며, 개발자가 Python 코드로 고정된 순서의 체인(Chain)과 외부 문서 검색(RAG)을 연결했습니다.
* **한계**: 실행 경로가 코드에 하드코딩되어 있어, 중간 단계에서 예상치 못한 오류나 누락된 정보가 발견되어도 스스로 추가 검색이나 우회 전략을 세우지 못했습니다.

##### 3세대: 단일 도구-실행 에이전트 (Single Tool-Using Agent, 2024 ~ 2025 초)
* **구조**: **ReAct (Reason + Act + Observe) 루프** — 모델이 스스로 도구를 선택·호출하고, 실행 결과(컴파일 에러, 테스트 로그)를 관찰한 뒤 다음 행동을 동적으로 결정합니다.
* **핵심 돌파구**: Function Calling의 고도화와 **MCP(Model Context Protocol)** 표준화로 에이전트가 코드베이스 편집, 터미널 실행, 브라우저 조작, DB 질의를 자율 수행하게 되었습니다.
* **한계**: 작업이 20~30턴 이상 길어지면 컨텍스트 창이 로그로 가득 차 성능이 급격히 저하되고, 파일 탐색·구현·보안 리뷰를 한 세션에서 직렬 처리하다 보니 속도와 품질이 모두 한계에 부딪혔습니다.

##### 4세대: 계층형 멀티에이전트 오케스트레이션 (Hierarchical Multi-Agent & Code Workflows, 2025 ~ 2026)
* **구조**: 중앙 오케스트레이터(또는 Python 워크플로 엔진)가 작업을 분해하고, 격리된 컨텍스트와 전용 도구·워크스페이스를 가진 다수의 서브에이전트/워커에게 병렬 위임한 뒤 결과를 구조화하여 통합합니다.
* **핵심 돌파구**:
  1. **컨텍스트 격리**: 5만 토큰의 탐색 로그를 서브에이전트 안에 가두고 500토큰 요약만 상위로 전달
  2. **워크스페이스 격리**: Git Worktree/Clone 기반 병렬 편집(`workspace="share"` / `"branch"`)으로 파일 충돌 원천 방지
  3. **코드-에이전트 하이브리드**: `run_workflow`나 LangGraph처럼 제어 흐름(루프, 병렬, 조건 분기, 스키마 검증)은 결정론적 코드가 담당하고, 추론·생성만 LLM에 맡김

##### 5세대: 자율 협업 Swarm & 엔터프라이즈 거버넌스 (Autonomous Swarm & OS, 2026 ~ 현재)
* **구조**: 엄격한 부모-자식 트리를 넘어, **공유 메시지 보드(Shared Board)** 위에서 코디네이터, 샤딩된 병렬 워커, 검증자(Verifier), 교착 감시자(Monitor)가 장시간 비동기 협업합니다.
* **핵심 돌파구**:
  1. **이종 모델 믹싱(Heterogeneous Model Tiering)**: 아키텍처 지휘는 고추론 모델(`pro`), 대량 실행은 고속 모델(`flash`), 모니터링·분류는 초경량 모델(`flash_lite`)로 자동 배분
  2. **프로토콜 표준화**: 수직 도구 연결(**MCP**)과 수평 에이전트 간 협업(**A2A, Agent2Agent**)의 이중 표준 확립
  3. **운영 거버넌스**: `hooks.json` 라이프사이클 훅, 터미널 샌드박스, 권한 정책, SDK 기반 CI/CD 내재화

---

### 3. 오케스트레이션 6대 핵심 디자인 패턴

복잡한 멀티에이전트 시스템도 분해해 보면 대부분 6가지 기본 디자인 패턴의 조합으로 귀결됩니다. 각 패턴은 **예측 가능성(제어성)**과 **적응력(자율성)** 사이의 고유한 트레이드오프를 가집니다.

![그림 1-3: 에이전트 오케스트레이션 6대 핵심 디자인 패턴과 Antigravity 매핑](assets/images/05_orchestration_6patterns.png)

*도판 해설: 순차 체이닝(결정론적)에서 공유 보드 Swarm(고자율 협업)까지 6가지 핵심 패턴의 데이터 흐름과 각각의 Antigravity 구현 매핑을 정리한 아키텍처 도식입니다.*

#### 패턴별 상세 비교 및 적용 가이드

| 패턴 | 핵심 동작 방식 | 언제 사용하는가? | 주의할 안티패턴 | Antigravity 구현 수단 |
| :--- | :--- | :--- | :--- | :--- |
| **1. 순차 체이닝 (Chaining)** | 단계 A 출력 → 검증 → 단계 B 입력으로 순차 전달 | 단계 간 의존성이 명확할 때 (설계 → 구현 → 테스트 → 문서화) | 단순한 작업을 과도하게 쪼개 지연 시간만 증가시키는 경우 | `run_workflow`의 `pipeline()`, `phase()` |
| **2. 의도 라우팅 (Routing)** | 분류기가 요청 난이도·도메인을 판별해 전문 에이전트/모델로 분기 | 보안/성능/문서 등 도메인별 프롬프트와 모델 티어가 크게 다를 때 | 라우터 설명이 모호해 잘못된 전문 에이전트로 오분류되는 경우 | `define_subagent` + `model` 티어 라우팅 |
| **3. 병렬 팬아웃 (Parallelization)** | 입력을 독립 단위(파일·모듈·관점)로 분할해 동시 실행 후 집계 | N개 파일 코드리뷰, 보안·성능·QA 다관점 감사 | 쓰기 워커들을 `inherit` 워크스페이스에 동시 투입해 파일 덮어쓰기 발생 | `parallel(items, fn)`, 다중 `invoke_subagent` |
| **4. 오케스트레이터-워커** | 중앙 LLM이 런타임에 하위 작업 목록을 동적 생성해 워커에 분배 | 사전에 수정할 파일 수나 하위 작업 개수를 예측할 수 없을 때 | 오케스트레이터가 워커에게 충분한 컨텍스트 없이 모호한 지시를 전달 | Discover `agent` → `parallel()` / Subagent 위임 |
| **5. 평가자-최적화기 루프** | 생성자(Fixer)와 평가자(Reviewer/pytest)가 통과 기준까지 반복 개선 | 엄격한 품질 게이트(보안 취약점 0건, 단위 테스트 100% 통과)가 필요할 때 | 최대 반복 횟수(`MAX_ATTEMPTS`) 없이 무한 루프·토큰 폭주 유발 | Stateful `reviewer = agent()` + `call_tool` 테스트 게이트 |
| **6. 공유 보드 Swarm** | 공개 보드에서 `@mention`과 상태 머신으로 다수 에이전트가 장기 협업 | 대규모 멀티-모듈 기능 동시 개발, 인터페이스 협의가 필요한 복합 프로젝트 | 병합 전 `kill` 호출로 격리 워크스페이스 변경 사항 유실 | `/swarm`, `tasks` 샤딩, `workspace="share"`, `swarm_monitor` |

---

### 4. 핵심 요약: 오케스트레이션 설계 3대 황금 원칙

1. **과잉 설계 금지(Start Simple)**: 단일 에이전트 + 잘 작성된 `GEMINI.md`(Rules)와 `SKILL.md`(Skills)로 해결되는 문제에 굳이 Swarm을 투입하지 마십시오. 컨텍스트 오염, 반복 팬아웃, 병렬 충돌이라는 **명확한 병목이 관측될 때** 단계적으로 오케스트레이션 레벨을 올립니다.
2. **제어 흐름은 코드로, 추론은 모델로**: 반복문, 조건 분기, 병렬 집계, 스키마 검증, 테스트 실행 게이트는 결정론적인 Python 코드(`run_workflow`, `hooks.json`)에 맡기고, LLM은 코드 이해·설계·패치 생성이라는 본연의 추론에 집중시킵니다.
3. **관측 가능성과 안전 경계 내재화**: 에이전트가 늘어날수록 오류 전파와 토큰 비용이 기하급수적으로 커집니다. 최소 권한(`EnableWriteTools: false`), 터미널 샌드박스, 워크스페이스 격리(`share`/`branch`), 최대 재시도 제한을 설계 초기부터 강제하십시오.


---

## Part 2. 각 모델별(타사) 및 오픈소스 오케스트레이션 현황

> **학습 목표**
> - 2026년 기준 주요 AI 모델사(Google, Anthropic, OpenAI, Microsoft/GitHub, Cursor)와 대표 오픈소스 프레임워크(LangGraph, CrewAI)의 오케스트레이션 전략을 비교 분석합니다.
> - **MCP**와 **A2A(Agent2Agent)** 두 산업 표준 프로토콜이 생태계에서 차지하는 역할을 이해합니다.
> - 조직과 프로젝트 성격에 따라 **Google Antigravity**와 타 솔루션을 어떻게 포지셔닝·선택할지 명확한 기준을 수립합니다.

---

### 1. 2026년 글로벌 오케스트레이션 생태계 지형도

2025~2026년을 기점으로 AI 오케스트레이션 시장은 두 가지 거대한 흐름으로 재편되었습니다.

1. **모델사 네이티브 오케스트레이션 플랫폼의 부상**: 과거에는 LLM API 위에 서드파티 프레임워크(LangChain 등)를 얹어 멀티에이전트를 직접 조립해야 했습니다. 이제는 Google(Antigravity/ADK), Anthropic(Claude Code/Agent Teams/Agent SDK), OpenAI(Codex/Agents SDK) 등 주요 모델사가 **자사 모델의 추론·도구 호출·장기 컨텍스트 특성에 최적화된 네이티브 오케스트레이션 런타임**을 직접 제공합니다.
2. **프레임워크의 통합과 프로덕션 성숙화**: 실험적 멀티에이전트 데모 시대가 끝나고, Microsoft는 AutoGen과 Semantic Kernel을 **Microsoft Agent Framework(GA)**로 통합했으며, LangGraph와 CrewAI(Flows) 역시 **결정론적 상태 관리·체크포인트·감사 로깅(HITL)** 중심으로 수렴했습니다.

![그림 2-1: 모델사별 · 프레임워크별 AI 오케스트레이션 생태계 현황 (2026)](assets/images/06_competitor_landscape.png)

*도판 해설: 가로축은 단일 세션/경량 위임에서 대규모 멀티에이전트·상태 그래프 규모로의 확장을, 세로축은 명시적 코드 제어에서 자율 계획·P2P 협업으로의 이동을 나타냅니다. Google Antigravity는 Subagent·Python 워크플로(`run_workflow`)·`/swarm`·Python SDK를 아우르며 우상단 핵심 영역과 코드 제어 영역을 폭넓게 포괄합니다.*

---

### 2. 주요 모델사별 오케스트레이션 현황 심층 분석

#### 2.1 Google: Antigravity + ADK + A2A 풀스택 생태계

Google은 **개발자 플랫폼(Antigravity)**, **멀티언어 에이전트 런타임(ADK)**, **에이전트 간 통신 표준(A2A)**을 3층으로 결합한 가장 입체적인 오케스트레이션 스택을 구축했습니다.

![그림 2-2: Google Antigravity 멀티-서피스 및 오케스트레이션 플랫폼 조감도](assets/images/02_antigravity_platform_visual.png)

*도판 해설: Antigravity는 단일 터미널 도구에 머물지 않고 CLI(`agy`), AI-first IDE, 독립 Desktop App(Antigravity 2.0), 그리고 Python SDK(`google-antigravity`)라는 4개 표면(Surface)을 하나의 코어 런타임으로 통합하며, 그 아래 Subagents · Dynamic Workflows · Swarm 3대 오케스트레이션 기둥을 제공합니다.*

* **Google Antigravity (개발자·엔지니어링 오케스트레이션 계층)**:
  * **4단계 통합 스펙트럼**: 단일 에이전트(Rules/Skills/MCP) → 커스텀 Subagents(`define_subagent`/`invoke_subagent` + `inherit`/`share`/`branch` 격리) → 코드 기반 Dynamic Workflows(`run_workflow` Python 스크립트 + JSON Schema 강제) → 공유 보드 `/swarm`(Sharding, 모델 믹싱, `swarm_monitor`)까지 단일 플랫폼에서 매끄럽게 확장됩니다.
  * **Antigravity Python SDK (`google-antigravity`)**: 컴파일된 런타임 바이너리를 내장한 비동기 SDK로 `Agent`, `LocalAgentConfig`, `CapabilitiesConfig`, `response.thoughts`/`tool_calls` 실시간 스트리밍을 제공해 CI/CD나 사내 서비스에 직접 임베딩할 수 있습니다.
* **Google ADK (Agent Development Kit)**:
  * Python뿐 아니라 **Go, TypeScript, Java, Kotlin**까지 지원하는 다언어 프로덕션 에이전트 프레임워크입니다. 양방향 오디오/비디오 스트리밍, 콜백, 상태 관리, MCP·A2A 네이티브 연동을 제공합니다.
* **A2A (Agent2Agent Protocol)**:
  * Google이 제안하고 Agentic AI Foundation(AAIF) 산하 오픈 표준으로 이관된 프로토콜입니다. HTTP/JSON-RPC/SSE 기반으로 서로 다른 언어·벤더·프레임워크로 제작된 에이전트들이 내부 메모리나 소스코드를 노출하지 않고(Opaque Execution) 서로 탐색·작업 위임·협업할 수 있게 합니다.

---

#### 2.2 Anthropic: Claude Code · Subagents · Agent Teams · Agent SDK

Anthropic은 **컨텍스트 격리(Context Hygiene)**와 **개발자 터미널 워크플로**를 중심으로 매우 정교한 계층형 오케스트레이션을 구축했습니다.

* **Subagents (Hub-and-Spoke 컨텍스트 격리)**:
  * `.claude/agents/` 또는 `~/.claude/agents/`에 YAML Frontmatter가 포함된 Markdown 파일로 커스텀 서브에이전트를 선언합니다(모델 Haiku/Sonnet/Opus 지정, 허용 도구 제한, 시스템 프롬프트 정의).
  * 부모 세션에서 대량 탐색·보안 스캔 등을 위임하면 서브에이전트가 독립 컨텍스트에서 실행 후 **압축된 요약만** 상위로 반환합니다.
* **Agent Teams (Peer-to-Peer 협업 세션)**:
  * `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` 기반으로, 단순 부모-자식 위임을 넘어 리드(Team Lead)와 다수의 독립 Claude Code 인스턴스(Teammates)가 **공유 태스크 리스트(Shared Task List)**와 직접 피어 메시징을 통해 병렬 협업합니다(예: 프론트엔드 팀원과 백엔드 팀원이 인터페이스를 직접 조율).
* **Claude Agent SDK (`claude-agent-sdk` / `@anthropic-ai/claude-agent-sdk`)**:
  * `query()` 인터페이스, `PreToolUse`/`PostToolUse` 훅, 헤드리스 모드(`-p`, JSON 출력)를 통해 GitHub Actions 등 CI/CD 파이프라인에 자동 PR 리뷰·보안 감사 에이전트를 내장할 수 있습니다.
* **트레이드오프**: Markdown 선언형 UX가 매우 직관적이지만, Python 코드로 복잡한 Fan-out/Fan-in DAG나 JSON Schema 강제 검증을 내장 실행하는 점에서는 Antigravity의 `run_workflow` 대비 별도 SDK 스크립팅 의존도가 높습니다.

---

#### 2.3 OpenAI: Agents SDK (Handoffs / Agents-as-Tools) & Codex

OpenAI는 무거운 추상화를 배제하고 **단순하고 투명한 Python/TypeScript 코드 프리미티브**로 멀티에이전트 오케스트레이션을 구현하는 철학을 취합니다.

* **핵심 2대 오케스트레이션 패턴**:
  1. **Handoffs (제어권 완전 이양)**: Triage(분류) 에이전트가 요청을 평가한 뒤 `transfer_to_refund_agent` 같은 자동 생성 도구를 통해 대화 소유권을 전문 에이전트에게 완전히 넘깁니다. 고객 응대·상담 라우팅처럼 전문가가 직접 대화를 이어가야 할 때 최적입니다.
  2. **Agents as Tools (`agent.asTool()`)**: 중앙 매니저 에이전트가 대화 소유권을 유지한 채 하위 전문 에이전트들을 함수 도구처럼 호출하여 결과를 종합합니다.
* **Codex CLI & Cloud Coding Agent**:
  * 격리된 클라우드 샌드박스 또는 로컬 CLI에서 저장소 분석, 패치 작성, 테스트 실행을 비동기 수행합니다.
* **강점 및 한계**: Guardrails, 내장 **Tracing 대시보드**가 뛰어나 디버깅과 감사에 강점이 있으나, Antigravity의 `workspace="share"`/`"branch"` 로컬 다중 워크스페이스 격리나 공유 보드 Swarm 같은 대규모 병렬 코드 협업 프리미티브는 상대적으로 별도 인프라 구성이 필요합니다.

---

#### 2.4 Microsoft & GitHub: Microsoft Agent Framework (GA) & Copilot Coding Agent

* **Microsoft Agent Framework (AutoGen + Semantic Kernel 통합 GA)**:
  * 기존 연구·대화형 멀티에이전트의 대명사였던 **AutoGen**은 공식적으로 유지보수 모드(Maintenance Mode)로 전환되었고(커뮤니티 포크 AG2는 별도 유지), Microsoft는 엔터프라이즈 플러그인 프레임워크였던 **Semantic Kernel**과 AutoGen을 하나로 통합한 **Microsoft Agent Framework**를 GA 출시했습니다.
  * 동적 LLM 대화 협업과 결정론적 그래프 기반 비즈니스 워크플로를 단일 프레임워크로 통합하며, MCP 및 A2A 표준을 네이티브 지원합니다.
* **GitHub Copilot Coding Agent**:
  * GitHub Issue를 Copilot 에이전트에 할당하면 GitHub Actions 기반 클라우드 환경에서 백그라운드로 코드를 수정하고 테스트를 돌린 뒤 Draft PR을 생성하는 **이슈-투-PR(Issue-to-PR) 비동기 오케스트레이션**에 특화되어 있습니다.

---

#### 2.5 Cursor: Background Agents & IDE 밀착형 병렬 워커

* **Cursor Background Agents**:
  * IDE 내부의 즉각적인 편집(Tab, Composer)을 넘어, 클라우드/원격 환경에서 다수의 백그라운드 에이전트를 동시에 띄워 대규모 리팩터링, 테스트 보강, 버그 수정을 비동기 처리하고 개발자가 Diff를 검토해 병합하는 워크플로를 제공합니다.
* **포지셔닝**: 개발자 개인의 IDE 생산성 극대화에 강점이 있으나, 프로그래밍 가능한 워크플로 엔진(`run_workflow`)이나 커스텀 SDK 기반 사내 파이프라인 통합 측면에서는 플랫폼 성격이 다릅니다.

---

#### 2.6 오픈소스 진영: LangGraph & CrewAI

* **LangGraph (결정론적 상태 그래프의 표준)**:
  * 노드(Node), 조건부 엣지(Conditional Edge), 명시적 상태 스키마(State), 영속 체크포인터(Checkpointer)를 기반으로 장기 실행·장애 복구·Human-in-the-Loop(HITL) 승인 흐름이 필수인 엔터프라이즈 백엔드 워크플로에서 사실상 표준으로 자리 잡았습니다.
* **CrewAI (역할 기반 Crews + 이벤트 드리븐 Flows)**:
  * Agent-Task-Crew라는 직관적인 조직도 모델로 빠른 프로토타이핑에 강하며, `@start`, `@listen`, `@router` 데코레이터 기반의 **Flows**를 도입해 결정론적 제어 흐름까지 보강했습니다.

---

### 3. 종합 기술 비교 매트릭스 (10개 핵심 기준)

| 비교 항목 | Google Antigravity | Anthropic Claude Code / SDK | OpenAI Agents SDK / Codex | MS Agent Framework / Copilot | LangGraph / CrewAI |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **핵심 철학** | 4계층 통합 스펙트럼 (CLI·IDE·App·SDK) | 컨텍스트 격리 + 터미널 에이전트 팀 | 단순 프리미티브 (Handoff & Tool) | 엔터프라이즈 통합 + GitHub PR 자동화 | 벤더 중립 그래프·역할 오케스트레이션 |
| **서브에이전트 위임** | 내장(`research`/`self`) + 동적 `define_subagent` | `.claude/agents/*.md` 선언형 Subagents | `agent.asTool()` / `handoff()` | Agent 컴포넌트 위임 | 서브그래프 / Crew 태스크 위임 |
| **코드 기반 워크플로** | **내장 `run_workflow` (Python async + Schema)** | Agent SDK(`query()`) 별도 스크립트 | Python/TS SDK 직접 구현 | 그래프 워크플로 엔진 내장 | **LangGraph DAG / CrewAI Flows** |
| **P2P / Swarm 협업** | **네이티브 `/swarm` (공유보드·Sharding·Monitor)** | Agent Teams (공유 태스크·P2P 메시징) | 별도 구현 필요 | 그룹챗 오케스트레이션 패턴 | 계층형/합의형 멀티에이전트 구성 |
| **병렬 코드 편집 격리** | **`inherit` / `share` / `branch` 네이티브 3모드** | Git Worktree 옵션 지원 | 클라우드 샌드박스 격리 | GitHub Actions 러너 격리 | 직접 파일시스템/컨테이너 격리 구현 |
| **모델 티어 믹싱** | **`flash_lite` / `flash` / `pro` 즉시 지정 + 무중단 전환** | Haiku / Sonnet / Opus 지정 | 모델별 Agent 인스턴스 지정 | Azure/OpenAI 다중 모델 라우팅 | **완전 멀티벤더 (Gemini·Claude·GPT 혼합)** |
| **구조화 출력 검증** | **`finish` 도구 JSON Schema 강제 검증** | Structured Outputs / SDK 파싱 | Pydantic 출력 타입 검증 | 타입 기반 응답 파서 | Pydantic / TypedDict State |
| **라이프사이클 거버넌스** | **`hooks.json` 6대 이벤트 + Sandbox + 권한 정책** | `PreToolUse`/`PostToolUse` 훅 | Input/Output Guardrails | 미들웨어 & 엔터프라이즈 RBAC | Interrupt/Checkpointer HITL |
| **표준 프로토콜 지원** | **MCP + A2A(ADK 연동)** | MCP 네이티브 | MCP 지원 | **MCP + A2A 네이티브** | MCP 어댑터 + A2A 연동 확산 |
| **최적 활용 시나리오** | SW 개발 전주기(탐색→리뷰→병렬개발→CI SDK) | 고품질 터미널 코딩 및 팀 병렬 리팩터링 | 고객상담 라우팅·경량 멀티에이전트 앱 | .NET/Azure 엔터프라이즈·GitHub 이슈 자동화 | 멀티 LLM 기반 복잡한 장기 업무 백엔드 |

---

### 4. 상호운용성 2대 표준: MCP와 A2A의 관계

현대 오케스트레이션 아키텍처를 이해할 때 **MCP**와 **A2A**를 경쟁 기술로 오해하기 쉽지만, 둘은 완전히 **직교(Orthogonal)하는 상호보완적 표준**입니다.

```text
[수평 계층: A2A (Agent2Agent Protocol)]
  Antigravity / ADK 에이전트  ◀═══ JSON-RPC / SSE ═══▶  외부 벤더·사내 Go/Java 에이전트
              │                                                     │
              ▼ [수직 계층: MCP (Model Context Protocol)]            ▼ [수직 계층: MCP]
   로컬 파일 · Git · Oracle DB · Google Workspace         사내 ERP · Jira · 모니터링 DB
```

* **MCP (Model Context Protocol — 수직 확장)**: 단일 에이전트가 외부 데이터 소스, API, 데이터베이스, 사내 도구와 표준화된 인터페이스로 연결되도록 정의합니다. (*"에이전트가 무엇을 다룰 수 있는가?"*)
* **A2A (Agent2Agent Protocol — 수평 협업)**: 서로 다른 팀·언어·프레임워크로 구축된 독립 에이전트들이 Agent Card로 역량을 탐색하고, 장기 실행 태스크(Task)와 아티팩트를 주고받으며 협업하도록 정의합니다. (*"에이전트가 누구와 협력할 수 있는가?"*)

---

### 5. 조직별 도입 의사결정 가이드

1. **개발팀의 일상 코딩부터 대규모 병렬 기능 개발, 정형화된 자동 리뷰 워크플로, CI SDK 통합까지 하나의 일관된 플랫폼으로 표준화하고 싶다면** → **Google Antigravity**가 단일 세션 → Subagent → `run_workflow` → `/swarm` → Python SDK의 4계층을 끊김 없이 제공합니다.
2. **멀티 벤더 모델(예: Gemini + Claude + GPT)을 하나의 백엔드 SaaS 서비스 내부 상태 머신으로 묶어 수일~수주간 체크포인트 영속화가 필요하다면** → **LangGraph** 또는 **Google ADK + A2A** 조합을 권장합니다.
3. **GitHub Issue 기반의 비동기 PR 생성 자동화가 최우선이라면** → **GitHub Copilot Coding Agent** 또는 **Antigravity SDK + GitHub Actions** 파이프라인을 결합하십시오.


---

## Part 3. [기초] Antigravity 오케스트레이션 입문: 단일 에이전트 제어와 기본 서브에이전트

> **학습 목표 (Level 1 · Foundation)**
> - Antigravity의 **4단계 오케스트레이션 스펙트럼**을 이해하고 작업 복잡도에 맞는 적정 레벨을 선택합니다.
> - **Rules(`GEMINI.md`)**, **Skills(`SKILL.md`)**, **MCP**, **Terminal Sandbox**를 통해 단일 에이전트를 정밀 제어합니다.
> - 내장 서브에이전트(`research`, `self`)로 **컨텍스트 오염 없이** 코드베이스를 병렬 탐색하는 실습을 완료합니다.

---

### 1. Antigravity 오케스트레이션 4단계 스펙트럼

Antigravity는 모든 작업에 무거운 멀티에이전트를 강제하지 않습니다. 문제의 규모와 반복성에 따라 4단계로 자연스럽게 확장할 수 있도록 설계되어 있습니다.

![그림 3-1: Antigravity 오케스트레이션 4단계 스펙트럼 및 아키텍처 선택 가이드](assets/images/07_antigravity_4tier_decision.png)

*도판 해설: Level 1(단일 에이전트 + 기본 위임)에서 Level 4(Swarm + SDK 거버넌스)까지의 도구 체인과 하단의 3단계 의사결정 플로우차트를 보여줍니다. 과잉 설계를 피하고 병목이 발생할 때 다음 단계로 승격하는 것이 핵심입니다.*

#### Antigravity 4대 실행 표면(Surfaces)

| 표면(Surface) | 실행 방식 | 주요 강점 | 추천 단계 |
| :--- | :--- | :--- | :--- |
| **Antigravity CLI (`agy`)** | 터미널 TUI (`agy` 실행, `/help`, `/swarm`) | 초고속 키보드 중심 워크플로, 원격 SSH·리눅스 서버 친화적 | Level 1 ~ 4 전 과정 |
| **Antigravity IDE** | VS Code 기반 AI-first 에디터 | Tab/Supercomplete, Inline Command(`Ctrl+I`), Visual Diff 오버레이 | Level 1 ~ 2 일상 개발 |
| **Antigravity 2.0 App** | 독립 데스크톱 앱 (Electron) | 다중 프로젝트 관리, Auxiliary Pane(Subagents·Tasks·Artifacts 실시간 시각화), Scheduled Tasks | Level 2 ~ 4 모니터링 |
| **Antigravity Python SDK** | `pip install google-antigravity` | CI/CD·백엔드 서비스 임베딩, `thoughts`/`tool_calls` 프로그래밍적 제어 | Level 4 자동화 플랫폼 |

---

### 2. 단일 에이전트 제어 아키텍처와 컨텍스트 위생

멀티에이전트 오케스트레이션을 잘 하려면 먼저 **단일 에이전트의 컨텍스트와 권한을 완벽히 통제**할 수 있어야 합니다.

![그림 3-2: 기초 단계 단일 에이전트 제어, 커스터마이징 계층 및 기본 Subagent 위임](assets/images/08_level1_foundation_arch.png)

*도판 해설: ① 커스터마이징 주입 계층(Rules/Skills/MCP/Sandbox)이 점진적 공개(Progressive Disclosure) 원칙으로 메인 컨텍스트에 주입되고, ② 메인 세션은 계획-실행-검증 루프를 수행하며, ③ 광범위한 탐색 작업은 읽기 전용 `research` 서브에이전트로 격리해 요약 결과만 돌려받는 전체 구조를 보여줍니다.*

#### 2.1 커스터마이징 5대 구성요소 & 로딩 우선순위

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

#### 2.2 Terminal Sandbox 보안 모델

Antigravity의 `run_command`는 기본적으로 **Standard Sandbox Mode(`BypassSandbox: false`)**에서 실행됩니다.
* **허용**: 현재 워크스페이스 읽기/쓰기, `/tmp`, 표준 시스템 바이너리 실행 → 사용자 승인 없이 자동 실행 가능
* **차단**: 외부 네트워크 접근, 워크스페이스 외부 임의 파일 접근 → 필요한 단일 명령에만 `BypassSandbox: true`를 분리 적용(명령 체인 전체에 권한 상승 금지)

#### 2.3 내장 서브에이전트 3종

| `TypeName` | 도구 권한 | 핵심 용도 |
| :--- | :--- | :--- |
| **`research`** | 읽기 전용 (파일 탐색, 검색, 웹 검색; 쓰기 불가, 네트워크 제한) | 수십 개 파일의 광범위한 코드베이스 조사, 보안/구조 분석 후 핵심 요약 반환 |
| **`self`** | 부모 에이전트와 동일한 전체 도구·시스템 프롬프트 상속 | 메인 컨텍스트와 분리된 독립 세션에서 복잡한 구현·검증 작업 위임 |
| **`image-generator`** | 이미지 생성·편집 특화 (Nano Banana) | 아키텍처 비주얼, UI 시안, 다이어그램 일러스트 생성 후 파일 경로 반환 |

---

### 3. [따라하기 실습] OrderFlow 코드베이스 탐색 및 기본 위임

이번 교육의 기초→초급→중급→고급 전 과정은 워크스페이스에 준비된 실제 Python 백엔드 프로젝트 **`examples/sample_app/` (OrderFlow API)**를 공통 대상으로 진행합니다.

#### 사전 준비: 실습 프로젝트 구조 및 초기 테스트 확인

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

#### 실습 1-1: 단일 에이전트 탐색 + Sandbox 테스트 실행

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

#### 실습 1-2: Rules(`GEMINI.md`) + Skill(`SKILL.md`) 점진적 공개 실습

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

#### 실습 1-3: 내장 `research` 서브에이전트 2개 병렬 위임 (컨텍스트 격리)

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

### 4. 자주 하는 실수와 트러블슈팅 (Level 1)

* **실수 1: `GEMINI.md`에 모든 절차를 장황하게 작성해 24KB 초과**
  * **해결**: 상시 준수해야 할 불변 규칙만 `GEMINI.md`에 간결하게 두고, 특정 상황에서만 쓰는 긴 절차서(감사, 배포, 마이그레이션)는 반드시 `.agents/skills/<name>/SKILL.md`로 분리해 **점진적 공개**를 활용하십시오.
* **실수 2: 파일 1~2개만 읽으면 되는 단순 질문에 `research` 서브에이전트 남용**
  * **해결**: 대상 파일 경로를 이미 알고 있고 분량이 작다면 메인 에이전트가 `read_file`로 직접 읽는 것이 훨씬 빠르고 토큰도 절약됩니다. `research`는 **광범위 탐색·다중 파일 조사**에 사용하십시오.
* **실수 3: 서브에이전트 결과에 "파일 경로와 줄 번호" 반환 형식을 명시하지 않음**
  * **해결**: 서브에이전트는 메인 대화를 보지 못하므로 프롬프트에 항상 **"무엇을 어떤 형식으로 반환할지(예: `파일:줄번호`, 심각도, 핵심 코드 스니펫)"**를 명시해야 합니다.


---

## Part 4. [초급] 커스텀 서브에이전트 설계, 워크스페이스 격리 및 비동기 메시징

> **학습 목표 (Level 2 · Beginner)**
> - `define_subagent`로 최소 권한 원칙이 적용된 전문 서브에이전트 타입을 설계하고 동적으로 등록합니다.
> - `invoke_subagent`의 **워크스페이스 격리 3모드(`inherit` / `share` / `branch`)** 차이를 정확히 이해하고 병렬 편집 충돌을 방지합니다.
> - `send_message`로 기존 서브에이전트 세션을 재사용하고, `manage_subagents`로 격리 리소스를 안전하게 정리하는 수명주기를 체득합니다.

---

### 1. 왜 커스텀 서브에이전트와 워크스페이스 격리가 필요한가?

Level 1에서 사용한 내장 `research` / `self` 서브에이전트만으로는 실무에서 두 가지 한계에 부딪힙니다.

1. **전문 페르소나 및 권한 경계의 부재**: 보안 감사관에게 불필요한 파일 쓰기 권한을 주면 분석 도중 임의로 코드를 건드릴 위험이 있고, 반대로 구현 워커에게 매번 장황한 보안·성능 지침을 반복 입력하면 비효율적입니다.
2. **병렬 코드 편집 시 파일 경합(Race Condition)**: 두 개의 쓰기 가능한 서브에이전트가 동일한 워크스페이스(`inherit`)에서 `app/orders.py`나 `tests/test_orders.py`를 동시에 수정하면 서로의 변경을 덮어쓰고 테스트가 깨집니다.

Antigravity는 이를 **`define_subagent` (역할·권한 캡슐화)** + **`Workspace` 격리 3모드** + **비동기 리액티브 메시징(`send_message`)**의 조합으로 해결합니다.

![그림 4-1: 커스텀 서브에이전트, 워크스페이스 격리 모드 및 비동기 메시징 시퀀스](assets/images/09_level2_subagent_workspace.png)

*도판 해설: 상단은 `inherit`, `share`, `branch` 세 가지 워크스페이스 격리 모드의 동작과 주의사항을 비교하고, 하단은 Parent Agent가 `define_subagent`로 3개 전문 에이전트를 등록한 뒤 병렬 `invoke_subagent` 호출, Reactive Wakeup 수신, `send_message`를 통한 기존 세션 재지시, 최종 패치 통합 및 `kill_all` 정리까지의 전체 시퀀스를 보여줍니다.*

---

### 2. `define_subagent` & `invoke_subagent` 핵심 스펙

#### 2.1 `define_subagent` 설계 파라미터

| 파라미터 | 타입 | 설계 가이드 및 최소 권한 원칙 |
| :--- | :--- | :--- |
| `Name` | `string` (필수) | 역할이 드러나는 고유 소문자 ID (예: `security-auditor`, `perf-optimizer`, `backend-fixer`) |
| `Description` | `string` (필수) | 이 에이전트를 언제 호출해야 하는지 명확한 트리거 조건 기술 |
| `SystemPrompt` | `string` (필수) | 전문 도메인 지식, 금지 사항, 출력 포맷(JSON/마크다운 표/git diff)을 구체적으로 명시 |
| `EnableWriteTools` | `boolean` | **기본 `false` 권장**. 파일 수정·명령 실행이 필요한 구현/패치 에이전트에만 `true` 부여 |
| `EnableMCPTools` | `boolean` | 외부 DB·Notion·Google Workspace 연동이 필요한 경우에만 `true` |
| `EnableSubagentTools` | `boolean` | 계층적 위임(서브에이전트가 다시 하위 에이전트 생성)이 꼭 필요한 경우에만 `true` |

#### 2.2 `invoke_subagent` 호출 파라미터

| 파라미터 | 선택값 / 설명 | 실무 선택 기준 |
| :--- | :--- | :--- |
| `TypeName` | `research`, `self`, 또는 `define_subagent`로 등록한 이름 | 정의한 전문 타입 지정 |
| `Role` | 2~5단어 직무 라벨 (예: `"Security Fixer"`) | 형제 서브에이전트들을 UI/로그에서 명확히 구분 |
| `Model` | `inherit`(기본), `flash_lite`, `flash`, `pro` | 정적 스캔·분류는 `flash`, 복잡한 아키텍처/보안 패치는 `pro`로 비용·품질 균형 |
| `Workspace` | `inherit`(기본), `share`, `branch` | 아래 격리 모드 비교표 참조 |

---

### 3. 워크스페이스 격리 3모드 완벽 비교

| 모드 | 내부 메커니즘 | 생성 속도 / 디스크 비용 | 병렬 쓰기 안전성 | 종료(`kill`) 시 동작 | 최적 활용 시나리오 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`inherit`** | 부모의 작업 디렉토리를 그대로 공유 | 즉시 / 0 | **위험** (동시 쓰기 시 충돌) | 부모 디렉토리 유지 | 읽기 전용 감사·탐색, 단일 순차 작업 |
| **`share`** | 부모 Git 저장소 스토리지를 공유하는 독립 작업 사본 | 빠름 / 낮음 | **안전** (격리된 워킹 트리) | **격리 폴더 자동 삭제** | 다중 기능/버그 병렬 수정 (**쓰기 워커 권장 기본값**) |
| **`branch`** | 부모 워크스페이스의 완전 독립 클론 생성 | 보통 / 높음 | **완전 안전** (완전 분리) | **클론 폴더 자동 삭제** | 의존성 교체, 파괴적 리팩터링, 대규모 구조 실험 |

> [!WARNING]
> **격리 워크스페이스 데이터 유실 주의!**
> `manage_subagents(Action="kill")` 또는 `kill_all`을 호출하면 해당 서브에이전트의 `share` / `branch` 워크스페이스가 **영구 삭제**됩니다(로그와 아티팩트만 보존). 반드시 서브에이전트가 보고한 `git diff` 패치나 브랜치 커밋을 부모 워크스페이스에 **먼저 통합·검증한 뒤** `kill`을 호출하십시오.

---

### 4. 비동기 메시징(`send_message`)과 수명주기 관리

Antigravity의 서브에이전트 통신은 **이벤트 기반 비동기 모델(Reactive Wakeup)**로 동작합니다.

1. **폴링 금지(No Polling)**: `invoke_subagent`를 호출하면 백그라운드에서 실행되며, 완료 또는 차단(Blocked) 시 시스템이 자동으로 부모 에이전트를 깨워 메시지를 전달합니다. 루프를 돌며 `manage_subagents(Action="list")`를 반복 호출하지 마십시오.
2. **기존 세션 재사용(`send_message`)**: 이미 실행했던 워커에게 추가 수정이나 누락 확인을 요청할 때 **새 서브에이전트를 띄우지 마십시오**. 반환받은 `conversationId`로 `send_message(Recipient=convId, Message=...)`를 보내면 워커가 기존 파일 컨텍스트와 작업 상태를 그대로 유지한 채 즉시 후속 작업을 수행합니다.
3. **명시적 정리(`manage_subagents`)**: 모든 작업이 통합 완료되면 `manage_subagents(Action="list")`로 활성 워커를 확인하고 `kill` 또는 `kill_all`로 정리합니다.

---

### 5. [따라하기 실습] 커스텀 전문 감사팀 구성 및 격리 병렬 패치

실습 명세 전문은 `examples/02_beginner/subagent_specs.md`에 저장되어 있습니다.

#### 실습 2-1: 3대 전문 감사 서브에이전트 정의 & 모델 티어 분리 병렬 실행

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

#### 실습 2-2: `share` / `branch` 격리 병렬 패치 & `send_message` 후속 지시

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

### 6. 초급 단계 핵심 점검표 (Level 2 → Level 3 전환 신호)

다음과 같은 상황이 반복된다면 이제 **Level 3 (`run_workflow` Dynamic Workflow)**로 올라갈 시점입니다.
* 서브에이전트를 수동으로 10~50개 파일마다 일일이 호출해야 하는 **대규모 Fan-out**이 필요할 때
* 서브에이전트 출력이 자유 텍스트여서 파싱이 흔들리고, **엄격한 JSON Schema 검증**이 필요할 때
* "리뷰 → 수정 → `pytest` 실행 → 통과할 때까지 최대 3회 반복" 같은 **결정론적 루프 제어**가 필요할 때


---

## Part 5. [중급] Dynamic Workflow (`run_workflow`): Python 코드 기반 프로그래밍적 오케스트레이션

> **학습 목표 (Level 3 · Intermediate)**
> - Python 스크립트(`run_workflow`)로 다수의 에이전트를 **결정론적 제어 흐름(루프·병렬·파이프라인·조건 분기)** 아래 오케스트레이션합니다.
> - **Schema-First 계약(`schema` + `finish`)**, **지연 평가(Lazy Evaluation)**, **Stateless vs Stateful 멀티턴 에이전트**의 차이를 완벽히 마스터합니다.
> - `call_tool()`과 `trajectory()`를 결합해 **Fan-out 코드리뷰**, **Evaluator-Optimizer 자동 수정 루프**, **실패 로그 마이닝 파이프라인** 3종을 직접 실행·응용합니다.

---

### 1. Dynamic Workflow (`run_workflow`) 아키텍처

`run_workflow`는 **오케스트레이션 로직 자체를 짧은 Python 스크립트로 작성해 실행하는 Antigravity의 핵심 프로그래밍 오케스트레이션 엔진**입니다. 독립된 `python3` 프로세스(Python 3.8+, 최상위 `await` 지원)에서 실행되며, 개발자는 익숙한 Python 문법(`for`, `if`, `try/except`, `json`)으로 에이전트들의 DAG를 정밀하게 제어합니다.

![그림 5-1: Dynamic Workflow (run_workflow) 실행 엔진과 Fan-out/Fan-in DAG](assets/images/10_level3_workflow_dag.png)

*도판 해설: 좌측 Python Workflow Script 프로세스가 `args`, `trajectory()`, `call_tool()`을 제어하면서, `phase("1. Discover")` → `phase("2. Parallel Review")`(`parallel()` 동시 팬아웃) → `phase("3. Synthesize")`(`pro` 모델 집계)의 3단계 DAG를 JSON Schema 검증 아래 실행하는 전체 아키텍처입니다.*

#### 1.1 핵심 프리미티브 완벽 레퍼런스

| 프리미티브 | 시그니처 / 동작 | 핵심 주의사항 |
| :--- | :--- | :--- |
| **`phase(name)`** | 명명된 실행 단계 시작 | 이후의 `log()`와 에이전트 카드가 UI에서 이 단계 아래 그룹핑됨 |
| **`log(*args)`** | 워크플로 실시간 로그 기록 | 결과의 `Logs:` 섹션과 UI에 표시 (`print()` 출력은 `Output:` 섹션으로 반환) |
| **`agent(...)`** | `agent(prompt=None, schema=None, role=None, type_name="self", workspace="inherit", model=None)` | **지연 평가(Lazy)**: 정의만으로는 실행되지 않음. 반드시 `await`하거나 `parallel`/`pipeline`에 전달 |
| **`parallel(items, fn)`** | 모든 항목에 대해 `fn(item)`을 **동시 실행** | 결과는 입력 순서 보장. **Fail-fast**: 하나라도 실패하면 나머지 실행 중인 에이전트 즉시 취소 |
| **`pipeline(items, fn)`** | 각 항목에 대해 `fn(item)`을 **하나씩 순차 실행** | 이전 단계 변경이 다음 단계에 영향을 주거나 순서가 중요한 작업에 사용 |
| **`call_tool(name, **args)`** | LLM 추론 없이 도구 직접 호출 | 결과는 `str` 반환. 실패/거부 시 `ToolError` 발생(`.denied` 속성으로 권한 거부 구분) |
| **`trajectory(...)`** | `await trajectory(last=None, types=None, tools=None, min_index=None, max_index=None)` | 워크플로 시작 **이전**의 부모 대화 스텝 조회(오래된 순). 실패 명령 출력 마이닝에 최적 |
| **전역 상수** | `args`, `WORKSPACES`, `CONVERSATION_ID`, `STEP_INDEX` | `args`는 호출 시 `Args` JSON 딕셔너리(`workflow.json`의 `argsSchema`로 자동 검증) |

---

### 2. 반드시 숙지해야 할 4가지 핵심 동작 원리

#### 2.1 Schema-First 계약 (환각·파싱 실패 원천 차단)
워크플로 안의 모든 `agent()` 실행에는 **`schema` (JSON Schema dict 또는 str)**가 필수입니다.
* 에이전트는 작업 종료 시 반드시 자신의 `finish` 도구를 호출해 결과를 제출해야 하며, 런타임이 `schema` 대비 유효성을 자동 검증합니다.
* `await agent(...)`는 파싱된 Python 객체(`list`, `dict`, `bool`, `str`)를 즉시 반환합니다. 자유 텍스트가 필요하면 `{"type": "string"}`을 지정합니다.
* 에이전트가 `finish`를 호출하지 않고 종료하면 워크플로는 즉시 실패 처리됩니다.

#### 2.2 Stateless (`await agent()`) vs Stateful (`a = agent(); await a()`)

| 구분 | 코드 형태 | 컨텍스트 유지 | 리소스 수명 | 대표 용도 |
| :--- | :--- | :--- | :--- | :--- |
| **Stateless (1회용)** | `res = await agent(prompt, schema)` | 1회 실행 후 종료 (두 번 await 시 캐시 반환) | 실행 종료 즉시 정리 | Fan-out 파일 리뷰, 단발성 변환·추출 |
| **Stateful (멀티턴)** | `a = agent(sys_prompt, role=...)`<br/>`r1 = await a(p1, s1)`<br/>`r2 = await a(p2, s2)` | **턴 간 전체 대화 컨텍스트 유지** | `del a` 또는 워크플로 종료 시 정리 | 리뷰→수정→재검증 루프(Evaluator-Optimizer) |

> [!CAUTION]
> **Stateless/Stateful 혼용 금지**: 하나의 `agent(...)` 객체는 **직접 `await`하거나** **호출(`a(...)`)하는 것 중 한 가지 방식**으로만 사용해야 합니다. 둘을 섞으면 오류가 발생합니다.

![그림 5-2: 컨텍스트 유지 멀티턴 에이전트 기반 리뷰-수정-재검증 루프](assets/images/11_level3_evaluator_loop.png)

*도판 해설: 좌측의 Stateful `reviewer` 에이전트가 Turn 1에서 발견한 결함 목록을 기억한 채, 우측의 Stateless Parallel Fixers가 수정하고 결정론적 `pytest` 게이트(`call_tool`)를 통과한 결과를 Turn 2에서 다시 검증하는 Evaluator-Optimizer 루프 구조입니다.*

#### 2.3 에페메랄 워크스페이스(`branch` / `share`) 데이터 회수 원칙
워크플로 에이전트에 `workspace="branch"` 또는 `workspace="share"`를 지정하면, **에이전트가 종료(`await` 완료, `del`, 또는 워크플로 종료)되는 즉시 해당 격리 디렉토리가 삭제**됩니다. 따라서 코드 수정 워커는 반드시 종료 전에:
1. 변경된 diff/패치 내용을 `finish` 결과 JSON에 담아 반환하거나,
2. 원격/공유 브랜치에 커밋·푸시하도록 프롬프트에 명시해야 합니다.

#### 2.4 컨텍스트 격리 & 프롬프트 완결성
워크플로 내부 에이전트들은 **부모 파이썬 스크립트나 서로의 존재를 볼 수 없습니다**. 각 `agent()` 프롬프트에는 필요한 파일 경로, 규칙, 출력 형식을 완결성 있게 f-string으로 주입해야 합니다.

---

### 3. [따라하기 실습] 3종 실전 Dynamic Workflow 실행

`examples/03_intermediate/` 디렉토리에 AST 구문 검증이 완료된 3개의 실전 워크플로 스크립트와 `workflow.json`이 준비되어 있습니다.

#### 실습 3-1: Fan-out / Fan-in 병렬 코드리뷰 (`01_fanout_code_review.py`)

**파일 위치**: `examples/03_intermediate/01_fanout_code_review.py` + `workflow.json`

**핵심 코드 구조:**
```python
# Phase 1: 대상 파일 동적 탐색 (flash)
phase("1. Discover Target Files")
files = await agent(
    f"'{target_dir}' 디렉토리 아래의 모든 Python(.py) 소스 파일 경로를 찾아 배열로 반환하라.",
    schema={"type": "array", "items": {"type": "string"}},
    role="File Discoverer",
    model="flash",
)

# Phase 2: 파일별 동시 병렬 리뷰 (flash + 엄격한 REVIEW_SCHEMA)
phase("2. Parallel File Review")
reviews = await parallel(
    files,
    lambda f: agent(
        f"파일 '{f}'을 정밀 감사하라. 보안(SQLi, 시크릿), 버그(입력검증, 중복결제), 성능(N+1)을 찾아 반환하라.",
        schema=REVIEW_SCHEMA,
        role=f"Review {f.split('/')[-1]}",
        model="flash",
    ),
)

# Phase 3: 고추론 pro 모델로 우선순위 통합 리포트 합성
phase("3. Synthesize Final Report")
report = await agent(
    f"다음은 파일별 병렬 코드리뷰 결과(JSON)이다.\n{json.dumps(reviews, ensure_ascii=False, indent=2)}\n"
    "중복을 제거하고 P0 → P1 → P2 순으로 조치 목록을 요약하라.",
    schema=FINAL_REPORT_SCHEMA,
    role="Lead Architect Aggregator",
    model="pro",
)
```

**따라하기 실행 프롬프트 (`agy` 또는 App에 입력):**
```text
`run_workflow` 도구를 사용해
`/home/andrew/workspaces/agents_test/ochestration/examples/03_intermediate/01_fanout_code_review.py`
워크플로를 실행해줘.
Args는 {"target_dir": "examples/sample_app/app"}로 전달하고,
최종 집계된 JSON 리포트를 표 형태로 정리해줘.
```

**관찰 포인트:**
* Phase 1이 `config.py`, `db.py`, `orders.py`, `payments.py`, `api.py` 5개 파일을 자동 발견합니다.
* Phase 2가 5개 `flash` 워커를 **동시 병렬 실행**해 직렬 대비 약 3~4배 빠르게 스캔합니다.
* Phase 3가 `pro` 모델로 중복을 제거하고 P0(SQLi, 하드코딩 시크릿, 중복결제) 최우선 조치 목록을 반환합니다.

---

#### 실습 3-2: Stateful Reviewer + 결정론적 `pytest` 게이트 루프 (`02_evaluator_optimizer_loop.py`)

**파일 위치**: `examples/03_intermediate/02_evaluator_optimizer_loop.py`

**핵심 패턴 해설:**
1. `reviewer = agent("...", role="Lead Reviewer (Stateful)", model="pro")`로 **멀티턴 상태 유지 리뷰어**를 생성합니다.
2. Turn 1(`await reviewer(...)`)에서 `BUG_LIST_SCHEMA`에 맞춘 결함 목록을 추출합니다.
3. `for attempt in range(1, MAX_ATTEMPTS + 1):` 루프 안에서:
   * `parallel()`로 각 결함을 `workspace="share"` 격리 환경에서 병렬 수정안을 생성합니다.
   * `await call_tool("run_command", CommandLine="PYTHONPATH=... pytest -q ...")`로 **결정론적 테스트 게이트**를 직접 실행하고 `ToolError`를 포착합니다.
   * Turn 2+(`await reviewer(...)`)에서 이전 턴의 지적 맥락을 그대로 기억한 채 `VERDICT_SCHEMA` (`passed: bool`, `remaining_bugs`)를 판정합니다.
4. `passed == True`면 즉시 탈출하고, 마지막에 `del reviewer`로 세션을 명시 해제합니다.

**따라하기 실행 프롬프트:**
```text
`run_workflow`로
`/home/andrew/workspaces/agents_test/ochestration/examples/03_intermediate/02_evaluator_optimizer_loop.py`
를 실행해줘. Args는 {"target_dir": "examples/sample_app", "max_attempts": 2}로 설정하고,
각 반복(Iteration)별 판정 로그를 요약해줘.
```

---

#### 실습 3-3: `trajectory()` 기반 실패 로그 마이닝 파이프라인 (`03_trajectory_debug_pipeline.py`)

**파일 위치**: `examples/03_intermediate/03_trajectory_debug_pipeline.py`

장시간 디버깅 세션에서 여러 차례 명령이 실패했을 때, 전체 대화를 LLM에 다시 밀어 넣는 대신 **`await trajectory(tools=["run_command"], last=30)`**로 에러 스텝만 외과수술처럼 뽑아내 `pipeline()`으로 시간순 원인 분석을 수행하는 고급 중급 기법입니다.

```python
steps = await trajectory(tools=["run_command"], last=30)
failed_steps = [
    {
        "step_index": s.index,
        "command": (s.args or {}).get("CommandLine", ""),
        "output": (s.output or "")[-3000:],  # 말미 3,000자만 슬라이싱해 토큰 절약
    }
    for s in steps
    if s.status == "ERROR" and s.output
]
analyses = await pipeline(failed_steps, lambda item: agent(..., schema=ANALYSIS_SCHEMA, model="flash"))
```

**주의사항**:
* `trajectory()`는 `run_workflow`가 시작되기 **이전**의 스텝만 반환합니다.
* 메모리에서 축출된 오래된 도구 출력(`status == "CLEARED"`, `output == None`)이 필요하면 대화 로그의 `transcript.jsonl` / `transcript_full.jsonl`을 직접 읽어야 합니다.

---

### 4. 중급 단계 실전 방어 코딩 패턴

1. **`ToolError.denied` 구분 처리**: 워크플로 내부에서는 사용자에게 승인 팝업을 띄울 수 없습니다. 사전 승인되지 않은 도구 호출은 `ToolError`를 발생시키며 `exc.denied == True`로 설정되므로, 거부된 호출은 건너뛰고 실제 런타임 오류만 실패 처리하도록 분기하십시오.
2. **Fail-fast 대응**: `parallel()`은 한 항목이 실패하면 나머지를 전부 취소합니다. 부분 실패를 허용하고 싶다면 `fn`을 `async def safe_review(f): try: ... except Exception as e: return {"file": f, "error": str(e)}` 형태로 감싸십시오.
3. **ScriptPath 우선 사용**: `run_workflow`에 인라인 `Script` 대신 파일 경로(`ScriptPath`)를 사용하면 에러 발생 줄 번호를 보고 즉시 수정·재실행할 수 있으며 Git 버전 관리와 `workflow.json` 스키마 검증 이점을 모두 누릴 수 있습니다.


---

## Part 6. [고급] Swarm 협업, Antigravity Python SDK 및 프로덕션 거버넌스

> **학습 목표 (Level 4 · Advanced)**
> - **`/swarm` 공유 메시지 보드 아키텍처**로 다수의 워커를 샤딩(`tasks`)·격리(`share`)·모델 믹싱·교착 감시(`swarm_monitor`)하며 대규모 멀티-모듈 개발을 지휘합니다.
> - **Antigravity Python SDK (`google-antigravity`)**로 CI/CD 파이프라인 및 사내 서비스에 멀티에이전트 오케스트레이션을 직접 임베딩합니다.
> - **Lifecycle Hooks(`hooks.json`)**, **권한 정책**, **모델 티어링(`flash_lite`/`flash`/`pro`)**으로 보안·품질·비용을 동시에 통제하는 프로덕션 거버넌스 체계를 구축합니다.

---

### 1. `/swarm` 공유 메시지 보드 아키텍처

`run_workflow`가 **"정해진 구조(DAG·루프)를 코드로 실행하는 오케스트레이션"**이라면, **`/swarm`**은 **"복잡하고 상호의존적인 대규모 목표를 여러 에이전트가 공개 메시지 보드 위에서 자율적으로 협의·분담·검증하는 협업 오케스트레이션"**입니다.

![그림 6-1: Swarm 공유 메시지 보드 협업 개념 일러스트](assets/images/03_swarm_collaboration_visual.png)

*도판 해설: 최상단 Coordinator가 작업 브리프를 중앙 Shared Board에 게시하면, 좌우의 Worker 1~4가 각자 격리된 Workspace에서 병렬 구현을 수행하며 보드를 통해 진행 상태와 인터페이스를 동기화하고, 우하단 Monitor가 전체 교착 상태를 상시 감시하는 구조입니다.*

![그림 6-2: /swarm 다중 에이전트 협업, Python SDK 및 프로덕션 거버넌스 통합 아키텍처](assets/images/12_level4_swarm_and_governance.png)

*도판 해설: 상단은 `/swarm`의 Sharding(`tasks`), 이종 모델 믹싱(Pro 지휘 + Flash 실행 + Flash Lite 모니터링), 무중단 모델 전환(`action="model"`), 상태 머신을 상세화하고, 하단은 프로덕션 운영을 위한 3대 기둥(Python SDK 임베딩 · Hooks 거버넌스 · 모델 티어 비용 최적화)을 정리한 통합 아키텍처입니다.*

#### 1.1 `swarm` 도구 액션 및 상태 머신 완벽 정리

| 액션 (`action`) | 핵심 파라미터 | 동작 및 프로덕션 운영 규칙 |
| :--- | :--- | :--- |
| **`title`** | `title` | Swarm UI 오버뷰에 표시할 목표 제목 지정 (코디네이터 전용) |
| **`models`** | `all: true/false` | 현재 환경에서 워커에 고정(pin)할 수 있는 모델 목록 조회 |
| **`add`** | `name`, `brief`, `workspace`, `model`, `tasks` / `n`, `fork` | 워커 생성 및 공개 보드에 `@name` 브리프 게시.<br/>• `tasks=[t1, t2]` → `<name>-1`, `<name>-2` 샤딩 스폰<br/>• `n=3` → 동일 역할 3개 복제 스폰<br/>• `fork="coordinator"` → 기존 멤버의 대화 컨텍스트를 분기 상속 |
| **`status`** | 없음 | 전체 멤버의 모델 및 실시간 상태 조회 |
| **`model`** | `name`, `model` | **`waiting` 상태 워커(또는 자신)의 모델을 대화 히스토리 유지 상태로 무중단 전환**. 쿼터/용량 초과 시 절대 `kill` 후 재스폰하지 말고 반드시 `model`로 전환! |
| **`kill`** | `name` | 워커 **영구 종료 및 전용 `share`/`branch` 워크스페이스 삭제**. 반드시 변경 사항을 메인 워크스페이스에 병합·검증한 뒤 마지막에 호출 |

**Swarm 워커 4가지 상태 머신:**
* **`waiting`**: 보드에서 대기(절전) 상태. **비용 0**. 누군가 `@name`으로 멘션하면 즉시 깨어납니다.
* **`working`**: 현재 턴 실행 중(파일 편집·테스트·분석 진행).
* **`stopped`**: 재시작 등으로 로드되지 않은 상태. 보드에서 `@name`으로 멘션하면 자동 부활(Revive)합니다.
* **`killed`**: 영구 삭제됨(부활 불가, 워크스페이스 파기).

#### 1.2 Swarm 운영 핵심 패턴 3가지
1. **브리프 자급자족 원칙**: `fork`를 쓰지 않는 한 새로 투입된 워커는 코디네이터의 이전 대화를 전혀 모릅니다. `brief`에는 반드시 **소유 범위(Owns)**, **수정 금지 경계**, **완료 정의(Definition of Done, 예: `pytest` 통과 증거)**를 명확히 적어야 합니다.
2. **이종 모델 믹싱 (Heterogeneous Mixing)**: 아키텍처 설계와 최종 병합 판단을 맡는 `Coordinator`는 `pro`로 두고, 명확히 샤딩된 모듈 구현 워커(`feat-1`, `feat-2`)는 `flash`, 교착 감시자(`monitor`)는 `flash_lite`로 배정해 속도와 비용을 극대화합니다.
3. **교착 감시(`swarm_monitor`) 패턴**: 장시간 실행되는 대형 스웜에서는 타이머 기반으로 전체 진행 상태를 점검해, 병목에 걸린 **단 한 명의 에이전트**만 정확히 `@mention`해 재기동하는 `monitor` 워커를 배치합니다.

---

### 2. Antigravity Python SDK (`google-antigravity`) 프로그래밍 통합

CLI나 앱을 넘어 **사내 CI/CD(GitHub Actions, Jenkins), 자동 보안 감사 서버, 야간 마이그레이션 배치**에 Antigravity 오케스트레이션을 내재화할 때는 공식 Python SDK를 사용합니다.

```bash
pip install google-antigravity
```
> [!IMPORTANT]
> `google-antigravity` PyPI 휠에는 플랫폼별 컴파일된 런타임 바이너리가 포함되어 있으므로 반드시 `pip`로 설치하십시오.

#### SDK 핵심 구성요소
* **`LocalAgentConfig`**: `system_instructions`와 권한 설정을 정의합니다. **기본값은 안전한 읽기 전용(Read-Only)**이며, 쓰기·명령 실행이 필요할 때만 명시적으로 `capabilities=CapabilitiesConfig()`를 전달합니다.
* **`async with Agent(config) as agent:`**: 바이너리 탐색, 도구 바인딩, 훅 등록, 정책 초기화와 종료 정리를 단일 비동기 컨텍스트 매니저로 처리합니다.
* **3중 실시간 스트리밍**:
  * `async for token in response:` — 응답 텍스트 토큰 스트리밍
  * `async for thought in response.thoughts:` — 모델 내부 추론(Thinking) 델타 관측
  * `async for call in response.tool_calls:` — 강타입 `ToolCall` 이벤트(`call.name`, `call.args`) 실시간 감사 로깅

---

### 3. 프로덕션 거버넌스: Lifecycle Hooks & 모델 티어 비용 최적화

멀티에이전트 시스템이 실무 팀에 도입되면 "에이전트가 위험한 명령을 실행하면 어쩌지?", "토큰 비용이 폭주하면 어쩌지?"라는 두 가지 질문에 반드시 답할 수 있어야 합니다.

#### 3.1 Lifecycle Hooks (`.agents/hooks.json`) 6대 이벤트

| 이벤트 | 발동 시점 | Matcher 대상 | 대표 프로덕션 활용 |
| :--- | :--- | :--- | :--- |
| **`SessionStart`** | 새 세션 시작 시 1회 | N/A | 환경 점검, 사내 정책 배너·컨텍스트 초기화 |
| **`PreToolUse`** | 도구 실행 직전 | 도구명 정규식 (`run_command`, `browser_.*`) | **보안 차단 게이트** (`rm -rf /`, `DROP TABLE`, `--force` 실행 차단) |
| **`PostToolUse`** | 도구 실행 직후 | 도구명 정규식 (`edit_file\|write_file`) | **자동 포매터(ruff/black) 및 회귀 테스트(`pytest`) 강제 실행** |
| **`PreInvocation`** | 모델 추론 요청 직전 | N/A | 토큰 사용량·컨텍스트 크기 사전 모니터링 |
| **`PostInvocation`** | 도구 호출 세트 완료 후 | N/A | 중간 진단 메트릭 수집 |
| **`Stop`** | 실행 루프 종료 시 | N/A | 감사 로그 기록, Slack/Webhook 완료 알림 발송 |

#### 3.2 모델 티어링 기반 비용·지연 최적화 가이드

모든 에이전트에 최상위 `pro` 모델을 일괄 적용하는 것은 전형적인 비용 안티패턴입니다. 작업 성격에 따라 3개 티어를 전략적으로 분배하면 **품질 저하 없이 전체 토큰 비용을 60~75% 절감**할 수 있습니다.

| 모델 티어 | 지연 / 비용 | 최적 할당 역할 |
| :--- | :--- | :--- |
| **`flash_lite`** | 초저지연 / 최저가 | 의도 라우팅(분류), 로그 필터링, `swarm_monitor` 교착 감시, 단순 JSON 포맷 변환 |
| **`flash`** | 저지연 / 경제적 | `parallel()` 대량 파일 리뷰, 샤딩된 정형 모듈 구현, 단위 테스트 보강, 문서 초안 |
| **`pro`** | 고추론 / 고품질 | 아키텍처 인터페이스 설계, Coordinator 지휘, Stateful 수석 리뷰어, 복잡한 보안 패치·최종 종합 |

---

### 4. [따라하기 실습] Swarm 병렬 개발, SDK CI 감사기, Hooks 보안 게이트

`examples/04_advanced/`에 바로 실행 및 적용 가능한 3가지 고급 실습 패키지가 준비되어 있습니다.

#### 실습 4-1: `/swarm`으로 OrderFlow v2.0 멀티-모듈 병렬 개발 (`swarm_playbook.md`)

`agy` 또는 Antigravity 2.0 App에서 아래 `/swarm` 프롬프트(`examples/04_advanced/swarm_playbook.md` 수록)를 실행합니다.

```text
/swarm OrderFlow v2.0 기능 확장(쿠폰 할인 엔진 + 결제 웹훅 알림)과 전체 보안/테스트 강화를 병렬 스웜으로 진행하자.
1. swarm 제목은 "OrderFlow v2.0 Parallel Delivery"로 지정해.
2. 코디네이터(너)는 Pro 모델로 아키텍처 인터페이스 계약(공통 DTO/DB 스키마)을 먼저 보드에 확정해.
3. Sharding(`tasks`)으로 `feat-1`, `feat-2` 워커를 `workspace="share"`, `model="flash"`로 투입해:
   - tasks[0]: examples/sample_app/app/discounts.py (VIP 10% 자동할인 + 정액/정률 쿠폰) 구현 및 단위 테스트
   - tasks[1]: examples/sample_app/app/webhooks.py (결제 완료 비동기 웹훅 발송 + 지수 백오프 재시도) 구현 및 단위 테스트
4. 별도 검증자 `qa-verifier`를 `workspace="inherit"`로 투입해 두 기능이 병합된 후 통합 테스트와 보안 회귀 검사를 수행해.
5. 장기 실행 교착(stall)을 방지하기 위해 경량 모델(`flash_lite`)로 `monitor` 워커를 추가해.
```

**운영 검증 포인트:**
1. `feat-1`과 `feat-2`가 각자의 `share` 워킹 카피에서 충돌 없이 동시에 개발을 진행합니다.
2. 도중 워커 쿼터가 소진되면 `swarm(action="model", name="feat-1", model="pro")`로 히스토리 유실 없이 전환합니다.
3. 코디네이터가 두 워커의 코드를 메인 워크스페이스에 병합하고 `qa-verifier`가 통합 `pytest`를 통과시킨 **이후에만** `swarm(action="kill", ...)`로 정리합니다.

---

#### 실습 4-2: Antigravity Python SDK 병렬 CI 감사기 (`sdk_orchestrator.py`)

**파일 위치**: `examples/04_advanced/sdk_orchestrator.py`

이 스크립트는 `asyncio.gather()`로 Security Auditor, Performance Engineer, QA Architect 3개 읽기 전용 SDK 에이전트를 동시 실행하면서 모든 `response.tool_calls`를 표준 에러(`stderr`)로 실시간 감사 로깅합니다.

```bash
# 1. SDK 설치 (실제 실행 시)
pip install google-antigravity

# 2. 병렬 CI 감사 오케스트레이터 실행
python3 examples/04_advanced/sdk_orchestrator.py
```

**핵심 코드 스니펫:**
```python
async with Agent(LocalAgentConfig(system_instructions=...)) as agent:
    response = await agent.chat(f"대상 경로 `{target.target_path}`를 분석하고 P0/P1 이슈를 보고하라.")

    async def stream_tool_calls() -> None:
        async for call in response.tool_calls:
            print(f"[{target.role}] ToolCall: {call.name}({call.args})", file=sys.stderr)

    await asyncio.gather(stream_text(), stream_tool_calls(), stream_thoughts())
```

---

#### 실습 4-3: Lifecycle Hooks 보안 차단 게이트 검증 (`hooks.json` + `safety_gate.sh`)

**파일 위치**:
* `examples/04_advanced/hooks.json` (`.agents/hooks.json`으로 복사해 프로젝트 전역 적용)
* `examples/04_advanced/scripts/safety_gate.sh` (`PreToolUse` 위험 명령 차단 스크립트)

로컬 터미널에서 보안 게이트 훅 스크립트가 파괴적 명령을 즉시 차단(Exit Code `2`)하고 정상 명령은 통과(Exit Code `0`)하는지 직접 검증해 봅니다.

```bash
# 1. 위험 명령 차단 검증 (기대 결과: SAFETY GATE BLOCKED, exit code 2)
echo '{"command": "rm -rf /"}' | ./examples/04_advanced/scripts/safety_gate.sh
echo "Exit code: $?"

# 2. 정상 테스트 명령 통과 검증 (기대 결과: 출력 없음, exit code 0)
echo '{"command": "pytest -q examples/sample_app/tests"}' | ./examples/04_advanced/scripts/safety_gate.sh
echo "Exit code: $?"
```

**프로덕션 적용 방법:**
```bash
mkdir -p .agents
cp examples/04_advanced/hooks.json .agents/hooks.json
```
이제 해당 리포지토리에서 실행되는 모든 Antigravity 에이전트와 워크플로 워커에 `PreToolUse`(위험 명령 차단), `PostToolUse`(파일 편집 직후 `pytest` 자동 검증), `Stop`(세션 감사 로그 기록) 거버넌스가 일괄 적용됩니다.

---

### 5. 프로덕션 오케스트레이션 최종 체크리스트

- [ ] **적정 레벨 선택**: 단일 세션+Skills로 충분한 작업을 과도하게 멀티에이전트화하지 않았는가?
- [ ] **컨텍스트 위생**: 대량 파일 조사·로그 분석을 `research` 또는 `trajectory()`로 격리했는가?
- [ ] **최소 권한 & 격리**: 읽기 전용 감사 워커에 `EnableWriteTools: false`를, 병렬 쓰기 워커에 `workspace="share"|"branch"`를 적용했는가?
- [ ] **결정론적 검증 게이트**: 코드 수정 루프에 `schema` 검증, `pytest` 실행, `MAX_ATTEMPTS` 상한을 모두 결합했는가?
- [ ] **안전한 수명주기**: 격리 워커를 `kill`하기 전에 반드시 패치/커밋을 메인 워크스페이스에 병합하고 테스트했는가?
- [ ] **비용 & 거버넌스**: `flash_lite`/`flash`/`pro` 모델 티어링과 `.agents/hooks.json` 보안 게이트를 적용했는가?


---

## 부록. 실습 프로젝트 파일 인덱스 및 빠른 검증 명령

본 교재의 모든 따라하기 실습은 워크스페이스 `examples/` 디렉토리에 즉시 실행 가능한 파일로 구성되어 있습니다.

| 구분 | 경로 | 용도 |
| :--- | :--- | :--- |
| **공통 코드베이스** | `examples/sample_app/app/*.py`, `tests/test_orders.py` | 6가지 의도적 결함(SQLi, 시크릿 노출, 음수 수량, N+1, 중복결제 등)을 포함한 OrderFlow API |
| **Level 1 (기초)** | `examples/01_foundation/GEMINI.md`, `.agents/skills/orderflow-audit/SKILL.md`, `prompts.md` | 규칙·스킬 점진적 공개 및 내장 `research` 병렬 위임 실습 |
| **Level 2 (초급)** | `examples/02_beginner/subagent_specs.md` | 커스텀 서브에이전트 3종 정의, `share`/`branch` 격리, `send_message` 실습 |
| **Level 3 (중급)** | `examples/03_intermediate/01_fanout_code_review.py`, `02_evaluator_optimizer_loop.py`, `03_trajectory_debug_pipeline.py`, `workflow.json` | AST 검증 완료된 `run_workflow` 실전 파이썬 스크립트 3종 |
| **Level 4 (고급)** | `examples/04_advanced/swarm_playbook.md`, `sdk_orchestrator.py`, `hooks.json`, `scripts/safety_gate.sh` | `/swarm` Sharding 플레이북, Python SDK CI 감사기, `PreToolUse` 보안 게이트 훅 |

### 실습 환경 일괄 검증 명령어

```bash
# 1. OrderFlow 기본 단위 테스트 실행
PYTHONPATH=examples/sample_app pytest -v examples/sample_app/tests

# 2. PreToolUse 보안 게이트 훅 차단 동작 검증 (기대 종료코드: 2)
echo '{"command": "rm -rf /"}' | ./examples/04_advanced/scripts/safety_gate.sh; echo "exit=$?"

# 3. Antigravity Python SDK 오케스트레이터 실행 (pip install google-antigravity 후)
python3 examples/04_advanced/sdk_orchestrator.py
```
