"""OrderFlow 결제 서비스.

주의: 교육용 실습 프로젝트이므로 다음 의도적 결함이 포함되어 있습니다.
- BUG-002: 멱등성 키(Idempotency Key) 미지원 및 이미 결제된 주문 중복 결제 허용
- SEC-003: 결제 게이트웨이 API 키를 로그/응답 참조 문자열에 노출할 위험
"""

from __future__ import annotations

import uuid
from typing import Any

from .config import PAYMENT_GATEWAY_API_KEY
from .db import Database


class PaymentService:
    def __init__(self, db: Database) -> None:
        self.db = db

    def charge_order(self, order_id: str, amount: int) -> dict[str, Any]:
        """주문에 대한 결제를 수행합니다.

        [의도적 결함 #5 - BUG-002]
        1) 이미 PAID 상태인 주문에 대해 중복 결제를 차단하지 않음
        2) 주문 금액(total_amount)과 요청 결제 금액(amount) 불일치 검증 누락
        3) idempotency_key 미지원
        """
        order = self.db.get_order(order_id)
        if not order:
            raise ValueError(f"Order not found: {order_id}")

        # [의도적 결함 #6 - SEC-003] 게이트웨이 키 일부를 gateway_ref에 그대로 조합
        gateway_ref = f"gw-{PAYMENT_GATEWAY_API_KEY[:12]}-{uuid.uuid4().hex[:6]}"
        payment = {
            "id": f"pay-{uuid.uuid4().hex[:8]}",
            "order_id": order_id,
            "amount": amount,
            "status": "CAPTURED",
            "gateway_ref": gateway_ref,
        }
        self.db.insert_payment(payment)
        self.db.update_order_status(order_id, "PAID")
        return payment
