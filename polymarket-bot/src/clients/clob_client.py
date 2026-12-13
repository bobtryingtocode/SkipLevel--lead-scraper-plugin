from __future__ import annotations

import asyncio
from typing import Any

from py_clob_client.client import ClobClient
from py_clob_client.clob_types import ApiCreds, OrderArgs
from py_clob_client.constants import POLYGON
from tenacity import retry, stop_after_attempt, wait_exponential

from ..config import settings
from ..logger import get_logger

log = get_logger(__name__)


class PolymarketCLOBClient:
    """Async-friendly wrapper over the synchronous py-clob-client."""

    def __init__(self) -> None:
        self._client = ClobClient(
            host=settings.clob_host,
            key=settings.private_key.get_secret_value(),
            chain_id=settings.chain_id or POLYGON,
        )
        creds: ApiCreds = self._client.create_or_derive_api_creds()
        self._client.set_api_creds(creds)

    async def _run(self, fn, *args, **kwargs):
        return await asyncio.to_thread(fn, *args, **kwargs)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=4), reraise=True)
    async def get_order_book(self, token_id: str) -> dict[str, Any]:
        return await self._run(self._client.get_order_book, token_id)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=4), reraise=True)
    async def get_midpoint(self, token_id: str) -> float:
        result = await self._run(self._client.get_midpoint, token_id)
        return float(result["mid"])

    async def place_order(self, order: OrderArgs) -> dict[str, Any]:
        signed = await self._run(self._client.create_order, order)
        return await self._run(self._client.post_order, signed)

    async def cancel_order(self, order_id: str) -> dict[str, Any]:
        return await self._run(self._client.cancel, order_id=order_id)
