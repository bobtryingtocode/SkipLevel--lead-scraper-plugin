from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Literal


@dataclass(slots=True)
class Signal:
    token_id: str
    side: Literal["BUY", "SELL"]
    price: float        # limit price in [0, 1]
    size_usdc: float    # notional in USDC
    reason: str = ""


@dataclass(slots=True)
class MarketSnapshot:
    """Everything a strategy needs to make a decision for a single market."""
    market: dict[str, Any]
    order_book: dict[str, Any]
    midpoint: float


class Strategy(ABC):
    """Inject custom alpha here. Pure function: snapshot -> signals."""

    name: str = "base"

    @abstractmethod
    async def evaluate(self, snapshot: MarketSnapshot) -> list[Signal]:
        ...
