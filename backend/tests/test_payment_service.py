from __future__ import annotations

from app.application.use_cases import CreatePaymentCommand, PaymentService
from app.infrastructure.ai.risk_graph import LangGraphRiskEngine
from app.infrastructure.blockchain.stablecoin import StablecoinSettlementSimulator
from app.infrastructure.event_bus.in_memory import InMemoryEventBus
from app.infrastructure.repositories.in_memory import InMemoryPaymentRepository


def build_service() -> tuple[PaymentService, InMemoryEventBus]:
    event_bus = InMemoryEventBus()
    service = PaymentService(
        repository=InMemoryPaymentRepository(),
        risk_engine=LangGraphRiskEngine(),
        stablecoin_gateway=StablecoinSettlementSimulator(),
        event_bus=event_bus,
    )
    return service, event_bus


def test_low_risk_payment_gets_settled() -> None:
    service, bus = build_service()

    payment = service.create_and_process_payment(
        CreatePaymentCommand(user_id="usr_123", amount_usd=120.0, destination_wallet="0xabc123456789")
    )

    assert payment.status.value == "settled"
    assert payment.tx_hash is not None
    assert payment.risk_score < 0.55
    assert [event.name for event in bus.list_events()] == [
        "payment.created",
        "payment.approved",
        "payment.settled",
    ]


def test_medium_risk_goes_to_review() -> None:
    service, bus = build_service()

    payment = service.create_and_process_payment(
        CreatePaymentCommand(user_id="usr_123", amount_usd=11000.0, destination_wallet="0xabc123456789")
    )

    assert payment.status.value == "review_required"
    assert 0.55 <= payment.risk_score < 0.8
    assert payment.tx_hash is None
    assert [event.name for event in bus.list_events()] == [
        "payment.created",
        "payment.review_required",
    ]


def test_high_risk_is_rejected() -> None:
    service, bus = build_service()

    payment = service.create_and_process_payment(
        CreatePaymentCommand(user_id="clientx", amount_usd=25000.0, destination_wallet="0x001111111111")
    )

    assert payment.status.value == "rejected"
    assert payment.risk_score >= 0.8
    assert payment.tx_hash is None
    assert [event.name for event in bus.list_events()] == [
        "payment.created",
        "payment.rejected",
    ]
