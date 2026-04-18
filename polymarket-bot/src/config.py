from __future__ import annotations

import os

from dotenv import load_dotenv
from pydantic import BaseModel, Field, SecretStr

load_dotenv()


class Settings(BaseModel):
    polygon_rpc_url: str = Field(default_factory=lambda: os.environ["POLYGON_RPC_URL"])
    private_key: SecretStr = Field(default_factory=lambda: SecretStr(os.environ["PRIVATE_KEY"]))
    clob_host: str = Field(default_factory=lambda: os.getenv("CLOB_HOST", "https://clob.polymarket.com"))
    gamma_host: str = Field(default_factory=lambda: os.getenv("GAMMA_HOST", "https://gamma-api.polymarket.com"))
    chain_id: int = Field(default_factory=lambda: int(os.getenv("CHAIN_ID", "137")))

    scan_interval_seconds: float = Field(default_factory=lambda: float(os.getenv("SCAN_INTERVAL_SECONDS", "15")))
    max_concurrent_markets: int = Field(default_factory=lambda: int(os.getenv("MAX_CONCURRENT_MARKETS", "20")))

    max_order_size_usdc: float = Field(default_factory=lambda: float(os.getenv("MAX_ORDER_SIZE_USDC", "25")))
    max_daily_notional_usdc: float = Field(default_factory=lambda: float(os.getenv("MAX_DAILY_NOTIONAL_USDC", "200")))

    log_level: str = Field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))


settings = Settings()
