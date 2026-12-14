"""[고급 실습 4-2] Antigravity Python SDK 기반 프로그래밍적 멀티 에이전트 오케스트레이터.

공식 패키지 설치:
    pip install google-antigravity

주요 기능 시연:
1. LocalAgentConfig + CapabilitiesConfig(읽기 전용 vs 쓰기 권한 분리)
2. asyncio.gather()를 이용한 다중 전문 에이전트 병렬 오케스트레이션
3. response.thoughts 및 response.tool_calls 실시간 감사 스트리밍
4. CI/CD 파이프라인(GitHub Actions 등)에서 PR 자동 감사 게이트로 임베딩 가능한 구조
"""

from __future__ import annotations

import asyncio
import json
import sys
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class AuditTarget:
    role: str
    focus: str
    target_path: str
    allow_write: bool = False


async def run_specialist_agent(target: AuditTarget) -> dict[str, Any]:
    """단일 전문 에이전트를 SDK로 기동하고 추론/도구 호출을 감사 로깅합니다."""
    from google.antigravity import Agent, CapabilitiesConfig, LocalAgentConfig

    # 보안 원칙: 감사 에이전트는 기본적으로 읽기 전용(capabilities 미지정)으로 실행
    config_kwargs: dict[str, Any] = {
        "system_instructions": (
            f"당신은 {target.role}입니다. "
            f"'{target.target_path}'에서 {target.focus} 영역만 정밀 분석하고 "
            "간결한 마크다운 요약으로 보고하십시오."
        ),
    }
    if target.allow_write:
        config_kwargs["capabilities"] = CapabilitiesConfig()

    config = LocalAgentConfig(**config_kwargs)

    collected_tokens: list[str] = []
    tool_audit_log: list[str] = []

    async with Agent(config) as agent:
        response = await agent.chat(
            f"대상 경로 `{target.target_path}`를 분석하고 P0/P1 이슈 목록을 보고하라."
        )

        async def stream_text() -> None:
            async for token in response:
                collected_tokens.append(token)

        async def stream_tool_calls() -> None:
            async for call in response.tool_calls:
                entry = f"[{target.role}] ToolCall: {call.name}({call.args})"
                tool_audit_log.append(entry)
                print(entry, file=sys.stderr)

        async def stream_thoughts() -> None:
            async for thought in response.thoughts:
                # 운영 환경에서는 구조화 로거(OpenTelemetry 등)로 전송
                _ = thought

        await asyncio.gather(stream_text(), stream_tool_calls(), stream_thoughts())

    return {
        "role": target.role,
        "report": "".join(collected_tokens),
        "tool_calls": tool_audit_log,
    }


async def orchestrate_ci_audit(target_path: str = "examples/sample_app/app") -> dict[str, Any]:
    """보안·성능·테스트 3개 전문 에이전트를 비동기 병렬 실행 후 결과를 집계합니다."""
    targets = [
        AuditTarget(
            role="Security Auditor",
            focus="SQL Injection, 하드코딩 시크릿, 민감정보 로그 노출",
            target_path=target_path,
            allow_write=False,
        ),
        AuditTarget(
            role="Performance Engineer",
            focus="N+1 쿼리, 불필요한 DB 풀스캔, 동기 블로킹 병목",
            target_path=target_path,
            allow_write=False,
        ),
        AuditTarget(
            role="QA Architect",
            focus="경계값 입력 검증, 결제 멱등성, 누락된 회귀 테스트",
            target_path=target_path,
            allow_write=False,
        ),
    ]

    results = await asyncio.gather(*(run_specialist_agent(t) for t in targets))
    return {
        "target_path": target_path,
        "specialist_count": len(results),
        "results": results,
    }


def main() -> None:
    try:
        import google.antigravity  # noqa: F401
    except ImportError:
        print(
            "[안내] `google-antigravity` 패키지가 설치되어 있지 않습니다.\n"
            "실제 실행하려면 `pip install google-antigravity` 후 다시 실행하세요.\n"
            "현재 파일의 Python 문법 및 구조는 정상입니다."
        )
        sys.exit(0)

    summary = asyncio.run(orchestrate_ci_audit())
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
