from __future__ import annotations

from app.application.grc_use_cases import CreateKycCaseCommand, GrcService
from app.infrastructure.ai.grc_graph import LangGraphGrcEngine
from app.infrastructure.event_bus.in_memory import InMemoryEventBus
from app.infrastructure.repositories.in_memory_grc import InMemoryKycCaseRepository


def build_service() -> tuple[GrcService, InMemoryEventBus]:
    bus = InMemoryEventBus()
    service = GrcService(
        repository=InMemoryKycCaseRepository(),
        screening_engine=LangGraphGrcEngine(),
        event_bus=bus,
    )
    return service, bus


def test_kyc_case_approved() -> None:
    service, bus = build_service()

    case = service.create_and_evaluate_case(
        CreateKycCaseCommand(
            user_id="usr_ok",
            full_name="Jane Miller",
            country_code="US",
            declared_monthly_volume_usd=2000,
            wallet_address="0xabc123456789",
        )
    )

    assert case.status.value == "approved"
    assert case.risk_score < 0.6
    assert [event.name for event in bus.list_events()] == ["grc.kyc_submitted", "grc.kyc_approved"]


def test_kyc_case_flagged() -> None:
    service, bus = build_service()

    case = service.create_and_evaluate_case(
        CreateKycCaseCommand(
            user_id="usr_flag",
            full_name="State Minister",
            country_code="IR",
            declared_monthly_volume_usd=75000,
            wallet_address="0x001234567890",
        )
    )

    assert case.status.value == "flagged"
    assert case.risk_score >= 0.6
    assert "high_risk_country" in case.signals
    assert [event.name for event in bus.list_events()] == ["grc.kyc_submitted", "grc.kyc_flagged"]
