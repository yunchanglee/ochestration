# Level 4 (고급) `/swarm` 공유 보드 협업 & 운영 플레이북

## 시나리오: OrderFlow v2.0 멀티-모듈 동시 기능 개발
기존 `examples/sample_app`에 두 개의 신규 기능(① 쿠폰/VIP 할인 엔진, ② 결제 완료 웹훅 & 재시도 큐)을
서로 다른 워커가 충돌 없이 병렬 구현하고, 전담 QA 검증 에이전트와 Monitor가 품질과 진행을 보장합니다.

---

## Step 1. `/swarm` 세션 시작 프롬프트 (사용자가 CLI/App에 입력)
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

## Step 2. 코디네이터가 실행하는 핵심 `swarm` 도구 호출 패턴

### 2-1) 스웜 제목 지정 및 사용 가능 모델 확인
```json
{"action": "title", "title": "OrderFlow v2.0 Parallel Delivery"}
{"action": "models"}
```

### 2-2) Sharding(`tasks`) + 격리 워크스페이스(`share`) + 모델 믹싱(`flash`)
```json
{
  "action": "add",
  "name": "feat",
  "workspace": "share",
  "model": "flash",
  "tasks": [
    "examples/sample_app/app/discounts.py를 구현하고 OrderService에 VIP/쿠폰 할인을 연동한 뒤 tests/test_discounts.py를 통과시켜라.",
    "examples/sample_app/app/webhooks.py를 구현하고 PaymentService 결제 완료 시 재시도 가능한 웹훅 디스패처를 연동한 뒤 tests/test_webhooks.py를 통과시켜라."
  ],
  "brief": "각자 할당된 모듈을 독립 워크스페이스에서 구현하고 pytest 통과 증거와 변경 파일 목록을 보드에 보고하라. 완료 조건: 신규 단위 테스트 100% 통과 및 기존 테스트 무결성 유지."
}
```
> 결과: `feat-1`과 `feat-2`가 각자의 Git 공유 워킹 카피에서 동시에 개발을 시작합니다.

### 2-3) 쿼터/용량 초과 시 무중단 모델 전환 (절대 `kill` 후 재스폰 금지!)
```json
{
  "action": "model",
  "name": "feat-1",
  "model": "pro"
}
```
> 기존 대화 히스토리와 작업 상태를 그대로 보존한 채 모델만 교체하여 중단 지점부터 이어서 실행합니다.

### 2-4) 병합 완료 후 워커 영구 정리 (`kill`)
```json
{"action": "status"}
{"action": "kill", "name": "feat-1"}
{"action": "kill", "name": "feat-2"}
```
> **주의:** `kill`은 워커의 `share`/`branch` 워크스페이스를 영구 삭제합니다. 반드시 코디네이터가 변경 사항을 메인 워크스페이스에 병합하고 `pytest`로 검증한 뒤에만 `kill`을 호출하십시오.
