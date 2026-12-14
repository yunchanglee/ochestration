"""OrderFlow SQLite 데이터베이스 접근 계층.

주의: 교육용 실습 프로젝트이므로 의도적인 SQL Injection 취약점 및 N+1 조회 패턴이 포함되어 있습니다.
"""

from __future__ import annotations

import sqlite3
from typing import Any


class Database:
    """간단한 SQLite 래퍼."""

    def __init__(self, db_path: str = ":memory:") -> None:
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        cur = self.conn.cursor()
        cur.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                tier TEXT NOT NULL DEFAULT 'STANDARD'
            );
            CREATE TABLE IF NOT EXISTS orders (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                item_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price INTEGER NOT NULL,
                total_amount INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'PENDING'
            );
            CREATE TABLE IF NOT EXISTS payments (
                id TEXT PRIMARY KEY,
                order_id TEXT NOT NULL,
                amount INTEGER NOT NULL,
                status TEXT NOT NULL,
                gateway_ref TEXT
            );
            """
        )
        cur.execute(
            "INSERT OR IGNORE INTO users (id, name, tier) VALUES ('u-100', 'Kim Dev', 'VIP')"
        )
        cur.execute(
            "INSERT OR IGNORE INTO users (id, name, tier) VALUES ('u-200', 'Lee Eng', 'STANDARD')"
        )
        self.conn.commit()

    def find_orders_by_user(self, user_id: str) -> list[dict[str, Any]]:
        """사용자의 주문 목록을 조회합니다.

        [의도적 결함 #2 - SEC-002] 문자열 포매팅을 사용한 SQL Injection 취약점!
        """
        query = f"SELECT * FROM orders WHERE user_id = '{user_id}'"
        rows = self.conn.execute(query).fetchall()
        return [dict(r) for r in rows]

    def get_user_by_id(self, user_id: str) -> dict[str, Any] | None:
        row = self.conn.execute(
            "SELECT * FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        return dict(row) if row else None

    def insert_order(self, order: dict[str, Any]) -> None:
        self.conn.execute(
            """
            INSERT INTO orders (id, user_id, item_name, quantity, unit_price, total_amount, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                order["id"],
                order["user_id"],
                order["item_name"],
                order["quantity"],
                order["unit_price"],
                order["total_amount"],
                order["status"],
            ),
        )
        self.conn.commit()

    def get_order(self, order_id: str) -> dict[str, Any] | None:
        row = self.conn.execute(
            "SELECT * FROM orders WHERE id = ?", (order_id,)
        ).fetchone()
        return dict(row) if row else None

    def update_order_status(self, order_id: str, status: str) -> None:
        self.conn.execute(
            "UPDATE orders SET status = ? WHERE id = ?", (status, order_id)
        )
        self.conn.commit()

    def insert_payment(self, payment: dict[str, Any]) -> None:
        self.conn.execute(
            """
            INSERT INTO payments (id, order_id, amount, status, gateway_ref)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                payment["id"],
                payment["order_id"],
                payment["amount"],
                payment["status"],
                payment["gateway_ref"],
            ),
        )
        self.conn.commit()

    def list_all_orders(self) -> list[dict[str, Any]]:
        rows = self.conn.execute("SELECT * FROM orders").fetchall()
        return [dict(r) for r in rows]
