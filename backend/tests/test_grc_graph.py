from __future__ import annotations

from app.domain.entities import KycCase
from app.infrastructure.ai.grc_graph import LangGraphGrcEngine


def test_grc_graph_builds_summary() -> None:
    engine = LangGraphGrcEngine()
    kyc_case = KycCase(
        id="kyc_1",
        user_id="u1",
        full_name="Jane Miller",
        country_code="US",
        declared_monthly_volume_usd=1500,
        wallet_address="0xabc12345",
    )

    score, summary, signals = engine.evaluate_case(kyc_case)

    assert 0.0 <= score <= 1.0
    assert "KYC decision" in summary
    assert isinstance(signals, list)


def test_grc_graph_signals_watchlist() -> None:
    engine = LangGraphGrcEngine()
    kyc_case = KycCase(
        id="kyc_2",
        user_id="u2",
        full_name="R. Minister",
        country_code="IR",
        declared_monthly_volume_usd=100000,
        wallet_address="0x00123456",
    )

    score, _, signals = engine.evaluate_case(kyc_case)

    assert score >= 0.6
    assert "high_risk_country" in signals
    assert "pep_hit" in signals
