from __future__ import annotations

import asyncio
import signal

from .clients.clob_client import PolymarketCLOBClient
from .clients.gamma_client import GammaClient
from .execution.executor import Executor
from .journal import TradeJournal
from .logger import configure_logging, get_logger
from .scanner.market_scanner import MarketScanner
from .strategy.example_strategy import WideSpreadMakerStrategy
from .wallet.wallet_manager import WalletManager


async def _main() -> None:
    configure_logging()
    log = get_logger("main")

    wallet = WalletManager()
    log.info("wallet.balances", matic=wallet.matic_balance(), usdc=wallet.usdc_balance())

    gamma = GammaClient()
    clob = PolymarketCLOBClient()
    strategy = WideSpreadMakerStrategy()
    journal = TradeJournal()
    executor = Executor(clob, journal=journal, strategy_name=strategy.name)
    scanner = MarketScanner(gamma=gamma, clob=clob, strategy=strategy, executor=executor)

    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, stop.set)

    runner = asyncio.create_task(scanner.run_forever())
    await stop.wait()
    log.info("shutdown.signal_received")
    runner.cancel()
    try:
        await runner
    except asyncio.CancelledError:
        pass
    await gamma.aclose()
    log.info("shutdown.complete")


def main() -> None:
    asyncio.run(_main())


if __name__ == "__main__":
    main()
