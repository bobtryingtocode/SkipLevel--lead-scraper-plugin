from __future__ import annotations

import asyncio
from typing import Any

from ..clients.clob_client import PolymarketCLOBClient
from ..clients.gamma_client import GammaClient
from ..config import settings
from ..execution.executor import Executor
from ..logger import get_logger
from ..strategy.base import MarketSnapshot, Strategy

log = get_logger(__name__)


class MarketScanner:
    """24/7 async loop: fetch markets -> snapshot each -> run strategy -> execute."""

    def __init__(
        self,
        gamma: GammaClient,
        clob: PolymarketCLOBClient,
        strategy: Strategy,
        executor: Executor,
    ) -> None:
        self._gamma = gamma
        self._clob = clob
        self._strategy = strategy
        self._executor = executor
        self._semaphore = asyncio.Semaphore(settings.max_concurrent_markets)

    async def _process_market(self, market: dict[str, Any]) -> None:
        token_ids = market.get("clobTokenIds") or []
        if not token_ids:
            return
        token_id = token_ids[0]

        async with self._semaphore:
            try:
                book, mid = await asyncio.gather(
                    self._clob.get_order_book(token_id),
                    self._clob.get_midpoint(token_id),
                )
            except Exception as e:
                log.warning("market.snapshot_failed", token_id=token_id, error=str(e))
                return

            snapshot = MarketSnapshot(market=market, order_book=book, midpoint=mid)
            try:
                signals = await self._strategy.evaluate(snapshot)
            except Exception as e:
                log.error("strategy.error", token_id=token_id, error=str(e))
                return

            for signal in signals:
                try:
                    await self._executor.submit(signal)
                except Exception as e:
                    log.error("execution.error", signal=signal.__dict__, error=str(e))

    async def _scan_once(self) -> None:
        markets = await self._gamma.list_active_markets(limit=100)
        log.info("scan.tick", n_markets=len(markets), strategy=self._strategy.name)
        await asyncio.gather(*(self._process_market(m) for m in markets))

    async def run_forever(self) -> None:
        backoff = 1.0
        while True:
            try:
                await self._scan_once()
                backoff = 1.0
            except asyncio.CancelledError:
                raise
            except Exception as e:
                log.error("scan.cycle_failed", error=str(e), backoff=backoff)
                await asyncio.sleep(backoff)
                backoff = min(backoff * 2, 60.0)
                continue
            await asyncio.sleep(settings.scan_interval_seconds)
