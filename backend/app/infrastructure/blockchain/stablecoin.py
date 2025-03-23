from __future__ import annotations

import hashlib

from app.domain.entities import Payment
from app.domain.ports import StablecoinGateway


class StablecoinSettlementSimulator(StablecoinGateway):
    """Simulates on-chain settlement for USDC-like transfers."""

    def settle(self, payment: Payment) -> str:
        raw = f"{payment.id}:{payment.user_id}:{payment.amount_usd}:{payment.destination_wallet}"
        digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        return f"0x{digest[:64]}"
