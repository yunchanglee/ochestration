"""OrderFlow 실습용 백엔드 서비스 설정 모듈.

주의: 교육용 실습 프로젝트이므로 의도적인 보안 안티패턴(하드코딩 시크릿)이 포함되어 있습니다.
Level 2(보안 감사) 및 Level 3(자동 수정 워크플로)에서 이를 탐지하고 환경변수 기반으로 개선합니다.
"""

import os

# [의도적 결함 #1 - SEC-001] 운영 시크릿 및 API 키 하드코딩
JWT_SECRET_KEY = "orderflow-super-secret-prod-key-2026-do-not-leak"
PAYMENT_GATEWAY_API_KEY = "pk_live_orderflow_9876543210abcdef"
ADMIN_MASTER_TOKEN = "admin-token-0000"

DATABASE_PATH = os.getenv("ORDERFLOW_DB_PATH", ":memory:")
DEFAULT_CURRENCY = "KRW"
TAX_RATE = 0.10
