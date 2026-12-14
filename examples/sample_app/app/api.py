"""OrderFlow API 엔트리포인트 (FastAPI 선택적 연동 지원)."""

from __future__ import annotations

from typing import Any

from .db import Database
from .orders import OrderService
from .payments import PaymentService


class OrderFlowApp:
    """프레임워크 독립적인 OrderFlow 애플리케이션 파사드."""

    def __init__(self, db_path: str = ":memory:") -> None:
        self.db = Database(db_path)
        self.orders = OrderService(self.db)
        self.payments = PaymentService(self.db)

    def handle_create_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self.orders.create_order(
            user_id=payload["user_id"],
            item_name=payload["item_name"],
            quantity=payload["quantity"],
            unit_price=payload["unit_price"],
        )

    def handle_charge(self, order_id: str, amount: int) -> dict[str, Any]:
        return self.payments.charge_order(order_id=order_id, amount=amount)


def create_fastapi_app() -> Any:
    """FastAPI가 설치된 환경에서 ASGI 앱을 생성합니다."""
    from fastapi import FastAPI, HTTPException

    api = FastAPI(title="OrderFlow API", version="0.1.0")
    core = OrderFlowApp()

    @api.post("/orders")
    def post_order(payload: dict[str, Any]) -> dict[str, Any]:
        return core.handle_create_order(payload)

    @api.get("/users/{user_id}/orders")
    def get_user_orders(user_id: str) -> list[dict[str, Any]]:
        return core.orders.get_user_orders(user_id)

    @api.post("/orders/{order_id}/charge")
    def post_charge(order_id: str, amount: int) -> dict[str, Any]:
        try:
            return core.handle_charge(order_id, amount)
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    return api
