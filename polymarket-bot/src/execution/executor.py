from __future__ import annotations

from datetime import date

from py_clob_client.clob_types import OrderArgs

from ..clients.clob_client import PolymarketCLOBClient
from ..config import settings
from ..journal import TradeJournal
from ..logger import get_logger
from ..strategy.base import Signal

log = get_logger(__name__)


class RiskBreachError(Exception):
    pass


class Executor:
    """Routes Signals to the CLOB after enforcing per-order and daily caps.

    Every signal — accepted, rejected, or errored — is persisted to the trade
    journal so you can audit the bot's behavior after the fact.
    """

    def __init__(
        self,
        clob: PolymarketCLOBClient,
        journal: TradeJournal | None = None,
        strategy_name: str = "unknown",
    ) -> None:
        self._clob = clob
        self._journal = journal or TradeJournal()
        self._strategy_name = strategy_name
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
            self._journal.record(
                strategy=self._strategy_name,
                signal=signal,
                status="rejected",
                reason=str(e),
            )
            return None

        size_shares = round(signal.size_usdc / max(signal.price, 0.01), 2)
        order = OrderArgs(
            token_id=signal.token_id,
            price=signal.price,
            size=size_shares,
            side=signal.side,
        )
        log.info("order.submit", signal=signal.__dict__, size_shares=size_shares)
        try:
            result = await self._clob.place_order(order)
        except Exception as e:
            log.error("order.error", signal=signal.__dict__, error=str(e))
            self._journal.record(
                strategy=self._strategy_name,
                signal=signal,
                status="error",
                size_shares=size_shares,
                reason=str(e),
            )
            raise

        self._daily_notional += signal.size_usdc
        self._journal.record(
            strategy=self._strategy_name,
            signal=signal,
            status="submitted",
            size_shares=size_shares,
            order_id=result.get("orderID") if isinstance(result, dict) else None,
            raw_response=result if isinstance(result, dict) else None,
        )
        log.info("order.placed", result=result)
        return result
