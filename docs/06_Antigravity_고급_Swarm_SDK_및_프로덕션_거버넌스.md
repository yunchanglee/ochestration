# Part 6. [고급] Swarm 협업, Antigravity Python SDK 및 프로덕션 거버넌스

> **학습 목표 (Level 4 · Advanced)**
> - **`/swarm` 공유 메시지 보드 아키텍처**로 다수의 워커를 샤딩(`tasks`)·격리(`share`)·모델 믹싱·교착 감시(`swarm_monitor`)하며 대규모 멀티-모듈 개발을 지휘합니다.
> - **Antigravity Python SDK (`google-antigravity`)**로 CI/CD 파이프라인 및 사내 서비스에 멀티에이전트 오케스트레이션을 직접 임베딩합니다.
> - **Lifecycle Hooks(`hooks.json`)**, **권한 정책**, **모델 티어링(`flash_lite`/`flash`/`pro`)**으로 보안·품질·비용을 동시에 통제하는 프로덕션 거버넌스 체계를 구축합니다.

---

## 1. `/swarm` 공유 메시지 보드 아키텍처

`run_workflow`가 **"정해진 구조(DAG·루프)를 코드로 실행하는 오케스트레이션"**이라면, **`/swarm`**은 **"복잡하고 상호의존적인 대규모 목표를 여러 에이전트가 공개 메시지 보드 위에서 자율적으로 협의·분담·검증하는 협업 오케스트레이션"**입니다.

![그림 6-1: Swarm 공유 메시지 보드 협업 개념 일러스트](../assets/images/03_swarm_collaboration_visual.png)

*도판 해설: 최상단 Coordinator가 작업 브리프를 중앙 Shared Board에 게시하면, 좌우의 Worker 1~4가 각자 격리된 Workspace에서 병렬 구현을 수행하며 보드를 통해 진행 상태와 인터페이스를 동기화하고, 우하단 Monitor가 전체 교착 상태를 상시 감시하는 구조입니다.*

![그림 6-2: /swarm 다중 에이전트 협업, Python SDK 및 프로덕션 거버넌스 통합 아키텍처](../assets/images/12_level4_swarm_and_governance.png)

*도판 해설: 상단은 `/swarm`의 Sharding(`tasks`), 이종 모델 믹싱(Pro 지휘 + Flash 실행 + Flash Lite 모니터링), 무중단 모델 전환(`action="model"`), 상태 머신을 상세화하고, 하단은 프로덕션 운영을 위한 3대 기둥(Python SDK 임베딩 · Hooks 거버넌스 · 모델 티어 비용 최적화)을 정리한 통합 아키텍처입니다.*

### 1.1 `swarm` 도구 액션 및 상태 머신 완벽 정리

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

### 1.2 Swarm 운영 핵심 패턴 3가지
1. **브리프 자급자족 원칙**: `fork`를 쓰지 않는 한 새로 투입된 워커는 코디네이터의 이전 대화를 전혀 모릅니다. `brief`에는 반드시 **소유 범위(Owns)**, **수정 금지 경계**, **완료 정의(Definition of Done, 예: `pytest` 통과 증거)**를 명확히 적어야 합니다.
2. **이종 모델 믹싱 (Heterogeneous Mixing)**: 아키텍처 설계와 최종 병합 판단을 맡는 `Coordinator`는 `pro`로 두고, 명확히 샤딩된 모듈 구현 워커(`feat-1`, `feat-2`)는 `flash`, 교착 감시자(`monitor`)는 `flash_lite`로 배정해 속도와 비용을 극대화합니다.
3. **교착 감시(`swarm_monitor`) 패턴**: 장시간 실행되는 대형 스웜에서는 타이머 기반으로 전체 진행 상태를 점검해, 병목에 걸린 **단 한 명의 에이전트**만 정확히 `@mention`해 재기동하는 `monitor` 워커를 배치합니다.

---

## 2. Antigravity Python SDK (`google-antigravity`) 프로그래밍 통합

CLI나 앱을 넘어 **사내 CI/CD(GitHub Actions, Jenkins), 자동 보안 감사 서버, 야간 마이그레이션 배치**에 Antigravity 오케스트레이션을 내재화할 때는 공식 Python SDK를 사용합니다.

```bash
pip install google-antigravity
```
> [!IMPORTANT]
> `google-antigravity` PyPI 휠에는 플랫폼별 컴파일된 런타임 바이너리가 포함되어 있으므로 반드시 `pip`로 설치하십시오.

### SDK 핵심 구성요소
* **`LocalAgentConfig`**: `system_instructions`와 권한 설정을 정의합니다. **기본값은 안전한 읽기 전용(Read-Only)**이며, 쓰기·명령 실행이 필요할 때만 명시적으로 `capabilities=CapabilitiesConfig()`를 전달합니다.
* **`async with Agent(config) as agent:`**: 바이너리 탐색, 도구 바인딩, 훅 등록, 정책 초기화와 종료 정리를 단일 비동기 컨텍스트 매니저로 처리합니다.
* **3중 실시간 스트리밍**:
  * `async for token in response:` — 응답 텍스트 토큰 스트리밍
  * `async for thought in response.thoughts:` — 모델 내부 추론(Thinking) 델타 관측
  * `async for call in response.tool_calls:` — 강타입 `ToolCall` 이벤트(`call.name`, `call.args`) 실시간 감사 로깅

---

## 3. 프로덕션 거버넌스: Lifecycle Hooks & 모델 티어 비용 최적화

멀티에이전트 시스템이 실무 팀에 도입되면 "에이전트가 위험한 명령을 실행하면 어쩌지?", "토큰 비용이 폭주하면 어쩌지?"라는 두 가지 질문에 반드시 답할 수 있어야 합니다.

### 3.1 Lifecycle Hooks (`.agents/hooks.json`) 6대 이벤트

| 이벤트 | 발동 시점 | Matcher 대상 | 대표 프로덕션 활용 |
| :--- | :--- | :--- | :--- |
| **`SessionStart`** | 새 세션 시작 시 1회 | N/A | 환경 점검, 사내 정책 배너·컨텍스트 초기화 |
| **`PreToolUse`** | 도구 실행 직전 | 도구명 정규식 (`run_command`, `browser_.*`) | **보안 차단 게이트** (`rm -rf /`, `DROP TABLE`, `--force` 실행 차단) |
| **`PostToolUse`** | 도구 실행 직후 | 도구명 정규식 (`edit_file\|write_file`) | **자동 포매터(ruff/black) 및 회귀 테스트(`pytest`) 강제 실행** |
| **`PreInvocation`** | 모델 추론 요청 직전 | N/A | 토큰 사용량·컨텍스트 크기 사전 모니터링 |
| **`PostInvocation`** | 도구 호출 세트 완료 후 | N/A | 중간 진단 메트릭 수집 |
| **`Stop`** | 실행 루프 종료 시 | N/A | 감사 로그 기록, Slack/Webhook 완료 알림 발송 |

### 3.2 모델 티어링 기반 비용·지연 최적화 가이드

모든 에이전트에 최상위 `pro` 모델을 일괄 적용하는 것은 전형적인 비용 안티패턴입니다. 작업 성격에 따라 3개 티어를 전략적으로 분배하면 **품질 저하 없이 전체 토큰 비용을 60~75% 절감**할 수 있습니다.

| 모델 티어 | 지연 / 비용 | 최적 할당 역할 |
| :--- | :--- | :--- |
| **`flash_lite`** | 초저지연 / 최저가 | 의도 라우팅(분류), 로그 필터링, `swarm_monitor` 교착 감시, 단순 JSON 포맷 변환 |
| **`flash`** | 저지연 / 경제적 | `parallel()` 대량 파일 리뷰, 샤딩된 정형 모듈 구현, 단위 테스트 보강, 문서 초안 |
| **`pro`** | 고추론 / 고품질 | 아키텍처 인터페이스 설계, Coordinator 지휘, Stateful 수석 리뷰어, 복잡한 보안 패치·최종 종합 |

---

## 4. [따라하기 실습] Swarm 병렬 개발, SDK CI 감사기, Hooks 보안 게이트

`examples/04_advanced/`에 바로 실행 및 적용 가능한 3가지 고급 실습 패키지가 준비되어 있습니다.

### 실습 4-1: `/swarm`으로 OrderFlow v2.0 멀티-모듈 병렬 개발 (`swarm_playbook.md`)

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

### 실습 4-2: Antigravity Python SDK 병렬 CI 감사기 (`sdk_orchestrator.py`)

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

### 실습 4-3: Lifecycle Hooks 보안 차단 게이트 검증 (`hooks.json` + `safety_gate.sh`)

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

## 5. 프로덕션 오케스트레이션 최종 체크리스트

- [ ] **적정 레벨 선택**: 단일 세션+Skills로 충분한 작업을 과도하게 멀티에이전트화하지 않았는가?
- [ ] **컨텍스트 위생**: 대량 파일 조사·로그 분석을 `research` 또는 `trajectory()`로 격리했는가?
- [ ] **최소 권한 & 격리**: 읽기 전용 감사 워커에 `EnableWriteTools: false`를, 병렬 쓰기 워커에 `workspace="share"|"branch"`를 적용했는가?
- [ ] **결정론적 검증 게이트**: 코드 수정 루프에 `schema` 검증, `pytest` 실행, `MAX_ATTEMPTS` 상한을 모두 결합했는가?
- [ ] **안전한 수명주기**: 격리 워커를 `kill`하기 전에 반드시 패치/커밋을 메인 워크스페이스에 병합하고 테스트했는가?
- [ ] **비용 & 거버넌스**: `flash_lite`/`flash`/`pro` 모델 티어링과 `.agents/hooks.json` 보안 게이트를 적용했는가?
