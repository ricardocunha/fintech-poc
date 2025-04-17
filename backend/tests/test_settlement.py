from __future__ import annotations

from app.domain.entities import Payment
from app.infrastructure.blockchain.stablecoin import StablecoinSettlementSimulator


def test_settlement_hash_is_deterministic() -> None:
    gateway = StablecoinSettlementSimulator()
    payment = Payment(
        id="pay_x",
        user_id="user_a",
        amount_usd=100.0,
        destination_wallet="0xabc",
    )

    tx1 = gateway.settle(payment)
    tx2 = gateway.settle(payment)

    assert tx1.startswith("0x")
    assert tx1 == tx2
    assert len(tx1) == 66
