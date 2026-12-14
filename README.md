# Google Antigravity Orchestration 실전 교육과정 (현업 개발자 / AI 엔지니어용)

Google Antigravity 플랫폼을 중심으로 **AI 에이전트 오케스트레이션의 이론·발전사·타사 비교**부터 **기초 → 초급 → 중급 → 고급 따라하기 실습**까지 한 번에 마스터할 수 있는 종합 기술 교육 패키지입니다.

---

## 1. 교육자료 구성 (문서 네비게이션)

### 통합 마스터 교재 (전체 수록)
- **통합 Markdown 교재**: [`Antigravity_Orchestration_교육자료_통합본.md`](./Antigravity_Orchestration_교육자료_통합본.md)
- **통합 고품질 PDF 교재**: [`Antigravity_Orchestration_교육자료_통합본.pdf`](./Antigravity_Orchestration_교육자료_통합본.pdf)

### 모듈별 분할 교재 (`docs/`)
| 모듈 | 파일 | 난이도 | 핵심 주제 | 포함 시각 자료 |
| :--- | :--- | :---: | :--- | :--- |
| **Part 1** | [`01_오케스트레이션_개념_및_발전단계.md`](./docs/01_오케스트레이션_개념_및_발전단계.md) | 이론 | 컨텍스트 경제학, 5단계 발전사, 6대 디자인 패턴 | 그림 1-1 ~ 1-3 (3종) |
| **Part 2** | [`02_타사_및_모델별_오케스트레이션_현황.md`](./docs/02_타사_및_모델별_오케스트레이션_현황.md) | 비교 | Google · Anthropic · OpenAI · MS · Cursor · LangGraph/CrewAI, MCP/A2A | 그림 2-1 ~ 2-2 (2종) |
| **Part 3** | [`03_Antigravity_기초_단일에이전트와_서브에이전트_입문.md`](./docs/03_Antigravity_기초_단일에이전트와_서브에이전트_입문.md) | **기초 (L1)** | 4단계 스펙트럼, Rules/Skills/MCP/Sandbox, 내장 `research` 위임 | 그림 3-1 ~ 3-2 (2종) |
| **Part 4** | [`04_Antigravity_초급_커스텀_서브에이전트와_워크스페이스_격리.md`](./docs/04_Antigravity_초급_커스텀_서브에이전트와_워크스페이스_격리.md) | **초급 (L2)** | `define_subagent`, `inherit`/`share`/`branch` 격리, `send_message` | 그림 4-1 (1종) |
| **Part 5** | [`05_Antigravity_중급_Dynamic_Workflow_프로그래밍적_오케스트레이션.md`](./docs/05_Antigravity_중급_Dynamic_Workflow_프로그래밍적_오케스트레이션.md) | **중급 (L3)** | `run_workflow` (`phase`/`parallel`/`pipeline`), Schema, Stateful Loop, `trajectory()` | 그림 5-1 ~ 5-2 (2종) |
| **Part 6** | [`06_Antigravity_고급_Swarm_SDK_및_프로덕션_거버넌스.md`](./docs/06_Antigravity_고급_Swarm_SDK_및_프로덕션_거버넌스.md) | **고급 (L4)** | `/swarm` 공유보드·Sharding·Monitor, Python SDK, `hooks.json`, 모델 티어링 | 그림 6-1 ~ 6-2 (2종) |

---

## 2. 실행 가능한 실습 프로젝트 (`examples/`)

전 단계는 의도적인 보안·성능·도메인 결함 6종이 심어진 Python 백엔드 프로젝트(**OrderFlow API**)를 공통 대상으로 실습합니다.

```text
examples/
├── sample_app/                                  # 공통 실습 대상 OrderFlow 백엔드 + pytest
│   ├── app/ (config.py, db.py, orders.py, payments.py, api.py)
│   └── tests/test_orders.py
├── 01_foundation/                               # [기초] GEMINI.md, orderflow-audit SKILL.md, 프롬프트 3종
├── 02_beginner/                                 # [초급] 커스텀 서브에이전트 3종 명세 & 격리 워크스페이스 실습
├── 03_intermediate/                             # [중급] run_workflow Python 스크립트 3종 + workflow.json
│   ├── 01_fanout_code_review.py
│   ├── 02_evaluator_optimizer_loop.py
│   ├── 03_trajectory_debug_pipeline.py
│   └── workflow.json
└── 04_advanced/                                 # [고급] /swarm 플레이북, Python SDK 오케스트레이터, Hooks 게이트
    ├── swarm_playbook.md
    ├── sdk_orchestrator.py
    ├── hooks.json
    └── scripts/safety_gate.sh
```

### 빠른 환경 확인
```bash
PYTHONPATH=examples/sample_app pytest -v examples/sample_app/tests
```
