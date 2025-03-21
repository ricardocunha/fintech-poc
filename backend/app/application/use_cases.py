from __future__ import annotations

from dataclasses import dataclass
from uuid import uuid4

from app.domain.entities import Payment, PaymentStatus
from app.domain.events import DomainEvent
from app.domain.ports import EventBus, PaymentRepository, RiskScoringEngine, StablecoinGateway


@dataclass(slots=True)
class CreatePaymentCommand:
    user_id: str
    amount_usd: float
    destination_wallet: str


class PaymentService:
    def __init__(
        self,
        repository: PaymentRepository,
        risk_engine: RiskScoringEngine,
        stablecoin_gateway: StablecoinGateway,
        event_bus: EventBus,
    ) -> None:
        self.repository = repository
        self.risk_engine = risk_engine
        self.stablecoin_gateway = stablecoin_gateway
        self.event_bus = event_bus

    def create_and_process_payment(self, command: CreatePaymentCommand) -> Payment:
        payment = Payment(
            id=f"pay_{uuid4().hex[:12]}",
            user_id=command.user_id,
            amount_usd=command.amount_usd,
            destination_wallet=command.destination_wallet,
        )
        self.repository.save(payment)
        self.event_bus.publish(DomainEvent(name="payment.created", payload={"payment_id": payment.id}))

        score, summary = self.risk_engine.score_payment(payment)
        payment.risk_score = score
        payment.risk_summary = summary

        if score >= 0.8:
            payment.status = PaymentStatus.REJECTED
            self.event_bus.publish(
                DomainEvent(
                    name="payment.rejected",
                    payload={"payment_id": payment.id, "risk_score": payment.risk_score},
                )
            )
        elif score >= 0.55:
            payment.status = PaymentStatus.REVIEW_REQUIRED
            self.event_bus.publish(
                DomainEvent(
                    name="payment.review_required",
                    payload={"payment_id": payment.id, "risk_score": payment.risk_score},
                )
            )
        else:
            payment.status = PaymentStatus.APPROVED
            self.event_bus.publish(
                DomainEvent(
                    name="payment.approved",
                    payload={"payment_id": payment.id, "risk_score": payment.risk_score},
                )
            )
            payment.tx_hash = self.stablecoin_gateway.settle(payment)
            payment.status = PaymentStatus.SETTLED
            self.event_bus.publish(
                DomainEvent(
                    name="payment.settled",
                    payload={"payment_id": payment.id, "tx_hash": payment.tx_hash},
                )
            )

        return self.repository.save(payment)

    def get_payment(self, payment_id: str) -> Payment | None:
        return self.repository.get(payment_id)

    def list_payments(self) -> list[Payment]:
        return self.repository.list_all()
