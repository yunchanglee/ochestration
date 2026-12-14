"""[중급 실습 3-3] trajectory() 기반 실패 명령 로그 마이닝 & 원인 분석 파이프라인.

이전 대화에서 실패한 `run_command` 스텝들을 재실행 없이 `await trajectory()`로 추출하고,
단계별 `pipeline()`으로 원인 분류 → 수정 패치 초안을 생성합니다.
"""

import json

phase("1. Mine Failed Commands from Trajectory")
steps = await trajectory(tools=["run_command"], last=30)
failed_steps = [
    {
        "step_index": s.index,
        "command": (s.args or {}).get("CommandLine", ""),
        "output": (s.output or "")[-3000:],  # 최근 3,000자로 컨텍스트 슬라이싱
    }
    for s in steps
    if s.status == "ERROR" and s.output
]
log(f"최근 30개 명령 중 실패 스텝 {len(failed_steps)}건 추출")

if not failed_steps:
    print(json.dumps({"status": "clean", "message": "실패한 명령 로그가 없습니다."}, ensure_ascii=False))
else:
    phase("2. Sequential Root-Cause Pipeline")
    ANALYSIS_SCHEMA = {
        "type": "object",
        "properties": {
            "step_index": {"type": "integer"},
            "root_cause": {"type": "string"},
            "fix_command_or_patch": {"type": "string"},
        },
        "required": ["step_index", "root_cause", "fix_command_or_patch"],
    }

    # 의존성이 있는 에러 연쇄를 시간순(oldest-first)으로 순차 분석
    analyses = await pipeline(
        failed_steps,
        lambda item: agent(
            f"실패 스텝 #{item['step_index']} 분석:\n"
            f"명령어: {item['command']}\n"
            f"출력(말미):\n{item['output']}\n\n"
            "근본 원인과 즉시 실행 가능한 해결 조치를 간결히 제시하라.",
            schema=ANALYSIS_SCHEMA,
            role=f"Diagnose step #{item['step_index']}",
            model="flash",
        ),
    )

    print(json.dumps(analyses, ensure_ascii=False, indent=2))
