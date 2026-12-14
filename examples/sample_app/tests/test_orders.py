"""OrderFlow 기본 단위 테스트 (의도적으로 보안/엣지 케이스 누락 상태)."""

from app.api import OrderFlowApp


def test_create_order_calculates_tax() -> None:
    app = OrderFlowApp()
    order = app.handle_create_order(
        {
            "user_id": "u-100",
            "item_name": "Mechanical Keyboard",
            "quantity": 2,
            "unit_price": 100000,
        }
    )
    assert order["status"] == "PENDING"
    assert order["total_amount"] == 220000


def test_charge_order_marks_paid() -> None:
    app = OrderFlowApp()
    order = app.handle_create_order(
        {
            "user_id": "u-100",
            "item_name": "USB-C Dock",
            "quantity": 1,
            "unit_price": 50000,
        }
    )
    payment = app.handle_charge(order["id"], order["total_amount"])
    assert payment["status"] == "CAPTURED"
    updated = app.db.get_order(order["id"])
    assert updated is not None and updated["status"] == "PAID"


def test_list_orders_with_users() -> None:
    app = OrderFlowApp()
    app.handle_create_order(
        {
            "user_id": "u-200",
            "item_name": "Monitor Stand",
            "quantity": 1,
            "unit_price": 30000,
        }
    )
    rows = app.orders.list_orders_with_users()
    assert len(rows) == 1
    assert rows[0]["user_name"] == "Lee Eng"
