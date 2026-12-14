# Part 5. [중급] Dynamic Workflow (`run_workflow`): Python 코드 기반 프로그래밍적 오케스트레이션

> **학습 목표 (Level 3 · Intermediate)**
> - Python 스크립트(`run_workflow`)로 다수의 에이전트를 **결정론적 제어 흐름(루프·병렬·파이프라인·조건 분기)** 아래 오케스트레이션합니다.
> - **Schema-First 계약(`schema` + `finish`)**, **지연 평가(Lazy Evaluation)**, **Stateless vs Stateful 멀티턴 에이전트**의 차이를 완벽히 마스터합니다.
> - `call_tool()`과 `trajectory()`를 결합해 **Fan-out 코드리뷰**, **Evaluator-Optimizer 자동 수정 루프**, **실패 로그 마이닝 파이프라인** 3종을 직접 실행·응용합니다.

---

## 1. Dynamic Workflow (`run_workflow`) 아키텍처

`run_workflow`는 **오케스트레이션 로직 자체를 짧은 Python 스크립트로 작성해 실행하는 Antigravity의 핵심 프로그래밍 오케스트레이션 엔진**입니다. 독립된 `python3` 프로세스(Python 3.8+, 최상위 `await` 지원)에서 실행되며, 개발자는 익숙한 Python 문법(`for`, `if`, `try/except`, `json`)으로 에이전트들의 DAG를 정밀하게 제어합니다.

![그림 5-1: Dynamic Workflow (run_workflow) 실행 엔진과 Fan-out/Fan-in DAG](../assets/images/10_level3_workflow_dag.png)

*도판 해설: 좌측 Python Workflow Script 프로세스가 `args`, `trajectory()`, `call_tool()`을 제어하면서, `phase("1. Discover")` → `phase("2. Parallel Review")`(`parallel()` 동시 팬아웃) → `phase("3. Synthesize")`(`pro` 모델 집계)의 3단계 DAG를 JSON Schema 검증 아래 실행하는 전체 아키텍처입니다.*

### 1.1 핵심 프리미티브 완벽 레퍼런스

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

## 2. 반드시 숙지해야 할 4가지 핵심 동작 원리

### 2.1 Schema-First 계약 (환각·파싱 실패 원천 차단)
워크플로 안의 모든 `agent()` 실행에는 **`schema` (JSON Schema dict 또는 str)**가 필수입니다.
* 에이전트는 작업 종료 시 반드시 자신의 `finish` 도구를 호출해 결과를 제출해야 하며, 런타임이 `schema` 대비 유효성을 자동 검증합니다.
* `await agent(...)`는 파싱된 Python 객체(`list`, `dict`, `bool`, `str`)를 즉시 반환합니다. 자유 텍스트가 필요하면 `{"type": "string"}`을 지정합니다.
* 에이전트가 `finish`를 호출하지 않고 종료하면 워크플로는 즉시 실패 처리됩니다.

### 2.2 Stateless (`await agent()`) vs Stateful (`a = agent(); await a()`)

| 구분 | 코드 형태 | 컨텍스트 유지 | 리소스 수명 | 대표 용도 |
| :--- | :--- | :--- | :--- | :--- |
| **Stateless (1회용)** | `res = await agent(prompt, schema)` | 1회 실행 후 종료 (두 번 await 시 캐시 반환) | 실행 종료 즉시 정리 | Fan-out 파일 리뷰, 단발성 변환·추출 |
| **Stateful (멀티턴)** | `a = agent(sys_prompt, role=...)`<br/>`r1 = await a(p1, s1)`<br/>`r2 = await a(p2, s2)` | **턴 간 전체 대화 컨텍스트 유지** | `del a` 또는 워크플로 종료 시 정리 | 리뷰→수정→재검증 루프(Evaluator-Optimizer) |

> [!CAUTION]
> **Stateless/Stateful 혼용 금지**: 하나의 `agent(...)` 객체는 **직접 `await`하거나** **호출(`a(...)`)하는 것 중 한 가지 방식**으로만 사용해야 합니다. 둘을 섞으면 오류가 발생합니다.

![그림 5-2: 컨텍스트 유지 멀티턴 에이전트 기반 리뷰-수정-재검증 루프](../assets/images/11_level3_evaluator_loop.png)

*도판 해설: 좌측의 Stateful `reviewer` 에이전트가 Turn 1에서 발견한 결함 목록을 기억한 채, 우측의 Stateless Parallel Fixers가 수정하고 결정론적 `pytest` 게이트(`call_tool`)를 통과한 결과를 Turn 2에서 다시 검증하는 Evaluator-Optimizer 루프 구조입니다.*

### 2.3 에페메랄 워크스페이스(`branch` / `share`) 데이터 회수 원칙
워크플로 에이전트에 `workspace="branch"` 또는 `workspace="share"`를 지정하면, **에이전트가 종료(`await` 완료, `del`, 또는 워크플로 종료)되는 즉시 해당 격리 디렉토리가 삭제**됩니다. 따라서 코드 수정 워커는 반드시 종료 전에:
1. 변경된 diff/패치 내용을 `finish` 결과 JSON에 담아 반환하거나,
2. 원격/공유 브랜치에 커밋·푸시하도록 프롬프트에 명시해야 합니다.

### 2.4 컨텍스트 격리 & 프롬프트 완결성
워크플로 내부 에이전트들은 **부모 파이썬 스크립트나 서로의 존재를 볼 수 없습니다**. 각 `agent()` 프롬프트에는 필요한 파일 경로, 규칙, 출력 형식을 완결성 있게 f-string으로 주입해야 합니다.

---

## 3. [따라하기 실습] 3종 실전 Dynamic Workflow 실행

`examples/03_intermediate/` 디렉토리에 AST 구문 검증이 완료된 3개의 실전 워크플로 스크립트와 `workflow.json`이 준비되어 있습니다.

### 실습 3-1: Fan-out / Fan-in 병렬 코드리뷰 (`01_fanout_code_review.py`)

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

### 실습 3-2: Stateful Reviewer + 결정론적 `pytest` 게이트 루프 (`02_evaluator_optimizer_loop.py`)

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

### 실습 3-3: `trajectory()` 기반 실패 로그 마이닝 파이프라인 (`03_trajectory_debug_pipeline.py`)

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

## 4. 중급 단계 실전 방어 코딩 패턴

1. **`ToolError.denied` 구분 처리**: 워크플로 내부에서는 사용자에게 승인 팝업을 띄울 수 없습니다. 사전 승인되지 않은 도구 호출은 `ToolError`를 발생시키며 `exc.denied == True`로 설정되므로, 거부된 호출은 건너뛰고 실제 런타임 오류만 실패 처리하도록 분기하십시오.
2. **Fail-fast 대응**: `parallel()`은 한 항목이 실패하면 나머지를 전부 취소합니다. 부분 실패를 허용하고 싶다면 `fn`을 `async def safe_review(f): try: ... except Exception as e: return {"file": f, "error": str(e)}` 형태로 감싸십시오.
3. **ScriptPath 우선 사용**: `run_workflow`에 인라인 `Script` 대신 파일 경로(`ScriptPath`)를 사용하면 에러 발생 줄 번호를 보고 즉시 수정·재실행할 수 있으며 Git 버전 관리와 `workflow.json` 스키마 검증 이점을 모두 누릴 수 있습니다.
