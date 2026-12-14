"""OrderFlow 주문 서비스.

주의: 교육용 실습 프로젝트이므로 다음 의도적 결함이 포함되어 있습니다.
- BUG-001: quantity / unit_price 음수 또는 0 입력 검증 누락
- PERF-001: list_orders_with_users()에서 주문 수만큼 DB를 반복 조회하는 N+1 쿼리 병목
"""

from __future__ import annotations

import uuid
from typing import Any

from .config import TAX_RATE
from .db import Database


class OrderService:
    def __init__(self, db: Database) -> None:
        self.db = db

    def create_order(
        self,
        user_id: str,
        item_name: str,
        quantity: int,
        unit_price: int,
    ) -> dict[str, Any]:
        """신규 주문을 생성합니다.

        [의도적 결함 #3 - BUG-001] quantity <= 0 또는 unit_price < 0 검증이 누락되어 있음.
        """
        subtotal = quantity * unit_price
        total_amount = int(subtotal * (1 + TAX_RATE))
        order = {
            "id": f"ord-{uuid.uuid4().hex[:8]}",
            "user_id": user_id,
            "item_name": item_name,
            "quantity": quantity,
            "unit_price": unit_price,
            "total_amount": total_amount,
            "status": "PENDING",
        }
        self.db.insert_order(order)
        return order

    def get_user_orders(self, user_id: str) -> list[dict[str, Any]]:
        return self.db.find_orders_by_user(user_id)

    def list_orders_with_users(self) -> list[dict[str, Any]]:
        """모든 주문에 사용자 정보를 결합하여 반환합니다.

        [의도적 결함 #4 - PERF-001] 전형적인 N+1 쿼리 병목 (JOIN 또는 배치 조회 미사용).
        """
        orders = self.db.list_all_orders()
        enriched: list[dict[str, Any]] = []
        for order in orders:
            user = self.db.get_user_by_id(order["user_id"])
            enriched.append(
                {
                    **order,
                    "user_name": user["name"] if user else "UNKNOWN",
                    "user_tier": user["tier"] if user else "NONE",
                }
            )
        return enriched
