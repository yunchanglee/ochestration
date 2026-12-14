#!/usr/bin/env bash
# Antigravity PreToolUse Safety Gate Hook 예제
# 위험한 파괴적 셸 명령이나 운영 DB 직접 조작 패턴이 감지되면 비정상 종료(exit 2)로 실행을 차단합니다.
set -euo pipefail

PAYLOAD="$(cat)"

DANGEROUS_PATTERNS=(
  "rm -rf /"
  "DROP TABLE"
  "git push --force"
  "curl .*\\|.*sh"
)

for pat in "${DANGEROUS_PATTERNS[@]}"; do
  if echo "$PAYLOAD" | grep -Eqi "$pat"; then
    echo "[SAFETY GATE BLOCKED] 금지된 위험 패턴 감지: $pat" >&2
    exit 2
  fi
done

exit 0
