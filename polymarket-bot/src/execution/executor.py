from __future__ import annotations

from datetime import date

from py_clob_client.clob_types import OrderArgs

from ..clients.clob_client import PolymarketCLOBClient
from ..config import settings
from ..logger import get_logger
from ..strategy.base import Signal

log = get_logger(__name__)


class RiskBreachError(Exception):
    pass


class Executor:
    """Routes Signals to the CLOB after enforcing per-order and daily caps."""

    def __init__(self, clob: PolymarketCLOBClient) -> None:
        self._clob = clob
        self._daily_notional = 0.0
        self._daily_date = date.today()

    def _check_risk(self, signal: Signal) -> None:
        if date.today() != self._daily_date:
            self._daily_date = date.today()
            self._daily_notional = 0.0

        if signal.size_usdc > settings.max_order_size_usdc:
            raise RiskBreachError(
                f"order size {signal.size_usdc} > cap {settings.max_order_size_usdc}"
            )
        if self._daily_notional + signal.size_usdc > settings.max_daily_notional_usdc:
            raise RiskBreachError(
                f"daily notional {self._daily_notional + signal.size_usdc} > cap "
                f"{settings.max_daily_notional_usdc}"
            )

    async def submit(self, signal: Signal) -> dict | None:
        try:
            self._check_risk(signal)
        except RiskBreachError as e:
            log.warning("risk.block", reason=str(e), signal=signal.__dict__)
            return None

        # Convert USDC notional to share size at the limit price.
        size_shares = round(signal.size_usdc / max(signal.price, 0.01), 2)
        order = OrderArgs(
            token_id=signal.token_id,
            price=signal.price,
            size=size_shares,
            side=signal.side,
        )
        log.info("order.submit", signal=signal.__dict__, size_shares=size_shares)
        result = await self._clob.place_order(order)
        self._daily_notional += signal.size_usdc
        log.info("order.placed", result=result)
        return result
