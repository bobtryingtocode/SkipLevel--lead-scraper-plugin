from __future__ import annotations

from src.journal import TradeJournal
from src.strategy.base import Signal


def _signal(price: float = 0.5, size: float = 5.0) -> Signal:
    return Signal(token_id="0xabc", side="BUY", price=price, size_usdc=size, reason="test")


def test_record_and_stats(tmp_path):
    journal = TradeJournal(db_path=tmp_path / "t.db")
    journal.record(strategy="s", signal=_signal(), status="submitted", size_shares=10.0)
    journal.record(strategy="s", signal=_signal(size=3.0), status="rejected", reason="cap")

    stats = journal.stats()
    assert stats["total"] == 1  # only submitted/filled count toward notional
    assert stats["notional_usdc"] == 5.0
    assert stats["by_status"] == {"submitted": 1, "rejected": 1}


def test_recent_returns_newest_first(tmp_path):
    journal = TradeJournal(db_path=tmp_path / "t.db")
    for i in range(3):
        journal.record(strategy="s", signal=_signal(price=0.1 * (i + 1)), status="submitted")

    rows = journal.recent(limit=2)
    assert len(rows) == 2
    assert rows[0]["price"] > rows[1]["price"]
