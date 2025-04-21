from __future__ import annotations

from app.domain.entities import Payment
from app.infrastructure.ai.risk_graph import LangGraphRiskEngine


def test_risk_graph_outputs_summary() -> None:
    engine = LangGraphRiskEngine()
    payment = Payment(
        id="pay_1",
        user_id="usr_a",
        amount_usd=5000.0,
        destination_wallet="0xabc987654321",
    )

    score, summary = engine.score_payment(payment)

    assert 0.0 <= score <= 1.0
    assert "score=" in summary


def test_risk_graph_detects_high_risk_pattern() -> None:
    engine = LangGraphRiskEngine()
    payment = Payment(
        id="pay_2",
        user_id="fraudx",
        amount_usd=25000.0,
        destination_wallet="0x001111111111",
    )

    score, summary = engine.score_payment(payment)

    assert score >= 0.8
    assert "High risk" in summary
