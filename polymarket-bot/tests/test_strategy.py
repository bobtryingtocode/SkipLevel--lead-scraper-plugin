from __future__ import annotations

import asyncio

from src.strategy.base import MarketSnapshot
from src.strategy.example_strategy import WideSpreadMakerStrategy


def test_wide_spread_emits_buy_signal():
    strat = WideSpreadMakerStrategy(min_spread=0.05, order_size_usdc=5)
    snap = MarketSnapshot(
        market={"clobTokenIds": ["0xabc"]},
        order_book={"bids": [{"price": "0.40"}], "asks": [{"price": "0.60"}]},
        midpoint=0.50,
    )
    signals = asyncio.run(strat.evaluate(snap))
    assert len(signals) == 1
    assert signals[0].side == "BUY"
    assert signals[0].price == 0.49
    assert signals[0].token_id == "0xabc"


def test_tight_spread_emits_nothing():
    strat = WideSpreadMakerStrategy(min_spread=0.05)
    snap = MarketSnapshot(
        market={"clobTokenIds": ["0xabc"]},
        order_book={"bids": [{"price": "0.49"}], "asks": [{"price": "0.51"}]},
        midpoint=0.50,
    )
    assert asyncio.run(strat.evaluate(snap)) == []
