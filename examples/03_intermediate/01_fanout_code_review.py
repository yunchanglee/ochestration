"""[중급 실습 3-1] Fan-out / Fan-in 병렬 코드리뷰 Dynamic Workflow.

실행 방법 (Antigravity 에이전트에서):
  run_workflow(
      ScriptPath="/abs/path/to/examples/03_intermediate/01_fanout_code_review.py",
      Description="OrderFlow 병렬 코드리뷰 및 우선순위 통합 리포트",
      Args={"target_dir": "examples/sample_app/app"}
  )
"""

import json

target_dir = args.get("target_dir", "examples/sample_app/app")

FILE_LIST_SCHEMA = {
    "type": "array",
    "items": {"type": "string"},
}

REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "file": {"type": "string"},
        "issues": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "severity": {"type": "string", "enum": ["P0", "P1", "P2"]},
                    "line": {"type": "integer"},
                    "category": {"type": "string", "enum": ["SECURITY", "BUG", "PERFORMANCE", "MAINTAINABILITY"]},
                    "summary": {"type": "string"},
                    "fix_suggestion": {"type": "string"},
                },
                "required": ["id", "severity", "line", "category", "summary", "fix_suggestion"],
            },
        },
    },
    "required": ["file", "issues"],
}

FINAL_REPORT_SCHEMA = {
    "type": "object",
    "properties": {
        "total_issues": {"type": "integer"},
        "p0_count": {"type": "integer"},
        "executive_summary": {"type": "string"},
        "prioritized_actions": {
            "type": "array",
            "items": {"type": "string"},
        },
    },
    "required": ["total_issues", "p0_count", "executive_summary", "prioritized_actions"],
}

# Phase 1: 대상 파일 동적 탐색 (가벼운 flash 모델 사용)
phase("1. Discover Target Files")
files = await agent(
    f"'{target_dir}' 디렉토리 아래의 모든 Python(.py) 소스 파일 경로를 찾아 배열로 반환하라. "
    "__init__.py는 제외하고 상대 경로만 반환하라.",
    schema=FILE_LIST_SCHEMA,
    role="File Discoverer",
    model="flash",
)
log(f"발견된 리뷰 대상 파일 ({len(files)}개): {files}")

# Phase 2: 파일별 병렬 Fan-out 코드리뷰 (독립 컨텍스트 + flash 티어)
phase("2. Parallel File Review")
reviews = await parallel(
    files,
    lambda f: agent(
        f"파일 '{f}'을 정밀 감사하라.\n"
        "보안(SQLi, 시크릿 노출), 버그(입력검증, 중복결제), 성능(N+1 쿼리)을 찾아 "
        "지정된 JSON 스키마에 맞춰 반환하라. 결함이 없으면 issues를 빈 배열로 반환하라.",
        schema=REVIEW_SCHEMA,
        role=f"Review {f.split('/')[-1]}",
        model="flash",
    ),
)

for r in reviews:
    log(f"- {r['file']}: {len(r['issues'])}건 발견")

# Phase 3: 고추론 pro 모델로 Fan-in 종합 및 우선순위화
phase("3. Synthesize Final Report")
report = await agent(
    "다음은 파일별 병렬 코드리뷰 결과(JSON)이다.\n"
    f"{json.dumps(reviews, ensure_ascii=False, indent=2)}\n\n"
    "중복을 제거하고 P0 → P1 → P2 순으로 즉시 실행할 조치 목록을 요약하라.",
    schema=FINAL_REPORT_SCHEMA,
    role="Lead Architect Aggregator",
    model="pro",
)

log(f"최종 집계: 총 {report['total_issues']}건 (P0: {report['p0_count']}건)")
print(json.dumps(report, ensure_ascii=False, indent=2))
