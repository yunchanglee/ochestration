"""[중급 실습 3-2] Stateful Reviewer + Parallel Fixers 평가자-최적화기 루프.

핵심 학습 포인트:
1. `reviewer = agent(...)`로 멀티턴 컨텍스트를 유지하는 Stateful 에이전트 생성
2. `parallel()`로 다수 결함을 동시 수정(또는 패치 제안)
3. `call_tool("run_command", ...)`로 실제 pytest 실행 결과를 객관적 게이트로 활용
4. `MAX_ATTEMPTS` 상한으로 무한 루프 및 토큰 폭주 방지
5. 완료 후 `del reviewer`로 명시적 리소스 해제
"""

import json

MAX_ATTEMPTS = args.get("max_attempts", 3)
TARGET_DIR = args.get("target_dir", "examples/sample_app")

BUG_LIST_SCHEMA = {
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "id": {"type": "string"},
            "file": {"type": "string"},
            "description": {"type": "string"},
        },
        "required": ["id", "file", "description"],
    },
}

VERDICT_SCHEMA = {
    "type": "object",
    "properties": {
        "passed": {"type": "boolean"},
        "summary": {"type": "string"},
        "remaining_bugs": BUG_LIST_SCHEMA,
    },
    "required": ["passed", "summary", "remaining_bugs"],
}

phase("1. Initial Audit (Stateful Reviewer Turn 1)")
reviewer = agent(
    "당신은 Python 백엔드 수석 보안·품질 리뷰어입니다. "
    "항상 실제 코드와 pytest 출력에 근거하여 엄격하게 판정합니다.",
    role="Lead Reviewer (Stateful)",
    model="pro",
)

bugs = await reviewer(
    f"'{TARGET_DIR}/app'의 치명적 보안 취약점(SQLi, 하드코딩 시크릿)과 "
    "도메인 결함(음수 수량, 중복 결제, N+1 쿼리)을 목록으로 추출하라.",
    schema=BUG_LIST_SCHEMA,
)
log(f"초기 탐지 결함: {len(bugs)}건")

final_verdict = None
for attempt in range(1, MAX_ATTEMPTS + 1):
    phase(f"2.{attempt}. Fix & Verify Iteration #{attempt}")

    if not bugs:
        log("남은 결함이 없어 루프를 조기 종료합니다.")
        break

    # 결함별 병렬 패치 설계 (실제 파일 편집 시 workspace='share'로 격리하거나 파일별 순차 적용)
    fixes = await parallel(
        bugs,
        lambda b: agent(
            f"결함 {b['id']} ({b['file']}): {b['description']}\n"
            "해당 결함을 해결하는 안전한 수정 패치와 회귀 테스트 코드를 작성하고 변경 요약을 반환하라.",
            schema={"type": "string"},
            role=f"Fix {b['id']}",
            workspace="share",
            model="flash",
        ),
    )

    # 결정론적 검증 게이트: LLM 판단에만 의존하지 않고 실제 pytest 실행
    try:
        test_output = await call_tool(
            "run_command",
            CommandLine=f"PYTHONPATH={TARGET_DIR} pytest -q {TARGET_DIR}/tests",
            WaitMsBeforeAsync=8000,
            toolSummary="Run sample_app pytest gate",
        )
    except ToolError as exc:
        test_output = f"TEST_FAILED ({exc.tool}): {exc.message}"

    # Stateful Reviewer Turn 2+: 이전 턴의 지적 맥락을 그대로 기억한 상태로 재검증!
    final_verdict = await reviewer(
        f"[시도 #{attempt} 검증 요청]\n"
        f"워커 수정 요약:\n{json.dumps(fixes, ensure_ascii=False, indent=2)}\n\n"
        f"pytest 실행 결과:\n{test_output}\n\n"
        "모든 결함이 누락 없이 해결되고 테스트가 통과했는지 판정하라.",
        schema=VERDICT_SCHEMA,
    )
    log(f"시도 #{attempt} 판정: passed={final_verdict['passed']} | {final_verdict['summary']}")

    if final_verdict["passed"]:
        break
    bugs = final_verdict["remaining_bugs"]

# Stateful 에이전트 명시적 종료
del reviewer

phase("3. Complete")
print(json.dumps(final_verdict or {"passed": True, "summary": "No bugs found"}, ensure_ascii=False, indent=2))
