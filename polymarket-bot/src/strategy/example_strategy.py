from __future__ import annotations

from .base import MarketSnapshot, Signal, Strategy


class WideSpreadMakerStrategy(Strategy):
    """Placeholder: posts a passive bid 1c below midpoint when the spread is wide.

    Replace `evaluate` with real alpha (SMA crossover, arbitrage, sentiment, etc).
    """

    name = "wide_spread_maker"

    def __init__(self, min_spread: float = 0.05, order_size_usdc: float = 5.0) -> None:
        self.min_spread = min_spread
        self.order_size_usdc = order_size_usdc

    async def evaluate(self, snapshot: MarketSnapshot) -> list[Signal]:
        bids = snapshot.order_book.get("bids") or []
        asks = snapshot.order_book.get("asks") or []
        if not bids or not asks:
            return []

        best_bid = float(bids[0]["price"])
        best_ask = float(asks[0]["price"])
        spread = best_ask - best_bid
        if spread < self.min_spread:
            return []

        token_id = snapshot.market.get("clobTokenIds", [None])[0]
        if not token_id:
            return []

        bid_price = round(snapshot.midpoint - 0.01, 2)
        return [
            Signal(
                token_id=token_id,
                side="BUY",
                price=max(0.01, bid_price),
                size_usdc=self.order_size_usdc,
                reason=f"spread={spread:.3f}",
            )
        ]
