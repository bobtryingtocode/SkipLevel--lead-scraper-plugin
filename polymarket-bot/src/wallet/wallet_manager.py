from __future__ import annotations

from functools import cached_property

from eth_account import Account
from eth_account.signers.local import LocalAccount
from web3 import Web3

from ..config import settings
from ..logger import get_logger

log = get_logger(__name__)

USDC_POLYGON = Web3.to_checksum_address("0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174")
ERC20_ABI = [
    {
        "constant": True,
        "inputs": [{"name": "_owner", "type": "address"}],
        "name": "balanceOf",
        "outputs": [{"name": "balance", "type": "uint256"}],
        "type": "function",
    }
]


class WalletManager:
    """Local signer for Polygon. Keys never leave this process."""

    def __init__(self) -> None:
        self._account: LocalAccount = Account.from_key(settings.private_key.get_secret_value())
        self._w3 = Web3(Web3.HTTPProvider(settings.polygon_rpc_url))
        if not self._w3.is_connected():
            raise RuntimeError(f"Cannot connect to Polygon RPC at {settings.polygon_rpc_url}")
        log.info("wallet.ready", address=self.address)

    @property
    def address(self) -> str:
        return self._account.address

    @cached_property
    def _usdc(self):
        return self._w3.eth.contract(address=USDC_POLYGON, abi=ERC20_ABI)

    def matic_balance(self) -> float:
        wei = self._w3.eth.get_balance(self.address)
        return float(self._w3.from_wei(wei, "ether"))

    def usdc_balance(self) -> float:
        raw = self._usdc.functions.balanceOf(self.address).call()
        return raw / 1_000_000  # USDC has 6 decimals

    def sign_message(self, message_hash: bytes) -> str:
        return self._account.signHash(message_hash).signature.hex()
