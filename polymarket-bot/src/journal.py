from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from .strategy.base import Signal

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "trades.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT NOT NULL,
    strategy TEXT NOT NULL,
    token_id TEXT NOT NULL,
    side TEXT NOT NULL,
    price REAL NOT NULL,
    size_usdc REAL NOT NULL,
    size_shares REAL,
    status TEXT NOT NULL,       -- submitted | filled | rejected | error
    order_id TEXT,
    reason TEXT,
    raw_response TEXT
);
CREATE INDEX IF NOT EXISTS idx_orders_ts ON orders(ts);
CREATE INDEX IF NOT EXISTS idx_orders_token ON orders(token_id);
"""


class TradeJournal:
    """SQLite-backed journal for every signal, submission, and fill."""

    def __init__(self, db_path: Path | str = DEFAULT_DB_PATH) -> None:
        self._path = Path(db_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as con:
            con.executescript(SCHEMA)

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        con = sqlite3.connect(self._path)
        con.row_factory = sqlite3.Row
        try:
            yield con
            con.commit()
        finally:
            con.close()

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat()

    def record(
        self,
        *,
        strategy: str,
        signal: Signal,
        status: str,
        size_shares: float | None = None,
        order_id: str | None = None,
        reason: str | None = None,
        raw_response: dict[str, Any] | None = None,
    ) -> int:
        with self._connect() as con:
            cur = con.execute(
                """
                INSERT INTO orders (ts, strategy, token_id, side, price, size_usdc,
                                    size_shares, status, order_id, reason, raw_response)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    self._now(),
                    strategy,
                    signal.token_id,
                    signal.side,
                    signal.price,
                    signal.size_usdc,
                    size_shares,
                    status,
                    order_id,
                    reason or signal.reason,
                    json.dumps(raw_response) if raw_response else None,
                ),
            )
            return cur.lastrowid

    def recent(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as con:
            rows = con.execute(
                "SELECT * FROM orders ORDER BY ts DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(r) for r in rows]

    def stats(self) -> dict[str, Any]:
        with self._connect() as con:
            by_status = {
                r["status"]: r["n"]
                for r in con.execute(
                    "SELECT status, COUNT(*) AS n FROM orders GROUP BY status"
                ).fetchall()
            }
            totals = con.execute(
                """
                SELECT
                    COUNT(*)                                    AS total,
                    COALESCE(SUM(size_usdc), 0)                 AS notional_usdc,
                    COALESCE(SUM(CASE WHEN side='BUY' THEN size_usdc ELSE 0 END), 0)  AS buy_usdc,
                    COALESCE(SUM(CASE WHEN side='SELL' THEN size_usdc ELSE 0 END), 0) AS sell_usdc
                FROM orders
                WHERE status IN ('submitted', 'filled')
                """
            ).fetchone()
        return {
            "total": totals["total"],
            "notional_usdc": round(totals["notional_usdc"], 2),
            "buy_usdc": round(totals["buy_usdc"], 2),
            "sell_usdc": round(totals["sell_usdc"], 2),
            "by_status": by_status,
        }
