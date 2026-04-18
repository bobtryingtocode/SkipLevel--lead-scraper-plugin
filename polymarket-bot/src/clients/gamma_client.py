from __future__ import annotations

from typing import Any

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from ..config import settings
from ..logger import get_logger

log = get_logger(__name__)


class GammaClient:
    """Read-only wrapper around Polymarket's Gamma metadata API."""

    def __init__(self, host: str | None = None, timeout: float = 10.0) -> None:
        self._client = httpx.AsyncClient(base_url=host or settings.gamma_host, timeout=timeout)

    async def aclose(self) -> None:
        await self._client.aclose()

    @retry(
        stop=stop_after_attempt(4),
        wait=wait_exponential(multiplier=1, min=1, max=8),
        retry=retry_if_exception_type((httpx.TransportError, httpx.HTTPStatusError)),
        reraise=True,
    )
    async def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        resp = await self._client.get(path, params=params)
        resp.raise_for_status()
        return resp.json()

    async def list_active_markets(self, limit: int = 100, offset: int = 0) -> list[dict[str, Any]]:
        params = {"active": "true", "closed": "false", "limit": limit, "offset": offset}
        return await self._get("/markets", params=params)

    async def get_market(self, condition_id: str) -> dict[str, Any]:
        return await self._get(f"/markets/{condition_id}")
